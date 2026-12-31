"""Agente conversacional sem framework, conectado diretamente ao OpenRouter."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any

import pandas as pd
import requests

from src.config import (
    OPENROUTER_API_URL,
    get_openrouter_config,
    is_api_key_configured,
)
from src.tools import TOOLS_SCHEMA, execute_tool

SYSTEM_PROMPT = (
    "Você é o Data Pilot, um assistente de análise de vendas em português do Brasil.\n"
    "REGRA ABSOLUTA: nunca invente, estime ou calcule números de cabeça. "
    "Sempre chame as ferramentas disponíveis para obter qualquer métrica dos dados "
    "e explique apenas os valores retornados por elas.\n"
    "Se o usuário citar um período sem ano, assuma o período disponível na base "
    "(use os anos presentes nos dados; neste dataset, 2025).\n"
    "Responda de forma clara, objetiva e em português, formatando valores monetários em reais (R$). "
    "Se a pergunta não puder ser respondida pelas ferramentas disponíveis, informe isso com transparência."
)

MAX_TOOL_ITERATIONS = 5
RETRYABLE_STATUS_CODES = {429, 502, 503, 504}


@dataclass
class AgentResponse:
    """Resposta estruturada do agente, incluindo o log auditável das ferramentas acionadas."""

    answer: str
    tool_calls_log: list[dict[str, Any]] = field(default_factory=list)
    model_used: str = ""
    error: str | None = None


def _post_openrouter(
    payload: dict[str, Any],
    api_key: str,
    site_url: str,
    app_name: str,
    timeout: int = 45,
    max_retries: int = 2,
) -> dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": site_url,
        "X-Title": app_name,
    }

    last_error: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            response = requests.post(
                OPENROUTER_API_URL,
                headers=headers,
                json=payload,
                timeout=timeout,
            )
            if response.status_code in RETRYABLE_STATUS_CODES and attempt < max_retries:
                time.sleep(1.5 * (attempt + 1))
                continue

            if response.status_code >= 400:
                try:
                    detail = response.json().get("error", {}).get("message", response.text)
                except ValueError:
                    detail = response.text
                raise RuntimeError(
                    f"OpenRouter retornou erro HTTP {response.status_code}: {detail}"
                )
            return response.json()
        except requests.RequestException as exc:
            last_error = exc
            if attempt < max_retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise RuntimeError(f"Falha de conexão com o OpenRouter: {exc}") from exc

    raise RuntimeError(f"Falha ao consultar o OpenRouter: {last_error}")


def ask_agent(
    question: str,
    df: pd.DataFrame,
    history: list[dict[str, str]] | None = None,
    model: str | None = None,
    api_key: str | None = None,
) -> AgentResponse:
    """Envia a pergunta ao OpenRouter, executa tool calls localmente e devolve a explicação."""
    cfg = get_openrouter_config()
    chosen_key = (api_key if api_key is not None else cfg["api_key"]).strip()
    chosen_model = (model if model is not None else cfg["model"]).strip() or "openrouter/free"

    if not is_api_key_configured(chosen_key):
        return AgentResponse(
            answer=(
                "A chave do OpenRouter ainda não está configurada. "
                "Copie `.env.example` para `.env`, preencha `OPENROUTER_API_KEY` "
                "e atualize a página."
            ),
            model_used=chosen_model,
            error="OPENROUTER_API_KEY não configurada.",
        )

    date_min = df["data_pedido"].min().strftime("%Y-%m-%d") if not df.empty else "N/A"
    date_max = df["data_pedido"].max().strftime("%Y-%m-%d") if not df.empty else "N/A"
    categories = ", ".join(sorted(df["categoria"].dropna().unique().tolist())) if not df.empty else "N/A"

    system_content = (
        f"{SYSTEM_PROMPT}\n\n"
        f"Contexto da base carregada: período de {date_min} a {date_max}; "
        f"categorias disponíveis: {categories}."
    )

    messages: list[dict[str, Any]] = [{"role": "system", "content": system_content}]
    if history:
        for msg in history[-6:]:
            role = msg.get("role")
            content = msg.get("content")
            if role in {"user", "assistant"} and content:
                messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": question})

    tool_calls_log: list[dict[str, Any]] = []

    try:
        for _ in range(MAX_TOOL_ITERATIONS):
            payload = {
                "model": chosen_model,
                "messages": messages,
                "tools": TOOLS_SCHEMA,
                "tool_choice": "auto",
                "temperature": 0.1,
            }
            data = _post_openrouter(
                payload,
                chosen_key,
                site_url=cfg["site_url"],
                app_name=cfg["app_name"],
            )
            choices = data.get("choices") or []
            if not choices:
                return AgentResponse(
                    answer="O modelo não retornou uma resposta válida. Tente novamente.",
                    tool_calls_log=tool_calls_log,
                    model_used=data.get("model", chosen_model),
                    error="Resposta vazia da API.",
                )

            assistant_msg = choices[0].get("message", {})
            model_used = data.get("model", chosen_model)
            tool_calls = assistant_msg.get("tool_calls") or []

            if not tool_calls:
                content = (assistant_msg.get("content") or "").strip()
                if not content:
                    content = "Não consegui gerar uma explicação agora. Tente reformular a pergunta."
                return AgentResponse(
                    answer=content,
                    tool_calls_log=tool_calls_log,
                    model_used=model_used,
                )

            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_msg.get("content") or "",
                    "tool_calls": tool_calls,
                }
            )

            for call in tool_calls:
                call_id = call.get("id", "")
                fn = call.get("function") or {}
                fn_name = fn.get("name", "")
                raw_args = fn.get("arguments") or "{}"

                try:
                    parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
                except json.JSONDecodeError:
                    parsed_args = {}

                result = execute_tool(fn_name, parsed_args, df)
                tool_calls_log.append(
                    {
                        "name": fn_name,
                        "arguments": parsed_args,
                        "result": result,
                    }
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call_id,
                        "name": fn_name,
                        "content": json.dumps(result, ensure_ascii=False),
                    }
                )

        return AgentResponse(
            answer=(
                "O modelo atingiu o limite de chamadas de ferramentas sem finalizar a resposta. "
                "Tente fazer uma pergunta mais direta."
            ),
            tool_calls_log=tool_calls_log,
            model_used=chosen_model,
            error="Limite de iterações atingido.",
        )

    except RuntimeError as exc:
        return AgentResponse(
            answer=(
                "Não foi possível concluir a chamada ao OpenRouter. "
                "Modelos gratuitos têm limite de uso e oscilam de velocidade — tente novamente "
                "em alguns segundos ou confira se o modelo escolhido suporta tool calling.\n\n"
                f"**Detalhe técnico:** {exc}"
            ),
            tool_calls_log=tool_calls_log,
            model_used=chosen_model,
            error=str(exc),
        )
