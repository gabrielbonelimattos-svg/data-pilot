"""Camada de métricas de negócio do Data Pilot.

Regra central: todo cálculo numérico acontece em Python aqui.
A IA apenas escolhe a ferramenta e explica o resultado retornado.
"""

from __future__ import annotations

import pandas as pd

COMPLETED_STATUS = "concluido"
CANCELLED_STATUS = "cancelado"


def filtrar_dados(
    df: pd.DataFrame,
    categoria: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> pd.DataFrame:
    """Aplica filtros opcionais de categoria e intervalo de datas (inclusivo)."""
    filtered = df.copy()

    if categoria and categoria.strip().lower() not in {"todas", "todos", "all"}:
        alvo = categoria.strip().lower()
        filtered = filtered[filtered["categoria"].str.lower() == alvo]

    if data_inicio:
        inicio = pd.to_datetime(data_inicio, errors="coerce")
        if pd.isna(inicio):
            raise ValueError(f"data_inicio inválida: '{data_inicio}'. Use o formato YYYY-MM-DD.")
        filtered = filtered[filtered["data_pedido"] >= inicio]

    if data_fim:
        fim = pd.to_datetime(data_fim, errors="coerce")
        if pd.isna(fim):
            raise ValueError(f"data_fim inválida: '{data_fim}'. Use o formato YYYY-MM-DD.")
        filtered = filtered[filtered["data_pedido"] <= fim]

    return filtered


def _apenas_concluidos(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == COMPLETED_STATUS]


def receita_total(
    df: pd.DataFrame,
    categoria: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> float:
    """Soma a receita apenas dos pedidos concluídos."""
    filtered = _apenas_concluidos(filtrar_dados(df, categoria, data_inicio, data_fim))
    return round(float(filtered["receita"].sum()), 2)


def total_pedidos(
    df: pd.DataFrame,
    categoria: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> int:
    """Conta os pedidos concluídos (por pedido_id único)."""
    filtered = _apenas_concluidos(filtrar_dados(df, categoria, data_inicio, data_fim))
    return int(filtered["pedido_id"].nunique())


def ticket_medio(
    df: pd.DataFrame,
    categoria: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> float:
    """Calcula receita total dividida pelo número de pedidos concluídos."""
    pedidos = total_pedidos(df, categoria, data_inicio, data_fim)
    if pedidos == 0:
        return 0.0
    receita = receita_total(df, categoria, data_inicio, data_fim)
    return round(receita / pedidos, 2)


def clientes_unicos(
    df: pd.DataFrame,
    categoria: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> int:
    """Conta os clientes únicos com pelo menos um pedido concluído."""
    filtered = _apenas_concluidos(filtrar_dados(df, categoria, data_inicio, data_fim))
    return int(filtered["cliente_id"].nunique())


def taxa_cancelamento(
    df: pd.DataFrame,
    categoria: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> float:
    """Calcula o percentual de pedidos cancelados sobre o total de pedidos no recorte."""
    filtered = filtrar_dados(df, categoria, data_inicio, data_fim)
    total = int(filtered["pedido_id"].nunique())
    if total == 0:
        return 0.0
    cancelados = int(filtered[filtered["status"] == CANCELLED_STATUS]["pedido_id"].nunique())
    return round((cancelados / total) * 100, 2)


def receita_media_por_cliente(
    df: pd.DataFrame,
    categoria: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> float:
    """Melhoria: calcula a receita média gerada por cliente único em pedidos concluídos."""
    clientes = clientes_unicos(df, categoria, data_inicio, data_fim)
    if clientes == 0:
        return 0.0
    receita = receita_total(df, categoria, data_inicio, data_fim)
    return round(receita / clientes, 2)


def receita_por_mes(
    df: pd.DataFrame,
    categoria: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> pd.DataFrame:
    """Retorna a receita mensal (pedidos concluídos) ordenada cronologicamente."""
    filtered = _apenas_concluidos(filtrar_dados(df, categoria, data_inicio, data_fim))
    if filtered.empty:
        return pd.DataFrame(columns=["ano_mes", "receita", "pedidos"])
    grouped = (
        filtered.groupby("ano_mes", as_index=False)
        .agg(receita=("receita", "sum"), pedidos=("pedido_id", "nunique"))
        .sort_values("ano_mes")
        .reset_index(drop=True)
    )
    grouped["receita"] = grouped["receita"].round(2)
    return grouped


def top_cidades_por_receita(
    df: pd.DataFrame,
    limite: int = 5,
    categoria: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> pd.DataFrame:
    """Melhoria: retorna as cidades que mais vendem (pedidos concluídos)."""
    filtered = _apenas_concluidos(filtrar_dados(df, categoria, data_inicio, data_fim))
    if filtered.empty:
        return pd.DataFrame(columns=["cidade", "estado", "receita", "pedidos"])
    grouped = (
        filtered.groupby(["cidade", "estado"], as_index=False)
        .agg(receita=("receita", "sum"), pedidos=("pedido_id", "nunique"))
        .sort_values("receita", ascending=False)
        .head(max(1, int(limite)))
        .reset_index(drop=True)
    )
    grouped["receita"] = grouped["receita"].round(2)
    return grouped


def receita_por_categoria(
    df: pd.DataFrame,
    data_inicio: str | None = None,
    data_fim: str | None = None,
) -> pd.DataFrame:
    """Retorna receita e quantidade de pedidos concluídos agrupados por categoria."""
    filtered = _apenas_concluidos(filtrar_dados(df, None, data_inicio, data_fim))
    if filtered.empty:
        return pd.DataFrame(columns=["categoria", "receita", "pedidos"])
    grouped = (
        filtered.groupby("categoria", as_index=False)
        .agg(receita=("receita", "sum"), pedidos=("pedido_id", "nunique"))
        .sort_values("receita", ascending=False)
        .reset_index(drop=True)
    )
    grouped["receita"] = grouped["receita"].round(2)
    return grouped


def resumo_por_periodo(
    df: pd.DataFrame,
    data_inicio: str,
    data_fim: str,
    categoria: str | None = None,
) -> dict[str, object]:
    """Melhoria: consolida todos os KPIs principais para um intervalo de datas específico."""
    filtered = filtrar_dados(df, categoria, data_inicio, data_fim)
    return {
        "data_inicio": data_inicio,
        "data_fim": data_fim,
        "categoria": categoria or "Todas",
        "receita_total": receita_total(filtered),
        "total_pedidos": total_pedidos(filtered),
        "ticket_medio": ticket_medio(filtered),
        "clientes_unicos": clientes_unicos(filtered),
        "receita_media_por_cliente": receita_media_por_cliente(filtered),
        "taxa_cancelamento_pct": taxa_cancelamento(filtered),
    }


def formatar_brl(valor: float) -> str:
    """Formata um número em reais (R$ 1.234,56)."""
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")
