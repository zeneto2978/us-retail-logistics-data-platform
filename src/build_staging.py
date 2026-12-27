import duckdb

from pathlib import Path


# PROJECT CONFIGURATION
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = (
    BASE_DIR / "warehouse" / "retail_warehouse.duckdb"
)


# BUILD STAGING LAYER
def main():

    print("\n--- BUILDING STAGING LAYER ---")

    # VERIFICA A EXISTÊNCIA DO BANCO DE DADOS
    if not DB_PATH.is_file():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    # ESTABELECE CONEXÃO COM O DUCKDB
    conn = duckdb.connect(database=str(DB_PATH))

    try:

        # INICIA UMA TRANSAÇÃO
        conn.execute("BEGIN TRANSACTION")

        try:

            # CRIA O SCHEMA STAGING
            conn.execute("""
                CREATE SCHEMA IF NOT EXISTS staging
            """)

            print("Staging schema created.")

            # CRIA E PADRONIZA A TABELA STAGING
            conn.execute("""
                CREATE OR REPLACE TABLE staging.stg_orders AS

                SELECT
                    order_id,
                    order_date,
                    customer_id,

                    UPPER(TRIM(state)) AS state,

                    TRIM(channel) AS channel,

                    TRIM(product) AS product,

                    TRIM(category) AS category,

                    quantity,

                    CAST(
                        unit_price AS DECIMAL(18,2)
                    ) AS unit_price,

                    TRIM(carrier) AS carrier,

                    ship_date,
                    delivery_date,

                    CAST(
                        shipping_cost AS DECIMAL(18,2)
                    ) AS shipping_cost,

                    CAST(
                        quantity * CAST(
                            unit_price AS DECIMAL(18,2)
                        )
                        AS DECIMAL(18,2)
                    ) AS order_revenue,

                    DATE_DIFF(
                        'day',
                        ship_date,
                        delivery_date
                    ) AS shipping_days

                FROM raw.orders
            """)

            # VALIDA A QUANTIDADE DE REGISTROS
            raw_count = conn.execute("""
                SELECT COUNT(*) FROM raw.orders
            """).fetchone()[0]

            staging_count, unique_orders = conn.execute("""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT order_id)
                FROM staging.stg_orders
            """).fetchone()

            print(f"Raw records: {raw_count}")
            print(f"Staging records: {staging_count}")
            print(f"Unique orders: {unique_orders}")

            # VERIFICA A INTEGRIDADE
            if not (
                raw_count > 0
                and raw_count == staging_count
                and staging_count == unique_orders
            ):
                raise ValueError(
                    "Staging integrity validation failed."
                )

            # CONFIRMA A TRANSAÇÃO
            conn.execute("COMMIT")

            print("\nStaging integrity validation passed.")

        except Exception:

            # DESFAZ AS ALTERAÇÕES EM CASO DE FALHA
            conn.execute("ROLLBACK")

            raise

        # EXIBE UMA AMOSTRA DOS DADOS
        print("\n--- STAGING DATA SAMPLE ---")

        print(
            conn.execute("""
                SELECT *
                FROM staging.stg_orders
                LIMIT 5
            """).df().to_string(index=False)
        )

        print("\nStaging layer successfully created.")

    finally:

        # ENCERRA A CONEXÃO
        conn.close()


# ENTRY POINT
if __name__ == "__main__":
    main()