from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "learning-rags"
    environment: str = "local"
    log_level: str = "INFO"

    database_url: str = "postgresql+psycopg://rag:rag@localhost:5432/rag"

    jwt_secret: str
    jwt_algorithm: str = "HS256"

    upload_storage_root: Path = Path("storage/uploads")
    max_upload_size_bytes: int = 25 * 1024 * 1024

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Cached so the environment is parsed once per process."""
    return Settings()
