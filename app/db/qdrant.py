"""Qdrant vector-store client + readiness probe.

Degrades gracefully when Qdrant is unreachable or unconfigured — the
``ping()`` function never raises; it returns a structured status dict instead.
"""
from __future__ import annotations

from ..core.config import get_settings


def ping() -> dict:
    """Probe the configured Qdrant instance.

    Returns a status dict with keys ``configured``, ``ok``, and ``detail``.
    Never raises — any connection error is caught and reported in ``detail``.

    Returns:
        ``{"configured": bool, "ok": bool, "detail": str}``
    """
    settings = get_settings()

    if not settings.qdrant_url:
        return {"configured": False, "ok": False, "detail": "QDRANT_URL unset"}

    try:
        from qdrant_client import QdrantClient

        client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key or None,
            check_compatibility=False,
        )
        client.get_collections()
        return {"configured": True, "ok": True, "detail": "reachable"}

    except Exception as exc:  # noqa: BLE001
        return {"configured": True, "ok": False, "detail": str(exc)[:200]}
