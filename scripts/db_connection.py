
import os
import psycopg
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Read database configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

def get_connection():
    """Create and return a PostgreSQL connection."""
    return psycopg.connect(**DB_CONFIG)


if __name__ == "__main__":
    try:
        with get_connection() as conn:
            print("Successfully connected to PostgreSQL!")

            with conn.cursor() as cur:
                cur.execute("SELECT version();")
                print(cur.fetchone()[0])

    except psycopg.Error as error:
        print("Database connection failed!")
        print(error)
