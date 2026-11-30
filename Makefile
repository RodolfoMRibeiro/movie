# Movie API — DX helpers (uv + Docker)
#
# Typical workflow:
#   1. cp .env.example .env
#   2. make sync && make pre-commit-install
#   3. make up          # Postgres + API via Compose
#   or: make db && make migrate && make dev

UV          ?= uv
SRC         := src
PYTHONPATH  := $(SRC)

export PYTHONPATH

.PHONY: help sync pre-commit-install \
	dev lint format mypy test test-cov \
	migrate migration \
	up down build logs \
	db db-down

.DEFAULT_GOAL := help

help:
	@echo Movie API
	@echo
	@echo Setup:
	@echo "  make sync                 uv sync (runtime + dev)"
	@echo "  make pre-commit-install   install git hooks (ruff)"
	@echo
	@echo Local DX \(needs Docker Desktop running\):
	@echo "  make db                   start Postgres only \(port 5434\)"
	@echo "  make migrate              alembic upgrade head"
	@echo "  make migration m=\"msg\"   alembic revision --autogenerate"
	@echo "  make dev                  uvicorn --reload on :8000"
	@echo "  tip: use make db + make dev  OR  make up  — not both on :8000"
	@echo "  make lint                 ruff check + format --check"
	@echo "  make format               ruff format + check --fix"
	@echo "  make mypy                 mypy strict on src/"
	@echo "  make test                 pytest unit suite"
	@echo "  make test-cov             pytest with coverage"
	@echo
	@echo Docker:
	@echo "  make up                   docker compose up --build -d"
	@echo "  make down                 docker compose down"
	@echo "  make build                docker build -t movie-api ."
	@echo "  make logs                 follow api + db logs"

# ------------------------------------------------------------------------------
# Setup
# ------------------------------------------------------------------------------

sync:
	$(UV) sync --group dev

pre-commit-install: sync
	$(UV) run pre-commit install

# ------------------------------------------------------------------------------
# Quality
# ------------------------------------------------------------------------------

lint: sync
	$(UV) run ruff check $(SRC) alembic scripts tests
	$(UV) run ruff format --check $(SRC) alembic scripts tests

format: sync
	$(UV) run ruff format $(SRC) alembic scripts tests
	$(UV) run ruff check --fix $(SRC) alembic scripts tests

mypy: sync
	$(UV) run mypy $(SRC)

test: sync
	$(UV) run pytest -m "unit"

test-cov: sync
	$(UV) run pytest -m "unit" --cov=src --cov-report=term-missing

# ------------------------------------------------------------------------------
# App / DB
# ------------------------------------------------------------------------------

dev: sync
	$(UV) run uvicorn main:app --reload --host 0.0.0.0 --port 8000 --app-dir $(SRC)

migrate: sync
	$(UV) run alembic upgrade head

migration: sync
	@test -n "$(m)" || (echo 'usage: make migration m="describe change"' && exit 1)
	$(UV) run alembic revision --autogenerate -m "$(m)"

db:
	@docker info >/dev/null 2>&1 || (echo "Docker is not running — start Docker Desktop, then retry." && exit 1)
	docker compose up -d db

db-down:
	docker compose stop db

# ------------------------------------------------------------------------------
# Docker Compose
# ------------------------------------------------------------------------------

up:
	@docker info >/dev/null 2>&1 || (echo "Docker is not running — start Docker Desktop, then retry." && exit 1)
	docker compose up --build -d

down:
	docker compose down

build:
	docker build -t movie-api .

logs:
	docker compose logs -f api db
