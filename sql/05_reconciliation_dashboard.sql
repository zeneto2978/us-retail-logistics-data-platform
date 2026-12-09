-- =============================================================
-- 05_reconciliation_dashboard.sql
-- OBJETIVO: conferir se os KPIs do dashboard (Teste 3: Online, novembro e dezembro)
--           são IGUAIS aos calculados diretamente no banco (Data Reconciliation).
-- COMO RODAR: psql -d retail_db -P pager=off -f sql/05_reconciliation_dashboard.sql
-- =============================================================

SELECT
    SUM(quantity * unit_price) AS total_revenue,             -- Deve bater com "Total Revenue".
    COUNT(*) AS orders,                                      -- Deve bater com "Orders".
    ROUND(AVG(quantity * unit_price), 2) AS avg_order_value, -- Deve bater com "Avg Order Value".
    ROUND(                                                   -- Deve bater com "Late Delivery Rate".
        AVG(CASE WHEN delivery_date - order_date > 5 THEN 1 ELSE 0 END) * 100,
        1
    ) AS late_rate_pct
FROM raw.orders
WHERE channel = 'Online'                                     -- Mesmo filtro de canal do Teste 3.
  AND EXTRACT(MONTH FROM order_date) BETWEEN 11 AND 12;      -- Mesmo filtro de meses do Teste 3.