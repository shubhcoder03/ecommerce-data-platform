
import csv
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_DIR / "data" / "raw" / "orders.csv"

total_orders = 0
total_order_value = 0.0
delivered_revenue = 0.0

category_orders = Counter()
category_revenue = defaultdict(float)
payment_counts = Counter()
status_counts = Counter()
city_orders = Counter()

order_ids = set()
duplicate_ids = 0
missing_values = 0
invalid_amounts = 0

with open(INPUT_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        total_orders += 1

        # Extract values
        order_id = row["order_id"]
        category = row["product_category"]
        status = row["order_status"]
        payment = row["payment_method"]
        city = row["city"]

        quantity = int(row["quantity"])
        unit_price = float(row["unit_price"])
        discount = float(row["discount_pct"])
        amount = float(row["total_amount"])

        # Data quality checks
        if order_id in order_ids:
            duplicate_ids += 1
        order_ids.add(order_id)

        if any(value == "" for value in row.values()):
            missing_values += 1

        expected_amount = round(
            quantity * unit_price * (1 - discount / 100), 2
        )

        if abs(amount - expected_amount) > 0.01:
            invalid_amounts += 1

        # Business metrics
        total_order_value += amount

        if status == "Delivered":
            delivered_revenue += amount

        category_orders[category] += 1
        category_revenue[category] += amount
        payment_counts[payment] += 1
        status_counts[status] += 1
        city_orders[city] += 1


# Display analysis
print("\n========== E-COMMERCE DATA ANALYSIS ==========")

print(f"\nTotal orders: {total_orders}")
print(f"Total order value: Rs. {total_order_value:,.2f}")
print(f"Delivered revenue: Rs. {delivered_revenue:,.2f}")

print("\n--- Orders by Category ---")
for category, count in category_orders.most_common():
    print(f"{category}: {count} orders")

print("\n--- Revenue by Category ---")
for category, revenue in sorted(
    category_revenue.items(),
    key=lambda item: item[1],
    reverse=True
):
    print(f"{category}: Rs. {revenue:,.2f}")

print("\n--- Payment Methods ---")
for payment, count in payment_counts.most_common():
    print(f"{payment}: {count}")

print("\n--- Order Status ---")
for status, count in status_counts.most_common():
    print(f"{status}: {count}")

print("\n--- Orders by City ---")
for city, count in city_orders.most_common():
    print(f"{city}: {count}")

print("\n--- Data Quality Report ---")
print(f"Duplicate order IDs: {duplicate_ids}")
print(f"Rows with missing values: {missing_values}")
print(f"Invalid order amounts: {invalid_amounts}")

print("\n==============================================")
