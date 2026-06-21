# Task 5 Report: Biome Scatter + World Assembly

## Status: DONE

## Commit
`c816c4d` — feat: scatter.py + worldgen v2 — biome terrain + deterministic placements

## Verify Output
```
biome: forest
placements: 41
spawn: x=1.7677168430659087 z=0.6824168707017674
terrain: size=80 hilliness=0.5 water_level=-0.5 seed=42
deterministic OK
```

## Stable Tests
13 passed, 0 failed (tests/test_art.py, tests/test_health.py, tests/test_config.py)

## Files Created/Modified
- CREATED: `app/gen/scatter.py` (154 lines) — BIOME_TERRAIN dict, scatter_placements(), build_terrain_spec()
- MODIFIED: `app/agent/worldgen.py` (174 lines) — full v2 biome assembly replacing tile-based approach

## Refactor Fix (180-line limit)
Fix: extracted _build_npcs/_build_entities to scatter.py. Line counts: worldgen.py=108 scatter.py=178.

## Key Implementation Notes
- scatter.py: 7 biome profiles with per-kind counts, collider flags, scale ranges; water-level filtering via height_at()
- worldgen.py: removed all layout/tile imports; kept stable_seed + _stable_seed alias; _find_open_pos uses 20-attempt jitter loop; NPCs/entities placed near spawn with rng offsets
- build_assets() called with spec.palette.grass (str) matching the updated signature
