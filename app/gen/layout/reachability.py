"""4-directional BFS reachability check over floor tiles.

Tiles with value 0 are walkable floor; value 1 is wall.
"""
from __future__ import annotations

from collections import deque


FLOOR = 0
WALL = 1


def is_reachable(
    tiles: list[list[int]],
    start: tuple[int, int],
    end: tuple[int, int],
) -> bool:
    """Return True if *end* is BFS-reachable from *start* over floor tiles.

    Args:
        tiles: 2D grid indexed [y][x] where 0=floor, 1=wall.
        start: (x, y) source position (must be a floor tile).
        end:   (x, y) target position (must be a floor tile).

    Returns:
        True when a 4-directional path of floor tiles connects start to end.
    """
    if start == end:
        return True

    height = len(tiles)
    width = len(tiles[0]) if height > 0 else 0

    sx, sy = start
    ex, ey = end

    # Both endpoints must be floor tiles
    if tiles[sy][sx] != FLOOR or tiles[ey][ex] != FLOOR:
        return False

    visited: set[tuple[int, int]] = {start}
    queue: deque[tuple[int, int]] = deque([start])

    while queue:
        cx, cy = queue.popleft()

        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = cx + dx, cy + dy

            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in visited:
                if tiles[ny][nx] == FLOOR:
                    if (nx, ny) == end:
                        return True
                    visited.add((nx, ny))
                    queue.append((nx, ny))

    return False
