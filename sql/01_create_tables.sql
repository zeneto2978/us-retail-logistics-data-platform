-- =============================================================
-- 01_create_tables.sql
-- OBJETIVO: criar a estrutura (schema e tabela) que vai receber os pedidos.
-- Em SQL, comentários começam com dois hífens: --
-- =============================================================

-- Cria um "schema" chamado raw: uma pasta lógica dentro do banco.
-- "raw" = dados brutos, exatamente como chegaram (mesma ideia da pasta data/raw).
-- IF NOT EXISTS evita erro se o schema já existir.
CREATE SCHEMA IF NOT EXISTS raw;

-- Apaga a tabela se ela já existir, para podermos rodar este script de novo do zero.
-- ATENÇÃO: DROP TABLE apaga a tabela E todos os dados dela!
DROP TABLE IF EXISTS raw.orders;

-- Cria a tabela de pedidos. Cada linha abaixo = uma coluna + o TIPO de dado dela.
CREATE TABLE raw.orders (
    order_id       INTEGER PRIMARY KEY,     -- Número inteiro. PRIMARY KEY = único e obrigatório (bloqueia duplicados!).
    order_date     DATE NOT NULL,           -- Data do pedido. NOT NULL = não pode ficar vazio.
    customer_id    INTEGER NOT NULL,        -- Código do cliente.
    state          CHAR(2) NOT NULL,        -- Sigla do estado: sempre exatamente 2 letras.
    channel        VARCHAR(10) NOT NULL,    -- Texto de até 10 caracteres: 'Online' ou 'Store'.
    product        VARCHAR(50) NOT NULL,    -- Nome do produto, até 50 caracteres.
    category       VARCHAR(30) NOT NULL,    -- Categoria, até 30 caracteres.
    quantity       INTEGER NOT NULL,        -- Quantidade comprada.
    unit_price     NUMERIC(10, 2) NOT NULL, -- Valor com 2 casas decimais EXATAS (o tipo certo para dinheiro).
    carrier        VARCHAR(20),             -- Transportadora. SEM "NOT NULL": pode ficar vazia (compras na loja).
    ship_date      DATE,                    -- Data de envio (vazia nas compras na loja).
    delivery_date  DATE,                    -- Data de entrega (vazia nas compras na loja).
    shipping_cost  NUMERIC(10, 2) NOT NULL  -- Custo do frete.
);