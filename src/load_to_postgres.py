import pandas as pd
from sqlalchemy import text
from db import get_engine

engine = get_engine()


# EXTRACT
online = pd.read_sql(
    "SELECT * FROM raw.orders WHERE channel = 'Online';",
    engine,
    parse_dates=["order_date", "delivery_date"],
)
print(f"Online orders read: {len(online):,}")


# TRANSFORM
online["delivery_days"] = (online["delivery_date"] - online["order_date"]).dt.days
online["is_late"] = online["delivery_days"] > 5

carrier_performance = (
    online.groupby("carrier")
    .agg(
        orders=("order_id", "count"),
        avg_delivery_days=("delivery_days", "mean"),
        late_rate_pct=("is_late", "mean"),
        avg_shipping_cost=("shipping_cost", "mean"),
    )
    .reset_index()
)

carrier_performance["late_rate_pct"] = carrier_performance["late_rate_pct"] * 100
carrier_performance = carrier_performance.round(2)

print("\n --- CARRIER PERFORMANCE (calculated in pandas) ---")
print(carrier_performance)


# LOAD
with engine.begin() as conn:
    conn.execute(text("CREATE SCHEMA IF NOT EXISTS analytics;"))

carrier_performance.to_sql(
    name="carrier_performance",
    con=engine,
    schema="analytics",
    if_exists="replace",
    index=False,
)
print("\nTable analytics.carrier_performance saved!")


# VALIDATION
check = pd.read_sql("SELECT * FROM analytics.carrier_performance ORDER BY late_rate_pct DESC;", engine)
print("\n--- READ BACK FROM POSTGRESQL ---")
print(check)