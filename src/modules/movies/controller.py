"""Movies HTTP — /movies."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from core.http.deps import DbSession
from modules.movies.dtos import CreditCreate, CreditRead, MovieCreate, MovieDetail, MovieRead, MovieUpdate
from modules.movies.service import (
    MovieConflictError,
    MovieNotFoundError,
    MovieService,
    MovieValidationError,
)

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("", response_model=list[MovieRead])
def list_movies(
    session: DbSession,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
) -> list[MovieRead]:
    return MovieService(session).list_all(skip=skip, limit=limit)


@router.post("", response_model=MovieDetail, status_code=status.HTTP_201_CREATED)
def create_movie(payload: MovieCreate, session: DbSession) -> MovieDetail:
    try:
        return MovieService(session).create(payload)
    except MovieValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=exc.detail) from exc


@router.get("/{movie_id}", response_model=MovieDetail)
def get_movie(movie_id: int, session: DbSession) -> MovieDetail:
    try:
        return MovieService(session).get(movie_id)
    except MovieNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found") from exc


@router.patch("/{movie_id}", response_model=MovieDetail)
def update_movie(movie_id: int, payload: MovieUpdate, session: DbSession) -> MovieDetail:
    try:
        return MovieService(session).update(movie_id, payload)
    except MovieNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found") from exc
    except MovieValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=exc.detail) from exc


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(movie_id: int, session: DbSession) -> None:
    try:
        MovieService(session).delete(movie_id)
    except MovieNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found") from exc


@router.post(
    "/{movie_id}/credits",
    response_model=CreditRead,
    status_code=status.HTTP_201_CREATED,
)
def add_movie_credit(movie_id: int, payload: CreditCreate, session: DbSession) -> CreditRead:
    try:
        return MovieService(session).add_credit(movie_id, payload)
    except MovieNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found") from exc
    except MovieValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=exc.detail) from exc
    except MovieConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail) from exc


@router.delete("/{movie_id}/credits/{credit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie_credit(movie_id: int, credit_id: int, session: DbSession) -> None:
    try:
        MovieService(session).delete_credit(movie_id, credit_id)
    except MovieNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Credit not found") from exc
