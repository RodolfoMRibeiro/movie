"""Central API router — /api/v1."""

from __future__ import annotations

from fastapi import APIRouter

from modules.genres.router import router as genres_router
from modules.health.router import router as health_router
from modules.movies.router import router as movies_router
from modules.people.router import router as people_router

API_V1 = "/api/v1"

api_router = APIRouter()
api_router.include_router(health_router, prefix=API_V1)
api_router.include_router(genres_router, prefix=API_V1)
api_router.include_router(people_router, prefix=API_V1)
api_router.include_router(movies_router, prefix=API_V1)
