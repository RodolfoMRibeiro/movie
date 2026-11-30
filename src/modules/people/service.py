"""Person application service."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from modules.people.dtos import PersonCreate, PersonRead, PersonUpdate
from modules.people.repository import PersonRepository


class PersonNotFoundError(Exception):
    pass


class PersonConflictError(Exception):
    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class PersonService:
    def __init__(self, session: Session) -> None:
        self._repo = PersonRepository(session)
        self._session = session

    def list_all(self, *, skip: int = 0, limit: int = 50) -> list[PersonRead]:
        return [PersonRead.model_validate(row) for row in self._repo.list_all(skip=skip, limit=limit)]

    def get(self, person_id: int) -> PersonRead:
        person = self._repo.get(person_id)
        if person is None:
            raise PersonNotFoundError
        return PersonRead.model_validate(person)

    def create(self, payload: PersonCreate) -> PersonRead:
        return PersonRead.model_validate(self._repo.create(payload))

    def update(self, person_id: int, payload: PersonUpdate) -> PersonRead:
        person = self._repo.get(person_id)
        if person is None:
            raise PersonNotFoundError
        return PersonRead.model_validate(self._repo.update(person, payload))

    def delete(self, person_id: int) -> None:
        person = self._repo.get(person_id)
        if person is None:
            raise PersonNotFoundError
        try:
            self._repo.delete(person)
        except IntegrityError as exc:
            self._session.rollback()
            raise PersonConflictError("Person is referenced by movie credits and cannot be deleted") from exc
