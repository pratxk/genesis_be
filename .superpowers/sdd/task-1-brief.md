# Task 1: Update app/schemas/world.py — v2 Pydantic Models

## Context
This is the Genesis backend (Python FastAPI + MCP). We are reworking the tile-maze world model
into a biome world with terrain and placements in continuous coordinates.

## File to modify
`/Users/kgen/Documents/GenAI/genesis_be/app/schemas/world.py`

## What to implement (exactly per contract)

Replace the v1 tile-maze models with v2 biome world models. The NEW file must have:

### New/changed models
1. **Palette** — change keys: `grass, terrain, rock, water, sky, accent, player, npc, objective` (9 keys).
   Remove old keys: `floor, wall, entity`.
2. **TerrainSpec** — new model: `size: int, hilliness: float, water_level: float | None, seed: int`
3. **Placement** — new model: `id: str, kind: str, x: float, z: float, scale: float, rot_y: float, collide: bool`
4. **Pos** — change to `x: float, z: float` (float, drop `y`)
5. **Objective** — change to `x: float, z: float, label: str` (float, drop tile `y`)
6. **Entity** — change to `x: float, z: float` (float, drop tile `y`)
7. **NPC** — change to `x: float, z: float` (float, drop tile `y`)
8. **World** — add fields: `biome: str`, `terrain: TerrainSpec`, `placements: list[Placement]`;
   keep `spawn: Pos`, `objective: Objective`, `npcs: list[NPC]`, `entities: list[Entity]`;
   DROP: `grid: Grid`, `tiles: list[list[int]]` (remove these fields entirely from World)
9. **Grid** class — REMOVE entirely (no longer needed)
10. **Assets, GenReport, CreateWorldRequest** — keep unchanged

### Exact palette keys (from contract):
```python
class Palette(BaseModel):
    grass: str
    terrain: str
    rock: str
    water: str
    sky: str
    accent: str
    player: str
    npc: str
    objective: str
```

### Exact TerrainSpec:
```python
class TerrainSpec(BaseModel):
    size: int
    hilliness: float
    water_level: float | None
    seed: int
```

### Exact Placement:
```python
class Placement(BaseModel):
    id: str
    kind: str
    x: float
    z: float
    scale: float
    rot_y: float
    collide: bool
```

### World additions:
```python
biome: str
terrain: TerrainSpec
placements: list[Placement] = Field(default_factory=list)
```

## Constraints
- Keep docstrings on every model and field
- PEP 8
- File must be <= 180 lines
- MUST NOT import from layout or gen modules (schemas is a pure data layer)
- Keep `Assets | None = None` optional on World
- Keep GenReport, CreateWorldRequest, Assets unchanged (only palette key change)

## After implementing
Run: `cd /Users/kgen/Documents/GenAI/genesis_be && uv run --with pytest --with httpx pytest -q tests/test_worldgen.py 2>&1 | head -40`
(Tests will fail because worldgen.py still uses old schema — that is expected at this stage.
The schema file itself must be syntactically valid and importable: `uv run python -c "from app.schemas.world import World, Palette, TerrainSpec, Placement; print('OK')"`)

Commit with: `git commit -m "feat: v2 World schema — biome, TerrainSpec, Placement, float coords"`

## Report
Write report to: `/Users/kgen/Documents/GenAI/genesis_be/.superpowers/sdd/task-1-report.md`
Include: status (DONE/BLOCKED/NEEDS_CONTEXT), commit hash, import check result.
Return only: status line, commit hash, one-line test summary.
