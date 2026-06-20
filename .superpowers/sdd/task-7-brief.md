# Task 7: Tests — v2 Assertions + New test_terrain.py

## Context
Genesis backend. All v2 code is in place. Now update/replace tests to match v2 contract.
Must run GREEN: `uv run --with pytest --with httpx pytest -q`

## Files to create/modify

### CREATE: tests/test_terrain.py
New test file for the terrain height function.

```python
"""Tests for app.gen.terrain.height_at() — shared formula determinism."""
import pytest
from app.gen.terrain import height_at


def test_height_at_returns_float():
    """height_at should return a float for any valid inputs."""
    result = height_at(0.0, 0.0, 1234, 0.5)
    assert isinstance(result, float)


def test_height_at_zero_hilliness_is_zero():
    """With hilliness=0, amplitude=0 so height is always 0."""
    assert height_at(10.0, -5.0, 42, 0.0) == 0.0
    assert height_at(0.0, 0.0, 0, 0.0) == 0.0


def test_height_at_deterministic():
    """Same inputs must always produce the same output."""
    a = height_at(5.5, -3.2, 999, 0.4)
    b = height_at(5.5, -3.2, 999, 0.4)
    assert a == b


def test_height_at_varies_with_position():
    """Different positions must produce different heights (non-constant)."""
    h1 = height_at(0.0, 0.0, 42, 0.5)
    h2 = height_at(10.0, 10.0, 42, 0.5)
    h3 = height_at(-5.0, 7.3, 42, 0.5)
    # All three should not be identical
    assert not (h1 == h2 == h3)


def test_height_at_seed_affects_output():
    """Different seeds must produce different heights at the same position."""
    h1 = height_at(5.0, 5.0, 100, 0.5)
    h2 = height_at(5.0, 5.0, 200, 0.5)
    assert h1 != h2


def test_height_at_hilliness_scales_amplitude():
    """Higher hilliness should produce larger amplitude heights."""
    h_low = abs(height_at(3.0, 3.0, 42, 0.1))
    h_high = abs(height_at(3.0, 3.0, 42, 0.9))
    assert h_high > h_low


def test_height_at_exact_formula():
    """Verify the exact formula values match the contract."""
    from math import sin, cos
    x, z, seed, hilliness = 10.0, -5.0, 1234, 0.4
    amp = 4.0 * hilliness
    expected = (
        sin((x * 0.15) + seed * 0.001) * cos((z * 0.15) - seed * 0.0013) * amp
        + sin((x * 0.37) - seed * 0.002) * 0.4 * amp
    )
    assert height_at(x, z, seed, hilliness) == pytest.approx(expected)
```

### REPLACE: tests/test_worldgen.py
Replace ALL existing content with v2 assertions.

```python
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
```

### REPLACE: tests/test_worlds_api.py
Replace tile assertions with v2 assertions.

```python
"""Tests for the /worlds REST API — v2 biome shape."""
import pytest


class _NoKeys:
    nim_api_key = ""
    openrouter_api_key = ""
    strong_model = "x"
    openrouter_llm_model = "y"
    nim_base_url = "z"


def _make_world(monkeypatch):
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    from app.agent.worldgen import generate_world
    return generate_world("test theme for store", 42)


def test_store_roundtrip(monkeypatch, tmp_path):
    """World saved to store and reloaded should have same id."""
    from app.core.config import get_settings
    s = get_settings()
    object.__setattr__(s, "object_store_dir", str(tmp_path))
    from app.db import world_store
    world_store._cache.clear()
    w = _make_world(monkeypatch)
    world_store.save(w)
    loaded = world_store.load(w.id)
    assert loaded is not None
    assert loaded.id == w.id
    assert loaded.biome == w.biome


def test_store_load_missing(monkeypatch, tmp_path):
    """Loading a non-existent world id returns None."""
    from app.core.config import get_settings
    s = get_settings()
    object.__setattr__(s, "object_store_dir", str(tmp_path))
    from app.db import world_store
    world_store._cache.clear()
    assert world_store.load("definitely-not-a-real-id") is None


def test_post_world_then_get(monkeypatch, tmp_path):
    """POST /worlds creates a v2 world; GET retrieves it by id."""
    monkeypatch.delenv("NIM_API_KEY", raising=False)
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    from app.db import world_store
    from app.core.config import get_settings
    s = get_settings()
    object.__setattr__(s, "object_store_dir", str(tmp_path))
    world_store._cache.clear()
    from fastapi.testclient import TestClient
    from app.main import app
    c = TestClient(app)
    r = c.post("/worlds", json={"theme": "polite robots", "seed": 1234})
    assert r.status_code == 200
    w = r.json()
    # v2 shape checks
    assert "biome" in w
    assert "terrain" in w
    assert "placements" in w
    assert w["terrain"]["size"] > 0
    assert len(w["placements"]) > 0
    # No v1 tile fields
    assert "tiles" not in w
    assert "grid" not in w
    # Retrieve by id
    r2 = c.get(f"/worlds/{w['id']}/world.json")
    assert r2.status_code == 200 and r2.json()["id"] == w["id"]
    assert c.get("/worlds/nope/world.json").status_code == 404
```

### REPLACE: tests/test_layout.py
The layout module (carve.py, tilemap.py, reachability.py) still exists as dead code for now.
Replace layout tests with a simple import check that doesn't test tile assertions:

```python
"""Placeholder — tile layout removed in v2. Tests kept as import guards."""


def test_layout_module_importable():
    """gen.layout submodules should still import without error."""
    from app.gen.layout import generate_tilemap, is_reachable  # noqa: F401
    assert callable(generate_tilemap)
    assert callable(is_reachable)
```

## After all test changes, run:
```
cd /Users/kgen/Documents/GenAI/genesis_be && uv run --with pytest --with httpx pytest -q 2>&1
```

All tests must pass. If any fail, fix them (check imports, missing fields, etc.).

Commit: `git commit -m "test: v2 test suite — terrain determinism, biome shape, API assertions"`

## Report
Write to: `/Users/kgen/Documents/GenAI/genesis_be/.superpowers/sdd/task-7-report.md`
Include: status, commit hash, full test output (pass/fail count), any failures and fixes.
Return: status, commit hash, test count (X passed, Y failed).
