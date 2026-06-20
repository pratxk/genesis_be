"""Biome-aware scatter placement and terrain spec builder for Genesis v2.

Provides deterministic procedural placement of scene objects at continuous
(x, z) coordinates, one scatter profile per biome.
"""
from __future__ import annotations

import math
import random

from app.gen.terrain import height_at
from app.schemas.world import Entity, NPC, TerrainSpec, Placement

BIOME_TERRAIN: dict[str, dict] = {
    "forest":  {"size": 80, "hilliness": 0.5,  "water_level": -0.5},
    "meadow":  {"size": 80, "hilliness": 0.25, "water_level": None},
    "town":    {"size": 80, "hilliness": 0.15, "water_level": None},
    "ruins":   {"size": 80, "hilliness": 0.35, "water_level": None},
    "islands": {"size": 80, "hilliness": 0.6,  "water_level": 0.0},
    "caves":   {"size": 70, "hilliness": 0.2,  "water_level": -1.0},
    "desert":  {"size": 90, "hilliness": 0.1,  "water_level": None},
}

_COLLIDERS: frozenset[str] = frozenset(
    {"pine", "tree", "rock", "house", "cottage", "ruin_pillar", "fence", "landmark"}
)
_LARGE_KINDS: frozenset[str] = frozenset({"landmark", "house", "cottage"})

_BIOME_PROFILES: dict[str, list[tuple[str, int, int]]] = {
    "forest":  [
        ("pine", 10, 20), ("tree", 5, 10), ("rock", 3, 6),
        ("bush", 5, 8), ("landmark", 1, 1),
    ],
    "meadow":  [("tree", 3, 6), ("flower", 8, 15), ("rock", 2, 4)],
    "town":    [
        ("house", 4, 8), ("cottage", 3, 5), ("lamp", 6, 10),
        ("stall", 2, 4), ("fence", 8, 15),
    ],
    "ruins":   [("ruin_pillar", 6, 12), ("rock", 5, 10), ("tree", 3, 5)],
    "islands": [("tree", 6, 12), ("rock", 3, 6)],
    "caves":   [("rock", 10, 20), ("log", 3, 5)],
    "desert":  [("rock", 4, 8)],
}


def build_terrain_spec(biome: str, seed: int) -> dict:
    """Return TerrainSpec kwargs dict for the given biome (defaults to forest)."""
    params = BIOME_TERRAIN.get(biome, BIOME_TERRAIN["forest"])
    return {**params, "seed": seed}


def scatter_placements(
    biome: str,
    seed: int,
    rng: random.Random,
    *,
    terrain_size: int,
    hilliness: float,
    water_level: float | None,
) -> list[dict]:
    """Generate deterministic biome-appropriate placements at continuous (x, z) coords.

    Skips positions whose terrain height is below water_level (when set).
    Returns list of dicts with keys: id, kind, x, z, scale, rot_y, collide.
    """
    profile = _BIOME_PROFILES.get(biome, _BIOME_PROFILES["forest"])
    half = terrain_size / 2 - 5  # inset boundary
    placements: list[dict] = []
    idx = 1

    for kind, lo, hi in profile:
        count = rng.randint(lo, hi)
        collide = kind in _COLLIDERS
        placed = 0
        attempts = 0
        max_attempts = count * 10  # avoid infinite loop

        while placed < count and attempts < max_attempts:
            attempts += 1
            x = rng.uniform(-half, half)
            z = rng.uniform(-half, half)

            # Skip submerged positions
            if water_level is not None:
                h = height_at(x, z, seed, hilliness)
                if h < water_level:
                    continue

            scale = (
                rng.uniform(1.5, 2.5) if kind in _LARGE_KINDS
                else rng.uniform(0.8, 1.4)
            )
            rot_y = rng.uniform(0, 6.2832)

            placements.append({"id": f"p{idx}", "kind": kind, "x": x, "z": z,
                               "scale": scale, "rot_y": rot_y, "collide": collide})
            idx += 1
            placed += 1

    return placements


def find_open_pos(
    cx: float,
    cz: float,
    seed: int,
    terrain: TerrainSpec,
    placements: list[Placement],
    rng: random.Random,
    *,
    max_r: float = 5.0,
) -> tuple[float, float]:
    """Find a position near (cx, cz) not blocked by a collider placement.

    Tries up to 20 random jitter positions within max_r; returns the first
    valid one, or (cx, cz) if none found. Position is always above water level.
    """
    colliders = [(p.x, p.z) for p in placements if p.collide]

    for _ in range(20):
        angle = rng.uniform(0, 6.2832)
        r = rng.uniform(0, max_r)
        x = cx + math.cos(angle) * r
        z = cz + math.sin(angle) * r

        if terrain.water_level is not None:
            h = height_at(x, z, seed, terrain.hilliness)
            if h < terrain.water_level:
                continue

        if any(math.hypot(x - px, z - pz) < 2.0 for px, pz in colliders):
            continue

        return x, z

    return cx, cz


def build_npcs(
    blueprints: list[dict],
    rng: random.Random,
    seed: int,
    terrain: TerrainSpec,
    spawn_x: float,
    spawn_z: float,
) -> list[NPC]:
    """Instantiate NPC models from blueprints, placed near spawn.

    Returns list of NPC instances with float x/z coords near (spawn_x, spawn_z).
    """
    npcs: list[NPC] = []
    for i, bp in enumerate(blueprints):
        ox, oz = rng.uniform(-8, 8), rng.uniform(-8, 8)
        npcs.append(NPC(id=f"n{i + 1}", name=bp["name"], role=bp["role"],
                        x=spawn_x + ox, z=spawn_z + oz,
                        persona=bp["persona"], greeting=bp["greeting"]))
    return npcs


def build_entities(
    blueprints: list[dict],
    rng: random.Random,
    seed: int,
    terrain: TerrainSpec,
    spawn_x: float,
    spawn_z: float,
) -> list[Entity]:
    """Instantiate Entity models from blueprints, placed near spawn.

    Returns list of Entity instances with float x/z coords near (spawn_x, spawn_z).
    """
    entities: list[Entity] = []
    for j, bp in enumerate(blueprints):
        ox, oz = rng.uniform(-10, 10), rng.uniform(-10, 10)
        entities.append(Entity(id=f"e{j + 1}", kind=bp.get("kind", "terminal"),
                               x=spawn_x + ox, z=spawn_z + oz,
                               label=bp.get("label", "Object")))
    return entities
