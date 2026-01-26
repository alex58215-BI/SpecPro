from __future__ import annotations

from core.models import GenerationResult, SpecDocument, SpecSection
from services.generation.renderers.freeformat import FreeFormatRenderer
from services.generation.renderers.masterspec import MasterSpecRenderer
from services.generation.renderers.nbs import NBSRenderer

RESULT = GenerationResult(
    document=SpecDocument(
        sections=[
            SpecSection(id="admin", title="Administrative", content="Intro"),
            SpecSection(id="overview", title="Product Overview", content="Details"),
        ]
    )
)


def test_freeformat_renderer() -> None:
    md = FreeFormatRenderer().render(RESULT)
    assert "# Administrative" in md and "# Product Overview" in md


def test_masterspec_renderer() -> None:
    md = MasterSpecRenderer().render(RESULT)
    assert md.startswith("## 1. Administrative") and "## 2. Product Overview" in md


def test_nbs_renderer() -> None:
    md = NBSRenderer().render(RESULT)
    assert "## Administrative" in md and "## Product Overview" in md
