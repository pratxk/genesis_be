import random
from app.gen.layout import generate_tilemap, is_reachable


def test_layout_dimensions_and_reachable():
    rng = random.Random(42)
    tiles, spawn, obj = generate_tilemap(40, 24, rng)
    assert len(tiles) == 24 and all(len(row) == 40 for row in tiles)
    assert tiles[spawn[1]][spawn[0]] == 0 and tiles[obj[1]][obj[0]] == 0
    assert is_reachable(tiles, spawn, obj)


def test_layout_is_deterministic():
    a = generate_tilemap(40, 24, random.Random(7))
    b = generate_tilemap(40, 24, random.Random(7))
    assert a == b


def test_is_reachable_blocked():
    tiles = [[0, 1, 0], [1, 1, 1], [0, 1, 0]]
    assert not is_reachable(tiles, (0, 0), (2, 2))
