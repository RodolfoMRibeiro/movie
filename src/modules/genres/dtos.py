"""Pydantic contracts for /genres."""

from __future__ import annotations

from datetime import datetime

from pydantic import Field

from shared.schemas import ApiModel


class GenreCreate(ApiModel):
    name: str = Field(min_length=1, max_length=80)
    description: str | None = None


class GenreUpdate(ApiModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    description: str | None = None


class GenreRead(ApiModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
