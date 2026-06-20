"""TDD tests for app/rag/memory.py — per-NPC in-process memory with Qdrant fallback.

Tests are written BEFORE the implementation (RED phase).
All tests exercise the no-Qdrant/no-key path (graceful in-process buffer).
"""
from __future__ import annotations

import pytest

import app.rag.memory as memory_mod
from app.core.config import Settings


class _NoKeys:
    """Minimal settings stub with no API keys — forces in-process fallback."""

    nim_api_key = ""
    openrouter_api_key = ""
    qdrant_url = ""
    qdrant_api_key = ""
    qdrant_npc_collection = "npc_memory"
    nim_base_url = "z"
    embed_model = "none"


@pytest.fixture(autouse=True)
def isolate(monkeypatch):
    """Reset the in-process buffer and force no-key settings before each test."""
    memory_mod._buffer.clear()

    # Force the fallback path by removing any real API keys from settings
    monkeypatch.setattr("app.rag.memory.get_settings", lambda: _NoKeys())

    yield
    memory_mod._buffer.clear()


def test_retrieve_empty_returns_list():
    """retrieve() returns an empty list when no memories have been written."""
    result = memory_mod.retrieve("world1", "n1", "hello", k=5)
    assert isinstance(result, list)
    assert result == []


def test_write_then_retrieve():
    """After write(), retrieve() returns a snippet containing the written text."""
    memory_mod.write("world1", "n1", "player", "Hello there")
    result = memory_mod.retrieve("world1", "n1", "hello", k=5)
    assert any("Hello there" in s for s in result)


def test_retrieve_scoped_to_world_and_npc():
    """Snippets from a different (world_id, npc_id) are NOT returned."""
    memory_mod.write("world1", "n1", "player", "Message for n1")
    memory_mod.write("world1", "n2", "player", "Message for n2")
    memory_mod.write("world2", "n1", "player", "Message for world2 n1")

    result = memory_mod.retrieve("world1", "n1", "query", k=10)
    assert any("Message for n1" in s for s in result)
    assert not any("Message for n2" in s for s in result)
    assert not any("Message for world2 n1" in s for s in result)


def test_retrieve_returns_at_most_k():
    """retrieve() honours the k limit."""
    for i in range(10):
        memory_mod.write("w", "n", "player", f"turn {i}")

    result = memory_mod.retrieve("w", "n", "query", k=3)
    assert len(result) <= 3


def test_write_never_raises(monkeypatch):
    """write() must not raise even if the buffer backend raises unexpectedly."""
    def boom(*a, **kw):
        raise RuntimeError("simulated backend error")

    monkeypatch.setattr(memory_mod, "_buffer_write", boom)
    # Should not raise
    memory_mod.write("w", "n", "player", "text")


def test_retrieve_never_raises(monkeypatch):
    """retrieve() must not raise even if both backends raise unexpectedly."""
    def boom(*a, **kw):
        raise RuntimeError("simulated backend error")

    monkeypatch.setattr(memory_mod, "_buffer_retrieve", boom)
    result = memory_mod.retrieve("w", "n", "query", k=5)
    assert result == []


def test_multiple_kinds_stored():
    """Both 'player' and 'npc' kind entries are stored and retrievable."""
    memory_mod.write("w", "n", "player", "Player said hello")
    memory_mod.write("w", "n", "npc", "NPC replied hi")

    result = memory_mod.retrieve("w", "n", "hello", k=10)
    assert any("Player said hello" in s for s in result)
    assert any("NPC replied hi" in s for s in result)


def test_retrieve_returns_recent_snippets():
    """retrieve() returns the most recent k snippets (newest last)."""
    for i in range(5):
        memory_mod.write("w", "n", "player", f"entry {i}")

    result = memory_mod.retrieve("w", "n", "anything", k=2)
    assert len(result) == 2
    # The last 2 written entries should appear
    assert any("entry 4" in s for s in result)
    assert any("entry 3" in s for s in result)
