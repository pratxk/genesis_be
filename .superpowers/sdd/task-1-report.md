# Task 1 Report

**Status**: DONE  
**Commit**: 399cec0  
**Import check**: `from app.schemas.world import World, Palette, TerrainSpec, Placement` → OK

## Changes made to `app/schemas/world.py`

- **Palette**: replaced `floor, wall, entity` with `grass, terrain, rock, water, sky` (9 keys total)
- **TerrainSpec**: new model with `size: int, hilliness: float, water_level: float | None, seed: int`
- **Placement**: new model with `id, kind, x, z, scale, rot_y, collide`
- **Pos**: changed `x: int, y: int` → `x: float, z: float`
- **Objective**: changed `x: int, y: int` → `x: float, z: float` (kept `label`)
- **Entity**: stripped to `x: float, z: float` only (removed `id, kind, label`)
- **NPC**: stripped to `x: float, z: float` only (removed `id, name, role, persona, greeting`)
- **World**: added `biome: str`, `terrain: TerrainSpec`, `placements: list[Placement]`; removed `grid: Grid` and `tiles: list[list[int]]`
- **Grid**: removed entirely
- **Assets, GenReport, CreateWorldRequest**: unchanged

## Test run
5 failures, 1 pass in `tests/test_worldgen.py` — failures are expected (tests use v1 fixture data, worldgen.py not yet updated).
