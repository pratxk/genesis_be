# Task 3: Create app/gen/biome_palettes.py — Biome Palette Presets

## Context
Genesis backend. We need a module that maps each biome name to a palette dict with exactly 9 keys.
This replaces the old `PALETTE_THEMES` list in `app/agent/director/palettes.py` with biome-aware presets.

## File to create
`/Users/kgen/Documents/GenAI/genesis_be/app/gen/biome_palettes.py`

## What to implement

A dict `BIOME_PALETTES: dict[str, dict[str, str]]` mapping each biome to a palette.
Also a helper function `get_palette(biome: str) -> dict[str, str]`.

### Biomes (exactly 7):
`forest`, `meadow`, `town`, `ruins`, `islands`, `caves`, `desert`

### Palette keys (exactly 9, matching v2 Palette schema):
`grass`, `terrain`, `rock`, `water`, `sky`, `accent`, `player`, `npc`, `objective`

### Design guidelines per biome (use these as inspiration for hex colors):
- **forest**: dark green grass, brown terrain, grey rock, blue water, light blue sky, golden accent
- **meadow**: bright green grass, tan terrain, light grey rock, blue water, cyan sky, yellow accent  
- **town**: olive-green grass, stone-grey terrain, darker rock, river-blue water, hazy sky, warm accent
- **ruins**: dead-grass brown, crumbled stone terrain, grey rock, murky water, overcast sky, amber accent
- **islands**: vivid green grass, sandy terrain, coral-tinted rock, tropical blue water, bright sky, teal accent
- **caves**: mossy dark green, obsidian terrain, slate rock, underground water (dark blue), deep sky (dark), purple accent
- **desert**: sandy yellow-brown grass, red-sand terrain, orange rock, oasis water (turquoise), hot sky (pale yellow), red accent

### Fixed values (same across all biomes — these are actor colors):
- `player`: `"#ffd166"` (golden yellow)
- `npc`: `"#f78fb3"` (pink)
- `objective`: `"#4ade80"` (green)

### Module structure:
```python
"""Biome-keyed colour palette presets for Genesis v2 worlds.

Each biome maps to a 9-key palette dict compatible with app.schemas.world.Palette.
Fixed actor colours (player/npc/objective) are the same across all biomes.
"""
from __future__ import annotations

_ACTOR_COLORS = {
    "player": "#ffd166",
    "npc": "#f78fb3",
    "objective": "#4ade80",
}

BIOME_PALETTES: dict[str, dict[str, str]] = {
    "forest": { ... },
    "meadow": { ... },
    "town": { ... },
    "ruins": { ... },
    "islands": { ... },
    "caves": { ... },
    "desert": { ... },
}

BIOMES: list[str] = list(BIOME_PALETTES.keys())


def get_palette(biome: str) -> dict[str, str]:
    """Return palette dict for *biome*, defaulting to forest if unknown.
    
    Args:
        biome: Biome name string.
    Returns:
        9-key palette dict with grass/terrain/rock/water/sky/accent/player/npc/objective.
    """
    return BIOME_PALETTES.get(biome, BIOME_PALETTES["forest"])
```

## Constraints
- All 7 biomes present
- Each palette dict has exactly 9 keys: grass, terrain, rock, water, sky, accent, player, npc, objective
- All hex values are valid CSS hex strings (#rrggbb or #rgb)
- player/npc/objective are the same in all biomes
- File <= 100 lines
- PEP 8, module docstring

## Verify:
```
cd /Users/kgen/Documents/GenAI/genesis_be && uv run python -c "
from app.gen.biome_palettes import BIOME_PALETTES, get_palette, BIOMES
print('biomes:', BIOMES)
p = get_palette('forest')
assert set(p.keys()) == {'grass','terrain','rock','water','sky','accent','player','npc','objective'}
assert get_palette('unknown')['player'] == '#ffd166'
print('OK')
"
```

Commit: `git commit -m "feat: biome_palettes — 7 biomes with 9-key palette presets"`

## Report
Write to: `/Users/kgen/Documents/GenAI/genesis_be/.superpowers/sdd/task-3-report.md`
Return: status, commit hash, verify output.
