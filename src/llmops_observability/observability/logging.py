"""Logging estructurado en JSON con structlog.

Cada log lleva contexto correlacionable (request_id, modelo, tokens, costo,
latencia), lo que permite cruzar logs con métricas y trazas.
"""

from __future__ import annotations

import logging

import structlog


def configure_logging(level: str = "INFO") -> None:
    """Configura structlog para emitir JSON a stdout."""
    logging.basicConfig(format="%(message)s", level=getattr(logging, level.upper(), logging.INFO))
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, level.upper(), logging.INFO)
        ),
        cache_logger_on_first_use=True,
    )


def get_logger(**context: object):
    """Devuelve un logger estructurado con contexto ya vinculado."""
    return structlog.get_logger().bind(**context)
