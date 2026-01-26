"""NBS-style renderer."""

from __future__ import annotations

from core.models import GenerationResult

from .base import BaseRenderer


class NBSRenderer(BaseRenderer):
    def render(self, result: GenerationResult) -> str:
        lines = []
        for sec in result.document.sections:
            lines.append(f"{sec.title.upper()}\n{sec.content}")
        return "\n\n".join(lines)
