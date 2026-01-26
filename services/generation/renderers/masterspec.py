"""MasterSpec-style renderer."""

from __future__ import annotations

from core.models import GenerationResult

from .base import BaseRenderer


class MasterSpecRenderer(BaseRenderer):
    def render(self, result: GenerationResult) -> str:
        lines = []
        for idx, sec in enumerate(result.document.sections, 1):
            lines.append(f"{idx}. {sec.title}\n{sec.content}")
        return "\n\n".join(lines)
