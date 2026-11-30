"""Shared domain enums."""

from __future__ import annotations

from enum import StrEnum


class CreditRole(StrEnum):
    DIRECTOR = "director"
    ACTOR = "actor"
    WRITER = "writer"
    PRODUCER = "producer"
