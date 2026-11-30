"""Genre application service."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from modules.genres.dtos import GenreCreate, GenreRead, GenreUpdate
from modules.genres.repository import GenreRepository


class GenreConflictError(Exception):
    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class GenreNotFoundError(Exception):
    pass


class GenreService:
    def __init__(self, session: Session) -> None:
        self._repo = GenreRepository(session)
        self._session = session

    def list_all(self, *, skip: int = 0, limit: int = 50) -> list[GenreRead]:
        return [GenreRead.model_validate(row) for row in self._repo.list_all(skip=skip, limit=limit)]

    def get(self, genre_id: int) -> GenreRead:
        genre = self._repo.get(genre_id)
        if genre is None:
            raise GenreNotFoundError
        return GenreRead.model_validate(genre)

    def create(self, payload: GenreCreate) -> GenreRead:
        if self._repo.get_by_name(payload.name):
            raise GenreConflictError(f"Genre '{payload.name}' already exists")
        try:
            genre = self._repo.create(payload)
        except IntegrityError as exc:
            self._session.rollback()
            raise GenreConflictError("Genre name must be unique") from exc
        return GenreRead.model_validate(genre)

    def update(self, genre_id: int, payload: GenreUpdate) -> GenreRead:
        genre = self._repo.get(genre_id)
        if genre is None:
            raise GenreNotFoundError
        try:
            updated = self._repo.update(genre, payload)
        except IntegrityError as exc:
            self._session.rollback()
            raise GenreConflictError("Genre name must be unique") from exc
        return GenreRead.model_validate(updated)

    def delete(self, genre_id: int) -> None:
        genre = self._repo.get(genre_id)
        if genre is None:
            raise GenreNotFoundError
        try:
            self._repo.delete(genre)
        except IntegrityError as exc:
            self._session.rollback()
            raise GenreConflictError("Genre is referenced by movies and cannot be deleted") from exc
