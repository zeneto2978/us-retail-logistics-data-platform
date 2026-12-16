import duckdb

conn = duckdb.connect(database=":memory:")

print("\n--- DUCKDB CONNECTION ---")
print("Connection established successfully.")


result = conn.execute("""
    SELECT 10 + 20 AS total
""").fetchall()

print("\n--- FIRST SQL QUERY ---")
print(result)


sales_df = conn.execute("""
    SELECT
        'Laptop' AS product,
        2 AS quantity,
        850.00 AS unit_price
""").df()

sales_df["revenue"] = (
    sales_df["quantity"] * sales_df["unit_price"]
)

print("\n--- DUCKDB AND PANDAS INTEGRATION ---")
print(sales_df)


conn.close()

print("\n--- CONNECTION CLOSED ---")
print("DuckDB test completed successfully.")