"""Movie application service."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from modules.genres.dtos import GenreRead
from modules.genres.entities import Genre
from modules.movies.dtos import CreditCreate, CreditRead, MovieCreate, MovieDetail, MovieRead, MovieUpdate
from modules.movies.entities import Movie
from modules.movies.repository import MovieRepository


class MovieNotFoundError(Exception):
    pass


class MovieValidationError(Exception):
    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class MovieConflictError(Exception):
    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class MovieService:
    def __init__(self, session: Session) -> None:
        self._repo = MovieRepository(session)
        self._session = session

    def _to_detail(self, movie: Movie) -> MovieDetail:
        return MovieDetail(
            id=movie.id,
            title=movie.title,
            release_year=movie.release_year,
            duration_minutes=movie.duration_minutes,
            synopsis=movie.synopsis,
            rating=movie.rating,
            created_at=movie.created_at,
            updated_at=movie.updated_at,
            genres=[GenreRead.model_validate(link.genre) for link in movie.genre_links],
            credits=[CreditRead.model_validate(credit) for credit in movie.credits],
        )

    def _resolve_genres(self, genre_ids: list[int]) -> list[Genre]:
        genres = self._repo.get_genres(genre_ids)
        found = {genre.id for genre in genres}
        missing = sorted(set(genre_ids) - found)
        if missing:
            raise MovieValidationError(f"Unknown genre_ids: {missing}")
        return genres

    def list_all(self, *, skip: int = 0, limit: int = 50) -> list[MovieRead]:
        return [MovieRead.model_validate(row) for row in self._repo.list_all(skip=skip, limit=limit)]

    def get(self, movie_id: int) -> MovieDetail:
        movie = self._repo.get_detail(movie_id)
        if movie is None:
            raise MovieNotFoundError
        return self._to_detail(movie)

    def create(self, payload: MovieCreate) -> MovieDetail:
        genres = self._resolve_genres(payload.genre_ids)
        movie = self._repo.create(payload, genres)
        return self._to_detail(movie)

    def update(self, movie_id: int, payload: MovieUpdate) -> MovieDetail:
        movie = self._repo.get(movie_id)
        if movie is None:
            raise MovieNotFoundError
        genres = None
        if payload.genre_ids is not None:
            genres = self._resolve_genres(payload.genre_ids)
        updated = self._repo.update(movie, payload, genres)
        return self._to_detail(updated)

    def delete(self, movie_id: int) -> None:
        movie = self._repo.get(movie_id)
        if movie is None:
            raise MovieNotFoundError
        self._repo.delete(movie)

    def add_credit(self, movie_id: int, payload: CreditCreate) -> CreditRead:
        movie = self._repo.get(movie_id)
        if movie is None:
            raise MovieNotFoundError
        if self._repo.get_person(payload.person_id) is None:
            raise MovieValidationError(f"Unknown person_id: {payload.person_id}")
        try:
            credit = self._repo.add_credit(movie, payload)
        except IntegrityError as exc:
            self._session.rollback()
            raise MovieConflictError("This person already has this role on the movie") from exc

        detailed = self._repo.get_detail(movie_id)
        assert detailed is not None
        for item in detailed.credits:
            if item.id == credit.id:
                return CreditRead.model_validate(item)
        raise RuntimeError("Credit created but not found")

    def delete_credit(self, movie_id: int, credit_id: int) -> None:
        credit = self._repo.get_credit(credit_id)
        if credit is None or credit.movie_id != movie_id:
            raise MovieNotFoundError
        self._repo.delete_credit(credit)
