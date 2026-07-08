from __future__ import annotations

from llmops_observability.instrument import measured_generate


def test_measured_generate_devuelve_metricas():
    out = measured_generate("una pregunta", lambda p: "una respuesta", model="local")
    assert out["status" if "status" in out else "answer"]
    assert out["cost_usd"] == 0.0  # modelo local
    assert out["input_tokens"] >= 1 and out["output_tokens"] >= 1
    assert out["latency_ms"] >= 0
    assert len(out["request_id"]) == 12
