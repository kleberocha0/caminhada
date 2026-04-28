"""Configuração compartilhada lida do ambiente."""
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Geral
    env: str = Field("dev", description="dev | staging | prod")
    secret_key: str = Field("change-me", description="JWT signing key")
    cors_origins: list[str] = ["http://localhost:3000", "https://caminhadanoturna.com"]

    # Banco
    database_url: str = "postgresql+asyncpg://caminhada:caminhada@db:5432/caminhada"
    redis_url: str = "redis://redis:6379/0"

    # Meta (WhatsApp + Instagram)
    meta_verify_token: str = "change-me"
    meta_app_secret: str = ""
    meta_phone_number_id: str = ""
    meta_access_token: str = ""
    meta_ig_account_id: str = ""

    # OpenAI (Luana fase 2)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Mercado Pago (Loja)
    mercado_pago_access_token: str = ""
    mercado_pago_webhook_secret: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
