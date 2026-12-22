
import pandas as pd
from pathlib import Path

project_dir = Path(__file__).resolve().parents[1]

csv_file = project_dir / "data/raw/orders.csv"

df = pd.read_csv(csv_file)

new_orders = []

for i in range(1001, 1101):

    new_orders.append({
        "order_id": f"ORD{i:04d}",
        "customer_name": f"Customer_{i}",
        "email": f"customer{i}@example.com",
        "product": "Laptop",
        "quantity": 2,
        "unit_price": 50000,
        "total_amount": 100000,
        "order_status": "Processing",
        "order_date": "2026-12-18"
    })

new_df = pd.DataFrame(new_orders)

updated_df = pd.concat(
    [df, new_df],
    ignore_index=True
)

updated_df.to_csv(csv_file, index=False)

print("100 new orders added successfully!")
print(f"Total CSV records: {len(updated_df)}")
