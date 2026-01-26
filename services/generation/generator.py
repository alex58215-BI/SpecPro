"""Specification generation orchestrator."""

from __future__ import annotations

from core.models import (
    GenerationRequest,
    GenerationResult,
    SpecDocument,
    SpecSection,
)
from services.llm.base import LLMProvider

from .renderers.base import BaseRenderer


class SpecGenerator:
    """Generate specifications from templates using an LLM."""

    def __init__(self, llm: LLMProvider) -> None:
        self.llm = llm

    def generate(self, request: GenerationRequest) -> GenerationResult:
        sections = []
        for sec in request.template.sections:
            content = sec.content or self.llm.generate(sec.title)
            sections.append(SpecSection(id=sec.id, title=sec.title, content=content))
        document = SpecDocument(sections=sections)
        return GenerationResult(document=document)

    def render(self, result: GenerationResult, renderer: BaseRenderer) -> str:
        return renderer.render(result)
