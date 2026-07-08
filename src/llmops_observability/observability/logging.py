"""Logging estructurado en JSON (structlog si está; si no, logging estándar)."""

from __future__ import annotations

import json
import logging
import sys


def get_logger(name: str = "llmops"):
    try:
        import structlog

        return structlog.get_logger(name)
    except Exception:  # ponytail: fallback a logging estándar con formato JSON
        logger = logging.getLogger(name)
        if not logger.handlers:
            h = logging.StreamHandler(sys.stdout)
            h.setFormatter(logging.Formatter("%(message)s"))
            logger.addHandler(h)
            logger.setLevel(logging.INFO)
        return _JsonAdapter(logger)


class _JsonAdapter:
    def __init__(self, logger):
        self._logger = logger

    def info(self, event: str, **kw) -> None:
        self._logger.info(json.dumps({"event": event, **kw}, ensure_ascii=False))
