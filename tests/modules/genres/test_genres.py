"""Genres HTTP API."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.unit


class TestGenres:
    def test_create_and_list(self, client: TestClient) -> None:
        created = client.post(
            "/api/v1/genres",
            json={"name": "Sci-Fi", "description": "Science fiction"},
        )
        assert created.status_code == 201
        body = created.json()
        assert body["id"] == 1
        assert body["name"] == "Sci-Fi"

        listed = client.get("/api/v1/genres")
        assert listed.status_code == 200
        assert len(listed.json()) == 1

    def test_duplicate_name_conflict(self, client: TestClient) -> None:
        assert client.post("/api/v1/genres", json={"name": "Drama"}).status_code == 201
        conflict = client.post("/api/v1/genres", json={"name": "Drama"})
        assert conflict.status_code == 409

    def test_get_update_delete(self, client: TestClient) -> None:
        created = client.post("/api/v1/genres", json={"name": "Action"}).json()
        genre_id = created["id"]

        fetched = client.get(f"/api/v1/genres/{genre_id}")
        assert fetched.status_code == 200
        assert fetched.json()["name"] == "Action"

        updated = client.patch(f"/api/v1/genres/{genre_id}", json={"description": "Boom"})
        assert updated.status_code == 200
        assert updated.json()["description"] == "Boom"

        deleted = client.delete(f"/api/v1/genres/{genre_id}")
        assert deleted.status_code == 204
        assert client.get(f"/api/v1/genres/{genre_id}").status_code == 404

    def test_not_found(self, client: TestClient) -> None:
        assert client.get("/api/v1/genres/999").status_code == 404
