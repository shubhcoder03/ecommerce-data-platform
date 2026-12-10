
import pandas as pd
import logging
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Input file
DATA_FILE = BASE_DIR / "data" / "raw" / "orders.csv"

# Log directory
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    filename=LOG_DIR / "pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def run_pipeline():

    try:
        logging.info("Pipeline started")

        # Read data
        df = pd.read_csv(DATA_FILE)
        logging.info("CSV file loaded successfully")

        # Convert date
        df["order_date"] = pd.to_datetime(
            df["order_date"],
            errors="coerce"
        )

        # Validate records
        missing_values = df.isnull().sum().sum()

        if missing_values > 0:
            logging.warning(
                f"Dataset contains {missing_values} missing values"
            )

        # Calculate business value
        valid_orders = df[
            df["order_status"] != "Cancelled"
        ]

        total_value = valid_orders["total_amount"].sum()

        logging.info(f"Total valid order value: {total_value}")

        print("Pipeline executed successfully!")
        print("Total records:", len(df))
        print("Valid order value: ₹", total_value)

    except FileNotFoundError:
        logging.error(f"Input file not found: {DATA_FILE}")
        print("ERROR: CSV file not found!")

    except Exception:
        logging.exception("Unexpected pipeline failure")
        print("ERROR: Pipeline execution failed!")

    finally:
        logging.info("Pipeline execution finished")


if __name__ == "__main__":
    run_pipeline()
