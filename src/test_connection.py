from sqlalchemy import text

from db import get_engine

engine = get_engine()

with engine.connect() as conn:
    version = conn.execute(text("SELECT version();")).scalar()

    total = conn.execute(text("SELECT COUNT(*) FROM raw.orders;")).scalar()

print("--- CONNECTION TEST ---")
print(f"Connected to: {version[:16]}")
print(f"Orders in raw.orders: {total:,}")
print("Connection OK!")