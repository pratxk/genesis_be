"""Postgres connection helper + readiness probe (Supabase session pooler)."""
from __future__ import annotations

from ..core.config import get_settings


def _database_url() -> str:
    """Indirection so tests can monkeypatch the URL."""
    return get_settings().database_url


def ping() -> dict:
    """Probe Postgres with a `SELECT 1`. Never raises — returns a status dict."""
    url = _database_url()
    if not url:
        return {"configured": False, "ok": False, "detail": "DATABASE_URL unset"}
    try:
        import psycopg

        with psycopg.connect(url, connect_timeout=5) as conn:
            with conn.cursor() as cur:
                cur.execute("select 1")
                cur.fetchone()
        return {"configured": True, "ok": True, "detail": "reachable"}
    except Exception as exc:  # noqa: BLE001
        return {"configured": True, "ok": False, "detail": str(exc)[:200]}
