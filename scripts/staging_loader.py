
import pandas as pd
import psycopg2
import logging

# Configure logging
logging.basicConfig(
    filename="logs/staging_loader.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

try:
    # Step 1: Read CSV
    df = pd.read_csv("data/raw/orders.csv")

    logging.info("CSV file loaded successfully")

    # Step 2: Connect to PostgreSQL
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="ecommerce_db",
        user="datauser",
        password="dev_password_123"
    )

    cursor = conn.cursor()

    # Step 3: Prepare insert query
    insert_query = """
        INSERT INTO staging_orders (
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
    """

    # Step 4: Convert DataFrame to records
    records = df.where(pd.notnull(df), None).values.tolist()

    # Step 5: Insert records
    cursor.executemany(insert_query, records)

    # Step 6: Commit transaction
    conn.commit()

    logging.info("%s records inserted into staging_orders", len(records))

    print(f"Successfully loaded {len(records)} records!")

except Exception as e:
    if "conn" in locals():
        conn.rollback()

    logging.error("Staging load failed: %s", e)
    print("Staging load failed:", e)

finally:
    if "cursor" in locals():
        cursor.close()

    if "conn" in locals():
        conn.close()
