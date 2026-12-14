
import psycopg

# Database connection configuration
DB_CONFIG = {
    "dbname": "ecommerce_db",
    "user": "datauser",
    "password": "dev_password_123",
    "host": "localhost",
    "port": 5432
}

try:
    # Establish database connection
    with psycopg.connect(**DB_CONFIG) as conn:

        # Create a cursor
        with conn.cursor() as cur:

            # Execute SQL query
            cur.execute("SELECT current_database(), current_user;")

            # Fetch query result
            result = cur.fetchone()

            print("Database connected successfully!")
            print("Database:", result[0])
            print("User:", result[1])

except Exception as e:
    print("Database connection failed:", e)
