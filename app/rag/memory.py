"""Per-NPC conversation memory with graceful in-process fallback.

Architecture:
- Primary path: Qdrant vector store (see :mod:`app.rag.memory_qdrant`), used
  when ``QDRANT_URL`` + ``NIM_API_KEY`` are configured.
- Fallback path: module-level ``_buffer`` dict, keyed by (world_id, npc_id).

Both paths share the same public API: :func:`retrieve` and :func:`write`.
Neither function ever raises; errors are silently swallowed so gameplay
continues even when the backend is unavailable.
"""
from __future__ import annotations

from collections import deque
from typing import Deque

from app.core.config import get_settings
from app.rag.memory_qdrant import qdrant_retrieve, qdrant_write

# ---------------------------------------------------------------------------
# In-process buffer — module-level, cleared between tests
# ---------------------------------------------------------------------------

_BUFFER_MAX = 50

# Keyed by (world_id, npc_id) → deque of text snippets
_buffer: dict[tuple[str, str], Deque[str]] = {}


def _buffer_key(world_id: str, npc_id: str) -> tuple[str, str]:
    """Return the normalised buffer key for a (world_id, npc_id) pair.

    Args:
        world_id: Unique world identifier.
        npc_id:   NPC identifier within the world.

    Returns:
        Tuple key used to index ``_buffer``.
    """
    return (world_id, npc_id)


def _buffer_write(world_id: str, npc_id: str, kind: str, text: str) -> None:
    """Append *text* to the in-process deque for (world_id, npc_id).

    Args:
        world_id: Unique world identifier.
        npc_id:   NPC identifier within the world.
        kind:     Source label — ``"player"`` or ``"npc"``.
        text:     The text snippet to store.
    """
    key = _buffer_key(world_id, npc_id)

    if key not in _buffer:
        _buffer[key] = deque(maxlen=_BUFFER_MAX)

    snippet = f"[{kind}] {text}"
    _buffer[key].append(snippet)


def _buffer_retrieve(world_id: str, npc_id: str, k: int) -> list[str]:
    """Return the *k* most-recent snippets for (world_id, npc_id).

    Args:
        world_id: Unique world identifier.
        npc_id:   NPC identifier within the world.
        k:        Maximum number of snippets to return.

    Returns:
        List of at most *k* text snippets, newest last.
    """
    key = _buffer_key(world_id, npc_id)
    dq = _buffer.get(key)

    if not dq:
        return []

    items = list(dq)
    return items[-k:]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def retrieve(world_id: str, npc_id: str, query: str, k: int = 5) -> list[str]:
    """Return relevant memory snippets for (world_id, npc_id).

    Tries the Qdrant vector path first; falls back to the in-process buffer.
    Never raises — returns an empty list on any error.

    Args:
        world_id: Unique world identifier.
        npc_id:   NPC identifier within the world.
        query:    Query text used for semantic search (ignored in buffer mode).
        k:        Maximum number of snippets to return.

    Returns:
        List of at most *k* relevant text snippets.
    """
    cfg = get_settings()

    if cfg.nim_api_key and cfg.qdrant_url:
        try:
            return qdrant_retrieve(cfg, world_id, npc_id, query, k)
        except Exception:
            pass

    try:
        return _buffer_retrieve(world_id, npc_id, k)
    except Exception:
        return []


def write(world_id: str, npc_id: str, kind: str, text: str) -> None:
    """Append a conversation turn to memory for (world_id, npc_id).

    Tries the Qdrant vector path first; falls back to the in-process buffer.
    Never raises — silently swallows any error.

    Args:
        world_id: Unique world identifier.
        npc_id:   NPC identifier within the world.
        kind:     Source label — ``"player"`` or ``"npc"``.
        text:     The text snippet to store.
    """
    cfg = get_settings()

    if cfg.nim_api_key and cfg.qdrant_url:
        try:
            qdrant_write(cfg, world_id, npc_id, kind, text)
            return
        except Exception:
            pass

    try:
        _buffer_write(world_id, npc_id, kind, text)
    except Exception:
        pass
