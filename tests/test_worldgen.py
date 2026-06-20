import random

from app.schemas.world import World, CreateWorldRequest


def test_world_schema_roundtrip():
    data = {
        "id": "w1", "theme": "t", "seed": 1, "title": "T", "mood": "m",
        "palette": {"floor": "#1", "wall": "#2", "accent": "#3", "player": "#4",
                    "objective": "#5", "npc": "#6", "entity": "#7"},
        "grid": {"width": 3, "height": 3}, "tiles": [[1,1,1],[1,0,1],[1,1,1]],
        "spawn": {"x": 1, "y": 1}, "objective": {"x": 1, "y": 1, "label": "g"},
        "entities": [], "npcs": [],
        "report": {"model": "fallback", "tokens": 0, "ms": 0, "reachable": True},
    }
    w = World.model_validate(data)
    assert w.grid.width == 3 and w.spawn.x == 1
    assert CreateWorldRequest(theme="t").seed is None


def test_director_fallback_no_key(monkeypatch):
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    spec = direct("polite robots on a derelict station", random.Random(1))
    assert spec.model == "fallback"
    assert spec.title and spec.mood and spec.objective_label
    assert spec.palette.floor.startswith("#")
    assert len(spec.npc_blueprints) >= 1


class _NoKeys:
    nim_api_key = ""
    openrouter_api_key = ""
    strong_model = "x"
    openrouter_llm_model = "y"
    nim_base_url = "z"


from app.agent.director import direct
from app.agent.worldgen import generate_world


def test_generate_world_is_valid_and_deterministic(monkeypatch):
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    a = generate_world("derelict station of polite robots", 1234)
    b = generate_world("derelict station of polite robots", 1234)
    assert a.tiles == b.tiles and a.spawn == b.spawn and a.npcs == b.npcs
    assert a.report.reachable is True
    # all actors stand on floor tiles
    for p in [a.spawn, a.objective, *a.npcs, *a.entities]:
        assert a.tiles[p.y][p.x] == 0


def test_seedless_is_stable_per_theme(monkeypatch):
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    a = generate_world("haunted candy forest", None)
    b = generate_world("haunted candy forest", None)
    assert a.seed == b.seed and a.tiles == b.tiles


def test_generate_world_always_reachable_across_seeds(monkeypatch):
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    for s in range(25):
        w = generate_world("tiny maze test", s)
        assert w.report.reachable is True
        assert w.tiles[w.objective.y][w.objective.x] == 0


def test_carve_corridor_connects_two_floor_cells():
    from app.agent.worldgen import _carve_corridor
    from app.gen.layout import is_reachable

    tiles = [[1, 1, 1, 1, 1] for _ in range(5)]
    tiles[1][1] = 0
    tiles[3][3] = 0
    assert not is_reachable(tiles, (1, 1), (3, 3))
    _carve_corridor(tiles, (1, 1), (3, 3))
    assert is_reachable(tiles, (1, 1), (3, 3))
