# Task 5: app/gen/scatter.py + app/agent/worldgen.py — Biome Scatter + World Assembly

## Context
Genesis backend. This is the core world generation task. Replace tile-based layout with
biome-appropriate scatter (continuous coordinates) and update the world assembler to produce
v2 World JSON. This is the most complex task.

## Files to create/modify
- CREATE: `/Users/kgen/Documents/GenAI/genesis_be/app/gen/scatter.py`
- MODIFY: `/Users/kgen/Documents/GenAI/genesis_be/app/agent/worldgen.py`

## Dependencies (all already committed by earlier tasks)
- `app/schemas/world.py` — has `World`, `TerrainSpec`, `Placement`, `Pos`, `Objective`, `NPC`, `Entity` (float x/z)
- `app/gen/terrain.py` — has `height_at(x, z, seed, hilliness) -> float`
- `app/gen/biome_palettes.py` — has `get_palette(biome)`, `BIOMES`
- `app/agent/director/spec.py` — `DirectorSpec` now has `biome: str`

## Part A: app/gen/scatter.py

Create a scatter module with deterministic biome-appropriate placements.

### Biome scatter configs
For each biome, define a profile: which kinds go in, how many, and what params.

```
VALID PLACEMENT KINDS (from contract):
pine, tree, bush, rock, log, house, cottage, ruin_pillar, fence, lamp, stall, landmark, flower
```

Biome → placement kinds and counts:
- **forest**: many pine (10-20) + tree (5-10) + rock (3-6) + bush (5-8) + 1 landmark
- **meadow**: sparse tree (3-6) + flower (8-15) + rock (2-4)
- **town**: house (4-8) + cottage (3-5) + lamp (6-10) + stall (2-4) + fence (8-15)
- **ruins**: ruin_pillar (6-12) + rock (5-10) + tree (3-5)
- **islands**: tree (6-12) + rock (3-6) (water handles island look)
- **caves**: rock (10-20) + log (3-5)
- **desert**: rock (4-8) (sparse)

### TerrainSpec per biome
```python
BIOME_TERRAIN: dict[str, dict] = {
    "forest":  {"size": 80, "hilliness": 0.5, "water_level": -0.5},
    "meadow":  {"size": 80, "hilliness": 0.25, "water_level": None},
    "town":    {"size": 80, "hilliness": 0.15, "water_level": None},
    "ruins":   {"size": 80, "hilliness": 0.35, "water_level": None},
    "islands": {"size": 80, "hilliness": 0.6,  "water_level": 0.0},
    "caves":   {"size": 70, "hilliness": 0.2,  "water_level": -1.0},
    "desert":  {"size": 90, "hilliness": 0.1,  "water_level": None},
}
```

### Core scatter function
```python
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
    
    Places objects at continuous (x, z) coords within [-terrain_size/2, terrain_size/2].
    Skips positions below water level. Returns list of placement dicts.
    
    Args:
        biome: Biome name (forest/meadow/town/ruins/islands/caves/desert).
        seed: World seed for terrain height lookup.
        rng: Seeded random for position generation.
        terrain_size: World extent in world units.
        hilliness: Terrain hilliness parameter.
        water_level: Y level of water plane, or None for no water.
    
    Returns:
        List of placement dicts with keys: id, kind, x, z, scale, rot_y, collide.
    """
```

Key constraints:
- All x,z within `[-terrain_size/2 + 5, terrain_size/2 - 5]` (5-unit inset from edge)
- Skip position if `water_level is not None and height_at(x,z,seed,hilliness) < water_level`
- `collide=True` for: pine, tree, rock, house, cottage, ruin_pillar, fence, landmark
- `collide=False` for: bush, flower, log, lamp, stall
- `scale` = `rng.uniform(0.8, 1.4)` for most; `rng.uniform(1.5, 2.5)` for landmark/house/cottage
- `rot_y` = `rng.uniform(0, 6.2832)` (random rotation 0..2π)
- IDs: `"p{i}"` where i is 1-indexed

Also expose:
```python
def build_terrain_spec(biome: str, seed: int) -> dict:
    """Return TerrainSpec kwargs dict for the given biome.
    
    Args:
        biome: Biome name.
        seed: World seed used as the terrain noise seed.
    Returns:
        Dict with keys: size, hilliness, water_level, seed.
    """
```

File must be <= 180 lines. Split helpers as needed.

## Part B: app/agent/worldgen.py

Replace the tile-based assembler with a v2 biome assembler.

