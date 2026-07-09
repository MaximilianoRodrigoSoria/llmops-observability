"""Tests de las métricas Prometheus (registro aislado por caso)."""

from __future__ import annotations

from llmops_observability.observability.metrics import Metrics


def test_observe_success_incrementa_contadores():
    m = Metrics()
    m.observe_success(model="m", latency_s=0.2, input_tokens=100, output_tokens=50, cost=0.01)
    assert m.registry.get_sample_value("llm_requests_total", {"model": "m", "status": "success"}) == 1
    assert m.registry.get_sample_value("llm_tokens_total", {"model": "m", "direction": "input"}) == 100
    assert m.registry.get_sample_value("llm_tokens_total", {"model": "m", "direction": "output"}) == 50
    assert m.registry.get_sample_value("llm_cost_usd_total", {"model": "m"}) == 0.01


def test_observe_error_incrementa_contadores():
    m = Metrics()
    m.observe_error(model="m", latency_s=0.1, error_type="timeout")
    assert m.registry.get_sample_value("llm_requests_total", {"model": "m", "status": "error"}) == 1
    assert m.registry.get_sample_value("llm_errors_total", {"model": "m", "error_type": "timeout"}) == 1


def test_render_expone_las_metricas():
    m = Metrics()
    m.observe_success(model="m", latency_s=0.1, input_tokens=1, output_tokens=1, cost=0.0)
    out = m.render().decode()
    assert "llm_requests_total" in out
    assert "llm_latency_seconds" in out
    assert "llm_cost_usd_total" in out
