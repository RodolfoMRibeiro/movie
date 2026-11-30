"""Movies HTTP API — genres, credits, constraints."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.unit


def _seed_genre_and_person(client: TestClient) -> tuple[int, int]:
    genre_id = client.post("/api/v1/genres", json={"name": "Sci-Fi"}).json()["id"]
    person_id = client.post(
        "/api/v1/people",
        json={"full_name": "Christopher Nolan", "birth_date": "1970-07-30"},
    ).json()["id"]
    return genre_id, person_id


class TestMovies:
    def test_create_movie_with_genre(self, client: TestClient) -> None:
        genre_id, _person_id = _seed_genre_and_person(client)

        created = client.post(
            "/api/v1/movies",
            json={
                "title": "Inception",
                "release_year": 2010,
                "duration_minutes": 148,
                "rating": 8.8,
                "genre_ids": [genre_id],
                "synopsis": "A thief who steals dreams.",
            },
        )
        assert created.status_code == 201
        body = created.json()
        assert body["title"] == "Inception"
        assert len(body["genres"]) == 1
        assert body["genres"][0]["name"] == "Sci-Fi"
        assert body["credits"] == []

    def test_unknown_genre_ids(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/movies",
            json={"title": "Ghost", "release_year": 2000, "genre_ids": [999]},
        )
        assert response.status_code == 400
        assert "Unknown genre_ids" in response.json()["detail"]

    def test_invalid_release_year(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/movies",
            json={"title": "Bad", "release_year": 1800},
        )
        assert response.status_code == 422

    def test_add_director_credit(self, client: TestClient) -> None:
        genre_id, person_id = _seed_genre_and_person(client)
        movie_id = client.post(
            "/api/v1/movies",
            json={"title": "Inception", "release_year": 2010, "genre_ids": [genre_id]},
        ).json()["id"]

        credit = client.post(
            f"/api/v1/movies/{movie_id}/credits",
            json={"person_id": person_id, "role": "director"},
        )
        assert credit.status_code == 201
        assert credit.json()["role"] == "director"
        assert credit.json()["person"]["full_name"] == "Christopher Nolan"

        detail = client.get(f"/api/v1/movies/{movie_id}")
        assert len(detail.json()["credits"]) == 1

    def test_actor_without_character_rejected(self, client: TestClient) -> None:
        genre_id, person_id = _seed_genre_and_person(client)
        movie_id = client.post(
            "/api/v1/movies",
            json={"title": "Inception", "release_year": 2010, "genre_ids": [genre_id]},
        ).json()["id"]

        response = client.post(
            f"/api/v1/movies/{movie_id}/credits",
            json={"person_id": person_id, "role": "actor"},
        )
        assert response.status_code == 422

    def test_duplicate_credit_conflict(self, client: TestClient) -> None:
        genre_id, person_id = _seed_genre_and_person(client)
        movie_id = client.post(
            "/api/v1/movies",
            json={"title": "Inception", "release_year": 2010, "genre_ids": [genre_id]},
        ).json()["id"]

        payload = {"person_id": person_id, "role": "director"}
        assert client.post(f"/api/v1/movies/{movie_id}/credits", json=payload).status_code == 201
        conflict = client.post(f"/api/v1/movies/{movie_id}/credits", json=payload)
        assert conflict.status_code == 409

    def test_delete_movie_and_credit(self, client: TestClient) -> None:
        genre_id, person_id = _seed_genre_and_person(client)
        movie_id = client.post(
            "/api/v1/movies",
            json={"title": "Inception", "release_year": 2010, "genre_ids": [genre_id]},
        ).json()["id"]
        credit_id = client.post(
            f"/api/v1/movies/{movie_id}/credits",
            json={"person_id": person_id, "role": "director"},
        ).json()["id"]

        assert client.delete(f"/api/v1/movies/{movie_id}/credits/{credit_id}").status_code == 204
        assert client.delete(f"/api/v1/movies/{movie_id}").status_code == 204
        assert client.get(f"/api/v1/movies/{movie_id}").status_code == 404

    def test_cannot_delete_person_with_credit(self, client: TestClient) -> None:
        genre_id, person_id = _seed_genre_and_person(client)
        movie_id = client.post(
            "/api/v1/movies",
            json={"title": "Inception", "release_year": 2010, "genre_ids": [genre_id]},
        ).json()["id"]
        assert (
            client.post(
                f"/api/v1/movies/{movie_id}/credits",
                json={"person_id": person_id, "role": "director"},
            ).status_code
            == 201
        )

        response = client.delete(f"/api/v1/people/{person_id}")
        assert response.status_code == 409
