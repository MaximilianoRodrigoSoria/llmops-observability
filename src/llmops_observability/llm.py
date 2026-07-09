"""Llamada LLM intercambiable (inyección de dependencias).

Por defecto es un mock determinista que corre sin red, ideal para demo y tests.
Para instrumentar un servicio real, pasá a `create_app` cualquier objeto con un
método `.complete(prompt) -> LLMResult` (por ejemplo, un wrapper del
`rag-pipeline-eval` de este portfolio).
"""

from __future__ import annotations

from dataclasses import dataclass

from .observability.cost import estimate_tokens


@dataclass
class LLMResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int


class MockLLM:
    """LLM falso y determinista: no sale a la red, útil para demo/observabilidad."""

    def __init__(self, model: str = "llama3.1:8b") -> None:
        self.model = model

    def complete(self, prompt: str) -> LLMResult:
        answer = f"[mock:{self.model}] respuesta a: {(prompt or '').strip()[:80]}"
        return LLMResult(
            text=answer,
            model=self.model,
            input_tokens=estimate_tokens(prompt),
            output_tokens=estimate_tokens(answer),
        )
