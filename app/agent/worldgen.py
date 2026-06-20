"""World assembler: combines layout generation with Director spec into a full World.

Orchestrates the pipeline:
1. Derive / accept a seed.
2. Generate a procedural tilemap.
3. Ask the Director for world spec (LLM or fallback).
4. Place NPCs and entities on floor tiles.
5. Guarantee objective reachability via a corridor safety net.
"""
from __future__ import annotations

import random
import time
import uuid

from app.agent.director import direct
from app.agent.placement import carve_corridor, pick_floor_tiles, stable_seed
from app.gen.art import build_assets
from app.gen.layout import generate_tilemap, is_reachable
from app.schemas.world import Entity, GenReport, NPC, Objective, Pos, World

_UUID_NS = uuid.UUID("12345678-1234-5678-1234-567812345678")

# Keep the old private name importable for tests that reference it directly
_stable_seed = stable_seed
_pick_floor_tiles = pick_floor_tiles
_carve_corridor = carve_corridor


def generate_world(theme: str, seed: int | None) -> World:
    """Generate a complete, validated, deterministic World.

    Same (theme, seed) always produces byte-identical output.
    If *seed* is None, it is derived deterministically from *theme* via SHA-256.

    Args:
        theme: Human-readable world theme string.
        seed:  Optional integer seed; derived from theme when omitted.

    Returns:
        A fully populated :class:`~app.schemas.world.World` instance.
    """
    if seed is None:
        seed = stable_seed(theme)

    rng = random.Random(seed)

    # Deterministic grid size within contract bounds
    width = rng.randint(20, 60)
    height = rng.randint(14, 36)
    tiles, spawn_xy, obj_xy = generate_tilemap(width, height, rng)

    t0 = time.monotonic()
    spec = direct(theme, rng)
    ms = int((time.monotonic() - t0) * 1000)

    # Build a stable UUID from theme + seed
    world_id = str(uuid.uuid5(_UUID_NS, f"{theme}:{seed}"))

    # Place actors on floor tiles, excluding the spawn and objective
    excluded: set[tuple[int, int]] = {spawn_xy, obj_xy}
    n_actors = len(spec.npc_blueprints) + len(spec.entity_blueprints)
    actor_tiles = pick_floor_tiles(tiles, n_actors, rng, exclude=excluded)

    npcs = _build_npcs(spec.npc_blueprints, actor_tiles, spawn_xy)
    entities = _build_entities(spec.entity_blueprints, actor_tiles, spawn_xy, len(spec.npc_blueprints))

    reachable = is_reachable(tiles, spawn_xy, obj_xy)
    if not reachable:
        # Safety net: guarantee the contract ("reachable in any served world").
        carve_corridor(tiles, spawn_xy, obj_xy)
        reachable = is_reachable(tiles, spawn_xy, obj_xy)

    # Build deterministic art assets — palette floor colour used as hint
    palette_hint = spec.palette.floor
    assets = build_assets(theme, spec.mood, palette_hint, seed)

    return World(
        id=world_id,
        theme=theme,
        seed=seed,
        title=spec.title,
        mood=spec.mood,
        palette=spec.palette,
        grid={"width": width, "height": height},
        tiles=tiles,
        spawn=Pos(x=spawn_xy[0], y=spawn_xy[1]),
        objective=Objective(x=obj_xy[0], y=obj_xy[1], label=spec.objective_label),
        entities=entities,
        npcs=npcs,
        report=GenReport(model=spec.model, tokens=spec.tokens, ms=ms, reachable=reachable),
        assets=assets,
    )


def _build_npcs(
    blueprints: list[dict],
    actor_tiles: list[tuple[int, int]],
    fallback_pos: tuple[int, int],
) -> list[NPC]:
    """Instantiate NPC models from *blueprints*, placing each on an actor tile.

    Args:
        blueprints:   List of NPC attribute dicts (name/role/persona/greeting).
        actor_tiles:  Pre-shuffled list of available floor-tile positions.
        fallback_pos: (x, y) used when actor_tiles runs out (shouldn't happen).

    Returns:
        List of :class:`~app.schemas.world.NPC` instances.
    """
    npcs: list[NPC] = []

    for i, bp in enumerate(blueprints):
        x, y = actor_tiles[i] if i < len(actor_tiles) else fallback_pos
        npcs.append(NPC(
            id=f"n{i + 1}",
            name=bp["name"],
            role=bp["role"],
            x=x,
            y=y,
            persona=bp["persona"],
            greeting=bp["greeting"],
        ))

    return npcs


def _build_entities(
    blueprints: list[dict],
    actor_tiles: list[tuple[int, int]],
    fallback_pos: tuple[int, int],
    npc_count: int,
) -> list[Entity]:
    """Instantiate Entity models from *blueprints*, placed after NPC tiles.

    Args:
        blueprints:   List of entity attribute dicts (kind/label).
        actor_tiles:  Pre-shuffled list of available floor-tile positions.
        fallback_pos: (x, y) used when actor_tiles runs out.
        npc_count:    Number of NPCs already placed (offsets the tile index).

    Returns:
        List of :class:`~app.schemas.world.Entity` instances.
    """
    entities: list[Entity] = []

    for j, bp in enumerate(blueprints):
        idx = npc_count + j
        x, y = actor_tiles[idx] if idx < len(actor_tiles) else fallback_pos
        entities.append(Entity(
            id=f"e{j + 1}",
            kind=bp.get("kind", "terminal"),
            x=x,
            y=y,
            label=bp.get("label", "Object"),
        ))

    return entities
