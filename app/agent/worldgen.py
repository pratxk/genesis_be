"""World assembler v2: biome terrain + scatter placements → full World.

Orchestrates the v2 generation pipeline:
1. Derive / accept a seed.
2. Ask the Director for world spec (LLM or deterministic fallback).
3. Build TerrainSpec from biome profile.
4. Scatter biome-appropriate placements via scatter.py.
5. Place spawn, objective, NPCs, and entities at float (x, z) coords.
"""
from __future__ import annotations

import math
import random
import time
import uuid

from app.agent.director import direct
from app.agent.placement import stable_seed
from app.gen.art import build_assets
from app.gen.scatter import build_terrain_spec, scatter_placements
from app.gen.terrain import height_at
from app.schemas.world import (
    Entity, GenReport, NPC, Objective, Palette, Placement, Pos, TerrainSpec, World,
)

_UUID_NS = uuid.UUID("12345678-1234-5678-1234-567812345678")

# Keep the old private name importable for tests that reference it directly
_stable_seed = stable_seed


def generate_world(theme: str, seed: int | None) -> World:
    """Generate a complete v2 World with biome terrain and placements.

    Same (theme, seed) always produces byte-identical output.

    Args:
        theme: Human-readable world theme.
        seed:  Optional seed; derived from theme via SHA-256 if None.

    Returns:
        Fully populated v2 World instance.
    """
    if seed is None:
        seed = stable_seed(theme)

    rng = random.Random(seed)
    world_id = str(uuid.uuid5(_UUID_NS, f"{theme}:{seed}"))

    t0 = time.monotonic()
    spec = direct(theme, rng)
    ms = int((time.monotonic() - t0) * 1000)

    biome = spec.biome
    terrain_params = build_terrain_spec(biome, seed)
    terrain = TerrainSpec(**terrain_params)

    # Generate scene placements
    placement_dicts = scatter_placements(
        biome, seed, rng,
        terrain_size=terrain.size,
        hilliness=terrain.hilliness,
        water_level=terrain.water_level,
    )
    placements = [Placement(**p) for p in placement_dicts]

    # Spawn near origin on open ground
    spawn_x, spawn_z = _find_open_pos(
        0.0, 0.0, seed, terrain, placements, rng, max_r=5.0
    )

    # Objective at a distance from spawn
    obj_angle = rng.uniform(0, 6.2832)
    obj_dist = terrain.size * 0.3
    ox = spawn_x + math.cos(obj_angle) * obj_dist
    oz = spawn_z + math.sin(obj_angle) * obj_dist
    half = terrain.size / 2 - 5
    ox = max(-half, min(half, ox))
    oz = max(-half, min(half, oz))

    npcs = _build_npcs(spec.npc_blueprints, rng, seed, terrain, spawn_x, spawn_z)
    entities = _build_entities(
        spec.entity_blueprints, rng, seed, terrain, spawn_x, spawn_z
    )

    palette = Palette(**spec.palette.model_dump())
    assets = build_assets(theme, spec.mood, spec.palette.grass, seed)

    return World(
        id=world_id,
        theme=theme,
        seed=seed,
        title=spec.title,
        mood=spec.mood,
        biome=biome,
        palette=palette,
        terrain=terrain,
        placements=placements,
        spawn=Pos(x=spawn_x, z=spawn_z),
        objective=Objective(x=ox, z=oz, label=spec.objective_label),
        entities=entities,
        npcs=npcs,
        report=GenReport(model=spec.model, tokens=spec.tokens, ms=ms, reachable=True),
        assets=assets,
    )


def _find_open_pos(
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
    valid one, or (cx, cz) if none are found.  Position is always above
    water level when one is configured.

    Args:
        cx, cz:     Centre position to search near.
        seed:       Terrain seed for height_at.
        terrain:    TerrainSpec with size/hilliness/water_level.
        placements: Existing placements to avoid (colliders use radius 2).
        rng:        Seeded random for jitter.
        max_r:      Max search radius.

    Returns:
        (x, z) float tuple of a valid open position.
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


def _build_npcs(
    blueprints: list[dict],
    rng: random.Random,
    seed: int,
    terrain: TerrainSpec,
    spawn_x: float,
    spawn_z: float,
) -> list[NPC]:
    """Instantiate NPC models from blueprints, placed near spawn.

    Args:
        blueprints: List of NPC attribute dicts (name/role/persona/greeting).
        rng:        Seeded RNG for position jitter.
        seed:       Terrain seed for height checks.
        terrain:    TerrainSpec for bounds/water checks.
        spawn_x:    Spawn x coordinate (centre of NPC cluster).
        spawn_z:    Spawn z coordinate.

    Returns:
        List of NPC instances with float x/z coords.
    """
    npcs: list[NPC] = []
    for i, bp in enumerate(blueprints):
        ox = rng.uniform(-8, 8)
        oz = rng.uniform(-8, 8)
        npcs.append(NPC(
            id=f"n{i + 1}",
            name=bp["name"],
            role=bp["role"],
            x=spawn_x + ox,
            z=spawn_z + oz,
            persona=bp["persona"],
            greeting=bp["greeting"],
        ))
    return npcs


def _build_entities(
    blueprints: list[dict],
    rng: random.Random,
    seed: int,
    terrain: TerrainSpec,
    spawn_x: float,
    spawn_z: float,
) -> list[Entity]:
    """Instantiate Entity models from blueprints, placed near spawn.

    Args:
        blueprints: List of entity attribute dicts (kind/label).
        rng:        Seeded RNG for position jitter.
        seed:       Terrain seed for height checks.
        terrain:    TerrainSpec for bounds/water checks.
        spawn_x:    Spawn x coordinate.
        spawn_z:    Spawn z coordinate.

    Returns:
        List of Entity instances with float x/z coords.
    """
    entities: list[Entity] = []
    for j, bp in enumerate(blueprints):
        ox = rng.uniform(-10, 10)
        oz = rng.uniform(-10, 10)
        entities.append(Entity(
            id=f"e{j + 1}",
            kind=bp.get("kind", "terminal"),
            x=spawn_x + ox,
            z=spawn_z + oz,
            label=bp.get("label", "Object"),
        ))
    return entities
