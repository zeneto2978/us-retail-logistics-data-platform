import duckdb
from pathlib import Path

# PROJECT CONFIGURATION
BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = BASE_DIR / "data" / "raw" / "orders_2025.csv"

WAREHOUSE_DIR = BASE_DIR / "warehouse"

DB_PATH = WAREHOUSE_DIR / "retail_warehouse.duckdb"

WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)

if not CSV_PATH.is_file():
    raise FileNotFoundError(f"Source file not found: {CSV_PATH}")

print("\n--- PROJECT CONFIGURATION ---")
print(f"Source file: {CSV_PATH}")
print(f"Database file: {DB_PATH}")


# DATABASE CONNECTION
conn = duckdb.connect(database=str(DB_PATH))

print("\n--- DATABASE CONNECTION ---")
print("Persistent DuckDB connection established.")


# DATA INGESTION
try:
    conn.execute("""
        CREATE SCHEMA IF NOT EXISTS raw
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw.orders AS
        SELECT *
        FROM read_csv_auto(?, header = true)
        """, [str(CSV_PATH)])

    print("\n--- DATA INGESTION ---")
    print("Raw orders table is ready.")


# DATA VALIDATION
    total_orders = conn.execute("""
        SELECT COUNT(*)
        FROM raw.orders
    """).fetchone()[0]

    print("\n --- DATA VALIDATION ---")
    print(f"Total orders: {total_orders:,}")

    sample_df = conn.execute("""
        SELECT *
        FROM raw.orders
        ORDER BY order_id
        LIMIT 5
    """).df()

    print("\n--- DATA SAMPLE ---")
    print(sample_df.to_string(index=False))

    if total_orders != 5000:
        raise ValueError(
            f"Expected 5000 orders, found {total_orders}"
        )
    print("\nInitial data validation passed.")
    

# CLOSE DATABASE CONNECTION
finally:

        conn.close()
        print("\n--- CONNECTION CLOSED")