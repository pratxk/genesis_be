"""Postgres connection helper + readiness probe (Supabase session pooler).

Degrades gracefully when unconfigured — ``ping()`` never raises.
"""
from __future__ import annotations

from ..core.config import get_settings


def _database_url() -> str:
    """Return the configured Postgres DATABASE_URL.

    Wrapped in a function so tests can monkeypatch the return value
    without touching :class:`~app.core.config.Settings`.

    Returns:
        The raw database URL string, or ``""`` when unconfigured.
    """
    return get_settings().database_url


def ping() -> dict:
    """Probe Postgres with a ``SELECT 1``.

    Returns a status dict with keys ``configured``, ``ok``, and ``detail``.
    Never raises — any connection or query error is caught and reported.

    Returns:
        ``{"configured": bool, "ok": bool, "detail": str}``
    """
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
