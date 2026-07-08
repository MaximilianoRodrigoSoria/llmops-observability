"""Envuelve una llamada al LLM registrando latencia, tokens, costo y estado.

Este es el corazón del proyecto: cada request queda medido de punta a punta.
"""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable

from llmops_observability.config import get_settings
from llmops_observability.observability import metrics, tracing
from llmops_observability.observability.cost import cost_usd, count_tokens
from llmops_observability.observability.logging import get_logger

_log = get_logger()


def measured_generate(prompt: str, generate: Callable[[str], str], model: str | None = None) -> dict:
    """Ejecuta `generate(prompt)` midiendo todo. Devuelve respuesta + métricas."""
    model = model or get_settings().default_model
    request_id = uuid.uuid4().hex[:12]
    in_tok = count_tokens(prompt, model)
    start = time.perf_counter()
    status = "success"
    error_type = None
    answer = ""
    try:
        answer = generate(prompt)
    except Exception as exc:  # noqa: BLE001
        status = "error"
        error_type = type(exc).__name__
        raise
    finally:
        latency = time.perf_counter() - start
        out_tok = count_tokens(answer, model)
        cost = cost_usd(model, in_tok, out_tok)
        metrics.record(model, status, latency, cost)
        tracing.trace("generate", {"request_id": request_id, "model": model, "cost_usd": cost})
        _log.info(
            "llm_request",
            request_id=request_id,
            model=model,
            status=status,
            error_type=error_type,
            input_tokens=in_tok,
            output_tokens=out_tok,
            cost_usd=cost,
            latency_ms=round(latency * 1000, 2),
        )
    return {
        "request_id": request_id,
        "model": model,
        "answer": answer,
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "cost_usd": cost,
        "latency_ms": round(latency * 1000, 2),
    }
