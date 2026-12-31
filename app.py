"""Data Pilot — Painel de vendas com agente conversacional via OpenRouter.

Execute com: streamlit run app.py
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.agent import ask_agent
from src.config import (
    CLEAN_DATA_PATH,
    ENV_PATH,
    RAW_DATA_PATH,
    get_openrouter_config,
    is_api_key_configured,
)
from src.generate_sample_data import generate_sales_csv
from src.metrics import (
    clientes_unicos,
    filtrar_dados,
    formatar_brl,
    receita_media_por_cliente,
    receita_por_mes,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    top_cidades_por_receita,
    total_pedidos,
)
from src.prepare_data import load_clean_data, prepare_and_save
from src.tools import TOOLS_SCHEMA

st.set_page_config(
    page_title="Data Pilot — Painel de Vendas",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(30, 64, 175, 0.08), rgba(15, 23, 42, 0.03));
    border: 1px solid rgba(148, 163, 184, 0.30);
    border-radius: 12px;
    padding: 14px 18px;
}
div[data-testid="stMetricLabel"] p {
    font-size: 0.85rem;
    font-weight: 600;
    opacity: 0.82;
}
div[data-testid="stMetricValue"] {
    font-size: 1.38rem;
    font-weight: 700;
}
.dp-subtitle {
    color: #64748b;
    font-size: 0.96rem;
    margin-top: -0.6rem;
    margin-bottom: 1.1rem;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

MONTH_LABELS_PT = {
    "01": "Jan",
    "02": "Fev",
    "03": "Mar",
    "04": "Abr",
    "05": "Mai",
    "06": "Jun",
    "07": "Jul",
    "08": "Ago",
    "09": "Set",
    "10": "Out",
    "11": "Nov",
    "12": "Dez",
}


def _format_month_pt(ano_mes: str) -> str:
    partes = ano_mes.split("-")
    if len(partes) == 2:
        ano, mes = partes
        return f"{MONTH_LABELS_PT.get(mes, mes)}/{ano[2:]}"
    return ano_mes


@st.cache_data(show_spinner=False)
def get_sales_data() -> pd.DataFrame:
    """Garante que a base limpa exista e a carrega com sep=';' e decimal=','."""
    if not CLEAN_DATA_PATH.exists():
        if not RAW_DATA_PATH.exists():
            generate_sales_csv(RAW_DATA_PATH)
        prepare_and_save(RAW_DATA_PATH, CLEAN_DATA_PATH)
    return load_clean_data(CLEAN_DATA_PATH)


def render_dashboard(df: pd.DataFrame) -> None:
    st.title("🧭 Data Pilot — Painel de Vendas")
    st.markdown(
        '<p class="dp-subtitle">Métricas calculadas em Python sobre pedidos concluídos '
        "(exceto taxa de cancelamento, que considera o total de pedidos do recorte).</p>",
        unsafe_allow_html=True,
    )

    categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
    data_min = df["data_pedido"].min().date()
    data_max = df["data_pedido"].max().date()

    with st.sidebar:
        st.divider()
        st.subheader("Filtros do Painel")
        categoria_sel = st.selectbox("Categoria", categorias, index=0)
        periodo = st.date_input(
            "Período",
            value=(data_min, data_max),
            min_value=data_min,
            max_value=data_max,
        )

    if isinstance(periodo, (tuple, list)) and len(periodo) == 2:
        dt_ini = periodo[0].isoformat()
        dt_fim = periodo[1].isoformat()
    else:
        dt_ini = data_min.isoformat()
        dt_fim = data_max.isoformat()

    cat_arg = None if categoria_sel == "Todas" else categoria_sel
    df_filtrado = filtrar_dados(df, categoria=cat_arg, data_inicio=dt_ini, data_fim=dt_fim)

    # Cálculo centralizado em src/metrics.py (mesmas funções do chat!)
    kpi_receita = receita_total(df_filtrado)
    kpi_pedidos = total_pedidos(df_filtrado)
    kpi_ticket = ticket_medio(df_filtrado)
    kpi_clientes = clientes_unicos(df_filtrado)
    kpi_cancelamento = taxa_cancelamento(df_filtrado)
    kpi_arpu = receita_media_por_cliente(df_filtrado)

    row1 = st.columns(3)
    row1[0].metric("Receita Total", formatar_brl(kpi_receita))
    row1[1].metric("Pedidos Concluídos", f"{kpi_pedidos:,}".replace(",", "."))
    row1[2].metric("Ticket Médio", formatar_brl(kpi_ticket))

    row2 = st.columns(3)
    row2[0].metric("Clientes Únicos", f"{kpi_clientes:,}".replace(",", "."))
    row2[1].metric("Taxa de Cancelamento", f"{kpi_cancelamento:.2f}%".replace(".", ","))
    row2[2].metric(
        "Receita Média / Cliente",
        formatar_brl(kpi_arpu),
        help="Métrica adicional: receita total dividida pelo número de clientes únicos (pedidos concluídos).",
    )

    st.divider()

    col_left, col_right = st.columns([1.35, 1])

    with col_left:
        st.subheader("Receita por Mês")
        mensal = receita_por_mes(df_filtrado)
        if mensal.empty:
            st.info("Não há pedidos concluídos para o filtro selecionado.")
        else:
            mensal["mes_label"] = mensal["ano_mes"].map(_format_month_pt)
            mensal["receita_fmt"] = mensal["receita"].map(formatar_brl)
            fig_mes = px.bar(
                mensal,
                x="mes_label",
                y="receita",
                text="receita_fmt",
                custom_data=["pedidos", "receita_fmt"],
                color_discrete_sequence=["#2563eb"],
                labels={"mes_label": "Mês", "receita": "Receita (R$)"},
            )
            max_mes = float(mensal["receita"].max()) if not mensal.empty else 0.0
            fig_mes.update_traces(
                textposition="outside",
                textfont_size=10,
                cliponaxis=False,
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Receita: %{customdata[1]}<br>"
                    "Pedidos concluídos: %{customdata[0]}<extra></extra>"
                ),
            )
            fig_mes.update_layout(
                height=390,
                margin=dict(t=32, r=12, b=24, l=12),
                yaxis_tickprefix="R$ ",
                yaxis_range=[0, max_mes * 1.18] if max_mes > 0 else None,
                xaxis_title="",
                yaxis_title="",
                showlegend=False,
            )
            st.plotly_chart(fig_mes, use_container_width=True)

    with col_right:
        st.subheader("Top 5 Cidades que Mais Vendem")
        cidades = top_cidades_por_receita(df_filtrado, limite=5)
        if cidades.empty:
            st.info("Não há dados de cidades para o filtro selecionado.")
        else:
            cidades["cidade_uf"] = cidades["cidade"] + " (" + cidades["estado"] + ")"
            cidades["receita_fmt"] = cidades["receita"].map(formatar_brl)
            cidades_plot = cidades.sort_values("receita", ascending=True)
            max_cidade = float(cidades_plot["receita"].max()) if not cidades_plot.empty else 0.0
            fig_cidades = px.bar(
                cidades_plot,
                x="receita",
                y="cidade_uf",
                orientation="h",
                text="receita_fmt",
                custom_data=["pedidos", "receita_fmt"],
                color_discrete_sequence=["#0d9488"],
                labels={"cidade_uf": "Cidade", "receita": "Receita (R$)"},
            )
            fig_cidades.update_traces(
                textposition="outside",
                textfont_size=10,
                cliponaxis=False,
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Receita: %{customdata[1]}<br>"
                    "Pedidos concluídos: %{customdata[0]}<extra></extra>"
                ),
            )
            fig_cidades.update_layout(
                height=390,
                margin=dict(t=32, r=24, b=24, l=12),
                xaxis_tickprefix="R$ ",
                xaxis_range=[0, max_cidade * 1.32] if max_cidade > 0 else None,
                xaxis_title="",
                yaxis_title="",
                showlegend=False,
            )
            st.plotly_chart(fig_cidades, use_container_width=True)

    with st.expander(f"🔎 Ver dados filtrados ({len(df_filtrado)} registros)"):
        df_view = df_filtrado.copy()
        df_view["data_pedido"] = df_view["data_pedido"].dt.strftime("%Y-%m-%d")
        st.dataframe(df_view, use_container_width=True, hide_index=True)
        csv_bytes = df_view.to_csv(index=False, sep=";", decimal=",").encode("utf-8")
        st.download_button(
            label="Baixar CSV filtrado (; e vírgula)",
            data=csv_bytes,
            file_name="sales_filtrado.csv",
            mime="text/csv",
        )


def render_chat(df: pd.DataFrame) -> None:
    st.title("💬 Conversa com os Dados")
    st.markdown(
        '<p class="dp-subtitle">Faça perguntas em português. O modelo decide qual ferramenta '
        "chamar, o Python calcula os números exatos e a IA apenas explica o resultado.</p>",
        unsafe_allow_html=True,
    )

    cfg = get_openrouter_config()
    key_ok = is_api_key_configured(cfg["api_key"])
    active_model = cfg["model"]

    with st.sidebar:
        st.divider()
        st.subheader("Configuração da IA")
        if key_ok:
            st.success("OpenRouter conectado")
        else:
            st.warning(f"Chave ausente em `{ENV_PATH.name}`. Preencha `OPENROUTER_API_KEY` e atualize a página.")
        st.caption(f"Modelo ativo: `{active_model}`")
        st.caption(f"Ferramentas registradas: `{len(TOOLS_SCHEMA)}`")

        if st.button("Limpar conversa", use_container_width=True):
            st.session_state["chat_messages"] = []
            st.rerun()

        with st.expander("Ferramentas disponíveis"):
            for item in TOOLS_SCHEMA:
                fn = item["function"]
                st.markdown(f"- **`{fn['name']}`**: {fn['description'].split('.')[0]}.")

    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = []

    st.markdown("**Exemplos de perguntas:**")
    suggestions = [
        "Qual foi a receita total da loja?",
        "Qual é a receita média por cliente?",
        "Quais são as 5 cidades que mais vendem?",
        "Resumo entre 2025-10-01 e 2025-12-31",
        "Taxa de cancelamento em Eletrônicos?",
    ]
    queued_prompt: str | None = None
    for row_start in range(0, len(suggestions), 2):
        row_items = suggestions[row_start : row_start + 2]
        cols = st.columns(2)
        for col_idx, text in enumerate(row_items):
            if cols[col_idx].button(text, key=f"sug_{row_start + col_idx}", use_container_width=True):
                queued_prompt = text

    for message in st.session_state["chat_messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            tool_log = message.get("tool_calls_log") or []
            if tool_log:
                with st.expander(f"🔍 Ferramentas acionadas ({len(tool_log)})"):
                    for entry in tool_log:
                        st.markdown(
                            f"**`{entry['name']}`** — argumentos: `{entry['arguments']}`"
                        )
                        st.json(entry["result"])

    user_input = st.chat_input("Pergunte sobre receita, pedidos, ticket médio, cidades, período...")
    prompt = queued_prompt or user_input

    if prompt:
        st.session_state["chat_messages"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        history_for_api = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state["chat_messages"][:-1]
        ]

        with st.chat_message("assistant"):
            with st.spinner("Consultando modelo e calculando métricas em Python..."):
                response = ask_agent(prompt, df, history=history_for_api)
            st.markdown(response.answer)
            if response.tool_calls_log:
                with st.expander(
                    f"🔍 Ferramentas acionadas ({len(response.tool_calls_log)})",
                    expanded=True,
                ):
                    for entry in response.tool_calls_log:
                        st.markdown(
                            f"**`{entry['name']}`** — argumentos: `{entry['arguments']}`"
                        )
                        st.json(entry["result"])

        st.session_state["chat_messages"].append(
            {
                "role": "assistant",
                "content": response.answer,
                "tool_calls_log": response.tool_calls_log,
            }
        )


def main() -> None:
    df = get_sales_data()

    with st.sidebar:
        st.markdown("## 🧭 Data Pilot")
        st.caption("Do dado cru à conversa com IA")
        pagina = st.radio(
            "Navegação",
            options=["📊 Painel", "💬 Conversa com os Dados"],
            index=0,
        )

    if pagina == "📊 Painel":
        render_dashboard(df)
    else:
        render_chat(df)


if __name__ == "__main__":
    main()
