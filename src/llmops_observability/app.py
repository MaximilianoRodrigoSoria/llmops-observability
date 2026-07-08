"""Servicio de ejemplo instrumentado. En producción, `generate` llamaría al LLM
real (o envolvería el rag-pipeline-eval); aquí se simula para poder medir.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from llmops_observability.instrument import measured_generate
from llmops_observability.observability.metrics import metrics_payload

app = FastAPI(title="llmops-observability", version="0.1.0")


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    model: str | None = None


def _fake_llm(prompt: str) -> str:
    # Placeholder determinista; reemplazar por la llamada real al LLM.
    return f"Respuesta simulada a: {prompt[:60]}"


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    return PlainTextResponse(metrics_payload())


@app.post("/generate")
def generate(req: GenerateRequest) -> dict:
    return measured_generate(req.prompt, _fake_llm, model=req.model)
