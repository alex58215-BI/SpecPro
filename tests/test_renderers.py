from __future__ import annotations

from core.models import GenerationResult, SpecDocument, SpecSection
from services.generation.renderers.freeformat import FreeFormatRenderer
from services.generation.renderers.masterspec import MasterSpecRenderer
from services.generation.renderers.nbs import NBSRenderer

RESULT = GenerationResult(
    document=SpecDocument(sections=[SpecSection(id="a", title="A", content="B")])
)


def test_freeformat_renderer() -> None:
    assert "A" in FreeFormatRenderer().render(RESULT)


def test_masterspec_renderer() -> None:
    assert "1." in MasterSpecRenderer().render(RESULT)


def test_nbs_renderer() -> None:
    assert "A" in NBSRenderer().render(RESULT)
