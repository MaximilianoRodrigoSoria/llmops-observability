from __future__ import annotations

import pytest

pytest.importorskip("httpx")

from fastapi.testclient import TestClient

from llmops_observability.app import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_generate_ok():
    r = client.post("/generate", json={"prompt": "hola", "model": "local"})
    assert r.status_code == 200
    body = r.json()
    assert body["cost_usd"] == 0.0
    assert "answer" in body and body["latency_ms"] >= 0


def test_generate_validacion():
    assert client.post("/generate", json={"prompt": ""}).status_code == 422
