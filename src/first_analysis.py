import pandas as pd

df = pd.read_csv("data/raw/sales.csv")

print("\n--- FIRST FIVE RECORDS ---")
print(df.head())

print("\n --- DATASET SHAPE ---")
print(df.shape)

print("\n --- DATASET INFORMATION ---")
df.info()

df["revenue"] = df["quantity"] * df["unit_price"]

total_revenue = df["revenue"].sum()

print("\n--- TOTAL REVENUE ---")
print(f"Total revenue: ${total_revenue:,.2f}")