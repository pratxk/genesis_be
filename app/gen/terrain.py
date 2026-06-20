"""Terrain height function shared between Python backend and TypeScript frontend.

This module implements the deterministic terrain height calculation that must
produce identical results across both backends. The formula is AUTHORITATIVE
and must not be altered.
"""

from math import sin, cos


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
    amp = 4.0 * hilliness
    h = sin((x * 0.15) + seed * 0.001) * cos((z * 0.15) - seed * 0.0013) * amp
    h += sin((x * 0.37) - seed * 0.002) * 0.4 * amp
    return h
