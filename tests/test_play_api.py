"""TDD tests for POST /worlds/{world_id}/npc/{npc_id}/say endpoint.

Tests are written BEFORE the implementation (RED phase).
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import app.rag.memory as memory_mod
from app.db import world_store
from app.agent.worldgen import generate_world


class _NoKeys:
    """Minimal settings stub that disables all external APIs."""

    nim_api_key = ""
    openrouter_api_key = ""
    strong_model = "none"
    openrouter_llm_model = "none"
    nim_base_url = "z"
    qdrant_url = ""
    qdrant_api_key = ""
    qdrant_npc_collection = "npc_memory"
    embed_model = "none"


@pytest.fixture(autouse=True)
def patch_and_clean(monkeypatch, tmp_path):
    """Patch settings to no-key mode, isolate world store, and clear memory."""
    # Force fallback path for director and NPC runtime
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    monkeypatch.setattr("app.agent.npc_runtime.get_settings", lambda: _NoKeys())
    monkeypatch.setattr("app.rag.memory.get_settings", lambda: _NoKeys())

    # Redirect world store to a temp dir
    monkeypatch.setattr(
        "app.db.world_store.get_settings",
        lambda: type("S", (), {"object_store_dir": str(tmp_path)})(),
    )

    # Clear caches
    world_store._cache.clear()
    memory_mod._buffer.clear()

    yield

    world_store._cache.clear()
    memory_mod._buffer.clear()


@pytest.fixture()
def client():
    """Return a FastAPI test client for the main app."""
    from app.main import app
    return TestClient(app)


@pytest.fixture()
def saved_world(monkeypatch, tmp_path):
    """Generate and save a world; return (world, first_npc_id)."""
    world = generate_world("test theme for play", 42)
    world_store.save(world)
    return world


def test_say_200_shape(client, saved_world):
    """POST /worlds/{id}/npc/{npc_id}/say returns 200 with SayResponse shape."""
    world = saved_world
    npc_id = world.npcs[0].id

    resp = client.post(
        f"/worlds/{world.id}/npc/{npc_id}/say",
        json={"message": "hello"},
    )
    assert resp.status_code == 200, resp.text

    data = resp.json()
    assert data["npc_id"] == npc_id
    assert isinstance(data["reply"], str) and data["reply"]
    assert "thought" in data  # may be None
    assert isinstance(data["model"], str)
    assert isinstance(data["memory_used"], list)


def test_say_unknown_world_404(client):
    """POST with unknown world_id returns 404."""
    resp = client.post(
        "/worlds/no-such-world/npc/n1/say",
        json={"message": "hello"},
    )
    assert resp.status_code == 404


def test_say_unknown_npc_404(client, saved_world):
    """POST with valid world but unknown npc_id returns 404."""
    world = saved_world
    resp = client.post(
        f"/worlds/{world.id}/npc/nXXX/say",
        json={"message": "hello"},
    )
    assert resp.status_code == 404


def test_say_second_call_memory_used(client, saved_world):
    """Second say to same NPC shows memory_used populated from first exchange."""
    world = saved_world
    npc_id = world.npcs[0].id
    url = f"/worlds/{world.id}/npc/{npc_id}/say"

    client.post(url, json={"message": "My name is Aiden"})
    resp2 = client.post(url, json={"message": "Who am I?"})

    data = resp2.json()
    assert len(data["memory_used"]) > 0
