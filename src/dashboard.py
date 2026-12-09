# =============================================================
# src/dashboard.py
# OBJETIVO: dashboard interativo de vendas e logística, lendo direto do PostgreSQL.
# COMO RODAR (na raiz do projeto):  python -m streamlit run src/dashboard.py
# O navegador abre sozinho no endereço http://localhost:8501
#
# ORGANIZAÇÃO DO ARQUIVO (cada função tem UMA responsabilidade):
#   load_orders()       -> LER os dados do banco (com cache)
#   apply_filters()     -> FILTRAR os pedidos conforme a barra lateral
#   compute_kpis()      -> CALCULAR os 4 indicadores do topo
#   carrier_summary()   -> RESUMIR o desempenho das transportadoras
#   render_*()          -> DESENHAR cada parte da tela
#   main()              -> ORQUESTRAR tudo, na ordem certa
# =============================================================

import pandas as pd
import streamlit as st          # "st" é o apelido padrão do Streamlit.

# Tipos de erro que vamos tratar de forma amigável:
# OperationalError (SQLAlchemy) = não conseguiu CONECTAR (servidor desligado, senha ou porta errada).
# DatabaseError (pandas)        = conectou, mas o SQL falhou (ex.: a tabela não existe).
#   Atenção: o pandas "embrulha" o erro de SQL do SQLAlchemy dentro deste tipo próprio dele.
from sqlalchemy.exc import OperationalError
from pandas.errors import DatabaseError

from db import get_engine       # Nossa função de conexão (src/db.py, da Aula 08). NÃO foi alterada.


# Cor de destaque dos gráficos (o mesmo azul da Aula 06).
PRIMARY = "#257de0"

# Regra de negócio: entrega com MAIS de 5 dias = atrasada.
# Fica numa constante para não repetir o número 5 espalhado pelo código.
LATE_THRESHOLD_DAYS = 5


# -------------------------------------------------------------
# 1. LEITURA DOS DADOS
# -------------------------------------------------------------
# @st.cache_data guarda o resultado na memória: o banco é consultado UMA vez,
# e os próximos cliques reutilizam os dados já carregados.
# "-> pd.DataFrame" é um TYPE HINT: avisa que a função devolve um DataFrame.
@st.cache_data
def load_orders() -> pd.DataFrame:
    """Lê todos os pedidos do PostgreSQL e prepara as colunas de análise."""
    engine = get_engine()

    # Lê a tabela raw.orders, já convertendo as colunas de data.
    df = pd.read_sql(
        "SELECT * FROM raw.orders;",
        engine,
        parse_dates=["order_date", "ship_date", "delivery_date"],
    )

    # Receita de cada pedido.
    df["revenue"] = df["quantity"] * df["unit_price"]

    # Primeiro dia do mês do pedido (ex.: 2025-03-17 -> 2025-03-01).
    # Usamos uma DATA (e não o nome do mês) para o gráfico ficar em ordem cronológica.
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()

    # Prazo de entrega em dias e marcação de atraso.
    df["delivery_days"] = (df["delivery_date"] - df["order_date"]).dt.days
    df["is_late"] = df["delivery_days"] > LATE_THRESHOLD_DAYS

    return df


# -------------------------------------------------------------
# 2. REGRAS DE CÁLCULO (funções "puras": recebem dados e devolvem dados,
#    sem desenhar nada na tela. Por isso, poderão ser TESTADAS automaticamente no futuro.)
# -------------------------------------------------------------
def apply_filters(
    df: pd.DataFrame,
    channels: list[str],
    categories: list[str],
    month_range: tuple[int, int],
) -> pd.DataFrame:
    """Devolve apenas os pedidos que atendem aos filtros escolhidos."""
    # isin() = "está dentro da lista escolhida".
    # between() = "está entre o mês inicial e o final" (incluindo os dois).
    start_month, end_month = month_range          # Separa a tupla (1, 12) em duas variáveis.
    mask = (
        df["channel"].isin(channels)
        & df["category"].isin(categories)
        & df["order_date"].dt.month.between(start_month, end_month)
    )
    return df.loc[mask]


