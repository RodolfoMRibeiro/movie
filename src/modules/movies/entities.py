"""Movie ORM models — movies, genres junction, credits."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db.models.base import Base
from shared.enums import CreditRole

if TYPE_CHECKING:
    from modules.genres.entities import Genre
    from modules.people.entities import Person


class Movie(Base):
    """Core movie entity — attributes depend only on the movie PK (3NF)."""

    __tablename__ = "movies"
    __table_args__ = (
        CheckConstraint(
            "release_year >= 1888 AND release_year <= 2100",
            name="ck_movies_release_year_range",
        ),
        CheckConstraint(
            "duration_minutes IS NULL OR duration_minutes > 0",
            name="ck_movies_duration_positive",
        ),
        CheckConstraint(
            "rating IS NULL OR (rating >= 0 AND rating <= 10)",
            name="ck_movies_rating_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    release_year: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_minutes: Mapped[int | None] = mapped_column(Integer)
    synopsis: Mapped[str | None] = mapped_column(Text)
    rating: Mapped[Decimal | None] = mapped_column(Numeric(3, 1))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    genre_links: Mapped[list[MovieGenre]] = relationship(
        back_populates="movie",
        cascade="all, delete-orphan",
    )
    credits: Mapped[list[MovieCredit]] = relationship(
        back_populates="movie",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Movie id={self.id} title={self.title!r}>"


class MovieGenre(Base):
    """M:N junction — a movie can have many genres, a genre many movies."""

    __tablename__ = "movie_genres"
    __table_args__ = (UniqueConstraint("movie_id", "genre_id", name="uq_movie_genres_movie_genre"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    genre_id: Mapped[int] = mapped_column(
        ForeignKey("genres.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    movie: Mapped[Movie] = relationship(back_populates="genre_links")
    genre: Mapped[Genre] = relationship(back_populates="movie_links")


class MovieCredit(Base):
    """Credits link people to movies with a role (actor, director, …)."""

    __tablename__ = "movie_credits"
    __table_args__ = (
        UniqueConstraint(
            "movie_id",
            "person_id",
            "role",
            name="uq_movie_credits_movie_person_role",
        ),
        CheckConstraint(
            "(role <> 'actor') OR (character_name IS NOT NULL)",
            name="ck_movie_credits_actor_needs_character",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    person_id: Mapped[int] = mapped_column(
        ForeignKey("people.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    role: Mapped[CreditRole] = mapped_column(
        Enum(
            CreditRole,
            name="credit_role",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
    )
    character_name: Mapped[str | None] = mapped_column(String(200))
    billing_order: Mapped[int | None] = mapped_column(Integer)

    movie: Mapped[Movie] = relationship(back_populates="credits")
    person: Mapped[Person] = relationship(back_populates="credits")
