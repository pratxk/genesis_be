"""Qdrant client + readiness probe. Degrades gracefully when unreachable."""
from __future__ import annotations

from ..core.config import get_settings


def ping() -> dict:
    """Probe Qdrant. Never raises — returns a status dict."""
    settings = get_settings()
    if not settings.qdrant_url:
        return {"configured": False, "ok": False, "detail": "QDRANT_URL unset"}
    try:
        from qdrant_client import QdrantClient

        client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key or None, check_compatibility=False)
        client.get_collections()
        return {"configured": True, "ok": True, "detail": "reachable"}
    except Exception as exc:  # noqa: BLE001
        return {"configured": True, "ok": False, "detail": str(exc)[:200]}
