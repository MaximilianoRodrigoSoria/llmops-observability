"""Servicio LLM instrumentado.

Expone:
- POST /query  — llama al LLM y registra latencia, tokens, costo y estado.
- GET  /metrics — métricas en formato Prometheus.
- GET  /health — chequeo de salud.

`create_app(llm, metrics)` permite inyectar un LLM y un registro de métricas
propios (usado en los tests para aislar cada caso).
"""

from __future__ import annotations

import time

from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from .config import get_settings
from .llm import MockLLM
from .middleware import RequestContextMiddleware
from .observability.cost import cost_usd
from .observability.logging import configure_logging, get_logger
from .observability.metrics import CONTENT_TYPE, Metrics


class QueryRequest(BaseModel):
    prompt: str = Field(..., min_length=1, description="Prompt para el LLM.")


class QueryResponse(BaseModel):
    answer: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    latency_ms: float


def create_app(llm: object | None = None, metrics: Metrics | None = None) -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.add_middleware(RequestContextMiddleware)
    app.state.llm = llm or MockLLM(model=settings.default_model)
    app.state.metrics = metrics or Metrics()

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/metrics")
    def metrics_endpoint() -> Response:
        return Response(app.state.metrics.render(), media_type=CONTENT_TYPE)

    @app.post("/query", response_model=QueryResponse)
    def query(req: QueryRequest):
        llm = app.state.llm
        metrics: Metrics = app.state.metrics
        model = getattr(llm, "model", "unknown")
        log = get_logger(model=model)

        start = time.perf_counter()
        try:
            result = llm.complete(req.prompt)
        except Exception as exc:  # noqa: BLE001 — se traduce a métrica + 502
            latency = time.perf_counter() - start
            error_type = type(exc).__name__
            metrics.observe_error(model=model, latency_s=latency, error_type=error_type)
            log.error("llm_error", error_type=error_type, latency_ms=round(latency * 1000, 2))
            return JSONResponse(
                status_code=502,
                content={"error": "llm_call_failed", "error_type": error_type},
            )

        latency = time.perf_counter() - start
        cost = cost_usd(result.model, result.input_tokens, result.output_tokens)
        metrics.observe_success(
            model=result.model,
            latency_s=latency,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            cost=cost,
        )
        log.info(
            "llm_success",
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            cost_usd=cost,
            latency_ms=round(latency * 1000, 2),
        )
        return QueryResponse(
            answer=result.text,
            model=result.model,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            cost_usd=cost,
            latency_ms=round(latency * 1000, 2),
        )

    return app


app = create_app()


def run() -> None:
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    run()
