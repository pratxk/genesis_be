"""Procedural rooms+corridors layout generator.

Generates a tilemap using a rooms-and-corridors algorithm.
Tiles: 0 = floor, 1 = wall.
"""
from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass


@dataclass
class Room:
    x: int
    y: int
    w: int
    h: int

    def center(self) -> tuple[int, int]:
        return (self.x + self.w // 2, self.y + self.h // 2)

    def intersects(self, other: Room) -> bool:
        return (
            self.x <= other.x + other.w
            and self.x + self.w >= other.x
            and self.y <= other.y + other.h
            and self.y + self.h >= other.y
        )


def _carve_room(tiles: list[list[int]], room: Room) -> None:
    for ry in range(room.y, room.y + room.h):
        for rx in range(room.x, room.x + room.w):
            tiles[ry][rx] = 0


def _carve_h_corridor(tiles: list[list[int]], x1: int, x2: int, y: int) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        tiles[y][x] = 0


def _carve_v_corridor(tiles: list[list[int]], y1: int, y2: int, x: int) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        tiles[y][x] = 0


def generate_tilemap(
    width: int,
    height: int,
    rng: random.Random,
) -> tuple[list[list[int]], tuple[int, int], tuple[int, int]]:
    """Generate a tilemap using rooms+corridors algorithm.

    Returns:
        tiles: 2D list of ints (0=floor, 1=wall), indexed [y][x]
        spawn: (x, y) tuple on a floor tile
        objective: (x, y) tuple on a floor tile, connected to spawn
    """
    # Start with all walls
    tiles: list[list[int]] = [[1] * width for _ in range(height)]

    max_rooms = max(6, (width * height) // 60)
    min_room_size = 3
    max_room_size = min(10, width // 4, height // 4)
    max_room_size = max(min_room_size + 1, max_room_size)

    rooms: list[Room] = []

    for _ in range(max_rooms * 5):  # Attempt many placements
        if len(rooms) >= max_rooms:
            break
        rw = rng.randint(min_room_size, max_room_size)
        rh = rng.randint(min_room_size, max_room_size)
        rx = rng.randint(1, width - rw - 2)
        ry = rng.randint(1, height - rh - 2)
        new_room = Room(rx, ry, rw, rh)

        # Check for overlaps (with 1-cell padding)
        padded = Room(rx - 1, ry - 1, rw + 2, rh + 2)
        if any(padded.intersects(r) for r in rooms):
            continue

        _carve_room(tiles, new_room)

        if rooms:
            prev_cx, prev_cy = rooms[-1].center()
            cx, cy = new_room.center()
            # Randomly choose H-then-V or V-then-H
            if rng.random() < 0.5:
                _carve_h_corridor(tiles, prev_cx, cx, prev_cy)
                _carve_v_corridor(tiles, prev_cy, cy, cx)
            else:
                _carve_v_corridor(tiles, prev_cy, cy, prev_cx)
                _carve_h_corridor(tiles, prev_cx, cx, cy)

        rooms.append(new_room)

    # Fallback: if no rooms generated, carve a minimal open area
    if not rooms:
        # Carve the entire interior
        for ry in range(1, height - 1):
            for rx in range(1, width - 1):
                tiles[ry][rx] = 0
        rooms.append(Room(1, 1, width - 2, height - 2))

    # Spawn in first room center, objective in last room center
    spawn = rooms[0].center()
    objective = rooms[-1].center() if len(rooms) > 1 else rooms[0].center()

    # If objective == spawn (only one room), pick a floor tile far from spawn
    if spawn == objective:
        floors = [
            (x, y)
            for y in range(height)
            for x in range(width)
            if tiles[y][x] == 0 and (x, y) != spawn
        ]
        if floors:
            # Pick the floor tile with maximum Manhattan distance from spawn
            objective = max(floors, key=lambda p: abs(p[0] - spawn[0]) + abs(p[1] - spawn[1]))

    return tiles, spawn, objective


def is_reachable(
    tiles: list[list[int]],
    start: tuple[int, int],
    end: tuple[int, int],
) -> bool:
    """BFS 4-directional reachability check over floor tiles (value 0).

    Returns True if 'end' is reachable from 'start' traversing only floor tiles.
    """
    if start == end:
        return True

    height = len(tiles)
    width = len(tiles[0]) if height > 0 else 0

    sx, sy = start
    ex, ey = end

    # Validate positions are floor tiles
    if tiles[sy][sx] != 0 or tiles[ey][ex] != 0:
        return False

    visited: set[tuple[int, int]] = {start}
    queue: deque[tuple[int, int]] = deque([start])

    while queue:
        cx, cy = queue.popleft()
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in visited:
                if tiles[ny][nx] == 0:
                    if (nx, ny) == end:
                        return True
                    visited.add((nx, ny))
                    queue.append((nx, ny))

    return False
