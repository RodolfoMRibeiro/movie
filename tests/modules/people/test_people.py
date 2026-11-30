"""People HTTP API."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.unit


class TestPeople:
    def test_create_get_list(self, client: TestClient) -> None:
        created = client.post(
            "/api/v1/people",
            json={
                "full_name": "Christopher Nolan",
                "birth_date": "1970-07-30",
                "country": "UK",
            },
        )
        assert created.status_code == 201
        person_id = created.json()["id"]

        fetched = client.get(f"/api/v1/people/{person_id}")
        assert fetched.status_code == 200
        assert fetched.json()["full_name"] == "Christopher Nolan"

        listed = client.get("/api/v1/people")
        assert listed.status_code == 200
        assert len(listed.json()) == 1

    def test_update_and_delete(self, client: TestClient) -> None:
        person_id = client.post(
            "/api/v1/people",
            json={"full_name": "Someone"},
        ).json()["id"]

        updated = client.patch(
            f"/api/v1/people/{person_id}",
            json={"country": "USA"},
        )
        assert updated.status_code == 200
        assert updated.json()["country"] == "USA"

        assert client.delete(f"/api/v1/people/{person_id}").status_code == 204
        assert client.get(f"/api/v1/people/{person_id}").status_code == 404

    def test_rejects_future_birth_date(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/people",
            json={"full_name": "Future", "birth_date": "2999-01-01"},
        )
        assert response.status_code == 422
