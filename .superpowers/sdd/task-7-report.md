# Task 7 Report: v2 Test Suite

## Status: COMPLETE

## Commit
`75818a5` — test: v2 test suite — terrain determinism, biome shape, API assertions

## Test Output
```
66 passed, 1 warning in 5.06s
```
(Warning: httpx deprecation notice from starlette testclient — cosmetic only, not a test failure)

## Files Changed

| File | Action | Notes |
|------|--------|-------|
| tests/test_terrain.py | CREATE | 7 new tests for height_at() formula |
| tests/test_worldgen.py | REPLACE | v2 biome/terrain/float-coord assertions |
| tests/test_worlds_api.py | REPLACE | v2 API shape checks, no tiles/grid |
| tests/test_layout.py | REPLACE | Simple import guard |
| tests/test_npc_runtime.py | FIX | Updated to v2 schemas (not in brief but blocked collection) |

## Fixes Applied

### test_npc_runtime.py (not in brief — blocked collection)
The file imported `Grid` from `app.schemas.world`, which no longer exists in v2.
Also used v1 Palette keys (floor/wall) and integer NPC x/y coords.
Updated to: v2 Palette (grass/terrain/rock/water/sky/accent/player/npc/objective),
TerrainSpec + Pos instead of Grid, float NPC coords (x/z not x/y).

## All Tests: 66 passed
