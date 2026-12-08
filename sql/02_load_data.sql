-- =============================================================
-- 02_load_data.sql
-- OBJETIVO: carregar o arquivo CSV de pedidos para dentro da tabela raw.orders.
-- ATENÇÃO: este script usa \copy, um comando do psql (terminal).
--          Ele NÃO funciona no Query Tool do pgAdmin.
-- =============================================================

-- Esvazia a tabela antes de carregar.
-- Assim, se você rodar o script duas vezes, os pedidos NÃO ficam duplicados.
TRUNCATE TABLE raw.orders;

-- \copy lê o arquivo do SEU Mac e envia as linhas para o servidor.
-- O caminho é relativo à pasta onde você abriu o psql (a raiz do projeto).
-- FORMAT csv  = o arquivo é um CSV (valores separados por vírgula).
-- HEADER true = a primeira linha tem os nomes das colunas, então não é um pedido e é ignorada.
\copy raw.orders FROM 'data/raw/orders_2025.csv' WITH (FORMAT csv, HEADER true)

-- Confere a carga: deve mostrar 5000.
SELECT COUNT(*) AS total_orders
FROM raw.orders;