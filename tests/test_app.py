"""Tests de la app instrumentada con FastAPI TestClient (offline)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from llmops_observability.app import create_app
from llmops_observability.llm import LLMResult
from llmops_observability.observability.metrics import Metrics


class OkLLM:
    model = "test-model"

    def complete(self, prompt: str) -> LLMResult:
        return LLMResult(text="hola", model=self.model, input_tokens=10, output_tokens=5)


class FailingLLM:
    model = "test-model"

    def complete(self, prompt: str) -> LLMResult:
        raise TimeoutError("boom")


def test_health():
    client = TestClient(create_app())
    assert client.get("/health").json() == {"status": "ok"}


def test_query_success_registra_metricas():
    m = Metrics()
    client = TestClient(create_app(llm=OkLLM(), metrics=m))
    r = client.post("/query", json={"prompt": "hola mundo"})
    assert r.status_code == 200
    body = r.json()
    assert body["answer"] == "hola"
    assert body["model"] == "test-model"
    assert body["input_tokens"] == 10 and body["output_tokens"] == 5
    assert m.registry.get_sample_value(
        "llm_requests_total", {"model": "test-model", "status": "success"}
    ) == 1
    assert "llm_requests_total" in client.get("/metrics").text


def test_query_error_devuelve_502_y_registra():
    m = Metrics()
    client = TestClient(create_app(llm=FailingLLM(), metrics=m))
    r = client.post("/query", json={"prompt": "x"})
    assert r.status_code == 502
    assert r.json()["error_type"] == "TimeoutError"
    assert m.registry.get_sample_value(
        "llm_errors_total", {"model": "test-model", "error_type": "TimeoutError"}
    ) == 1


def test_query_validacion_422():
    client = TestClient(create_app())
    assert client.post("/query", json={"prompt": ""}).status_code == 422
