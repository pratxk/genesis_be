"""World assembler: combines layout generation with Director spec into a full World."""
from __future__ import annotations

import hashlib
import random
import time
import uuid

from app.agent.director import direct
from app.gen.layout import generate_tilemap, is_reachable
from app.schemas.world import Entity, GenReport, NPC, Objective, Pos, World

_UUID_NS = uuid.UUID("12345678-1234-5678-1234-567812345678")


def _stable_seed(theme: str) -> int:
    return int.from_bytes(hashlib.sha256(theme.encode()).digest()[:4], "big")


def _carve_corridor(tiles: list[list[int]], a: tuple[int, int], b: tuple[int, int]) -> None:
    """Carve a straight L-corridor of floor tiles between a and b (deterministic, no rng).

    Used as a reachability safety net so a served world is never soft-locked,
    while preserving byte-identical output for a given (theme, seed).
    """
    (ax, ay), (bx, by) = a, b
    for x in range(min(ax, bx), max(ax, bx) + 1):
        tiles[ay][x] = 0
    for y in range(min(ay, by), max(ay, by) + 1):
        tiles[y][bx] = 0


def _pick_floor_tiles(
    tiles: list[list[int]],
    count: int,
    rng: random.Random,
    exclude: set[tuple[int, int]] | None = None,
) -> list[tuple[int, int]]:
    """Pick 'count' distinct floor tiles, excluding positions in 'exclude'."""
    h = len(tiles)
    w = len(tiles[0]) if h > 0 else 0
    excluded = set(exclude or [])
    floors = [
        (x, y)
        for y in range(h)
        for x in range(w)
        if tiles[y][x] == 0 and (x, y) not in excluded
    ]
    rng.shuffle(floors)
    return floors[:count]


def generate_world(theme: str, seed: int | None) -> World:
    """Generate a complete, validated, deterministic World.

    Same (theme, seed) always produces byte-identical output.
    If seed is None, derives it deterministically from theme via SHA-256.
    """
    if seed is None:
        seed = _stable_seed(theme)

    rng = random.Random(seed)

    # Deterministic grid size within contract bounds
    width = rng.randint(20, 60)
    height = rng.randint(14, 36)
    tiles, spawn_xy, obj_xy = generate_tilemap(width, height, rng)

    t0 = time.monotonic()
    spec = direct(theme, rng)
    ms = int((time.monotonic() - t0) * 1000)

    # Build world id: stable uuid5 from theme+seed
    world_id = str(uuid.uuid5(_UUID_NS, f"{theme}:{seed}"))

    # Place NPCs and entities on floor tiles (exclude spawn and objective)
    excluded: set[tuple[int, int]] = {spawn_xy, obj_xy}
    n_actors = len(spec.npc_blueprints) + len(spec.entity_blueprints)
    actor_tiles = _pick_floor_tiles(tiles, n_actors, rng, exclude=excluded)

    npcs: list[NPC] = []
    for i, bp in enumerate(spec.npc_blueprints):
        if i < len(actor_tiles):
            x, y = actor_tiles[i]
        else:
            x, y = spawn_xy  # fallback (shouldn't happen on typical maps)
        npcs.append(NPC(
            id=f"n{i + 1}",
            name=bp["name"],
            role=bp["role"],
            x=x,
            y=y,
            persona=bp["persona"],
            greeting=bp["greeting"],
        ))

    entities: list[Entity] = []
    for j, bp in enumerate(spec.entity_blueprints):
        idx = len(spec.npc_blueprints) + j
        if idx < len(actor_tiles):
            x, y = actor_tiles[idx]
        else:
            x, y = spawn_xy
        entities.append(Entity(
            id=f"e{j + 1}",
            kind=bp.get("kind", "terminal"),
            x=x,
            y=y,
            label=bp.get("label", "Object"),
        ))

    reachable = is_reachable(tiles, spawn_xy, obj_xy)
    if not reachable:
        # Safety net: guarantee the contract ("reachable in any served world").
        _carve_corridor(tiles, spawn_xy, obj_xy)
        reachable = is_reachable(tiles, spawn_xy, obj_xy)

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
    )
