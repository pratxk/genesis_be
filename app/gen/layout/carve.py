"""Low-level tile-carving helpers for the rooms+corridors generator.

All functions write floor tiles (value 0) directly into the given *tiles*
2D list — no return value (side-effect only).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Room:
    """Axis-aligned rectangular room defined by its top-left corner and size."""

    x: int
    y: int
    w: int
    h: int

    def center(self) -> tuple[int, int]:
        """Return the integer center (x, y) of this room."""
        return (self.x + self.w // 2, self.y + self.h // 2)

    def intersects(self, other: "Room") -> bool:
        """Return True if this room overlaps *other* (axis-aligned test).

        Args:
            other: The room to test intersection against.
        """
        return (
            self.x <= other.x + other.w
            and self.x + self.w >= other.x
            and self.y <= other.y + other.h
            and self.y + self.h >= other.y
        )


def carve_room(tiles: list[list[int]], room: Room) -> None:
    """Carve all cells of *room* to floor (0) in *tiles*.

    Args:
        tiles: 2D grid indexed [y][x], modified in place.
        room:  The Room whose interior cells become floor.
    """
    for ry in range(room.y, room.y + room.h):
        for rx in range(room.x, room.x + room.w):
            tiles[ry][rx] = 0


def carve_h_corridor(tiles: list[list[int]], x1: int, x2: int, y: int) -> None:
    """Carve a horizontal floor corridor from x1 to x2 at row *y*.

    Args:
        tiles: 2D grid indexed [y][x], modified in place.
        x1:    Start column (inclusive); order with x2 does not matter.
        x2:    End column (inclusive).
        y:     The row to carve.
    """
    for x in range(min(x1, x2), max(x1, x2) + 1):
        tiles[y][x] = 0


def carve_v_corridor(tiles: list[list[int]], y1: int, y2: int, x: int) -> None:
    """Carve a vertical floor corridor from y1 to y2 at column *x*.

    Args:
        tiles: 2D grid indexed [y][x], modified in place.
        y1:    Start row (inclusive); order with y2 does not matter.
        y2:    End row (inclusive).
        x:     The column to carve.
    """
    for y in range(min(y1, y2), max(y1, y2) + 1):
        tiles[y][x] = 0
