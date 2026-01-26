"""LLM-based translator implementation."""

from __future__ import annotations

from services.llm.base import LLMProvider

from .base import Translator


class LLMTranslator(Translator):
    def __init__(self, llm: LLMProvider) -> None:
        self.llm = llm

    def translate(self, text: str, target_lang: str) -> str:  # pragma: no cover
        prompt = f"Translate to {target_lang}: {text}"
        return self.llm.generate(prompt)
