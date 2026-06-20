"""Local filesystem + in-memory world store.

Worlds are persisted as JSON files under::

    {object_store_dir}/{world_id}/world.json

An in-memory dict reduces redundant disk reads within a single process.
Tests clear the cache via ``world_store._cache.clear()``.
"""
from __future__ import annotations

import json
from pathlib import Path

from app.core.config import get_settings
from app.schemas.world import World

# Module-level cache — cleared in tests via world_store._cache.clear()
_cache: dict[str, World] = {}


def _world_path(world_id: str) -> Path:
    """Return the expected filesystem path for *world_id*'s JSON file.

    Args:
        world_id: Unique world identifier string.

    Returns:
        Absolute :class:`~pathlib.Path` to ``world.json``.
    """
    base = Path(get_settings().object_store_dir)
    return base / world_id / "world.json"


def save(world: World) -> None:
    """Persist *world* to disk and update the in-memory cache.

    Args:
        world: The :class:`~app.schemas.world.World` instance to store.
    """
    path = _world_path(world.id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(world.model_dump_json(), encoding="utf-8")
    _cache[world.id] = world


def load(world_id: str) -> World | None:
    """Load a world from the in-memory cache or from disk.

    Args:
        world_id: Unique world identifier to look up.

    Returns:
        The :class:`~app.schemas.world.World` instance, or ``None`` if not found.
    """
    if world_id in _cache:
        return _cache[world_id]

    path = _world_path(world_id)
    if not path.exists():
        return None

    data = json.loads(path.read_text(encoding="utf-8"))
    world = World.model_validate(data)
    _cache[world_id] = world
    return world
