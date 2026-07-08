"""Traza con Langfuse (opcional). Si no está configurado, es no-op."""

from __future__ import annotations

from llmops_observability.config import get_settings


def trace(name: str, metadata: dict) -> None:
    s = get_settings()
    if not (s.langfuse_public_key and s.langfuse_secret_key):
        return
    try:
        from langfuse import Langfuse

        Langfuse(
            public_key=s.langfuse_public_key,
            secret_key=s.langfuse_secret_key,
            host=s.langfuse_host,
        ).trace(name=name, metadata=metadata)
    except Exception:  # ponytail: nunca romper el request por la observabilidad
        pass
