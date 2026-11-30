"""Genre ORM model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db.models.base import Base

if TYPE_CHECKING:
    from modules.movies.entities import MovieGenre


class Genre(Base):
    """Normalized genre lookup table (3NF)."""

    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # No delete cascade — DB FK is ON DELETE RESTRICT.
    movie_links: Mapped[list[MovieGenre]] = relationship(back_populates="genre")

    def __repr__(self) -> str:
        return f"<Genre id={self.id} name={self.name!r}>"
