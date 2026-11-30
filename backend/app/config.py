from pathlib import Path
import os
from dotenv import dotenv_values, load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT_DIR / ".env"
load_dotenv(ENV_FILE)
ENV_FILE_VALUES = dotenv_values(ENV_FILE)


def _configured_value(name: str, default: str = "") -> str:
    """Use a non-empty process value, otherwise fall back to the project .env file."""
    process_value = os.getenv(name, "")
    if process_value.strip():
        return process_value
    file_value = ENV_FILE_VALUES.get(name)
    return file_value if file_value is not None else default

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
COMPANY_DOCS = DATA_DIR / "company"
LEADS_FILE = DATA_DIR / "leads.jsonl"
SKILL_FILE = Path(__file__).resolve().parents[1] / "skills" / "customer-intake" / "SKILL.md"

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
APP_NAME = os.getenv("APP_NAME", "Azeroth Boosters")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-v4.1-flash-1017")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
OPENROUTER_SUMMARY_MODEL = _configured_value("OPENROUTER_SUMMARY_MODEL", "")
OPENROUTER_SUMMARY_API_KEY = _configured_value("OPENROUTER_SUMMARY_API_KEY", "") or OPENROUTER_API_KEY
OPENROUTER_SUMMARY_BASE_URL = _configured_value("OPENROUTER_SUMMARY_BASE_URL", "") or OPENROUTER_BASE_URL
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8001/mcp")
LANGFUSE_ENABLED = bool(os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"))
LANGFUSE_TRACING_ENVIRONMENT = os.getenv("LANGFUSE_TRACING_ENVIRONMENT", "development")

BOOSTER_CONTACT_EMAIL = _configured_value("BOOSTER_CONTACT_EMAIL")
SMTP_HOST = _configured_value("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(_configured_value("SMTP_PORT", "587"))
SMTP_USERNAME = _configured_value("SMTP_USERNAME")
SMTP_PASSWORD = _configured_value("SMTP_PASSWORD")
SMTP_FROM_EMAIL = _configured_value("SMTP_FROM_EMAIL")
SMTP_USE_SSL = _configured_value("SMTP_USE_SSL", "false").lower() == "true"
