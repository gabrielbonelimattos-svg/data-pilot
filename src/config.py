"""Configurações centrais de caminhos e integração com o OpenRouter."""

from pathlib import Path
import os

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "sales.csv"
CLEAN_DATA_PATH = BASE_DIR / "data" / "processed" / "sales_clean.csv"

load_dotenv(ENV_PATH)

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip() or "openrouter/free"
OPENROUTER_SITE_URL = os.getenv("OPENROUTER_SITE_URL", "https://github.com/seu-usuario/data-pilot").strip()
OPENROUTER_APP_NAME = os.getenv("OPENROUTER_APP_NAME", "Data Pilot").strip()

CSV_SEP = ";"
CSV_DECIMAL = ","


def get_openrouter_config() -> dict[str, str]:
    """Recarrega o arquivo .env e retorna as configurações atuais do OpenRouter."""
    load_dotenv(ENV_PATH, override=True)
    return {
        "api_key": os.getenv("OPENROUTER_API_KEY", "").strip(),
        "model": os.getenv("OPENROUTER_MODEL", "openrouter/free").strip() or "openrouter/free",
        "site_url": os.getenv(
            "OPENROUTER_SITE_URL", "https://github.com/seu-usuario/data-pilot"
        ).strip(),
        "app_name": os.getenv("OPENROUTER_APP_NAME", "Data Pilot").strip(),
    }


def is_api_key_configured(api_key: str) -> bool:
    """Verifica se há uma chave válida (não vazia e não placeholder)."""
    cleaned = api_key.strip()
    if not cleaned:
        return False
    lowered = cleaned.lower()
    return not any(token in lowered for token in ("sua_chave", "your_key", "changeme"))
