"""Rooms+corridors tilemap orchestration.

Generates a complete tilemap (2D list of 0/1 ints) together with a
guaranteed-reachable spawn and objective position.
"""
from __future__ import annotations

import random

from app.gen.layout.carve import Room, carve_h_corridor, carve_room, carve_v_corridor


def generate_tilemap(
    width: int,
    height: int,
    rng: random.Random,
) -> tuple[list[list[int]], tuple[int, int], tuple[int, int]]:
    """Generate a tilemap using the rooms+corridors algorithm.

    Args:
        width:  Grid width in tiles.
        height: Grid height in tiles.
        rng:    Seeded :class:`random.Random` instance for determinism.

    Returns:
        A 3-tuple of:
        - *tiles*: 2D list indexed [y][x], 0=floor, 1=wall.
        - *spawn*: (x, y) on a floor tile (first room center).
        - *objective*: (x, y) on a floor tile connected to spawn.
    """
    # Begin with all walls
    tiles: list[list[int]] = [[1] * width for _ in range(height)]

    max_rooms = max(6, (width * height) // 60)
    min_room_size = 3
    max_room_size = max(min_room_size + 1, min(10, width // 4, height // 4))

    rooms: list[Room] = []
    rooms = _place_rooms(tiles, width, height, max_rooms, min_room_size, max_room_size, rng)

    # Fallback: if no rooms were placed, open the entire interior
    if not rooms:
        for fy in range(1, height - 1):
            for fx in range(1, width - 1):
                tiles[fy][fx] = 0
        rooms.append(Room(1, 1, width - 2, height - 2))

    spawn = rooms[0].center()
    objective = rooms[-1].center() if len(rooms) > 1 else rooms[0].center()

    # If spawn == objective (single room), pick the farthest floor tile
    if spawn == objective:
        objective = _farthest_floor_tile(tiles, width, height, spawn)

    return tiles, spawn, objective


def _place_rooms(
    tiles: list[list[int]],
    width: int,
    height: int,
    max_rooms: int,
    min_size: int,
    max_size: int,
    rng: random.Random,
) -> list[Room]:
    """Attempt to place up to *max_rooms* non-overlapping rooms and link them.

    Args:
        tiles:     2D grid to carve into (modified in place).
        width:     Grid width.
        height:    Grid height.
        max_rooms: Upper bound on rooms to place.
        min_size:  Minimum room side length.
        max_size:  Maximum room side length.
        rng:       Seeded RNG for determinism.

    Returns:
        List of successfully placed :class:`Room` objects.
    """
    rooms: list[Room] = []

    for _ in range(max_rooms * 5):  # over-attempt to reach max_rooms
        if len(rooms) >= max_rooms:
            break

        rw = rng.randint(min_size, max_size)
        rh = rng.randint(min_size, max_size)
        rx = rng.randint(1, width - rw - 2)
        ry = rng.randint(1, height - rh - 2)
        new_room = Room(rx, ry, rw, rh)

        # Reject rooms that overlap existing ones (with 1-cell padding)
        padded = Room(rx - 1, ry - 1, rw + 2, rh + 2)
        if any(padded.intersects(r) for r in rooms):
            continue

        carve_room(tiles, new_room)
        _connect_to_previous(tiles, rooms, new_room, rng)
        rooms.append(new_room)

    return rooms


def _connect_to_previous(
    tiles: list[list[int]],
    rooms: list[Room],
    new_room: Room,
    rng: random.Random,
) -> None:
    """Carve an L-shaped corridor from the last placed room to *new_room*.

    Args:
        tiles:    2D grid to carve corridors into.
        rooms:    Already-placed rooms (may be empty for the first room).
        new_room: Newly placed room to connect.
        rng:      Seeded RNG for corridor direction choice.
    """
    if not rooms:
        return

    prev_cx, prev_cy = rooms[-1].center()
    cx, cy = new_room.center()

    # Randomly choose horizontal-then-vertical or vertical-then-horizontal
    if rng.random() < 0.5:
        carve_h_corridor(tiles, prev_cx, cx, prev_cy)
        carve_v_corridor(tiles, prev_cy, cy, cx)
    else:
        carve_v_corridor(tiles, prev_cy, cy, prev_cx)
        carve_h_corridor(tiles, prev_cx, cx, cy)


def _farthest_floor_tile(
    tiles: list[list[int]],
    width: int,
    height: int,
    origin: tuple[int, int],
) -> tuple[int, int]:
    """Return the floor tile with maximum Manhattan distance from *origin*.

    Falls back to *origin* itself when no other floor tiles exist.

    Args:
        tiles:  2D grid indexed [y][x].
        width:  Grid width.
        height: Grid height.
        origin: (x, y) reference position to maximise distance from.

    Returns:
        (x, y) of the farthest floor tile, or *origin* if none found.
    """
    floors = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if tiles[y][x] == 0 and (x, y) != origin
    ]

    if not floors:
        return origin

    return max(floors, key=lambda p: abs(p[0] - origin[0]) + abs(p[1] - origin[1]))
