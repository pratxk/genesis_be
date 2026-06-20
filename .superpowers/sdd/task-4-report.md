# Task 4 Report: Director v2 — Biome Selection + Updated LLM/Fallback/Spec

## Status
DONE

## Commit Hash
2845688

## Verify Output
```
biome: forest
model: meta/llama-3.3-70b-instruct
palette keys: ['grass', 'terrain', 'rock', 'water', 'sky', 'accent', 'player', 'npc', 'objective']
OK
```

## Changes Made

### app/agent/director/spec.py
- Added `biome: str` field to `DirectorSpec` dataclass (positional, between `mood` and `palette`)
- Updated docstring to document the new field

### app/agent/director/palettes.py
- Removed `PALETTE_THEMES` list (old keys: floor/wall/entity — obsolete)
- Updated module docstring to note that palettes are now in `app.gen.biome_palettes`
- Retained `ADJECTIVES`, `MOODS`, `NPC_NAMES`, `NPC_ROLES`, `NOUNS` unchanged
- File is now 46 lines (well under 80-line limit)

### app/agent/director/fallback.py
- Replaced `PALETTE_THEMES` import with `from app.gen.biome_palettes import BIOMES, get_palette`
- Removed `PALETTE_THEMES` from palettes imports
- `build_fallback` now picks biome via `rng.randint(0, len(BIOMES) - 1)` for determinism
- `Palette` constructed from `get_palette(biome)` (new 9-key schema)
- `DirectorSpec` instantiation now includes `biome=biome`

### app/agent/director/llm.py
- Updated `_PROMPT_TEMPLATE` to request `biome` field and new palette keys (grass/terrain/rock/water/sky/accent/player/npc/objective)
- Old keys (floor/wall/entity) removed from prompt
- `call_llm` parses `data.get("biome", "forest")` with "forest" fallback
- `DirectorSpec` instantiation now includes `biome=biome`
