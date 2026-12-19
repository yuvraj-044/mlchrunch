from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = f"sqlite:///{(BASE_DIR / 'data' / 'byteml.db').as_posix()}"
    jwt_secret: str = "dev-local-jwt-secret-change-in-production-at-least-32-chars"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7

    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"

    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    supabase_storage_bucket: str = "byteml-files"

    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_amount_cents: int = 999
    stripe_currency: str = "usd"

    default_ai_provider: str = "local-rag"
    hf_token: str = ""
    hf_model: str = "Qwen/Qwen2.5-7B-Instruct"
    openai_compat_base_url: str = ""
    openai_compat_api_key: str = ""
    openai_compat_model: str = "gpt-4o-mini"

    storage_dir: str = str(BASE_DIR / "storage")


@lru_cache
def get_settings() -> Settings:
    return Settings()
