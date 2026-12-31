"""Definição das ferramentas (JSON Schema) e despacho de execução para o agente."""

from __future__ import annotations

from typing import Any, Callable

import pandas as pd

from src.metrics import (
    clientes_unicos,
    formatar_brl,
    receita_media_por_cliente,
    receita_por_categoria,
    receita_por_mes,
    receita_total,
    resumo_por_periodo,
    taxa_cancelamento,
    ticket_medio,
    top_cidades_por_receita,
    total_pedidos,
)

# Parâmetros reutilizáveis para filtros opcionais
_OPTIONAL_FILTER_PROPS: dict[str, Any] = {
    "categoria": {
        "type": "string",
        "description": (
            "Filtro opcional por categoria de produto "
            "(ex.: 'Eletrônicos', 'Casa e Cozinha', 'Livros', 'Esporte e Lazer', 'Moda'). "
            "Omita para considerar todas as categorias."
        ),
    },
    "data_inicio": {
        "type": "string",
        "description": "Data inicial opcional no formato YYYY-MM-DD (inclusiva).",
    },
    "data_fim": {
        "type": "string",
        "description": "Data final opcional no formato YYYY-MM-DD (inclusiva).",
    },
}

TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "obter_receita_total",
            "description": (
                "Calcula o faturamento/receita total em reais dos pedidos CONCLUÍDOS. "
                "Use quando o usuário perguntar quanto a loja faturou ou vendeu no total "
                "(com ou sem filtro de categoria/período). Não use para ticket médio ou ranking."
            ),
            "parameters": {
                "type": "object",
                "properties": _OPTIONAL_FILTER_PROPS,
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_total_pedidos",
            "description": (
                "Conta a quantidade total de pedidos CONCLUÍDOS. "
                "Use quando o usuário perguntar quantos pedidos ou vendas concluídas ocorreram."
            ),
            "parameters": {
                "type": "object",
                "properties": _OPTIONAL_FILTER_PROPS,
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_ticket_medio",
            "description": (
                "Calcula o ticket médio por pedido (receita total dividida pelo número de pedidos concluídos). "
                "Use quando o usuário perguntar o valor médio por PEDIDO. "
                "Não confunda com receita média por CLIENTE."
            ),
            "parameters": {
                "type": "object",
                "properties": _OPTIONAL_FILTER_PROPS,
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_clientes_unicos",
            "description": (
                "Conta quantos clientes distintos (únicos) fizeram pelo menos um pedido concluído. "
                "Use quando o usuário perguntar quantos clientes compraram na loja."
            ),
            "parameters": {
                "type": "object",
                "properties": _OPTIONAL_FILTER_PROPS,
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_taxa_cancelamento",
            "description": (
                "Calcula a taxa percentual de pedidos CANCELADOS em relação ao total de pedidos. "
                "Use quando o usuário perguntar sobre cancelamentos ou percentual de pedidos cancelados."
            ),
            "parameters": {
                "type": "object",
                "properties": _OPTIONAL_FILTER_PROPS,
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_receita_media_por_cliente",
            "description": (
                "Calcula a receita média (ARPU) gerada por CLIENTE único em pedidos concluídos "
                "(receita total dividida pelo número de clientes únicos). "
                "Use quando o usuário perguntar quanto cada cliente gasta em média ou receita média por cliente. "
                "Não confunda com ticket médio por pedido."
            ),
            "parameters": {
                "type": "object",
                "properties": _OPTIONAL_FILTER_PROPS,
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_receita_por_mes",
            "description": (
                "Retorna a série mensal de receita e quantidade de pedidos concluídos (formato YYYY-MM). "
                "Use quando o usuário perguntar sobre evolução mensal, melhor/pior mês ou sazonalidade."
            ),
            "parameters": {
                "type": "object",
                "properties": _OPTIONAL_FILTER_PROPS,
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_top_cidades",
            "description": (
                "Retorna o ranking das cidades que mais vendem em receita (pedidos concluídos). "
                "Use quando o usuário perguntar quais cidades vendem mais, top cidades ou desempenho por cidade."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "limite": {
                        "type": "integer",
                        "description": "Quantidade máxima de cidades no ranking. Padrão: 5.",
                        "default": 5,
                    },
                    **_OPTIONAL_FILTER_PROPS,
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_receita_por_categoria",
            "description": (
                "Retorna a receita e a quantidade de pedidos concluídos agrupados por categoria de produto. "
                "Use quando o usuário comparar categorias ou perguntar qual categoria vende mais."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "data_inicio": _OPTIONAL_FILTER_PROPS["data_inicio"],
                    "data_fim": _OPTIONAL_FILTER_PROPS["data_fim"],
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_resumo_por_periodo",
            "description": (
                "Retorna um resumo completo de KPIs (receita, pedidos, ticket médio, clientes únicos, "
                "receita média por cliente e taxa de cancelamento) para um período específico de datas. "
                "Use quando o usuário pedir uma visão geral ou múltiplos indicadores de um mês, trimestre "
                "ou intervalo explícito (ex.: 'entre janeiro e março de 2025', 'no segundo semestre de 2025')."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "data_inicio": {
                        "type": "string",
                        "description": "Data inicial obrigatória no formato YYYY-MM-DD.",
                    },
                    "data_fim": {
                        "type": "string",
                        "description": "Data final obrigatória no formato YYYY-MM-DD.",
                    },
                    "categoria": _OPTIONAL_FILTER_PROPS["categoria"],
                },
                "required": ["data_inicio", "data_fim"],
            },
        },
    },
]


def _tool_receita_total(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    valor = receita_total(df, args.get("categoria"), args.get("data_inicio"), args.get("data_fim"))
    return {
        "metrica": "receita_total",
        "valor": valor,
        "valor_formatado": formatar_brl(valor),
        "criterio": "apenas pedidos concluídos",
        "filtros": args,
    }


def _tool_total_pedidos(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    valor = total_pedidos(df, args.get("categoria"), args.get("data_inicio"), args.get("data_fim"))
    return {
        "metrica": "total_pedidos",
        "valor": valor,
        "criterio": "apenas pedidos concluídos",
        "filtros": args,
    }


def _tool_ticket_medio(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    valor = ticket_medio(df, args.get("categoria"), args.get("data_inicio"), args.get("data_fim"))
    return {
        "metrica": "ticket_medio",
        "valor": valor,
        "valor_formatado": formatar_brl(valor),
        "criterio": "receita total / pedidos concluídos",
        "filtros": args,
    }


def _tool_clientes_unicos(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    valor = clientes_unicos(df, args.get("categoria"), args.get("data_inicio"), args.get("data_fim"))
    return {
        "metrica": "clientes_unicos",
        "valor": valor,
        "criterio": "clientes distintos com pelo menos um pedido concluído",
        "filtros": args,
    }


def _tool_taxa_cancelamento(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    valor = taxa_cancelamento(df, args.get("categoria"), args.get("data_inicio"), args.get("data_fim"))
    return {
        "metrica": "taxa_cancelamento_pct",
        "valor": valor,
        "valor_formatado": f"{valor:.2f}%".replace(".", ","),
        "criterio": "pedidos cancelados / total de pedidos no recorte",
        "filtros": args,
    }


def _tool_receita_media_por_cliente(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    valor = receita_media_por_cliente(
        df, args.get("categoria"), args.get("data_inicio"), args.get("data_fim")
    )
    return {
        "metrica": "receita_media_por_cliente",
        "valor": valor,
        "valor_formatado": formatar_brl(valor),
        "criterio": "receita total / clientes únicos (pedidos concluídos)",
        "filtros": args,
    }


def _tool_receita_por_mes(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    mensal = receita_por_mes(df, args.get("categoria"), args.get("data_inicio"), args.get("data_fim"))
    registros = [
        {
            "ano_mes": row["ano_mes"],
            "receita": float(row["receita"]),
            "receita_formatada": formatar_brl(float(row["receita"])),
            "pedidos": int(row["pedidos"]),
        }
        for _, row in mensal.iterrows()
    ]
    return {
        "metrica": "receita_por_mes",
        "criterio": "apenas pedidos concluídos",
        "filtros": args,
        "meses": registros,
    }


def _tool_top_cidades(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    limite = int(args.get("limite", 5) or 5)
    ranking = top_cidades_por_receita(
        df,
        limite=limite,
        categoria=args.get("categoria"),
        data_inicio=args.get("data_inicio"),
        data_fim=args.get("data_fim"),
    )
    registros = [
        {
            "posicao": idx + 1,
            "cidade": row["cidade"],
            "estado": row["estado"],
            "receita": float(row["receita"]),
            "receita_formatada": formatar_brl(float(row["receita"])),
            "pedidos": int(row["pedidos"]),
        }
        for idx, row in ranking.iterrows()
    ]
    return {
        "metrica": "top_cidades",
        "limite": limite,
        "criterio": "apenas pedidos concluídos",
        "filtros": args,
        "cidades": registros,
    }


def _tool_receita_por_categoria(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    cats = receita_por_categoria(df, args.get("data_inicio"), args.get("data_fim"))
    registros = [
        {
            "categoria": row["categoria"],
            "receita": float(row["receita"]),
            "receita_formatada": formatar_brl(float(row["receita"])),
            "pedidos": int(row["pedidos"]),
        }
        for _, row in cats.iterrows()
    ]
    return {
        "metrica": "receita_por_categoria",
        "criterio": "apenas pedidos concluídos",
        "filtros": args,
        "categorias": registros,
    }


def _tool_resumo_por_periodo(df: pd.DataFrame, args: dict[str, Any]) -> dict[str, Any]:
    data_inicio = args.get("data_inicio")
    data_fim = args.get("data_fim")
    if not data_inicio or not data_fim:
        return {"erro": "Os parâmetros 'data_inicio' e 'data_fim' são obrigatórios (YYYY-MM-DD)."}
    resumo = resumo_por_periodo(df, data_inicio, data_fim, args.get("categoria"))
    return {
        **resumo,
        "receita_total_formatada": formatar_brl(float(resumo["receita_total"])),
        "ticket_medio_formatado": formatar_brl(float(resumo["ticket_medio"])),
        "receita_media_por_cliente_formatada": formatar_brl(
            float(resumo["receita_media_por_cliente"])
        ),
        "taxa_cancelamento_formatada": f"{float(resumo['taxa_cancelamento_pct']):.2f}%".replace(
            ".", ","
        ),
    }


TOOL_MAP: dict[str, Callable[[pd.DataFrame, dict[str, Any]], dict[str, Any]]] = {
    "obter_receita_total": _tool_receita_total,
    "obter_total_pedidos": _tool_total_pedidos,
    "obter_ticket_medio": _tool_ticket_medio,
    "obter_clientes_unicos": _tool_clientes_unicos,
    "obter_taxa_cancelamento": _tool_taxa_cancelamento,
    "obter_receita_media_por_cliente": _tool_receita_media_por_cliente,
    "obter_receita_por_mes": _tool_receita_por_mes,
    "obter_top_cidades": _tool_top_cidades,
    "obter_receita_por_categoria": _tool_receita_por_categoria,
    "obter_resumo_por_periodo": _tool_resumo_por_periodo,
}


def execute_tool(name: str, arguments: dict[str, Any] | None, df: pd.DataFrame) -> dict[str, Any]:
    """Executa uma ferramenta pelo nome usando os dados reais em Python."""
    handler = TOOL_MAP.get(name)
    if handler is None:
        return {"erro": f"Ferramenta desconhecida: '{name}'."}
    safe_args = arguments if isinstance(arguments, dict) else {}
    try:
        return handler(df, safe_args)
    except Exception as exc:
        return {"erro": f"Erro ao executar '{name}': {exc}"}
