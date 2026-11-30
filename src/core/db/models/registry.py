"""Composition root — import models so Alembic / metadata see every table."""

from __future__ import annotations

from modules.genres.entities import Genre
from modules.movies.entities import Movie, MovieCredit, MovieGenre
from modules.people.entities import Person

__all__ = [
    "Genre",
    "Movie",
    "MovieCredit",
    "MovieGenre",
    "Person",
]
