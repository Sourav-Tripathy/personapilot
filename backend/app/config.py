from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


def _clean_env_value(v: str | None) -> str | None:
    if v is None:
        return None
    s = v.strip()
    # Support values written like: KEY = "value"
    if (len(s) >= 2) and ((s[0] == s[-1]) and s[0] in ('"', "'")):
        s = s[1:-1].strip()
    return s


def _getenv(*names: str, default: str | None = None) -> str | None:
    for n in names:
        v = _clean_env_value(os.getenv(n))
        if v:
            return v
    return default


class Settings:
    # MongoDB
    mongodb_uri: str
    mongodb_db: str

    # Bolna (optional)
    bolna_api_key: str | None
    bolna_base_url: str
    bolna_webhook_url: str | None
    bolna_agent_id: str | None
    bolna_from_phone_number: str | None

    # App
    environment: str
    cors_allow_origins: str

    def __init__(self) -> None:
        # Load backend/.env explicitly (so you don't need to export vars manually)
        backend_dir = Path(__file__).resolve().parents[1]
        load_dotenv(dotenv_path=backend_dir / ".env", override=False)

        # Keep compatibility with older docs / your current .env keys
        self.mongodb_uri = (
            _getenv(
                "MONGODB_URI",
                "MONGO_URI",
                "MONGODB_URL",
                "MONGO_URL",
                default="mongodb://localhost:27017",
            )
            or "mongodb://localhost:27017"
        )
        self.mongodb_db = (
            _getenv("MONGODB_DB", "MONGO_DB", default="personapilot") or "personapilot"
        )

        self.bolna_api_key = _getenv("BOLNA_API_KEY", "BOLNA_KEY", default=None)
        self.bolna_base_url = (
            _getenv("BOLNA_BASE_URL", "BOLNA_URL", default="https://api.bolna.ai/v2")
            or "https://api.bolna.ai/v2"
        )
        self.bolna_webhook_url = _getenv("BOLNA_WEBHOOK_URL", default=None)
        self.bolna_agent_id = _getenv("BOLNA_AGENT_ID", default=None)
        self.bolna_from_phone_number = _getenv("BOLNA_FROM_PHONE_NUMBER", default=None)

        self.environment = (
            _getenv("ENVIRONMENT", "ENV", "NODE_ENV", default="development")
            or "development"
        )
        self.cors_allow_origins = (
            _getenv(
                "CORS_ALLOW_ORIGINS", "CORS_ORIGINS", default="http://localhost:3000"
            )
            or "http://localhost:3000"
        )


# Note: `.env` is loaded by pydantic-settings in the original version.
# Your current setup uses `uvicorn` launched from `backend/`, so `.env` is
# typically loaded by your shell or tooling. If you rely on `.env` file loading
# without exporting variables, add `python-dotenv` loading in your entrypoint.
settings = Settings()
