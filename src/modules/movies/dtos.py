"""Pydantic contracts for /movies."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import Field, model_validator

from modules.genres.dtos import GenreRead
from modules.people.dtos import PersonRead
from shared.enums import CreditRole
from shared.schemas import ApiModel


class MovieCreate(ApiModel):
    title: str = Field(min_length=1, max_length=255)
    release_year: int = Field(ge=1888, le=2100)
    duration_minutes: int | None = Field(default=None, gt=0)
    synopsis: str | None = None
    rating: Decimal | None = Field(default=None, ge=0, le=10)
    genre_ids: list[int] = Field(default_factory=list)


class MovieUpdate(ApiModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    release_year: int | None = Field(default=None, ge=1888, le=2100)
    duration_minutes: int | None = Field(default=None, gt=0)
    synopsis: str | None = None
    rating: Decimal | None = Field(default=None, ge=0, le=10)
    genre_ids: list[int] | None = None


class MovieRead(ApiModel):
    id: int
    title: str
    release_year: int
    duration_minutes: int | None
    synopsis: str | None
    rating: Decimal | None
    created_at: datetime
    updated_at: datetime


class CreditCreate(ApiModel):
    person_id: int
    role: CreditRole
    character_name: str | None = Field(default=None, max_length=200)
    billing_order: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def actor_requires_character(self) -> CreditCreate:
        if self.role == CreditRole.ACTOR and not self.character_name:
            raise ValueError("character_name is required when role is actor")
        return self


class CreditRead(ApiModel):
    id: int
    movie_id: int
    person_id: int
    role: CreditRole
    character_name: str | None
    billing_order: int | None
    person: PersonRead


class MovieDetail(MovieRead):
    genres: list[GenreRead] = Field(default_factory=list)
    credits: list[CreditRead] = Field(default_factory=list)