def compute_kpis(df: pd.DataFrame) -> dict[str, float | None]:
    """Calcula os 4 indicadores do topo. A taxa de atraso é None se não houver pedidos online."""
    # Só pedidos online têm entrega, então a taxa de atraso usa apenas eles.
    online = df.loc[df["channel"] == "Online"]
    late_rate = online["is_late"].mean() * 100 if not online.empty else None

    # Um dicionário: cada CHAVE é o nome do indicador; cada VALOR é o número calculado.
    return {
        "total_revenue": df["revenue"].sum(),
        "orders": len(df),
        "avg_order_value": df["revenue"].mean(),
        "late_rate_pct": late_rate,
    }


def carrier_summary(online: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por transportadora com pedidos, prazo médio, % de atraso e frete médio."""
    summary = (
        online.groupby("carrier")
        .agg(
            orders=("order_id", "count"),
            avg_delivery_days=("delivery_days", "mean"),
            late_rate_pct=("is_late", "mean"),
            avg_shipping_cost=("shipping_cost", "mean"),
        )
        .reset_index()
    )
    summary["late_rate_pct"] = summary["late_rate_pct"] * 100
    return summary.sort_values("late_rate_pct", ascending=False)


# -------------------------------------------------------------
# 3. FUNÇÕES DE TELA (cada uma desenha UMA parte do dashboard)
# -------------------------------------------------------------
def render_sidebar(df: pd.DataFrame) -> tuple[list[str], list[str], tuple[int, int]]:
    """Desenha os filtros na barra lateral e devolve o que o usuário escolheu."""
    st.sidebar.header("Filters")

    # multiselect = escolher UM ou MAIS itens. default = começa com todos selecionados.
    channels = sorted(df["channel"].unique())
    selected_channels = st.sidebar.multiselect("Channel", channels, default=channels)

    categories = sorted(df["category"].unique())
    selected_categories = st.sidebar.multiselect("Category", categories, default=categories)

    # slider com DOIS valores = escolher um intervalo (mês inicial e mês final).
    month_range = st.sidebar.slider("Months", min_value=1, max_value=12, value=(1, 12))

    return selected_channels, selected_categories, month_range


def render_kpis(kpis: dict[str, float | None]) -> None:
    """Desenha os 4 indicadores lado a lado. "-> None" = a função não devolve nada, só desenha."""
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Revenue", f"${kpis['total_revenue']:,.0f}", border=True)
    col2.metric("Orders", f"{kpis['orders']:,}", border=True)
    col3.metric("Avg Order Value", f"${kpis['avg_order_value']:,.2f}", border=True)

    # Sem pedidos online não há entregas para medir: mostra "N/A".
    late = kpis["late_rate_pct"]
    col4.metric("Late Delivery Rate", "N/A" if late is None else f"{late:.1f}%", border=True)


def render_charts(df: pd.DataFrame, online: pd.DataFrame) -> None:
    """Desenha os 4 gráficos, em duas linhas de duas colunas."""
    # height=350 = altura fixa, para os gráficos lado a lado ficarem alinhados.
    # Nas barras DEITADAS (horizontal=True), o eixo dos valores fica embaixo,
    # mas o Streamlit ainda o chama de "y". Por isso o título do eixo vai em y_label.

    # ----- Linha 1 -----
    left, right = st.columns(2)

    with left:   # Tudo dentro deste "with" aparece na coluna da esquerda.
        st.subheader("Revenue peaks in the holiday season")
        monthly = df.groupby("month", as_index=False)["revenue"].sum()
        st.line_chart(monthly, x="month", y="revenue", color=PRIMARY,
                      x_label="Month", y_label="Revenue (US$)", height=350)

    with right:
        st.subheader("Revenue by category")
        by_category = df.groupby("category", as_index=False)["revenue"].sum()
        # sort="-revenue" = ordena da MAIOR para a menor receita.
        st.bar_chart(by_category, x="category", y="revenue", color=PRIMARY,
                     horizontal=True, sort="-revenue",
                     x_label="", y_label="Revenue (US$)", height=350)

    # ----- Linha 2 -----
    left, right = st.columns(2)

    with left:
        st.subheader("Top 5 states by revenue")
        # nlargest(5, ...) = as 5 linhas com MAIOR receita.
        top_states = df.groupby("state", as_index=False)["revenue"].sum().nlargest(5, "revenue")
        st.bar_chart(top_states, x="state", y="revenue", color=PRIMARY,
                     horizontal=True, sort="-revenue",
                     x_label="", y_label="Revenue (US$)", height=350)

    with right:
        st.subheader("Late delivery rate by carrier")
        if online.empty:
            st.info("Select the Online channel to see delivery performance.")
        else:
            late_by_carrier = carrier_summary(online)[["carrier", "late_rate_pct"]].round(1)
            st.bar_chart(late_by_carrier, x="carrier", y="late_rate_pct", color=PRIMARY,
                         horizontal=True, sort="-late_rate_pct",
                         x_label="", y_label="Late deliveries (%)", height=350)


def render_carrier_table(online: pd.DataFrame) -> None:
    """Desenha a tabela detalhada de desempenho das transportadoras."""
    st.subheader("Carrier performance")
    if online.empty:
        return   # Sem pedidos online, não há tabela para mostrar: sai da função.

    # column_config define o NOME e o FORMATO de exibição de cada coluna.
    st.dataframe(
        carrier_summary(online),
        hide_index=True,
        column_config={
            "carrier": "Carrier",
            "orders": st.column_config.NumberColumn("Orders", format="%d"),
            "avg_delivery_days": st.column_config.NumberColumn("Avg delivery (days)", format="%.2f"),
            "late_rate_pct": st.column_config.NumberColumn("Late rate", format="%.1f%%"),
            "avg_shipping_cost": st.column_config.NumberColumn("Avg shipping cost", format="$%.2f"),
        },
    )


# -------------------------------------------------------------
# 4. ORQUESTRAÇÃO
# -------------------------------------------------------------
def main() -> None:
    """Monta o dashboard na ordem: configuração -> dados -> filtros -> KPIs -> gráficos -> tabela."""
    # Precisa ser o PRIMEIRO comando do Streamlit a ser executado.
    st.set_page_config(page_title="US Retail Dashboard", page_icon="📦", layout="wide")

    st.title("📦 US Retail Sales & Logistics Dashboard")
    st.caption("Data source: PostgreSQL (raw.orders) · 2025 orders")

    # TRATAMENTO DE EXCEÇÕES: se o banco falhar, mostramos uma mensagem CLARA
    # em vez da "tela vermelha" cheia de detalhes técnicos.
    try:
        df = load_orders()
    except OperationalError:
        st.error(
            "Could not connect to PostgreSQL. Check that the server is running "
            "(run `pg_isready` in the terminal) and that ~/.pgpass is configured."
        )
        st.stop()    # Para o script aqui: sem dados, não há o que desenhar.
    except DatabaseError:
        st.error(
            "Connected to PostgreSQL, but the query failed. "
            "Check that the table raw.orders exists in the retail_db database."
        )
        st.stop()

    # Filtros -> dados filtrados.
    channels, categories, month_range = render_sidebar(df)
    filtered = apply_filters(df, channels, categories, month_range)

    # Se os filtros não deixarem nenhum pedido, avisa e para.
    if filtered.empty:
        st.warning("No orders match the selected filters.")
        st.stop()

    # Só pedidos online têm entrega (usado nos gráficos e na tabela de transportadoras).
    online = filtered.loc[filtered["channel"] == "Online"]

    render_kpis(compute_kpis(filtered))
    render_charts(filtered, online)
    render_carrier_table(online)

    # Rodapé com a quantidade de pedidos considerados nos filtros atuais.
    st.caption(f"Showing {len(filtered):,} of {len(df):,} orders based on the selected filters.")


# O Streamlit executa este arquivo como o programa principal ("__main__"),
# então esta condição é verdadeira e a função main() é chamada.
if __name__ == "__main__":
    main()