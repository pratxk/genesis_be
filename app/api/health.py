"""Public, unauthenticated probes.

  GET /health        liveness probe (used by the keep-alive cron + FE status)
  GET /health/deps   readiness probe for Qdrant + Postgres (added in Task 3)
"""
from __future__ import annotations

from fastapi import APIRouter

from ..db import postgres, qdrant

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    """Liveness probe — returns 200 once the app has started."""
    return {"status": "ok"}


@router.get("/health/deps")
def health_deps() -> dict:
    """Readiness probe for external dependencies (graceful, never 500s)."""
    return {"qdrant": qdrant.ping(), "postgres": postgres.ping()}
