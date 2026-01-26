"""Translation service interface."""

from __future__ import annotations

from abc import ABC, abstractmethod


class Translator(ABC):
    @abstractmethod
    def translate(self, text: str, target_lang: str) -> str:
        """Translate ``text`` into ``target_lang``."""
