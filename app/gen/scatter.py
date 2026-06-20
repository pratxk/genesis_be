"""Biome-aware scatter placement and terrain spec builder for Genesis v2.

Provides deterministic procedural placement of scene objects at continuous
(x, z) coordinates, one scatter profile per biome.
"""
from __future__ import annotations

import random

from app.gen.terrain import height_at

# ---------------------------------------------------------------------------
# Biome terrain parameters
# ---------------------------------------------------------------------------

BIOME_TERRAIN: dict[str, dict] = {
    "forest":  {"size": 80, "hilliness": 0.5,  "water_level": -0.5},
    "meadow":  {"size": 80, "hilliness": 0.25, "water_level": None},
    "town":    {"size": 80, "hilliness": 0.15, "water_level": None},
    "ruins":   {"size": 80, "hilliness": 0.35, "water_level": None},
    "islands": {"size": 80, "hilliness": 0.6,  "water_level": 0.0},
    "caves":   {"size": 70, "hilliness": 0.2,  "water_level": -1.0},
    "desert":  {"size": 90, "hilliness": 0.1,  "water_level": None},
}

# ---------------------------------------------------------------------------
# Collider set and scale ranges
# ---------------------------------------------------------------------------

_COLLIDERS: frozenset[str] = frozenset(
    {"pine", "tree", "rock", "house", "cottage", "ruin_pillar", "fence", "landmark"}
)
_LARGE_KINDS: frozenset[str] = frozenset({"landmark", "house", "cottage"})

# ---------------------------------------------------------------------------
# Biome scatter profiles: list of (kind, min_count, max_count)
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def build_terrain_spec(biome: str, seed: int) -> dict:
    """Return TerrainSpec kwargs dict for the given biome.

    Args:
        biome: Biome name (must be a key in BIOME_TERRAIN; defaults to forest).
        seed:  World seed used as the terrain noise seed.

    Returns:
        Dict with keys: size, hilliness, water_level, seed.
    """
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
    """Generate deterministic biome-appropriate placements.

    Places objects at continuous (x, z) coords within
    [-terrain_size/2 + 5, terrain_size/2 - 5].  Skips positions whose
    terrain height is below *water_level* (when set).

    Args:
        biome:        Biome name (forest/meadow/town/ruins/islands/caves/desert).
        seed:         World seed for terrain height lookup.
        rng:          Seeded random for position generation.
        terrain_size: World extent in world units.
        hilliness:    Terrain hilliness parameter.
        water_level:  Y level of water plane, or None for no water.

    Returns:
        List of placement dicts with keys: id, kind, x, z, scale, rot_y, collide.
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

            placements.append({
                "id": f"p{idx}",
                "kind": kind,
                "x": x,
                "z": z,
                "scale": scale,
                "rot_y": rot_y,
                "collide": collide,
            })
            idx += 1
            placed += 1

    return placements
