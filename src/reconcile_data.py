import duckdb
import pandas as pd

from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import text

from db import get_engine


# PROJECT CONFIGURATION
BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = BASE_DIR / "data" / "raw" / "orders_2025.csv"

DB_PATH = (
    BASE_DIR / "warehouse" / "retail_warehouse.duckdb"
)


# KPI STANDARDIZATION
def build_metrics(
    total_orders,
    total_units,
    unique_customers,
    total_revenue
):

    # PADRONIZA O VALOR MONETÁRIO
    revenue = Decimal(str(total_revenue)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    # CALCULA O TICKET MÉDIO
    average_order_value = (
        revenue / total_orders
        if total_orders > 0
        else Decimal("0.00")
    )

    # RETORNA OS INDICADORES EM UM DICIONÁRIO
    return {
        "total_orders": int(total_orders),
        "total_units": int(total_units),
        "unique_customers": int(unique_customers),
        "total_revenue": revenue,
        "average_order_value": average_order_value.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    }

# CSV METRICS
def get_csv_metrics():

    df = pd.read_csv(
        CSV_PATH,
        dtype={"unit_price" : str}
    )

    prices = df["unit_price"].map(Decimal)

    revenue = (df["quantity"] * prices).sum()

    return build_metrics(
        len(df),
        df["quantity"].sum(),
        df["customer_id"].nunique(),
        revenue
    )


# SHARED SQL QUERY
KPI_QUERY = """
    SELECT
        COUNT(*) AS total_orders,
        
        SUM(quantity) AS total_units,
        
        COUNT(DISTINCT customer_id)
            AS unique_customers,
            
        SUM(
            quantity * CAST(unit_price AS DECIMAL(18,2))
        ) AS total_revenue
        
    FROM raw.orders
"""


# POSTGRESQL METRICS
def get_postgres_metrics():

    engine = get_engine()

    try:
        with engine.connect() as conn:
            result = conn.execute(
                text(KPI_QUERY)
            ).one()

        return build_metrics(*result)

    finally:
        engine.dispose()


# DUCKDB METRICS
def get_duckdb_metrics():

    conn = duckdb.connect(
        database=str(DB_PATH),
        read_only=True
    )

    try:
        result = conn.execute(
            KPI_QUERY
        ).fetchone()

        return build_metrics(*result)

    finally:
        conn.close()


# DATA RECONCILIATION
def main():

    print("\n--- DATA RECONCILIATION ---")

    for path in (CSV_PATH, DB_PATH):
        if not path.is_file():
            raise FileNotFoundError(
                f"File not found: {path}"
            )

    csv_metrics = get_csv_metrics()
    postgres_metrics = get_postgres_metrics()
    duckdb_metrics = get_duckdb_metrics()

    results = []


    for metric, csv_value in csv_metrics.items():

        postgres_value = postgres_metrics[metric]
        duckdb_value = duckdb_metrics[metric]

        status = (
            "PASS"
            if csv_value == postgres_value == duckdb_value
            else "FAIL"
        )

        results.append({
            "metric": metric,
            "csv": csv_value,
            "postgresql": postgres_value,
            "duckdb": duckdb_value,
            "status": status
        })


    report = pd.DataFrame(results)

    print(report.to_string(index=False))

    if(report["status"] == "PASS").all():
        print("\nData reconciliation passed.")
        return 0

    print("\nData reconciliation failed.")
    return 1

# ENTRY POINT
if __name__ == "__main__":
    raise SystemExit(main())