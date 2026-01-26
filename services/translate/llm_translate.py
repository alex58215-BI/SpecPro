"""LLM-based translator implementation."""

from __future__ import annotations

from services.llm.base import LLMProvider

from .base import Translator


class LLMTranslator(Translator):
    def __init__(self, llm: LLMProvider) -> None:
        self.llm = llm

    def translate(self, text: str, source_lang: str, target_lang: str) -> str:  # pragma: no cover
        system = (
            "You are a precise technical translator. Preserve terminology, do not "
            "hallucinate, and keep numbers/units unchanged."
        )
        user = (
            f"Translate from {source_lang} to {target_lang}. Keep the meaning and "
            f"technical terms intact. Text: {text}"
        )
        return self.llm.generate(system, user, temperature=0.0, seed=0)
