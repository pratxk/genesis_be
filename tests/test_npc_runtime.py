"""TDD tests for app/agent/npc_runtime.py — NPC perceive→remember→decide→reflect.

Tests are written BEFORE the implementation (RED phase).
All tests use the no-LLM-key fallback path.
"""
from __future__ import annotations

import pytest

import app.rag.memory as memory_mod
from app.schemas.world import NPC, World, Palette, TerrainSpec, Pos, Objective, GenReport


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
def patch_settings(monkeypatch):
    """Force no-key settings and clear memory buffer before each test."""
    memory_mod._buffer.clear()
    monkeypatch.setattr("app.agent.npc_runtime.get_settings", lambda: _NoKeys())
    monkeypatch.setattr("app.rag.memory.get_settings", lambda: _NoKeys())
    yield
    memory_mod._buffer.clear()


def _make_world(npc: NPC) -> World:
    """Build a minimal World containing a single NPC for testing."""
    return World(
        id="test-world",
        theme="test",
        seed=1,
        title="Test World",
        mood="eerie",
        biome="ruins",
        palette=Palette(
            grass="#111", terrain="#222", rock="#333", water="#444",
            sky="#555", accent="#666", player="#777", npc="#888",
            objective="#999",
        ),
        terrain=TerrainSpec(size=80, hilliness=0.3, water_level=None, seed=1),
        placements=[],
        spawn=Pos(x=0.0, z=0.0),
        objective=Objective(x=9.0, z=9.0, label="exit"),
        entities=[],
        npcs=[npc],
        report=GenReport(model="fallback"),
    )


@pytest.fixture()
def npc():
    """Return a reusable NPC fixture."""
    return NPC(
        id="n1",
        name="Atlas",
        role="guardian",
        x=3.0,
        z=3.0,
        persona="A stoic guardian who speaks in riddles.",
        greeting="Halt. State your purpose.",
    )


def test_converse_returns_dict_shape(npc):
    """converse() returns a dict with the required SayResponse-shaped keys."""
    from app.agent.npc_runtime import converse

    world = _make_world(npc)
    result = converse(world, npc, "Hello")
    assert isinstance(result, dict)
    assert "reply" in result
    assert "thought" in result
    assert "model" in result
    assert "memory_used" in result


def test_converse_fallback_reply_nonempty(npc):
    """With no LLM key, converse() still returns a non-empty reply string."""
    from app.agent.npc_runtime import converse

    world = _make_world(npc)
    result = converse(world, npc, "Hello")
    assert isinstance(result["reply"], str)
    assert len(result["reply"]) > 0


def test_converse_fallback_model_field(npc):
    """With no LLM key, model field must equal 'fallback'."""
    from app.agent.npc_runtime import converse

    world = _make_world(npc)
    result = converse(world, npc, "Hi there")
    assert result["model"] == "fallback"


def test_converse_memory_used_is_list(npc):
    """memory_used must be a list (possibly empty) on first call."""
    from app.agent.npc_runtime import converse

    world = _make_world(npc)
    result = converse(world, npc, "Hello")
    assert isinstance(result["memory_used"], list)


def test_second_call_memory_reflects_prior_turns(npc):
    """After the first exchange, second call's memory_used includes prior content."""
    from app.agent.npc_runtime import converse

    world = _make_world(npc)
    converse(world, npc, "My name is Aiden")
    result2 = converse(world, npc, "Do you remember what I said?")
    assert len(result2["memory_used"]) > 0
    # At least one snippet should contain content from the first exchange
    combined = " ".join(result2["memory_used"])
    assert "Aiden" in combined or "name" in combined.lower()


def test_thought_is_str_or_none(npc):
    """thought must be a str or None — never another type."""
    from app.agent.npc_runtime import converse

    world = _make_world(npc)
    result = converse(world, npc, "Are you real?")
    assert result["thought"] is None or isinstance(result["thought"], str)


def test_converse_never_raises_on_error(npc, monkeypatch):
    """converse() must not raise even if memory.write raises unexpectedly."""
    from app.agent.npc_runtime import converse
    import app.rag.memory as mem

    def boom(*a, **kw):
        raise RuntimeError("backend exploded")

    monkeypatch.setattr(mem, "write", boom)
    world = _make_world(npc)
    # Should complete without raising
    result = converse(world, npc, "Test")
    assert result["reply"]
