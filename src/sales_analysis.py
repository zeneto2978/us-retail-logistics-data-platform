import pandas as pd

df = pd.read_csv("data/raw/sales.csv")

df["order_date"] = pd.to_datetime(df["order_date"])

df["revenue"] = df["quantity"] * df["unit_price"]

# KEY PERFORMANCE INDICATORS (KPIs)

total_revenue = df["revenue"].sum()

total_orders = df["order_id"].nunique()

total_units = df["quantity"].sum()

average_order_value = total_revenue / total_orders

print("\n--- BUSINESS KPIs ---")

print(f"Total Revenue: ${total_revenue:,.2f}")
print(f"Total Orders: {total_orders}")
print(f"Total Units Sold: {total_units}")
print(f"Average Order Value: ${average_order_value:,.2f}")


# REVENUE BY STATE

revenue_by_state = (
    df.groupby("state") ["revenue"]
    .sum()
    .sort_values(ascending=False)
)

print("\n --- REVENUE BY STATE ---")
print(revenue_by_state)


# REVENUE BY CATEGORY

revenue_by_category = (
    df.groupby("category") ["revenue"]
    .sum()
    .sort_values(ascending=False)
)

print("\n --- REVENUE BY CATEGORY ---")
print(revenue_by_category)


# BEST-SELLING PRODUCTS

units_by_product = (
    df.groupby("product") ["quantity"]
    .sum()
    .sort_values(ascending=False)
)

print("\n --- BEST-SELLING PRODUCTS ---")
print(units_by_product)


# FILTERING DATA

nj_sales = df.loc[df["state"] == "NJ"]

print("\n --- NEW JERSEY SALES ---")
print(nj_sales)

high_value_sales = df.loc[df["revenue"] >= 1000]

print("\n --- HIGH VALUE SALES ---")
print(high_value_sales)