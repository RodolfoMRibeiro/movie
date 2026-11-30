"""Pydantic contracts for /people."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import Field, field_validator

from shared.schemas import ApiModel


class PersonCreate(ApiModel):
    full_name: str = Field(min_length=1, max_length=200)
    birth_date: date | None = None
    country: str | None = Field(default=None, max_length=100)
    biography: str | None = None

    @field_validator("birth_date")
    @classmethod
    def birth_date_not_future(cls, value: date | None) -> date | None:
        if value is not None and value > date.today():
            raise ValueError("birth_date cannot be in the future")
        return value


class PersonUpdate(ApiModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    birth_date: date | None = None
    country: str | None = Field(default=None, max_length=100)
    biography: str | None = None

    @field_validator("birth_date")
    @classmethod
    def birth_date_not_future(cls, value: date | None) -> date | None:
        if value is not None and value > date.today():
            raise ValueError("birth_date cannot be in the future")
        return value


class PersonRead(ApiModel):
    id: int
    full_name: str
    birth_date: date | None
    country: str | None
    biography: str | None
    created_at: datetime
