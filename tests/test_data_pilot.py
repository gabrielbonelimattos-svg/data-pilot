"""Testes unitários das camadas de limpeza, métricas, ferramentas e loop do agente."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd

from src.agent import ask_agent
from src.metrics import (
    clientes_unicos,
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
from src.prepare_data import clean_sales_dataframe, load_clean_data, prepare_and_save
from src.tools import TOOLS_SCHEMA, TOOL_MAP, execute_tool


def _make_raw_sample() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "pedido_id": "PED-001",
                "data_pedido": "2025-01-10",
                "cliente_id": "CLI-1",
                "categoria": "eletronicos ",
                "produto": "Mouse",
                "cidade": "  SÃO PAULO ",
                "estado": "sp",
                "quantidade": 2,
                "preco_unitario": "100.00",
                "status": "Concluído",
            },
            # Duplicado proposital
            {
                "pedido_id": "PED-001",
                "data_pedido": "2025-01-10",
                "cliente_id": "CLI-1",
                "categoria": "ELETRÔNICOS",
                "produto": "Mouse",
                "cidade": "São Paulo",
                "estado": "SP",
                "quantidade": 2,
                "preco_unitario": "100.00",
                "status": "CONCLUIDO",
            },
            {
                "pedido_id": "PED-002",
                "data_pedido": "15/01/2025",
                "cliente_id": "CLI-1",
                "categoria": "Livros",
                "produto": "Python",
                "cidade": "Curitiba",
                "estado": "PR",
                "quantidade": 1,
                "preco_unitario": "100,00",
                "status": "concluido ",
            },
            {
                "pedido_id": "PED-003",
                "data_pedido": "2025-02-05",
                "cliente_id": "CLI-2",
                "categoria": "Eletrônicos",
                "produto": "Teclado",
                "cidade": "Rio de Janeiro",
                "estado": "RJ",
                "quantidade": 1,
                "preco_unitario": "300.00",
                "status": "Concluido",
            },
            {
                "pedido_id": "PED-004",
                "data_pedido": "2025-02-12",
                "cliente_id": "CLI-3",
                "categoria": "Eletrônicos",
                "produto": "Monitor",
                "cidade": "São Paulo",
                "estado": "SP",
                "quantidade": 1,
                "preco_unitario": "900.00",
                "status": "Cancelado",
            },
        ]
    )


def test_clean_and_roundtrip_csv(tmp_path: Path) -> None:
    raw_csv = tmp_path / "sales.csv"
    clean_csv = tmp_path / "sales_clean.csv"
    _make_raw_sample().to_csv(raw_csv, index=False)

    df_clean, stats = prepare_and_save(raw_csv, clean_csv)
    assert stats["duplicados_removidos"] == 1
    assert stats["linhas_finais"] == 4

    # Verifica formato exigido: ';' como separador e ',' como decimal
    text = clean_csv.read_text(encoding="utf-8")
    assert ";" in text.splitlines()[0]
    assert "200,0" in text or "200,00" in text

    df_loaded = load_clean_data(clean_csv)
    assert len(df_loaded) == len(df_clean)
    assert set(df_loaded["status"].unique()) == {"concluido", "cancelado"}
    assert "receita" in df_loaded.columns


def test_metrics_and_chat_consistency() -> None:
    df, _ = clean_sales_dataframe(_make_raw_sample())

    # Concluídos: PED-001 (200), PED-002 (100), PED-003 (300) => 600
    assert receita_total(df) == 600.0
    assert total_pedidos(df) == 3
    assert ticket_medio(df) == 200.0
    assert clientes_unicos(df) == 2  # CLI-1 e CLI-2
    assert receita_media_por_cliente(df) == 300.0
    assert taxa_cancelamento(df) == 25.0  # 1 cancelado de 4 pedidos

    # Os números das ferramentas do chat DEVEM bater com os do painel
    assert execute_tool("obter_receita_total", {}, df)["valor"] == receita_total(df)
    assert execute_tool("obter_total_pedidos", {}, df)["valor"] == total_pedidos(df)
    assert execute_tool("obter_ticket_medio", {}, df)["valor"] == ticket_medio(df)
    assert execute_tool("obter_clientes_unicos", {}, df)["valor"] == clientes_unicos(df)
    assert execute_tool("obter_taxa_cancelamento", {}, df)["valor"] == taxa_cancelamento(df)
    assert (
        execute_tool("obter_receita_media_por_cliente", {}, df)["valor"]
        == receita_media_por_cliente(df)
    )

    # Mensal, categorias, cidades e período
    mensal = receita_por_mes(df)
    assert list(mensal["ano_mes"]) == ["2025-01", "2025-02"]
    assert list(mensal["receita"]) == [300.0, 300.0]

    cats = receita_por_categoria(df)
    assert cats.iloc[0]["categoria"] == "Eletrônicos"
    assert cats.iloc[0]["receita"] == 500.0

    cidades = top_cidades_por_receita(df, limite=2)
    assert list(cidades["cidade"]) == ["Rio de Janeiro", "São Paulo"]

    resumo = resumo_por_periodo(df, "2025-01-01", "2025-01-31")
    assert resumo["receita_total"] == 300.0
    assert resumo["total_pedidos"] == 2
    assert resumo["taxa_cancelamento_pct"] == 0.0


def test_tools_schema_matches_map() -> None:
    schema_names = {item["function"]["name"] for item in TOOLS_SCHEMA}
    assert schema_names == set(TOOL_MAP.keys())


def test_agent_executes_tool_call_and_returns_answer() -> None:
    df, _ = clean_sales_dataframe(_make_raw_sample())

    first_resp = MagicMock()
    first_resp.status_code = 200
    first_resp.json.return_value = {
        "model": "openrouter/free",
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "id": "call_1",
                            "type": "function",
                            "function": {
                                "name": "obter_receita_media_por_cliente",
                                "arguments": json.dumps({}),
                            },
                        }
                    ],
                }
            }
        ],
    }

    second_resp = MagicMock()
    second_resp.status_code = 200
    second_resp.json.return_value = {
        "model": "openrouter/free",
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": "A receita média por cliente é de R$ 300,00.",
                }
            }
        ],
    }

    with patch("src.agent.requests.post", side_effect=[first_resp, second_resp]) as mock_post:
        result = ask_agent(
            "Qual é a receita média por cliente?",
            df,
            api_key="sk-or-test-key",
            model="openrouter/free",
        )

    assert result.error is None
    assert "R$ 300,00" in result.answer
    assert len(result.tool_calls_log) == 1
    assert result.tool_calls_log[0]["name"] == "obter_receita_media_por_cliente"
    assert result.tool_calls_log[0]["result"]["valor"] == 300.0
    assert mock_post.call_count == 2
