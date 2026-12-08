import pandas as pd
from db import get_engine

engine = get_engine()

query = """
    SELECT 
        carrier,
        COUNT(*) AS orders,
        ROUND(AVG(CASE WHEN delivery_date - order_date > 5 THEN 1 ELSE 0 END) * 100,1)
            AS late_rate_pct
    FROM raw.orders
    WHERE channel = 'Online'
    GROUP BY carrier
    ORDER BY late_rate_pct DESC;
"""

late_rate = pd.read_sql(query, engine)

print("--- LATE DELIVERY RATE (from PostgreSQL) ---")
print(late_rate)

worst = late_rate.iloc[0]
print(f"\nWorst carrier: {worst['carrier']} ({worst['late_rate_pct']}% late)")

orders = pd.read_sql("SELECT * FROM raw.orders;", engine)

print("\n--- FULL TABLE ---")
print(f"Shape: {orders.shape}")
print(orders.dtypes)