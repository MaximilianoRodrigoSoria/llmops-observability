"""Conteo de tokens y cálculo de costo por modelo.

El conteo por defecto es una heurística determinista (sin red), lo que mantiene
los tests reproducibles y offline. Si `tiktoken` está instalado y se pide
explícitamente, se usa para un conteo más preciso.

Los precios son de referencia (USD por 1.000 tokens) y se ajustan en un solo
lugar: la tabla `PRICES`.
"""

from __future__ import annotations

# Precio (USD) por 1.000 tokens: (input, output). Valores de ejemplo.
PRICES: dict[str, tuple[float, float]] = {
    "claude-sonnet-5": (0.003, 0.015),
    "claude-haiku-4-5": (0.0008, 0.004),
    "gpt-4o-mini": (0.00015, 0.0006),
    "llama3.1:8b": (0.0, 0.0),  # local, sin costo
}


def estimate_tokens(text: str) -> int:
    """Estimación determinista de tokens (~4 caracteres por token)."""
    return max(1, len(text or "") // 4)


def count_tokens(text: str, model: str | None = None, use_tiktoken: bool = False) -> int:
    """Cuenta tokens. Con `use_tiktoken=True` usa tiktoken si está disponible;
    si no, cae a la heurística (nunca rompe ni sale a la red por defecto)."""
    if use_tiktoken:
        try:
            import tiktoken

            enc = tiktoken.get_encoding("cl100k_base")
            return len(enc.encode(text or ""))
        except Exception:
            pass
    return estimate_tokens(text)


def price_for(model: str) -> tuple[float, float]:
    """Devuelve (precio_input, precio_output) por 1k tokens; (0,0) si no está en la tabla."""
    return PRICES.get(model, (0.0, 0.0))


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Costo en USD de un request: tokens × precio_por_modelo / 1000."""
    p_in, p_out = price_for(model)
    total = (input_tokens / 1000.0) * p_in + (output_tokens / 1000.0) * p_out
    return round(total, 6)
