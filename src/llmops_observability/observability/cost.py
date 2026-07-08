"""Conteo de tokens y cálculo de costo por request."""

from __future__ import annotations

from llmops_observability.config import PRICES_PER_MTOK


def count_tokens(text: str, model: str | None = None) -> int:
    """Cuenta tokens con tiktoken si está; si no, estima ~4 chars/token."""
    try:
        import tiktoken

        enc = tiktoken.get_encoding("cl100k_base")
        return len(enc.encode(text or ""))
    except Exception:  # ponytail: sin tiktoken caemos a una estimación barata
        return max(1, len(text or "") // 4)


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Costo en USD según la tabla de precios (fallback: modelo default)."""
    price_in, price_out = PRICES_PER_MTOK.get(model, PRICES_PER_MTOK["claude-3-5-sonnet-latest"])
    return round((input_tokens * price_in + output_tokens * price_out) / 1_000_000, 6)
