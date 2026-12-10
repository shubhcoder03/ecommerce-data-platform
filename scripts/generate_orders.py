
import pandas as pd
import random
from faker import Faker

# Initialize Faker
fake = Faker()

# Available products
products = {
    "Laptop": 55000,
    "Mobile": 25000,
    "Headphones": 2000,
    "Keyboard": 1500,
    "Monitor": 12000,
    "Mouse": 800,
    "Smartwatch": 5000
}

# Possible order statuses
statuses = ["Delivered", "Pending", "Cancelled", "Shipped"]

orders = []

# Generate 1000 orders
for i in range(1000):

    product = random.choice(list(products.keys()))
    quantity = random.randint(1, 5)
    unit_price = products[product]

    order = {
        "order_id": f"ORD{10001 + i}",
        "customer_name": fake.name(),
        "email": fake.email(),
        "product": product,
        "quantity": quantity,
        "unit_price": unit_price,
        "total_amount": quantity * unit_price,
        "order_status": random.choice(statuses),
        "order_date": fake.date_between(
            start_date="-1y",
            end_date="today"
        )
    }

    orders.append(order)

# Convert records into DataFrame
df = pd.DataFrame(orders)

# Save CSV file
df.to_csv("../data/raw/orders.csv", index=False)

print("Successfully generated 1000 orders!")
print(df.head())
print("\nDataset shape:", df.shape)
