
import pandas as pd
import psycopg
import logging

# Configure logging
logging.basicConfig(
    filename="logs/load_orders.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Database configuration
DB_CONFIG = {
    "dbname": "ecommerce_db",
    "user": "datauser",
    "password": "dev_password_123",
    "host": "localhost",
    "port": 5432
}

CSV_PATH = "data/raw/orders.csv"

try:
    logging.info("ETL pipeline started")

    # Step 1: Read CSV
    df = pd.read_csv(CSV_PATH)

    logging.info(f"CSV loaded: {len(df)} records")

    # Step 2: Validate data
    required_columns = [
        "order_id", "customer_name", "email", "product",
        "quantity", "unit_price", "total_amount",
        "order_status", "order_date"
    ]

    if list(df.columns) != required_columns:
        raise ValueError("CSV columns do not match expected schema")

    if df.isnull().any().any():
        raise ValueError("CSV contains missing values")

    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs found")

    if (df["quantity"] <= 0).any():
        raise ValueError("Invalid quantity found")

    if (df["unit_price"] < 0).any() or (df["total_amount"] < 0).any():
        raise ValueError("Invalid monetary value found")

    logging.info("Data validation successful")

    # Step 3: Connect to PostgreSQL
    with psycopg.connect(**DB_CONFIG) as conn:

        with conn.cursor() as cur:

            # Step 4: Insert records
            insert_query = """
                INSERT INTO orders (
                    order_id, customer_name, email, product,
                    quantity, unit_price, total_amount,
                    order_status, order_date
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            records = list(df.itertuples(index=False, name=None))

            cur.executemany(insert_query, records)

            logging.info(f"Inserted {len(records)} records")

    logging.info("ETL pipeline completed successfully")

    print(f"Successfully loaded {len(df)} records into PostgreSQL!")

except Exception as e:
    logging.exception("ETL pipeline failed")
    print("Pipeline failed:", e)
