"""Métricas Prometheus (con fallback no-op si prometheus_client no está)."""

from __future__ import annotations

try:
    from prometheus_client import Counter, Histogram, generate_latest

    _REQS = Counter("llm_requests_total", "Requests totales", ["model", "status"])
    _COST = Counter("llm_cost_usd_total", "Costo acumulado en USD", ["model"])
    _LAT = Histogram("llm_latency_seconds", "Latencia por request", ["model"])
    _ENABLED = True
except Exception:  # ponytail: sin la lib, las métricas son no-op
    _ENABLED = False

    def generate_latest() -> bytes:  # type: ignore
        return b"# prometheus_client no instalado\n"


def record(model: str, status: str, latency_s: float, cost: float) -> None:
    if not _ENABLED:
        return
    _REQS.labels(model=model, status=status).inc()
    _COST.labels(model=model).inc(cost)
    _LAT.labels(model=model).observe(latency_s)


def metrics_payload() -> bytes:
    return generate_latest()
