"""Person ORM model."""

from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db.models.base import Base

if TYPE_CHECKING:
    from modules.movies.entities import MovieCredit


class Person(Base):
    """People who work on movies (actors, directors, writers, …)."""

    __tablename__ = "people"
    __table_args__ = (
        CheckConstraint(
            "birth_date IS NULL OR birth_date <= CURRENT_DATE",
            name="ck_people_birth_date_not_future",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    birth_date: Mapped[date | None] = mapped_column(Date)
    country: Mapped[str | None] = mapped_column(String(100))
    biography: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # No delete cascade — DB FK is ON DELETE RESTRICT.
    credits: Mapped[list[MovieCredit]] = relationship(back_populates="person")

    def __repr__(self) -> str:
        return f"<Person id={self.id} full_name={self.full_name!r}>"
