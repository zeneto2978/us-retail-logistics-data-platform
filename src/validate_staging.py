import duckdb

from pathlib import Path


# PROJECT CONFIGURATION
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = (
    BASE_DIR / "warehouse" / "retail_warehouse.duckdb"
)


# STAGING VALIDATION
def main():

    print("\n--- STAGING DATA VALIDATION ---")

    conn = duckdb.connect(
        database=str(DB_PATH),
        read_only=True
    )

    try:

        # OBTÉM INDICADORES DA CAMADA RAW
        raw_metrics = conn.execute("""
            SELECT
                COUNT(*),
                COUNT(DISTINCT order_id),
                SUM(quantity),
                COUNT(DISTINCT customer_id),

                SUM(
                    quantity * CAST(
                        unit_price AS DECIMAL(18,2)
                    )
                ),

                SUM(
                    CAST(shipping_cost AS DECIMAL(18,2))
                )

            FROM raw.orders
        """).fetchone()

        # OBTÉM INDICADORES DA CAMADA STAGING
        staging_metrics = conn.execute("""
            SELECT
                COUNT(*),
                COUNT(DISTINCT order_id),
                SUM(quantity),
                COUNT(DISTINCT customer_id),
                SUM(order_revenue),
                SUM(shipping_cost)

            FROM staging.stg_orders
        """).fetchone()

        # COMPARA OS INDICADORES DAS DUAS CAMADAS
        metric_names = [
            "total_orders",
            "unique_orders",
            "total_units",
            "unique_customers",
            "total_revenue",
            "total_shipping_cost"
        ]

        all_passed = raw_metrics[0] > 0

        for name, raw, staging in zip(
            metric_names,
            raw_metrics,
            staging_metrics
        ):

            status = "PASS" if raw == staging else "FAIL"

            print(
                f"{name}: "
                f"Raw={raw} | "
                f"Staging={staging} | "
                f"{status}"
            )

            if status == "FAIL":
                all_passed = False

        # VALIDA OS CAMPOS DERIVADOS
        invalid_derived_fields = conn.execute("""
            SELECT COUNT(*)

            FROM staging.stg_orders

            WHERE order_revenue IS DISTINCT FROM
                quantity * unit_price

            OR shipping_days IS DISTINCT FROM
                delivery_date - ship_date
        """).fetchone()[0]

        print(
            f"\nInvalid derived fields: "
            f"{invalid_derived_fields}"
        )

        # VALIDA AS REGRAS DE NEGÓCIO LOGÍSTICAS
        invalid_logistics = conn.execute("""
            SELECT COUNT(*)

            FROM staging.stg_orders

            WHERE
                channel IS NULL

                OR channel NOT IN ('Online', 'Store')

                OR (
                    channel = 'Store'

                    AND (
                        carrier IS NOT NULL
                        OR ship_date IS NOT NULL
                        OR delivery_date IS NOT NULL
                        OR shipping_days IS NOT NULL
                        OR shipping_cost IS DISTINCT FROM 0
                    )
                )

                OR (
                    channel = 'Online'

                    AND (
                        carrier IS NULL
                        OR ship_date IS NULL
                        OR delivery_date IS NULL
                        OR shipping_days IS NULL
                        OR shipping_days < 0
                        OR shipping_cost IS NULL
                        OR shipping_cost < 0
                    )
                )
        """).fetchone()[0]

        print(f"Invalid logistics records: {invalid_logistics}")

        # RESULTADO FINAL DA VALIDAÇÃO
        if (
            all_passed
            and staging_metrics[0] == staging_metrics[1]
            and invalid_derived_fields == 0
            and invalid_logistics == 0
        ):
            print("\nStaging validation passed.")
            return 0

        print("\nStaging validation failed.")
        return 1

    finally:
        conn.close()


# ENTRY POINT
if __name__ == "__main__":
    raise SystemExit(main())