"""Free-format renderer producing Markdown."""

from __future__ import annotations

from core.models import GenerationResult

from .base import BaseRenderer


class FreeFormatRenderer(BaseRenderer):
    def render(self, result: GenerationResult) -> str:
        lines = []
        for sec in result.document.sections:
            lines.append(f"# {sec.title}\n\n{sec.content}")
        return "\n\n".join(lines)
