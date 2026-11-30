"""Pure DTO / validation tests — no database."""

from __future__ import annotations

from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from modules.movies.dtos import CreditCreate, MovieCreate
from modules.people.dtos import PersonCreate
from shared.enums import CreditRole

pytestmark = pytest.mark.unit


class TestMovieCreate:
    def test_rejects_year_before_cinema(self) -> None:
        with pytest.raises(ValidationError):
            MovieCreate(title="Too old", release_year=1800)

    def test_rejects_negative_duration(self) -> None:
        with pytest.raises(ValidationError):
            MovieCreate(title="Bad", release_year=2000, duration_minutes=0)

    def test_accepts_valid_payload(self) -> None:
        movie = MovieCreate(title="Inception", release_year=2010, rating="8.8")
        assert movie.title == "Inception"


class TestCreditCreate:
    def test_actor_requires_character(self) -> None:
        with pytest.raises(ValidationError):
            CreditCreate(person_id=1, role=CreditRole.ACTOR)

    def test_director_without_character_ok(self) -> None:
        credit = CreditCreate(person_id=1, role=CreditRole.DIRECTOR)
        assert credit.character_name is None

    def test_actor_with_character_ok(self) -> None:
        credit = CreditCreate(person_id=1, role=CreditRole.ACTOR, character_name="Cobb")
        assert credit.character_name == "Cobb"


class TestPersonCreate:
    def test_rejects_future_birth_date(self) -> None:
        with pytest.raises(ValidationError):
            PersonCreate(full_name="Time Traveler", birth_date=date.today() + timedelta(days=1))

    def test_accepts_past_birth_date(self) -> None:
        person = PersonCreate(full_name="Nolan", birth_date=date(1970, 7, 30))
        assert person.full_name == "Nolan"
