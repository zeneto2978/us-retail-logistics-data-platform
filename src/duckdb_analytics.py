import duckdb
from pathlib import Path

# PROJECT CONFIGURATION
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = (
    BASE_DIR / "warehouse" / "retail_warehouse.duckdb"
)

if not DB_PATH.is_file():
    raise FileNotFoundError(
        f"Database file not found: {DB_PATH}"
    )

print("\n--- PROJECT CONFIGURATION ---")
print(f"Database file: {DB_PATH}")


# DATABASE CONNECTION
conn = duckdb.connect(
    database=str(DB_PATH),
    read_only=True
)

print("\n--- DATABASE CONNECTION ---")
print("Read-only connection established.")


# BUSINESS KPIs
try:
    kpi_df = conn.execute("""
        SELECT
            COUNT(*) AS total_orders,

            SUM(quantity) AS total_units,

            COUNT(DISTINCT customer_id)
                AS unique_customers,
                
            SUM(
                quantity * CAST(unit_price AS DECIMAL(18,2))
            ) AS total_revenue,
            
            ROUND(
                SUM(
                    quantity * CAST(unit_price AS DECIMAL(18,2))
                ) / NULLIF(COUNT(*), 0),
                2
            ) AS average_order_value
            
        FROM raw.orders
    """).df()

    print("\n--- BUSINESS KPIs ---")
    print(kpi_df.to_string(index=False))


# CLOSE DATABASE CONNECTION
finally:
    conn.close()
    print("\n--- CONNECTION CLOSED ---")