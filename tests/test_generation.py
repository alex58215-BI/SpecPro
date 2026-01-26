from __future__ import annotations

from core.models import (
    GenerationRequest,
    ProductMetadata,
    SpecTemplate,
)
from services.generation.generator import SpecGenerator
from services.llm.openai_provider import OpenAIProvider


def test_generate_returns_result() -> None:
    template = SpecTemplate(product_group="demo", sections=[])
    product = ProductMetadata(name="Widget")
    request = GenerationRequest(template=template, product=product)
    generator = SpecGenerator(OpenAIProvider("stub"))
    result = generator.generate(request)
    assert result.document.sections == []
