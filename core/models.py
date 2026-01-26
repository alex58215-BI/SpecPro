"""Data models for the SpecPro application."""

from __future__ import annotations

from typing import List, Optional

try:
    from pydantic import BaseModel
except Exception:  # pragma: no cover - fallback

    class BaseModel:  # type: ignore
        def __init__(self, **data: object) -> None:
            for key, value in data.items():
                setattr(self, key, value)

        @classmethod
        def model_validate(cls, data: dict) -> "BaseModel":
            return cls(**data)


class SpecSection(BaseModel):
    id: str
    title: str
    content: str = ""


class SpecTemplate(BaseModel):
    product_group: str
    sections: List["SpecSection"]


class SpecDocument(BaseModel):
    sections: List["SpecSection"]


class ProductMetadata(BaseModel):
    name: str
    description: Optional[str] = None


class GenerationRequest(BaseModel):
    template: SpecTemplate
    product: ProductMetadata
    language: str = "en"


class GenerationResult(BaseModel):
    document: SpecDocument
