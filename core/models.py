"""Data models for the SpecPro application.

Non-functional requirements implemented here:
- Determinism: models are strictly typed; structure is validated and stable.
- Extensibility: new product groups/formats/languages require adding files, not code.
- Observability/Security: leave logging to services; models forbid extras to avoid leaking fields.
"""

from __future__ import annotations

from datetime import datetime
from typing import ClassVar, List, Optional, Literal, Annotated

from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, StringConstraints, field_validator, model_validator


class SpecSection(BaseModel):
    """A single section within a specification, recursively nestable."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    id: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    content: str = ""
    subsections: List["SpecSection"] = Field(default_factory=list)

    @field_validator("subsections")
    @classmethod
    def ensure_no_none(cls, v: List["SpecSection"]) -> List["SpecSection"]:
        return v or []


class SpecTemplate(BaseModel):
    """Canonical template driving structure for a product group and format."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    product_group: Literal["altivar_process", "eae"]
    format: Literal["masterspec", "nbs", "freeformat"] = "freeformat"
    language: Literal["en", "es"] = "en"
    sections: List["SpecSection"]

    class TemplateMetadata(BaseModel):
        model_config = ConfigDict(extra="forbid", validate_assignment=True)

        version: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
        last_updated: datetime

    metadata: "SpecTemplate.TemplateMetadata" = Field(
        default_factory=lambda: SpecTemplate.TemplateMetadata(
            version="0.0.0", last_updated=datetime.utcnow()
        )
    )


class SpecDocument(BaseModel):
    """A generated specification document instance for a specific product."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    product_id: str = ""
    product_name: str = ""
    product_group: str = ""
    format: str = ""
    language: str = ""
    sections: List["SpecSection"]
    sources: List[str] = Field(default_factory=list)
    generation_notes: dict = Field(default_factory=dict)


class ProductMetadata(BaseModel):
    """Metadata about a product in a catalog for generation context."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    id: str = ""
    name: str
    group: str = ""
    variants: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    description: Optional[str] = None


class GenerationRequest(BaseModel):
    """Request to generate a specification document.

    Primary (strict) fields are defined below. A legacy shape with
    keys {template, product} is also accepted and mapped for compatibility.
    """

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    # Strict fields
    product_id: str = ""
    product_group: Optional[Literal["altivar_process", "eae"]] = None
    format: Literal["masterspec", "nbs", "freeformat"] = "freeformat"
    language: Literal["en", "es"] = "en"
    strict_template: bool = True
    rag_top_k: int = 5
    temperature: float = 0.0
    seed: Optional[int] = None

    # Private storage for legacy interop
    _legacy_template: SpecTemplate | None = PrivateAttr(default=None)
    _legacy_product: ProductMetadata | None = PrivateAttr(default=None)

    @model_validator(mode="before")
    @classmethod
    def accept_legacy_shape(cls, data: object) -> object:  # type: ignore[override]
        if not isinstance(data, dict):
            return data
        if "template" in data or "product" in data:
            # Map into strict fields with reasonable defaults
            template = data.get("template")
            product = data.get("product") or {}
            mapped = {
                "product_id": getattr(product, "id", None)
                or (product.get("id") if isinstance(product, dict) else "")
                or "",
                "format": getattr(template, "format", None)
                or (template.get("format") if isinstance(template, dict) else None)
                or "freeformat",
                "language": getattr(template, "language", None)
                or (template.get("language") if isinstance(template, dict) else None)
                or "en",
                "strict_template": True,
                "rag_top_k": 3,
                "temperature": 0.0,
            }
            # Keep original for private attrs (set in post-init)
            mapped["__legacy_template__"] = template
            mapped["__legacy_product__"] = product
            return mapped
        return data

    def __init__(self, **data: object) -> None:  # type: ignore[override]
        legacy_template = data.pop("__legacy_template__", None)
        legacy_product = data.pop("__legacy_product__", None)
        super().__init__(**data)
        # Store legacy instances if provided
        if isinstance(legacy_template, SpecTemplate):
            self._legacy_template = legacy_template
        elif isinstance(legacy_template, dict):
            try:
                self._legacy_template = SpecTemplate.model_validate(legacy_template)
            except Exception:
                self._legacy_template = None
        if isinstance(legacy_product, ProductMetadata):
            self._legacy_product = legacy_product
        elif isinstance(legacy_product, dict):
            try:
                self._legacy_product = ProductMetadata.model_validate(legacy_product)
            except Exception:
                self._legacy_product = None

    # Compatibility property so existing code accessing request.template keeps working
    @property
    def template(self) -> SpecTemplate:
        if self._legacy_template is not None:
            return self._legacy_template
        # Minimal empty template as a fallback; real pipeline should supply one
        return SpecTemplate(product_group="altivar_process", sections=[])


class GenerationResult(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    document: SpecDocument
    raw_model_trace: Optional[str] = None
