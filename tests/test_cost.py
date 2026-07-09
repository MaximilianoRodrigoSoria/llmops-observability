"""Tests del cálculo de tokens y costo (determinista, offline)."""

from __future__ import annotations

from llmops_observability.observability import cost


def test_estimate_tokens_heuristica():
    assert cost.estimate_tokens("") == 1
    assert cost.estimate_tokens("a" * 40) == 10


def test_price_for_conocido_y_desconocido():
    assert cost.price_for("claude-haiku-4-5") == (0.0008, 0.004)
    assert cost.price_for("modelo-inexistente") == (0.0, 0.0)


def test_cost_usd_calcula():
    # 1000 in + 1000 out con haiku: 0.0008 + 0.004 = 0.0048
    assert cost.cost_usd("claude-haiku-4-5", 1000, 1000) == 0.0048


def test_cost_usd_local_es_cero():
    assert cost.cost_usd("llama3.1:8b", 1000, 5000) == 0.0


def test_count_tokens_usa_heuristica_por_defecto():
    txt = "abcd" * 10
    assert cost.count_tokens(txt, use_tiktoken=False) == cost.estimate_tokens(txt)
