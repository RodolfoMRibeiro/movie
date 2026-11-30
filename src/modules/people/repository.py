"""Person persistence."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.people.dtos import PersonCreate, PersonUpdate
from modules.people.entities import Person


class PersonRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_all(self, *, skip: int = 0, limit: int = 50) -> list[Person]:
        stmt = select(Person).order_by(Person.full_name).offset(skip).limit(limit)
        return list(self._session.scalars(stmt))

    def get(self, person_id: int) -> Person | None:
        return self._session.get(Person, person_id)

    def create(self, payload: PersonCreate) -> Person:
        person = Person(**payload.model_dump())
        self._session.add(person)
        self._session.commit()
        self._session.refresh(person)
        return person

    def update(self, person: Person, payload: PersonUpdate) -> Person:
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(person, field, value)
        self._session.add(person)
        self._session.commit()
        self._session.refresh(person)
        return person

    def delete(self, person: Person) -> None:
        self._session.delete(person)
        self._session.commit()
