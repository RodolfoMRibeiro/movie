"""Genre persistence."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.genres.dtos import GenreCreate, GenreUpdate
from modules.genres.entities import Genre


class GenreRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_all(self, *, skip: int = 0, limit: int = 50) -> list[Genre]:
        stmt = select(Genre).order_by(Genre.name).offset(skip).limit(limit)
        return list(self._session.scalars(stmt))

    def get(self, genre_id: int) -> Genre | None:
        return self._session.get(Genre, genre_id)

    def get_by_name(self, name: str) -> Genre | None:
        stmt = select(Genre).where(Genre.name == name)
        return self._session.scalars(stmt).first()

    def get_many(self, genre_ids: list[int]) -> list[Genre]:
        if not genre_ids:
            return []
        stmt = select(Genre).where(Genre.id.in_(genre_ids))
        return list(self._session.scalars(stmt))

    def create(self, payload: GenreCreate) -> Genre:
        genre = Genre(**payload.model_dump())
        self._session.add(genre)
        self._session.commit()
        self._session.refresh(genre)
        return genre

    def update(self, genre: Genre, payload: GenreUpdate) -> Genre:
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(genre, field, value)
        self._session.add(genre)
        self._session.commit()
        self._session.refresh(genre)
        return genre

    def delete(self, genre: Genre) -> None:
        self._session.delete(genre)
        self._session.commit()
