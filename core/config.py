"""Application settings loaded from environment variables."""

from __future__ import annotations

from typing import Optional

try:
    from pydantic_settings import BaseSettings
except Exception:  # pragma: no cover - fallback if dependency missing

    class BaseSettings:  # type: ignore
        """Minimal fallback settings base class."""

        def __init__(self, **kwargs: object) -> None:
            for key, value in kwargs.items():
                setattr(self, key, value)


class Settings(BaseSettings):
    """Global application settings."""

    openai_api_key: Optional[str] = None
    model_name: str = "gpt-4"


def get_settings() -> Settings:
    """Return application settings instance."""
    return Settings()
