from __future__ import annotations

from llmops_observability.observability.cost import cost_usd, count_tokens


def test_count_tokens_fallback():
    assert count_tokens("hola mundo") >= 1


def test_cost_conocido():
    # sonnet: 3 USD/Mtok in, 15 USD/Mtok out
    c = cost_usd("claude-3-5-sonnet-latest", 1_000_000, 1_000_000)
    assert abs(c - 18.0) < 1e-6


def test_cost_modelo_desconocido_usa_default():
    assert cost_usd("modelo-raro", 1000, 0) > 0


def test_cost_local_es_cero():
    assert cost_usd("local", 1000, 1000) == 0.0
