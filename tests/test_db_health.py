from fastapi.testclient import TestClient

from app.db import postgres, qdrant
from app.main import app

client = TestClient(app)


def test_postgres_ping_unconfigured_is_graceful(monkeypatch):
    monkeypatch.setattr(postgres, "_database_url", lambda: "")
    res = postgres.ping()
    assert res["configured"] is False
    assert res["ok"] is False


def test_qdrant_ping_returns_shape():
    res = qdrant.ping()
    assert set(res) == {"configured", "ok", "detail"}


def test_health_deps_endpoint():
    res = client.get("/health/deps")
    assert res.status_code == 200
    body = res.json()
    assert "qdrant" in body and "postgres" in body
