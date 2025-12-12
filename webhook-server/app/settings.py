from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    # WhatsApp Cloud API (Meta)
    whatsapp_verify_token: str
    meta_app_secret: str

    host: str
    port: int
    database_path: str


def get_settings() -> Settings:
    # Observação: propositalmente sem python-dotenv para não depender de mais libs.
    # Se você quiser usar .env, no Windows você pode setar as vars no Terminal ou criar um script.
    verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN", "").strip()
    meta_app_secret = os.getenv("META_APP_SECRET", "").strip()

    host = os.getenv("HOST", "0.0.0.0").strip() or "0.0.0.0"
    port = int(os.getenv("PORT", "8000"))
    db_path = os.getenv("DATABASE_PATH", "data/events.db").strip() or "data/events.db"

    return Settings(
        whatsapp_verify_token=verify_token,
        meta_app_secret=meta_app_secret,
        host=host,
        port=port,
        database_path=db_path,
    )
