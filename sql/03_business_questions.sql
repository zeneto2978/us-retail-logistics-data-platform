-- =============================================================
-- 03_business_questions.sql
-- OBJETIVO: responder às perguntas de negócio da Aula 05, agora em SQL.
-- COMO RODAR (no terminal, na raiz do projeto):
--     psql -d retail_db -P pager=off -f sql/03_business_questions.sql
-- As linhas que começam com \echo só funcionam no psql (terminal):
-- elas imprimem um TÍTULO antes de cada resultado, para você saber qual é qual.
-- =============================================================


\echo '===== Q1. Como sao os dados? (primeiras 5 linhas) ====='
SELECT
    order_id,          -- Escolhemos só as colunas que interessam,
    order_date,        -- em vez de "SELECT *" (todas as colunas).
    state,
    product,
    quantity,
    unit_price,
    carrier
FROM raw.orders        -- Tabela de origem: schema "raw", tabela "orders".
ORDER BY order_id      -- Ordena pelo número do pedido (do menor para o maior).
LIMIT 5;               -- Mostra apenas as 5 primeiras linhas.


\echo '===== Q2. KPIs gerais da empresa ====='
SELECT
    COUNT(*) AS total_orders,                        -- Conta todas as linhas (pedidos).
    COUNT(DISTINCT customer_id) AS total_customers,  -- Conta clientes SEM repetir (= nunique do pandas).
    SUM(quantity) AS units_sold,                     -- Soma das unidades vendidas.
    SUM(quantity * unit_price) AS total_revenue,     -- Receita total: soma de quantidade x preço.
    ROUND(AVG(quantity * unit_price), 2)             -- Média por pedido (ticket médio),
        AS avg_order_value,                          -- arredondada para 2 casas decimais.
    PERCENTILE_CONT(0.5) WITHIN GROUP                -- MEDIANA: o valor do meio (percentil 50%)
        (ORDER BY quantity * unit_price)             -- da receita dos pedidos, em ordem crescente.
        AS median_order_value
FROM raw.orders;
-- "AS" dá um apelido (nome) à coluna do resultado.


\echo '===== Q3a. Pedidos por canal ====='
SELECT
    channel,                 -- Coluna usada para agrupar.
    COUNT(*) AS orders       -- Quantidade de pedidos em cada grupo.
FROM raw.orders
GROUP BY channel             -- Um grupo para cada valor diferente de channel.
ORDER BY orders DESC;        -- DESC = do maior para o menor.


\echo '===== Q3b. ERRADO: comparar com = NULL (sempre retorna 0) ====='
-- NULL não é um valor, é a AUSÊNCIA de valor.
-- Nada é "igual" a NULL (nem o próprio NULL), então esta contagem dá 0.
SELECT COUNT(*) AS wrong_way
FROM raw.orders
WHERE carrier = NULL;


\echo '===== Q3c. CERTO: usar IS NULL ====='
-- Para testar ausência de valor, usamos IS NULL (ou IS NOT NULL).
SELECT COUNT(*) AS right_way
FROM raw.orders
WHERE carrier IS NULL;


\echo '===== Q4. Receita por categoria ====='
SELECT
    category,                                  -- Categoria do produto.
    COUNT(*) AS orders,                        -- Pedidos da categoria.
    SUM(quantity * unit_price) AS revenue      -- Receita da categoria.
FROM raw.orders
GROUP BY category                              -- Um grupo por categoria.
ORDER BY revenue DESC;                         -- Maior receita primeiro.


\echo '===== Q5. Receita por mes (sazonalidade) ====='
SELECT
    EXTRACT(MONTH FROM order_date) AS month_number,   -- Extrai o número do mês (1 a 12) da data.
    TO_CHAR(order_date, 'Mon') AS month_name,         -- Converte a data no nome do mês ('Jan').
    COUNT(*) AS orders,                               -- Pedidos no mês.
    SUM(quantity * unit_price) AS revenue             -- Receita no mês.
FROM raw.orders
GROUP BY month_number, month_name                     -- Agrupa pelas duas colunas de mês.
ORDER BY month_number;                                -- Ordem cronológica (Jan -> Dec).


\echo '===== Q6. Top 5 estados por receita ====='
SELECT
    state,                                    -- Sigla do estado.
    SUM(quantity * unit_price) AS revenue     -- Receita do estado.
FROM raw.orders
GROUP BY state
ORDER BY revenue DESC                         -- Do maior para o menor...
LIMIT 5;                                      -- ...e mostra só os 5 primeiros.


\echo '===== Q7. Desempenho das transportadoras ====='
SELECT
    carrier,                                                  -- Transportadora.
    COUNT(*) AS orders,                                       -- Pedidos entregues por ela.
    ROUND(AVG(delivery_date - order_date), 2)                 -- Data - data = número de DIAS entre elas.
        AS avg_delivery_days,                                 -- Média de dias até a entrega.
    MAX(delivery_date - order_date) AS max_delivery_days,     -- O maior prazo registrado.
    ROUND(AVG(shipping_cost), 2) AS avg_shipping_cost         -- Frete médio.
FROM raw.orders
WHERE channel = 'Online'          -- Só pedidos online têm entrega. Texto em SQL vai entre aspas SIMPLES.
GROUP BY carrier
ORDER BY avg_delivery_days;       -- A mais rápida primeiro.


\echo '===== Q8. Taxa de atraso por transportadora (entrega > 5 dias) ====='
SELECT
    carrier,
    COUNT(*) AS orders,                                   -- Total de entregas.
    -- CASE WHEN = o "if/else" do SQL: 1 se atrasou, 0 se não.
    -- A SOMA desses 1s = total de pedidos atrasados.
    SUM(CASE WHEN delivery_date - order_date > 5 THEN 1 ELSE 0 END) AS late_orders,
    -- A MÉDIA dos 1s e 0s = proporção de atrasos. x 100 = porcentagem. ROUND(..., 1) = 1 casa decimal.
    ROUND(AVG(CASE WHEN delivery_date - order_date > 5 THEN 1 ELSE 0 END) * 100, 1) AS late_rate_pct
FROM raw.orders
WHERE channel = 'Online'
GROUP BY carrier
ORDER BY late_rate_pct DESC;      -- A pior transportadora primeiro.


\echo '===== Q9. Produtos com receita acima de $200 mil (HAVING) ====='
SELECT
    product,
    SUM(quantity * unit_price) AS revenue
FROM raw.orders
GROUP BY product
-- WHERE filtra LINHAS antes de agrupar; HAVING filtra GRUPOS depois de agrupar.
-- "Receita do produto" só existe DEPOIS do agrupamento, por isso usamos HAVING.
HAVING SUM(quantity * unit_price) > 200000
ORDER BY revenue DESC;