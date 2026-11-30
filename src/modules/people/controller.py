"""People HTTP — /people."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from core.http.deps import DbSession
from modules.people.dtos import PersonCreate, PersonRead, PersonUpdate
from modules.people.service import PersonConflictError, PersonNotFoundError, PersonService

router = APIRouter(prefix="/people", tags=["people"])


@router.get("", response_model=list[PersonRead])
def list_people(
    session: DbSession,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
) -> list[PersonRead]:
    return PersonService(session).list_all(skip=skip, limit=limit)


@router.post("", response_model=PersonRead, status_code=status.HTTP_201_CREATED)
def create_person(payload: PersonCreate, session: DbSession) -> PersonRead:
    return PersonService(session).create(payload)


@router.get("/{person_id}", response_model=PersonRead)
def get_person(person_id: int, session: DbSession) -> PersonRead:
    try:
        return PersonService(session).get(person_id)
    except PersonNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Person not found") from exc


@router.patch("/{person_id}", response_model=PersonRead)
def update_person(person_id: int, payload: PersonUpdate, session: DbSession) -> PersonRead:
    try:
        return PersonService(session).update(person_id, payload)
    except PersonNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Person not found") from exc


@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(person_id: int, session: DbSession) -> None:
    try:
        PersonService(session).delete(person_id)
    except PersonNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Person not found") from exc
    except PersonConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail) from exc
