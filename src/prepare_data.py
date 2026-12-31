"""Camada de preparação e limpeza dos dados de vendas."""

from __future__ import annotations

import unicodedata
from pathlib import Path

import pandas as pd

from src.config import CLEAN_DATA_PATH, CSV_DECIMAL, CSV_SEP, RAW_DATA_PATH

REQUIRED_COLUMNS = [
    "pedido_id",
    "data_pedido",
    "cliente_id",
    "categoria",
    "produto",
    "cidade",
    "estado",
    "quantidade",
    "preco_unitario",
    "status",
]

CATEGORY_CANONICAL = {
    "eletronicos": "Eletrônicos",
    "casa e cozinha": "Casa e Cozinha",
    "livros": "Livros",
    "esporte e lazer": "Esporte e Lazer",
    "moda": "Moda",
}

STATUS_CANONICAL = {
    "concluido": "concluido",
    "completed": "concluido",
    "finalizado": "concluido",
    "pago": "concluido",
    "cancelado": "cancelado",
    "cancelled": "cancelado",
    "canceled": "cancelado",
    "pendente": "pendente",
    "pending": "pendente",
    "em processamento": "pendente",
}


def _strip_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def _normalize_text(value: object) -> str:
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().split())


def _standardize_status(value: object) -> str:
    cleaned = _strip_accents(_normalize_text(value)).lower()
    return STATUS_CANONICAL.get(cleaned, cleaned or "desconhecido")


def _standardize_category(value: object) -> str:
    cleaned = _normalize_text(value)
    key = _strip_accents(cleaned).lower()
    return CATEGORY_CANONICAL.get(key, cleaned.title())


def _standardize_city(value: object) -> str:
    cleaned = _normalize_text(value)
    if not cleaned:
        return "Não informada"
    small_words = {"de", "da", "do", "das", "dos", "e"}
    words = cleaned.lower().split()
    formatted = [
        word if (idx > 0 and word in small_words) else word.capitalize()
        for idx, word in enumerate(words)
    ]
    return " ".join(formatted)


def _parse_dates(series: pd.Series) -> pd.Series:
    """Converte datas em formato ISO (YYYY-MM-DD) ou brasileiro (DD/MM/YYYY)."""
    iso = pd.to_datetime(series.astype(str).str.strip(), format="%Y-%m-%d", errors="coerce")
    br_mask = iso.isna()
    if br_mask.any():
        br = pd.to_datetime(
            series[br_mask].astype(str).str.strip(),
            format="%d/%m/%Y",
            errors="coerce",
        )
        iso.loc[br_mask] = br
    fallback_mask = iso.isna()
    if fallback_mask.any():
        iso.loc[fallback_mask] = pd.to_datetime(
            series[fallback_mask],
            errors="coerce",
            dayfirst=True,
        )
    return iso


def clean_sales_dataframe(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Limpa e padroniza o DataFrame de vendas, retornando dados limpos e resumo da limpeza."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df_raw.columns]
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes em sales.csv: {', '.join(missing)}")

    df = df_raw[REQUIRED_COLUMNS].copy()
    initial_rows = len(df)

    # Padronização de campos textuais
    df["pedido_id"] = df["pedido_id"].map(_normalize_text).str.upper()
    df["cliente_id"] = df["cliente_id"].map(_normalize_text).str.upper()
    df["categoria"] = df["categoria"].map(_standardize_category)
    df["produto"] = df["produto"].map(_normalize_text)
    df["cidade"] = df["cidade"].map(_standardize_city)
    df["estado"] = df["estado"].map(_normalize_text).str.upper()
    df["status"] = df["status"].map(_standardize_status)

    # Conversão de datas e numéricos
    df["data_pedido"] = _parse_dates(df["data_pedido"])
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce")
    df["preco_unitario"] = pd.to_numeric(
        df["preco_unitario"].astype(str).str.replace(",", ".", regex=False),
        errors="coerce",
    )

    # Remoção de linhas inválidas e duplicadas
    df = df.dropna(subset=["data_pedido", "quantidade", "preco_unitario"])
    df = df[(df["quantidade"] > 0) & (df["preco_unitario"] >= 0)]
    invalid_rows = initial_rows - len(df)

    before_dedup = len(df)
    df = df.drop_duplicates(subset=["pedido_id"], keep="first")
    duplicates_removed = before_dedup - len(df)

    # Tipos finais e coluna derivada de receita
    df["quantidade"] = df["quantidade"].astype(int)
    df["preco_unitario"] = df["preco_unitario"].round(2)
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    df["ano_mes"] = df["data_pedido"].dt.to_period("M").astype(str)

    df = df.sort_values(["data_pedido", "pedido_id"]).reset_index(drop=True)

    summary = {
        "linhas_originais": initial_rows,
        "linhas_invalidas_removidas": invalid_rows,
        "duplicados_removidos": duplicates_removed,
        "linhas_finais": len(df),
    }
    return df, summary


def prepare_and_save(
    raw_path: Path = RAW_DATA_PATH,
    clean_path: Path = CLEAN_DATA_PATH,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Lê sales.csv bruto, limpa os dados e salva com separador ';' e decimal ','."""
    if not raw_path.exists():
        raise FileNotFoundError(
            f"Arquivo bruto não encontrado em {raw_path}. "
            "Execute 'python -m src.generate_sample_data' primeiro ou adicione seu sales.csv."
        )

    df_raw = pd.read_csv(raw_path)
    df_clean, summary = clean_sales_dataframe(df_raw)

    clean_path.parent.mkdir(parents=True, exist_ok=True)
    df_to_save = df_clean.copy()
    df_to_save["data_pedido"] = df_to_save["data_pedido"].dt.strftime("%Y-%m-%d")
    df_to_save.to_csv(
        clean_path,
        index=False,
        sep=CSV_SEP,
        decimal=CSV_DECIMAL,
        encoding="utf-8",
    )
    return df_clean, summary


def load_clean_data(clean_path: Path = CLEAN_DATA_PATH) -> pd.DataFrame:
    """Carrega sales_clean.csv usando exatamente o mesmo separador ';' e decimal ','."""
    if not clean_path.exists():
        raise FileNotFoundError(
            f"Arquivo limpo não encontrado em {clean_path}. "
            "Execute 'python -m src.prepare_data' para gerá-lo."
        )

    df = pd.read_csv(
        clean_path,
        sep=CSV_SEP,
        decimal=CSV_DECIMAL,
        encoding="utf-8",
        parse_dates=["data_pedido"],
    )
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0).astype(int)
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce").fillna(0.0)
    df["receita"] = pd.to_numeric(df["receita"], errors="coerce").fillna(0.0)
    df["ano_mes"] = df["data_pedido"].dt.to_period("M").astype(str)
    return df


if __name__ == "__main__":
    _, stats = prepare_and_save()
    print("Limpeza concluída com sucesso!")
    for key, value in stats.items():
        print(f"  - {key}: {value}")
    print(f"Arquivo salvo em: {CLEAN_DATA_PATH} (sep='{CSV_SEP}', decimal='{CSV_DECIMAL}')")
