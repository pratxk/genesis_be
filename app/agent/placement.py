"""Actor placement helpers for world generation.

Provides stable-seed derivation, floor-tile selection, and a deterministic
corridor-carving safety net used to guarantee objective reachability.
"""
from __future__ import annotations

import hashlib
import random


def stable_seed(theme: str) -> int:
    """Derive a deterministic integer seed from *theme* via SHA-256.

    The same theme string always produces the same seed, enabling
    reproducible world generation without an explicit seed argument.

    Args:
        theme: Human-readable world theme string.

    Returns:
        A non-negative 32-bit integer seed.
    """
    return int.from_bytes(hashlib.sha256(theme.encode()).digest()[:4], "big")


def pick_floor_tiles(
    tiles: list[list[int]],
    count: int,
    rng: random.Random,
    exclude: set[tuple[int, int]] | None = None,
) -> list[tuple[int, int]]:
    """Return up to *count* distinct floor-tile positions, shuffled.

    Args:
        tiles:   2D grid indexed [y][x] where 0=floor, 1=wall.
        count:   Maximum number of positions to return.
        rng:     Seeded :class:`random.Random` for deterministic shuffle.
        exclude: Optional set of (x, y) positions to skip.

    Returns:
        A list of at most *count* (x, y) floor-tile tuples.
    """
    h = len(tiles)
    w = len(tiles[0]) if h > 0 else 0
    excluded = set(exclude or [])

    floors = [
        (x, y)
        for y in range(h)
        for x in range(w)
        if tiles[y][x] == 0 and (x, y) not in excluded
    ]

    rng.shuffle(floors)
    return floors[:count]


def carve_corridor(
    tiles: list[list[int]],
    a: tuple[int, int],
    b: tuple[int, int],
) -> None:
    """Carve a deterministic L-shaped floor corridor between *a* and *b*.

    Used as a reachability safety net so a served world is never soft-locked.
    The result is byte-identical for a given (a, b) pair — no RNG involved.

    First carves horizontally from a to b's column at a's row, then vertically
    from a's row to b's row at b's column.

    Args:
        tiles: 2D grid indexed [y][x], modified in place.
        a:     Start position (x, y).
        b:     End position (x, y).
    """
    (ax, ay), (bx, by) = a, b

    for x in range(min(ax, bx), max(ax, bx) + 1):
        tiles[ay][x] = 0

    for y in range(min(ay, by), max(ay, by) + 1):
        tiles[y][bx] = 0
