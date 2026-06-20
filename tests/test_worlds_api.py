"""Tests for the /worlds REST API — v2 biome shape."""
import pytest


class _NoKeys:
    nim_api_key = ""
    openrouter_api_key = ""
    strong_model = "x"
    openrouter_llm_model = "y"
    nim_base_url = "z"


def _make_world(monkeypatch):
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    from app.agent.worldgen import generate_world
    return generate_world("test theme for store", 42)


def test_store_roundtrip(monkeypatch, tmp_path):
    """World saved to store and reloaded should have same id."""
    from app.core.config import get_settings
    s = get_settings()
    object.__setattr__(s, "object_store_dir", str(tmp_path))
    from app.db import world_store
    world_store._cache.clear()
    w = _make_world(monkeypatch)
    world_store.save(w)
    loaded = world_store.load(w.id)
    assert loaded is not None
    assert loaded.id == w.id
    assert loaded.biome == w.biome


def test_store_load_missing(monkeypatch, tmp_path):
    """Loading a non-existent world id returns None."""
    from app.core.config import get_settings
    s = get_settings()
    object.__setattr__(s, "object_store_dir", str(tmp_path))
    from app.db import world_store
    world_store._cache.clear()
    assert world_store.load("definitely-not-a-real-id") is None


def test_post_world_then_get(monkeypatch, tmp_path):
    """POST /worlds creates a v2 world; GET retrieves it by id."""
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    from app.db import world_store
    from app.core.config import get_settings
    s = get_settings()
    object.__setattr__(s, "object_store_dir", str(tmp_path))
    world_store._cache.clear()
    from fastapi.testclient import TestClient
    from app.main import app
    c = TestClient(app)
    r = c.post("/worlds", json={"theme": "polite robots", "seed": 1234})
    assert r.status_code == 200
    w = r.json()
    # v2 shape checks
    assert "biome" in w
    assert "terrain" in w
    assert "placements" in w
    assert w["terrain"]["size"] > 0
    assert len(w["placements"]) > 0
    # No v1 tile fields
    assert "tiles" not in w
    assert "grid" not in w
    # Retrieve by id
    r2 = c.get(f"/worlds/{w['id']}/world.json")
    assert r2.status_code == 200 and r2.json()["id"] == w["id"]
    assert c.get("/worlds/nope/world.json").status_code == 404
