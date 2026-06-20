# Task 2: Create app/gen/terrain.py — Shared height_at() Function

## Context
This is the Genesis backend (Python FastAPI). We are implementing the shared terrain height
function that must match EXACTLY between the Python backend and a TypeScript frontend.

## File to create
`/Users/kgen/Documents/GenAI/genesis_be/app/gen/terrain.py`

## What to implement

Create a new module with the `height_at()` function. The formula is AUTHORITATIVE and must be
implemented EXACTLY as specified (no deviations):

```python
def height_at(x: float, z: float, seed: int, hilliness: float) -> float:
    """Compute terrain height at (x, z) using a deterministic sin-sum noise.

    This formula is shared between the Python backend and the TypeScript frontend
    and MUST produce identical results. Do not alter the constants.

    Formula (authoritative):
        amp = 4.0 * hilliness
        h  = sin((x*0.15) + seed*0.001) * cos((z*0.15) - seed*0.0013) * amp
        h += sin((x*0.37) - seed*0.002) * 0.4 * amp
        return h

    Args:
        x:         World x coordinate (continuous float, origin-centered).
        z:         World z coordinate (continuous float, origin-centered).
        seed:      Integer seed matching the world/terrain seed.
        hilliness: Float 0..1 driving amplitude (0=flat, 1=very hilly).

    Returns:
        Y height (float) at position (x, z). Character walks at this height
        plus their capsule offset. Spawn/objective/placement y = height_at(x,z).
    """
    from math import sin, cos
    amp = 4.0 * hilliness
    h = sin((x * 0.15) + seed * 0.001) * cos((z * 0.15) - seed * 0.0013) * amp
    h += sin((x * 0.37) - seed * 0.002) * 0.4 * amp
    return h
```

## Constraints
- Use `from math import sin, cos` (standard library only, no numpy)
- The constants (0.15, 0.001, 0.0013, 0.37, 0.002, 4.0, 0.4) are EXACT — do not change them
- Module docstring explaining the shared contract
- File <= 60 lines
- PEP 8

## Verify by running
`cd /Users/kgen/Documents/GenAI/genesis_be && uv run python -c "from app.gen.terrain import height_at; print(height_at(0,0,1234,0.4)); print(height_at(10.5,-3.2,42,0.7))"`

Expected: two float values printed without error.

Also verify determinism:
`uv run python -c "from app.gen.terrain import height_at; assert height_at(5.0,3.0,42,0.5) == height_at(5.0,3.0,42,0.5); print('deterministic OK')"`

Commit: `git commit -m "feat: terrain height_at() — exact shared formula for BE+FE"`

## Report
Write to: `/Users/kgen/Documents/GenAI/genesis_be/.superpowers/sdd/task-2-report.md`
Return: status, commit hash, output of the two verify commands.