### Key changes:
1. Remove imports: `generate_tilemap`, `is_reachable` from `gen.layout`
2. Remove imports: `carve_corridor`, `pick_floor_tiles` from `agent.placement`  
3. Keep: `stable_seed` (still needed for seedless worlds)
4. Add imports: `scatter_placements`, `build_terrain_spec` from `app.gen.scatter`
5. Add import: `height_at` from `app.gen.terrain`
6. Add imports: `TerrainSpec`, `Placement` from `app.schemas.world`

### New generate_world():
```python
def generate_world(theme: str, seed: int | None) -> World:
    """Generate a complete v2 World with biome terrain and placements.
    
    Same (theme, seed) always produces byte-identical output.
    
    Args:
        theme: Human-readable world theme.
        seed: Optional seed; derived from theme via SHA-256 if None.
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
    
    # Generate placements
    placement_dicts = scatter_placements(
        biome, seed, rng,
        terrain_size=terrain.size,
        hilliness=terrain.hilliness,
        water_level=terrain.water_level,
    )
    placements = [Placement(**p) for p in placement_dicts]
    
    # Place spawn near origin on open ground
    spawn_x, spawn_z = _find_open_pos(0.0, 0.0, seed, terrain, placements, rng, max_r=5.0)
    
    # Place objective at distance from spawn
    obj_angle = rng.uniform(0, 6.2832)
    obj_dist = terrain.size * 0.3
    ox = spawn_x + math.cos(obj_angle) * obj_dist
    oz = spawn_z + math.sin(obj_angle) * obj_dist
    # Clamp to terrain bounds
    half = terrain.size / 2 - 5
    ox = max(-half, min(half, ox))
    oz = max(-half, min(half, oz))
    
    # Place NPCs/entities near spawn
    npcs = _build_npcs(spec.npc_blueprints, rng, seed, terrain, spawn_x, spawn_z)
    entities = _build_entities(spec.entity_blueprints, rng, seed, terrain, spawn_x, spawn_z)
    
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
```

### Helper: _find_open_pos
```python
def _find_open_pos(
    cx: float, cz: float, seed: int, terrain: TerrainSpec,
    placements: list[Placement], rng: random.Random, *, max_r: float = 5.0
) -> tuple[float, float]:
    """Find a position near (cx, cz) not blocked by a collider placement.
    
    Tries up to 20 random jitter positions within max_r; returns closest valid one.
    Position is always above water level (if set).
    
    Args:
        cx, cz: Center position to search near.
        seed: Terrain seed for height_at.
        terrain: TerrainSpec with size/hilliness/water_level.
        placements: Existing placements to avoid (colliders, radius 2).
        rng: Seeded random for jitter.
        max_r: Max search radius.
    Returns:
        (x, z) float tuple.
    """
```

### Helper: _build_npcs / _build_entities
Place each NPC/entity near spawn using small random offsets (deterministic via rng).
Return `list[NPC]` / `list[Entity]` with float x/z coords.

### Keep backward compat
Keep `_stable_seed = stable_seed` at module level for any test that imports it directly.
Keep `_carve_corridor` and `_pick_floor_tiles` as None or removed — tests/test_worldgen.py
will be rewritten in Task 7. For now, just ensure the module is importable.

## Constraints
- worldgen.py <= 180 lines; split helpers to scatter.py if needed
- scatter.py <= 180 lines
- PEP 8, docstrings on all functions
- No network calls — deterministic pure-python
- `import math` needed for cos/sin in worldgen.py

## Verify:
```
cd /Users/kgen/Documents/GenAI/genesis_be && uv run python -c "
import os; os.environ.pop('NIM_API_KEY', None)
from app.agent.worldgen import generate_world
w = generate_world('enchanted forest', 42)
print('biome:', w.biome)
print('placements:', len(w.placements))
print('spawn:', w.spawn)
print('terrain:', w.terrain)
assert w.biome in ['forest','meadow','town','ruins','islands','caves','desert']
assert len(w.placements) > 0
assert isinstance(w.spawn.x, float)
w2 = generate_world('enchanted forest', 42)
assert w.id == w2.id and len(w.placements) == len(w2.placements)
print('deterministic OK')
"
```

Commit: `git commit -m "feat: scatter.py + worldgen v2 — biome terrain + deterministic placements"`

## Report
Write to: `/Users/kgen/Documents/GenAI/genesis_be/.superpowers/sdd/task-5-report.md`
Return: status, commit hash, verify output.
