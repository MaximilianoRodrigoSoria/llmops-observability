"""Configuración: precios por modelo y credenciales opcionales de Langfuse."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# USD por 1M de tokens (input, output). Ajustar según proveedor/fecha.
PRICES_PER_MTOK: dict[str, tuple[float, float]] = {
    "claude-3-5-sonnet-latest": (3.0, 15.0),
    "claude-3-5-haiku-latest": (0.8, 4.0),
    "gpt-4o-mini": (0.15, 0.6),
    "local": (0.0, 0.0),
}
DEFAULT_MODEL = "claude-3-5-sonnet-latest"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    default_model: str = Field(default=DEFAULT_MODEL, alias="DEFAULT_MODEL")
    langfuse_public_key: str = Field(default="", alias="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str = Field(default="", alias="LANGFUSE_SECRET_KEY")
    langfuse_host: str = Field(default="http://localhost:3000", alias="LANGFUSE_HOST")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
