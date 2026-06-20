"""Tests for app.agent.worldgen — v2 biome world generation."""
import pytest
from app.agent.director import direct
from app.agent.worldgen import generate_world, _stable_seed


class _NoKeys:
    nim_api_key = ""
    openrouter_api_key = ""
    strong_model = "x"
    openrouter_llm_model = "y"
    nim_base_url = "z"


def test_world_schema_roundtrip():
    """World model should accept and validate a minimal v2 payload."""
    from app.schemas.world import World
    data = {
        "id": "w1", "theme": "t", "seed": 1, "title": "T", "mood": "m",
        "biome": "forest",
        "palette": {
            "grass": "#1", "terrain": "#2", "rock": "#3", "water": "#4",
            "sky": "#5", "accent": "#6", "player": "#7", "npc": "#8",
            "objective": "#9",
        },
        "terrain": {"size": 80, "hilliness": 0.4, "water_level": None, "seed": 1},
        "placements": [],
        "spawn": {"x": 0.0, "z": 0.0},
        "objective": {"x": 20.0, "z": -14.0, "label": "goal"},
        "entities": [], "npcs": [],
        "report": {"model": "fallback", "tokens": 0, "ms": 0, "reachable": True},
    }
    w = World.model_validate(data)
    assert w.biome == "forest"
    assert w.terrain.size == 80
    assert isinstance(w.spawn.x, float)


def test_director_fallback_no_key(monkeypatch):
    """Director fallback must produce biome + v2 palette keys without LLM."""
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    spec = direct("polite robots on a derelict station", __import__("random").Random(1))
    assert spec.model == "fallback"
    assert spec.biome in ["forest", "meadow", "town", "ruins", "islands", "caves", "desert"]
    assert spec.title and spec.mood and spec.objective_label
    assert hasattr(spec.palette, "grass")
    assert not hasattr(spec.palette, "floor")


def test_generate_world_v2_shape(monkeypatch):
    """Generated world must have biome, terrain, placements in v2 shape."""
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    w = generate_world("enchanted forest of ancient pines", 1234)
    assert w.biome in ["forest", "meadow", "town", "ruins", "islands", "caves", "desert"]
    assert w.terrain.size > 0
    assert w.terrain.hilliness >= 0
    assert len(w.placements) > 0
    # Coordinates are floats, not ints
    assert isinstance(w.spawn.x, float)
    assert isinstance(w.objective.x, float)
    # No tile fields
    assert not hasattr(w, "tiles")
    assert not hasattr(w, "grid")


def test_generate_world_is_deterministic(monkeypatch):
    """Same (theme, seed) must produce identical worlds."""
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    a = generate_world("derelict station of polite robots", 1234)
    b = generate_world("derelict station of polite robots", 1234)
    assert a.id == b.id
    assert a.biome == b.biome
    assert len(a.placements) == len(b.placements)
    assert a.spawn.x == b.spawn.x and a.spawn.z == b.spawn.z
    assert a.npcs == b.npcs


def test_seedless_is_stable_per_theme(monkeypatch):
    """World without explicit seed should derive same seed from theme each time."""
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    a = generate_world("haunted candy forest", None)
    b = generate_world("haunted candy forest", None)
    assert a.seed == b.seed and a.id == b.id


def test_placements_float_coords(monkeypatch):
    """All placements must have float x/z within terrain bounds."""
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    w = generate_world("tiny maze test", 7)
    half = w.terrain.size / 2
    for p in w.placements:
        assert isinstance(p.x, float)
        assert isinstance(p.z, float)
        assert -half <= p.x <= half
        assert -half <= p.z <= half


def test_fallback_path_works(monkeypatch):
    """Fallback (no API key) must produce a valid World across multiple seeds."""
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    for s in range(5):
        w = generate_world("tiny test", s)
        assert w.report.model == "fallback"
        assert len(w.placements) > 0
        assert w.terrain.size > 0
