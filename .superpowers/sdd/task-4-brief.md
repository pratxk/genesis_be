# Task 4: Director v2 — Biome Selection + Updated LLM/Fallback/Spec

## Context
Genesis backend. The Director must now produce a `biome` field in addition to the existing
palette, title, mood, etc. The `Palette` schema changed keys (see Task 1 outcomes below).
We need to update:
- `app/agent/director/spec.py` — add `biome: str` to `DirectorSpec`
- `app/agent/director/palettes.py` — update word pools; replace `PALETTE_THEMES` list with biome-aware fallback
- `app/agent/director/fallback.py` — pick biome from theme hash + RNG; use biome palette
- `app/agent/director/llm.py` — ask LLM for biome; parse new palette keys from LLM response

## Dependencies from Task 1 (already committed)
- `app/schemas/world.py` now has `Palette` with keys: `grass, terrain, rock, water, sky, accent, player, npc, objective`
- Old keys `floor, wall, entity` are GONE from Palette

## Dependencies from Tasks 2+3 (already committed)
- `app/gen/biome_palettes.py` exists with `BIOME_PALETTES`, `get_palette(biome)`, `BIOMES`

## What to change

### 1. app/agent/director/spec.py
Add `biome: str = "forest"` field to `DirectorSpec`:
```python
@dataclass
class DirectorSpec:
    title: str
    mood: str
    biome: str
    palette: Palette
    objective_label: str
    npc_blueprints: list[dict] = field(default_factory=list)
    entity_blueprints: list[dict] = field(default_factory=list)
    model: str = "fallback"
    tokens: int = 0
```

### 2. app/agent/director/palettes.py
- Keep `ADJECTIVES`, `MOODS`, `NPC_NAMES`, `NPC_ROLES`, `NOUNS` unchanged
- REMOVE `PALETTE_THEMES` list (no longer needed — biome_palettes replaces it)
- Keep file <= 80 lines

### 3. app/agent/director/fallback.py
Pick biome deterministically from theme string hash + rng:
```python
from app.gen.biome_palettes import BIOMES, get_palette

def build_fallback(theme: str, rng: random.Random) -> DirectorSpec:
    # Pick biome: use theme hash for initial bias, rng for variation
    biome_idx = (hash(theme) & 0xFFFFFF) % len(BIOMES)
    # Let rng pick from the same index to keep determinism
    biome = BIOMES[rng.randint(0, len(BIOMES) - 1)]
    palette_dict = get_palette(biome)
    palette = Palette(**palette_dict)
    ...
    return DirectorSpec(
        title=title,
        mood=mood,
        biome=biome,
        palette=palette,
        objective_label=...,
        ...
    )
```

### 4. app/agent/director/llm.py
Update prompt to ask for biome and new palette keys:
```
_PROMPT_TEMPLATE = (
    'Generate a JSON world spec for theme: "{theme}". '
    'Return ONLY JSON with keys: title (str), mood (str, 2-3 adjectives), '
    'biome (one of: forest/meadow/town/ruins/islands/caves/desert), '
    'palette (obj with grass/terrain/rock/water/sky/accent/player/npc/objective as hex colors), '
    'objective_label (str), npc_blueprints (array of 2-3 objs with name/role/persona/greeting), '
    'entity_blueprints (array of 1-2 objs with kind/label).'
)
```
Parse `data["biome"]` and pass it to `DirectorSpec`. Fallback to `"forest"` if missing.

### 5. app/agent/director/__init__.py
No changes needed — `direct()` already calls `build_fallback()` and `call_llm()`.

## Constraints
- All files <= 180 lines
- PEP 8, docstrings on all functions
- `build_fallback` must remain deterministic for same (theme, seed): same rng picks same biome
- `Palette` is imported from `app.schemas.world` (already updated in Task 1)
- `get_palette` comes from `app.gen.biome_palettes`

## Verify (no API key needed — exercises fallback):
```
cd /Users/kgen/Documents/GenAI/genesis_be && uv run python -c "
import random
from app.agent.director import direct
spec = direct('haunted forest', random.Random(42))
print('biome:', spec.biome)
print('model:', spec.model)
print('palette keys:', list(spec.palette.model_dump().keys()))
assert spec.biome in ['forest','meadow','town','ruins','islands','caves','desert']
assert hasattr(spec.palette, 'grass')
assert not hasattr(spec.palette, 'floor')
print('OK')
"
```

Commit: `git commit -m "feat: director v2 — biome selection, updated palette keys, LLM prompt"`

## Report
Write to: `/Users/kgen/Documents/GenAI/genesis_be/.superpowers/sdd/task-4-report.md`
Return: status, commit hash, verify output.
