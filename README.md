# Movie API

Simple movie catalog API built with **FastAPI**, **SQLAlchemy**, **Alembic**, **PostgreSQL**, and **uv**.

Layout and DX intentionally mirror patterns from a larger FastAPI codebase: `src/` + `modules/` (entities / dtos / repository / service / controller), plus **ruff**, **mypy**, **pre-commit**, and a **Makefile**.

## Stack

| Layer | Choice |
| --- | --- |
| Package manager | [uv](https://docs.astral.sh/uv/) |
| API | FastAPI |
| ORM | SQLAlchemy 2.x |
| Migrations | Alembic |
| Database | PostgreSQL 16 |
| Lint / types | ruff + mypy (strict) |
| Git hooks | pre-commit (ruff format + check) |
| Containers | Docker + Compose |

## Domain / schema

Normalized to 3NF with FK, UNIQUE and CHECK constraints:

```
genres ──────────┐
                 │
people           │     movie_genres   (M:N)
  │              │           │
  │              ▼           ▼
  │            movies ◄──────┘
  └──── movie_credits  (person ↔ movie + role)
```

## Project layout

```
src/
  main.py
  api_router.py
  core/                 # config, db, http deps
  shared/               # enums, base pydantic
  modules/
    health/
    genres/             # entities, dtos, repository, service, controller, router
    people/
    movies/
alembic/
Makefile
.pre-commit-config.yaml
Dockerfile
docker-compose.yml
pyproject.toml
.env.example
```

## Quick start (Docker)

```bash
cp .env.example .env
make up
# or: docker compose up --build
```

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health

On boot the API container runs `alembic upgrade head`, then starts Uvicorn.

## Local development

```bash
cp .env.example .env
make sync
make pre-commit-install
make db
make migrate
make dev
```

## Quality

```bash
make format    # ruff format + autofix
make lint      # ruff check + format --check
make mypy      # mypy --strict on src/
make test      # pytest (SQLite in-memory)
make test-cov  # pytest + coverage
```

## Tests

```
tests/
  conftest.py              # SQLite engine + TestClient fixtures
  unit/test_dtos.py        # pure Pydantic validation
  modules/
    health|genres|people|movies/
```

## Useful Make targets

| Target | What it does |
| --- | --- |
| `make sync` | `uv sync --group dev` |
| `make dev` | uvicorn reload on `:8000` |
| `make test` | pytest unit suite |
| `make migrate` | `alembic upgrade head` |
| `make migration m="msg"` | autogenerate revision |
| `make up` / `make down` | Compose stack |
| `make build` | `docker build -t movie-api .` |

## Example requests

```bash
curl -s -X POST http://localhost:8000/api/v1/genres \
  -H 'Content-Type: application/json' \
  -d '{"name":"Sci-Fi","description":"Science fiction"}'

curl -s -X POST http://localhost:8000/api/v1/people \
  -H 'Content-Type: application/json' \
  -d '{"full_name":"Christopher Nolan","birth_date":"1970-07-30","country":"UK"}'

curl -s -X POST http://localhost:8000/api/v1/movies \
  -H 'Content-Type: application/json' \
  -d '{"title":"Inception","release_year":2010,"duration_minutes":148,"rating":8.8,"genre_ids":[1]}'

curl -s -X POST http://localhost:8000/api/v1/movies/1/credits \
  -H 'Content-Type: application/json' \
  -d '{"person_id":1,"role":"director"}'
```

## Environment

Copy `.env.example` → `.env`. Important variables:

- `POSTGRES_*` — database credentials / host (Compose publishes Postgres on **5434** by default)
- `DATABASE_URL` — optional full SQLAlchemy URL (`postgresql+psycopg://...`)
- `API_PORT` — host port published by Compose (default `8000`)
