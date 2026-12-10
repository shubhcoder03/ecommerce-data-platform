
import pandas as pd

# Read CSV dataset
df = pd.read_csv("data/raw/orders.csv")


# Convert order_date from string to datetime
df["order_date"] = pd.to_datetime(df["order_date"])

print("\nDate Data Type:")
print(df["order_date"].dtype)

# Calculate order value excluding cancelled orders
valid_orders = df[df["order_status"] != "Cancelled"]

realizable_order_value = valid_orders["total_amount"].sum()

print("\nOrder Value Excluding Cancelled Orders: ₹",
      realizable_order_value)

# Calculate delivered order value
delivered_orders = df[df["order_status"] == "Delivered"]

delivered_value = delivered_orders["total_amount"].sum()

print("\nDelivered Order Value: ₹", delivered_value)

# Monthly order analysis
df["month"] = df["order_date"].dt.month

print("\nMonthly Order Count:")
print(df.groupby("month")["order_id"].count())




print("========== DATASET OVERVIEW ==========")

# Dataset dimensions
print("\nDataset Shape:", df.shape)

# Column information
print("\nColumn Information:")
print(df.info())

# First five records
print("\nFirst 5 Records:")
print(df.head())

print("\n========== DATA QUALITY CHECKS ==========")

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check duplicate records
print("\nDuplicate Rows:", df.duplicated().sum())

# Check duplicate order IDs
print("Duplicate Order IDs:", df["order_id"].duplicated().sum())

# Verify total amount calculation
invalid_amounts = df[
    df["total_amount"] != df["quantity"] * df["unit_price"]
]

print("Invalid Total Amounts:", len(invalid_amounts))

print("\n========== BUSINESS ANALYSIS ==========")

# Total revenue
print("\nTotal Revenue: ₹", df["total_amount"].sum())

# Orders by status
print("\nOrders by Status:")
print(df["order_status"].value_counts())

# Top 5 products by revenue
print("\nRevenue by Product:")
print(
    df.groupby("product")["total_amount"]
    .sum()
    .sort_values(ascending=False)
)

print("\n========== VALIDATION COMPLETED ==========")
