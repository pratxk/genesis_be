"""Per-NPC conversation memory with graceful in-process fallback.

Architecture:
- Primary path: Qdrant vector store (when QDRANT_URL + NIM_API_KEY configured).
- Fallback path: module-level ``_buffer`` dict, keyed by (world_id, npc_id).

Both paths share the same public API: :func:`retrieve` and :func:`write`.
Neither function ever raises; errors are silently swallowed so gameplay
continues even when the backend is unavailable.
"""
from __future__ import annotations

from collections import deque
from typing import Deque

from app.core.config import get_settings  # noqa: F401 — imported for monkeypatching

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
    try:
        return _qdrant_retrieve(world_id, npc_id, query, k)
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
    try:
        _qdrant_write(world_id, npc_id, kind, text)
        return
    except Exception:
        pass

    try:
        _buffer_write(world_id, npc_id, kind, text)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Qdrant path — guarded by try/except; raises if not configured
# ---------------------------------------------------------------------------

def _qdrant_retrieve(
    world_id: str, npc_id: str, query: str, k: int
) -> list[str]:
    """Retrieve snippets via Qdrant dense vector search.

    Raises if Qdrant or the embedding model is not configured, triggering the
    fallback in :func:`retrieve`.

    Args:
        world_id: Unique world identifier.
        npc_id:   NPC identifier within the world.
        query:    Text to embed and search with.
        k:        Maximum number of results to return.

    Returns:
        List of matching text snippets from Qdrant.

    Raises:
        Exception: When Qdrant or NIM is not available/configured.
    """
    cfg = get_settings()
    if not cfg.nim_api_key or not cfg.qdrant_url:
        raise RuntimeError("Qdrant/NIM not configured")

    # Lazy import to avoid hard dependency when Qdrant is absent
    from qdrant_client import QdrantClient
    from openai import OpenAI

    embed_client = OpenAI(api_key=cfg.nim_api_key, base_url=cfg.nim_base_url)
    resp = embed_client.embeddings.create(model=cfg.embed_model, input=[query])
    vector = resp.data[0].embedding

    qd = QdrantClient(url=cfg.qdrant_url, api_key=cfg.qdrant_api_key or None)
    hits = qd.search(
        collection_name=cfg.qdrant_npc_collection,
        query_vector=vector,
        limit=k,
        query_filter={
            "must": [
                {"key": "world_id", "match": {"value": world_id}},
                {"key": "npc_id", "match": {"value": npc_id}},
            ]
        },
    )
    return [h.payload["text"] for h in hits if h.payload]


def _qdrant_write(
    world_id: str, npc_id: str, kind: str, text: str
) -> None:
    """Write a snippet to Qdrant with per-NPC payload metadata.

    Raises if Qdrant or the embedding model is not configured, triggering the
    fallback in :func:`write`.

    Args:
        world_id: Unique world identifier.
        npc_id:   NPC identifier within the world.
        kind:     Source label — ``"player"`` or ``"npc"``.
        text:     The text snippet to embed and store.

    Raises:
        Exception: When Qdrant or NIM is not available/configured.
    """
    cfg = get_settings()
    if not cfg.nim_api_key or not cfg.qdrant_url:
        raise RuntimeError("Qdrant/NIM not configured")

    import uuid as _uuid

    from qdrant_client import QdrantClient
    from qdrant_client.models import PointStruct
    from openai import OpenAI

    embed_client = OpenAI(api_key=cfg.nim_api_key, base_url=cfg.nim_base_url)
    resp = embed_client.embeddings.create(model=cfg.embed_model, input=[text])
    vector = resp.data[0].embedding

    qd = QdrantClient(url=cfg.qdrant_url, api_key=cfg.qdrant_api_key or None)
    point = PointStruct(
        id=str(_uuid.uuid4()),
        vector=vector,
        payload={"world_id": world_id, "npc_id": npc_id, "kind": kind, "text": text},
    )
    qd.upsert(collection_name=cfg.qdrant_npc_collection, points=[point])
