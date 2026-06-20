"""Qdrant vector backend for per-NPC memory.

This is the primary memory path used by :mod:`app.rag.memory` when both
``QDRANT_URL`` and ``NIM_API_KEY`` are configured (the caller decides this and
passes the loaded settings in). Each function may raise when the backend is
unreachable, signalling :mod:`app.rag.memory` to fall back to its in-process
buffer.

Embeddings are produced via the NIM-compatible OpenAI client; points are stored
in one collection and filtered per ``(world_id, npc_id)``.
"""
from __future__ import annotations

import uuid


def _embed(cfg, text: str) -> list[float]:
    """Embed *text* via the NIM-compatible embeddings endpoint.

    Args:
        cfg:  Loaded application settings (provides keys + model + base URL).
        text: The text to embed.

    Returns:
        The dense embedding vector.
    """
    from openai import OpenAI

    client = OpenAI(api_key=cfg.nim_api_key, base_url=cfg.nim_base_url)
    resp = client.embeddings.create(model=cfg.embed_model, input=[text])

    return resp.data[0].embedding


def qdrant_retrieve(cfg, world_id: str, npc_id: str, query: str, k: int) -> list[str]:
    """Retrieve snippets via Qdrant dense vector search, filtered per NPC.

    Args:
        cfg:      Loaded application settings.
        world_id: Unique world identifier.
        npc_id:   NPC identifier within the world.
        query:    Text to embed and search with.
        k:        Maximum number of results to return.

    Returns:
        List of matching text snippets from Qdrant.

    Raises:
        Exception: When Qdrant or NIM is unreachable/misconfigured.
    """
    vector = _embed(cfg, query)

    from qdrant_client import QdrantClient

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


def qdrant_write(cfg, world_id: str, npc_id: str, kind: str, text: str) -> None:
    """Embed and upsert one memory snippet with per-NPC payload metadata.

    Args:
        cfg:      Loaded application settings.
        world_id: Unique world identifier.
        npc_id:   NPC identifier within the world.
        kind:     Source label — ``"player"`` or ``"npc"``.
        text:     The text snippet to embed and store.

    Raises:
        Exception: When Qdrant or NIM is unreachable/misconfigured.
    """
    vector = _embed(cfg, text)

    from qdrant_client import QdrantClient
    from qdrant_client.models import PointStruct

    qd = QdrantClient(url=cfg.qdrant_url, api_key=cfg.qdrant_api_key or None)
    point = PointStruct(
        id=str(uuid.uuid4()),
        vector=vector,
        payload={"world_id": world_id, "npc_id": npc_id, "kind": kind, "text": text},
    )
    qd.upsert(collection_name=cfg.qdrant_npc_collection, points=[point])
