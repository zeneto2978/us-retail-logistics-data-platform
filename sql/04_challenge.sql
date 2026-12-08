-- =============================================================
-- 04_challenge.sql
-- DESAFIO: qual é o ticket médio (receita média por pedido) de cada canal?
-- Pergunta de negócio: o cliente da loja física gasta mais por pedido que o online?
-- =============================================================

SELECT
    channel,                                -- ESPAÇO 1: a coluna do canal (Online ou Store).
                                            -- Ela aparece "sozinha" no SELECT, então precisa ir no GROUP BY.

    ROUND(AVG(quantity * unit_price), 2)    -- ESPAÇO 2: AVG = média.
                                            -- 1º) quantity * unit_price = receita de CADA pedido.
                                            -- 2º) AVG(...) = média dessas receitas dentro do grupo.
                                            -- 3º) ROUND(..., 2) = arredonda para 2 casas decimais (centavos).
        AS avg_order_value                  -- Apelido da coluna no resultado: "valor médio do pedido".

FROM raw.orders                             -- De onde vêm os dados: schema raw, tabela orders.

GROUP BY channel                            -- ESPAÇO 3: forma um grupo para cada canal (Online e Store)
                                            -- e calcula a média separadamente em cada grupo.

ORDER BY avg_order_value DESC;              -- Ordena do maior ticket médio para o menor.