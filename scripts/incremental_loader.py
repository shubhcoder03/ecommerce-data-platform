
import os
import logging
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv


# 1. Project configuration
PROJECT_DIR = Path(__file__).resolve().parents[1]
CSV_FILE = PROJECT_DIR / "data" / "raw" / "orders.csv"
LOG_FILE = PROJECT_DIR / "logs" / "pipeline.log"

load_dotenv(PROJECT_DIR / ".env")


# 2. Logging configuration
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# 3. Database connection
def get_connection():

    required_vars = [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD"
    ]

    missing = [var for var in required_vars if not os.getenv(var)]

    if missing:
        raise ValueError(f"Missing environment variables: {missing}")

    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


# 3.1 Create audit record
def create_audit_record():

    query = """
        INSERT INTO pipeline_audit (
            pipeline_name,
            status
        )
        VALUES (%s, %s)
        RETURNING run_id
    """

    with get_connection() as conn:

        with conn.cursor() as cursor:

            cursor.execute(
                query,
                ("ecommerce_incremental_loader", "RUNNING")
            )

            run_id = cursor.fetchone()[0]

    return run_id


# 3.2 Update audit record
def update_audit_record(
    run_id,
    status,
    extracted=0,
    rejected=0,
    csv_duplicates=0,
    database_duplicates=0,
    inserted=0,
    error=None
):

    query = """
        UPDATE pipeline_audit
        SET
            completed_at = CURRENT_TIMESTAMP,
            status = %s,
            extracted_count = %s,
            rejected_count = %s,
            csv_duplicates = %s,
            database_duplicates = %s,
            inserted_count = %s,
            error_message = %s
        WHERE run_id = %s
    """

    with get_connection() as conn:

        with conn.cursor() as cursor:

            cursor.execute(
                query,
                (
                    status,
                    extracted,
                    rejected,
                    csv_duplicates,
                    database_duplicates,
                    inserted,
                    error,
                    run_id
                )
            )


# 4. Extract CSV records
def extract_data():

    logger.info("Incremental ETL started")

    df = pd.read_csv(CSV_FILE)

    logger.info(f"Records extracted: {len(df)}")

    return df


# 5. Validate records
def validate_data(df):

    required_columns = [
        "order_id",
        "customer_name",
        "product",
        "quantity",
        "unit_price",
        "total_amount",
        "order_date"
    ]

    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing CSV columns: {missing_columns}")

    df = df.copy()

    # Convert numeric fields
    for col in ["quantity", "unit_price", "total_amount"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Convert date field
    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce"
    )

    # Validate required fields
    valid_mask = (
        df["order_id"].notna()
        & df["order_id"].astype(str).str.strip().ne("")
        & df["customer_name"].notna()
        & df["customer_name"].astype(str).str.strip().ne("")
        & df["product"].notna()
        & df["product"].astype(str).str.strip().ne("")
        & df["quantity"].notna()
        & df["quantity"].gt(0)
        & df["unit_price"].notna()
        & df["unit_price"].ge(0)
        & df["total_amount"].notna()
        & df["total_amount"].ge(0)
        & df["order_date"].notna()
    )

    valid_df = df[valid_mask].copy()

    rejected_count = len(df) - len(valid_df)

    logger.info(f"Rejected records: {rejected_count}")

    # Remove duplicate order IDs within CSV
    before_dedup = len(valid_df)

    valid_df = valid_df.drop_duplicates(
        subset=["order_id"],
        keep="first"
    )

    csv_duplicates = before_dedup - len(valid_df)

    logger.info(f"CSV duplicates removed: {csv_duplicates}")

    return valid_df, rejected_count, csv_duplicates


# 6. Load new records into PostgreSQL
def load_data(df):

    insert_query = """
        INSERT INTO orders (
            order_id,
            customer_name,
            email,
            product,
            quantity,
            unit_price,
            total_amount,
            order_status,
            order_date
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (order_id) DO NOTHING
    """

    records = []

    for row in df.itertuples(index=False):

        records.append((
            str(row.order_id),
            row.customer_name,
            None if pd.isna(row.email) else row.email,
            row.product,
            int(row.quantity),
            float(row.unit_price),
            float(row.total_amount),
            None if pd.isna(row.order_status) else row.order_status,
            row.order_date.date()
        ))

    batch_size = 500

    with get_connection() as conn:

        with conn.cursor() as cursor:

            for start in range(0, len(records), batch_size):

                batch = records[start:start + batch_size]

                cursor.executemany(insert_query, batch)

            inserted_count = cursor.rowcount

    return inserted_count


# 7. Main execution

def main():

    run_id = None

    extracted = 0
    rejected = 0
    csv_duplicates = 0
    database_duplicates = 0
    inserted = 0

    try:

        # Create audit entry
        run_id = create_audit_record()

        logger.info(f"Pipeline run ID: {run_id}")

        # Extract
        df = extract_data()
        extracted = len(df)

        # Validate
        valid_df, rejected, csv_duplicates = validate_data(df)

        # Load
        inserted = load_data(valid_df)

        database_duplicates = len(valid_df) - inserted

        # Mark execution successful
        update_audit_record(
            run_id,
            "SUCCESS",
            extracted,
            rejected,
            csv_duplicates,
            database_duplicates,
            inserted
        )

        logger.info("Incremental ETL completed successfully")

        print("\n========== ETL SUMMARY ==========")
        print(f"Run ID                  : {run_id}")
        print(f"Extracted records       : {extracted}")
        print(f"Rejected records        : {rejected}")
        print(f"CSV duplicates          : {csv_duplicates}")
        print(f"Database duplicates     : {database_duplicates}")
        print(f"New records inserted    : {inserted}")
        print("Status                  : SUCCESS")
        print("=================================")

    except Exception as e:

        logger.exception("Incremental ETL failed")

        if run_id is not None:

            try:

                update_audit_record(
                    run_id,
                    "FAILED",
                    extracted,
                    rejected,
                    csv_duplicates,
                    database_duplicates,
                    inserted,
                    str(e)
                )

            except Exception:

                logger.exception("Failed to update audit record")

        raise


if __name__ == "__main__":
    main()

