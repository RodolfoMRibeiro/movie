"""Genres HTTP — /genres."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from core.http.deps import DbSession
from modules.genres.dtos import GenreCreate, GenreRead, GenreUpdate
from modules.genres.service import GenreConflictError, GenreNotFoundError, GenreService

router = APIRouter(prefix="/genres", tags=["genres"])


@router.get("", response_model=list[GenreRead])
def list_genres(
    session: DbSession,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
) -> list[GenreRead]:
    return GenreService(session).list_all(skip=skip, limit=limit)


@router.post("", response_model=GenreRead, status_code=status.HTTP_201_CREATED)
def create_genre(payload: GenreCreate, session: DbSession) -> GenreRead:
    try:
        return GenreService(session).create(payload)
    except GenreConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail) from exc


@router.get("/{genre_id}", response_model=GenreRead)
def get_genre(genre_id: int, session: DbSession) -> GenreRead:
    try:
        return GenreService(session).get(genre_id)
    except GenreNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Genre not found") from exc


@router.patch("/{genre_id}", response_model=GenreRead)
def update_genre(genre_id: int, payload: GenreUpdate, session: DbSession) -> GenreRead:
    try:
        return GenreService(session).update(genre_id, payload)
    except GenreNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Genre not found") from exc
    except GenreConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail) from exc


@router.delete("/{genre_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_genre(genre_id: int, session: DbSession) -> None:
    try:
        GenreService(session).delete(genre_id)
    except GenreNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Genre not found") from exc
    except GenreConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail) from exc
