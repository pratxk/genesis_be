"""Local filesystem + in-memory world store.

Worlds are persisted as JSON files under:
    {object_store_dir}/{world_id}/world.json

An in-memory LRU-style cache reduces redundant disk reads.
"""
from __future__ import annotations

import json
from pathlib import Path

from app.core.config import get_settings
from app.schemas.world import World

# Module-level in-memory cache — cleared in tests via world_store._cache.clear()
_cache: dict[str, World] = {}


def _world_path(world_id: str) -> Path:
    base = Path(get_settings().object_store_dir)
    return base / world_id / "world.json"


def save(world: World) -> None:
    """Persist a world to disk and update the cache."""
    path = _world_path(world.id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(world.model_dump_json(), encoding="utf-8")
    _cache[world.id] = world


def load(world_id: str) -> World | None:
    """Load a world from cache or disk. Returns None if not found."""
    if world_id in _cache:
        return _cache[world_id]
    path = _world_path(world_id)
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    world = World.model_validate(data)
    _cache[world_id] = world
    return world
