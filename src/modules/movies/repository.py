"""Movie persistence."""

from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.sql.base import ExecutableOption

from modules.genres.entities import Genre
from modules.movies.dtos import CreditCreate, MovieCreate, MovieUpdate
from modules.movies.entities import Movie, MovieCredit, MovieGenre
from modules.people.entities import Person


class MovieRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def _detail_options(self) -> Sequence[ExecutableOption]:
        return (
            selectinload(Movie.genre_links).selectinload(MovieGenre.genre),
            selectinload(Movie.credits).selectinload(MovieCredit.person),
        )

    def list_all(self, *, skip: int = 0, limit: int = 50) -> list[Movie]:
        stmt = select(Movie).order_by(Movie.title).offset(skip).limit(limit)
        return list(self._session.scalars(stmt))

    def get(self, movie_id: int) -> Movie | None:
        return self._session.get(Movie, movie_id)

    def get_detail(self, movie_id: int) -> Movie | None:
        stmt = select(Movie).where(Movie.id == movie_id).options(*self._detail_options())
        return self._session.scalars(stmt).first()

    def get_genres(self, genre_ids: list[int]) -> list[Genre]:
        if not genre_ids:
            return []
        stmt = select(Genre).where(Genre.id.in_(genre_ids))
        return list(self._session.scalars(stmt))

    def create(self, payload: MovieCreate, genres: list[Genre]) -> Movie:
        data = payload.model_dump(exclude={"genre_ids"})
        movie = Movie(**data)
        movie.genre_links = [MovieGenre(genre=genre) for genre in genres]
        self._session.add(movie)
        self._session.commit()
        detailed = self.get_detail(movie.id)
        assert detailed is not None
        return detailed

    def update(self, movie: Movie, payload: MovieUpdate, genres: list[Genre] | None) -> Movie:
        data = payload.model_dump(exclude_unset=True, exclude={"genre_ids"})
        for field, value in data.items():
            setattr(movie, field, value)

        if genres is not None:
            movie.genre_links.clear()
            movie.genre_links.extend(MovieGenre(genre=genre) for genre in genres)

        self._session.add(movie)
        self._session.commit()
        detailed = self.get_detail(movie.id)
        assert detailed is not None
        return detailed

    def delete(self, movie: Movie) -> None:
        self._session.delete(movie)
        self._session.commit()

    def get_person(self, person_id: int) -> Person | None:
        return self._session.get(Person, person_id)

    def add_credit(self, movie: Movie, payload: CreditCreate) -> MovieCredit:
        credit = MovieCredit(
            movie_id=movie.id,
            person_id=payload.person_id,
            role=payload.role,
            character_name=payload.character_name,
            billing_order=payload.billing_order,
        )
        self._session.add(credit)
        self._session.commit()
        self._session.refresh(credit)
        return credit

    def get_credit(self, credit_id: int) -> MovieCredit | None:
        return self._session.get(MovieCredit, credit_id)

    def delete_credit(self, credit: MovieCredit) -> None:
        self._session.delete(credit)
        self._session.commit()
