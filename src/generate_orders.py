# Simulates the order system of a US retail company.
# In a real company, this data would come from a database or an API.
import numpy as np
import pandas as pd

# 1. CONFIGURATION
rng = np.random.default_rng(seed=42)  # Fixed seed: same data every run.
N_ORDERS = 5000

products = pd.DataFrame({
    "product": ["Laptop", "Monitor", "Keyboard", "Mouse", "Headphones", "Webcam",
                "Office Chair", "Desk", "Bookshelf", "Desk Lamp", "Coffee Maker", "Water Bottle"],
    "category": ["Electronics"] * 6 + ["Furniture"] * 3 + ["Home"] * 3,
    "unit_price": [850.0, 250.0, 65.0, 35.0, 120.0, 90.0,
                   180.0, 320.0, 140.0, 45.0, 95.0, 25.0],
})

states = ["CA", "TX", "NY", "FL", "NJ", "PA", "IL", "WA", "GA", "OH"]
state_weights = [0.20, 0.16, 0.14, 0.12, 0.08, 0.08, 0.07, 0.06, 0.05, 0.04]

carriers = ["UPS", "FedEx", "USPS"]
carrier_days = {"UPS": (2, 5), "FedEx": (1, 4), "USPS": (3, 8)}

# Seasonality: more orders in November and December (holiday season).
month_weights = np.array([7, 6, 7, 7, 8, 8, 8, 8, 8, 9, 12, 12], dtype=float)
month_weights /= month_weights.sum()

# 2. ORDER GENERATION
months = rng.choice(np.arange(1, 13), size=N_ORDERS, p=month_weights)
days = rng.integers(1, 29, size=N_ORDERS)
order_date = pd.to_datetime({"year": 2025, "month": months, "day": days})

product_idx = rng.integers(0, len(products), size=N_ORDERS)
carrier = rng.choice(carriers, size=N_ORDERS, p=[0.45, 0.35, 0.20])

ship_delay = rng.integers(0, 3, size=N_ORDERS)
transit = np.array([rng.integers(carrier_days[c][0], carrier_days[c][1] + 1) for c in carrier])
ship_date = order_date + pd.to_timedelta(ship_delay, unit="D")
delivery_date = ship_date + pd.to_timedelta(transit, unit="D")

orders = pd.DataFrame({
    "order_date": order_date,
    "customer_id": rng.integers(1, 1501, size=N_ORDERS),
    "state": rng.choice(states, size=N_ORDERS, p=state_weights),
    "channel": rng.choice(["Online", "Store"], size=N_ORDERS, p=[0.7, 0.3]),
    "product": products["product"].to_numpy()[product_idx],
    "category": products["category"].to_numpy()[product_idx],
    "quantity": rng.choice([1, 1, 1, 2, 2, 3, 4, 5], size=N_ORDERS),
    "unit_price": products["unit_price"].to_numpy()[product_idx],
    "carrier": carrier,
    "ship_date": ship_date,
    "delivery_date": delivery_date,
    "shipping_cost": np.round(rng.uniform(5, 40, size=N_ORDERS), 2),
})

# Store purchases are not shipped: no carrier, dates or shipping cost.
store = orders["channel"] == "Store"
orders.loc[store, ["carrier", "ship_date", "delivery_date"]] = None
orders.loc[store, "shipping_cost"] = 0.0

orders = orders.sort_values("order_date").reset_index(drop=True)

# Order IDs follow the chronological order, like in a real system.
orders.insert(0, "order_id", np.arange(100001, 100001 + N_ORDERS))

# 3. EXPORT
orders.to_csv("data/raw/orders_2025.csv", index=False)
print(f"Generated {len(orders):,} orders -> data/raw/orders_2025.csv")