"""Métricas Prometheus del servicio LLM.

`Metrics` encapsula su propio `CollectorRegistry`, lo que permite instanciar un
registro aislado en los tests (sin chocar con el registro global ni entre casos).
La app usa una instancia por proceso.
"""

from __future__ import annotations

from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Histogram,
    generate_latest,
)

CONTENT_TYPE = CONTENT_TYPE_LATEST

# Buckets de latencia en segundos, apropiados para llamadas a LLM.
_LATENCY_BUCKETS = (0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0)


class Metrics:
    def __init__(self, registry: CollectorRegistry | None = None) -> None:
        self.registry = registry or CollectorRegistry()
        self.requests = Counter(
            "llm_requests_total",
            "Total de requests al LLM",
            ["model", "status"],
            registry=self.registry,
        )
        self.errors = Counter(
            "llm_errors_total",
            "Total de errores por tipo",
            ["model", "error_type"],
            registry=self.registry,
        )
        self.latency = Histogram(
            "llm_latency_seconds",
            "Latencia por request",
            ["model", "phase"],
            buckets=_LATENCY_BUCKETS,
            registry=self.registry,
        )
        self.cost = Counter(
            "llm_cost_usd_total",
            "Costo acumulado en USD",
            ["model"],
            registry=self.registry,
        )
        self.tokens = Counter(
            "llm_tokens_total",
            "Tokens procesados",
            ["model", "direction"],
            registry=self.registry,
        )

    def observe_success(
        self,
        *,
        model: str,
        latency_s: float,
        input_tokens: int,
        output_tokens: int,
        cost: float,
    ) -> None:
        self.requests.labels(model=model, status="success").inc()
        self.latency.labels(model=model, phase="total").observe(latency_s)
        self.tokens.labels(model=model, direction="input").inc(input_tokens)
        self.tokens.labels(model=model, direction="output").inc(output_tokens)
        self.cost.labels(model=model).inc(cost)

    def observe_error(self, *, model: str, latency_s: float, error_type: str) -> None:
        self.requests.labels(model=model, status="error").inc()
        self.errors.labels(model=model, error_type=error_type).inc()
        self.latency.labels(model=model, phase="total").observe(latency_s)

    def render(self) -> bytes:
        """Exposición en formato Prometheus (para el endpoint /metrics)."""
        return generate_latest(self.registry)
