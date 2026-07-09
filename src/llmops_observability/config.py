"""Configuración de la capa de observabilidad (settings desde entorno/.env)."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        populate_by_name=True,
    )

    app_name: str = Field(default="llmops-observability", alias="APP_NAME")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    default_model: str = Field(default="llama3.1:8b", alias="DEFAULT_MODEL")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
