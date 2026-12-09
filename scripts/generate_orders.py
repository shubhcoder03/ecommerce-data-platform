
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Reproducible sample data
random.seed(42)

# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_FILE = PROJECT_DIR / "data" / "raw" / "orders.csv"

# Sample e-commerce data
cities = ["Mumbai", "Pune", "Delhi", "Bangalore",
          "Hyderabad", "Chennai", "Kolkata", "Jaipur"]

categories = ["Electronics", "Clothing", "Home",
              "Books", "Beauty", "Sports"]

payment_methods = ["UPI", "Credit Card", "Debit Card",
                   "Cash on Delivery", "Net Banking"]

order_statuses = ["Delivered", "Shipped", "Processing",
                  "Cancelled", "Returned"]

products = {
    "Electronics": ["P001", "P002", "P003", "P004"],
    "Clothing": ["P005", "P006", "P007", "P008"],
    "Home": ["P009", "P010", "P011", "P012"],
    "Books": ["P013", "P014", "P015", "P016"],
    "Beauty": ["P017", "P018", "P019", "P020"],
    "Sports": ["P021", "P022", "P023", "P024"]
}

fields = [
    "order_id", "order_date", "customer_id",
    "product_id", "product_category", "quantity",
    "unit_price", "discount_pct", "payment_method",
    "order_status", "city", "total_amount"
]

# Generate orders
orders = []

for i in range(1, 1001):
    category = random.choice(categories)
    quantity = random.randint(1, 5)
    unit_price = round(random.uniform(199, 15000), 2)
    discount_pct = random.choice([0, 5, 10, 15, 20])

    total_amount = round(
        quantity * unit_price * (1 - discount_pct / 100), 2
    )

    order_date = datetime.now() - timedelta(
        days=random.randint(0, 90),
        hours=random.randint(0, 23)
    )

    order = {
        "order_id": f"ORD{i:05d}",
        "order_date": order_date.strftime("%Y-%m-%d %H:%M:%S"),
        "customer_id": f"CUST{random.randint(1, 300):04d}",
        "product_id": random.choice(products[category]),
        "product_category": category,
        "quantity": quantity,
        "unit_price": unit_price,
        "discount_pct": discount_pct,
        "payment_method": random.choice(payment_methods),
        "order_status": random.choice(order_statuses),
        "city": random.choice(cities),
        "total_amount": total_amount
    }

    orders.append(order)

# Write CSV file
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(orders)

print(f"Successfully generated {len(orders)} orders!")
print(f"File saved at: {OUTPUT_FILE}")
