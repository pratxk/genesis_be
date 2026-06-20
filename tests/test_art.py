"""TDD tests for app/gen/art.py — Pollinations asset URL builder.

Tests are intentionally written BEFORE the implementation (RED phase).
"""
from __future__ import annotations

from urllib.parse import urlparse, parse_qs, unquote

import pytest

from app.gen.art import build_assets
from app.schemas.world import Assets


def test_build_assets_returns_assets_model():
    """build_assets returns an Assets instance with all 6 string fields populated."""
    a = build_assets("cyberpunk city", "eerie", "#1b2733,#2a3a4a", 42)
    assert isinstance(a, Assets)
    assert all(isinstance(getattr(a, f), str) for f in
               ("style", "floor", "wall", "player", "npc", "background"))


def test_all_image_urls_start_with_pollinations():
    """Every URL field must use the Pollinations CDN origin."""
    a = build_assets("fantasy ruins", "melancholy", "#aabbcc", 1)
    base = "https://image.pollinations.ai/prompt/"
    for field in ("floor", "wall", "player", "npc", "background"):
        url = getattr(a, field)
        assert url.startswith(base), f"{field!r} URL does not start with {base}: {url}"


def test_urls_are_percent_encoded():
    """Prompt text (spaces, commas) must be percent-encoded in the URL."""
    a = build_assets("haunted forest", "foreboding", "#001122", 7)
    for field in ("floor", "wall", "player", "npc", "background"):
        url = getattr(a, field)
        # raw spaces would appear as literal ' ', encoding uses %20 or +
        path = url.split("?")[0]
        assert " " not in path, f"{field!r} URL path contains unencoded space: {url}"


def test_determinism_same_theme_seed():
    """Identical (theme, seed) must produce byte-identical Assets."""
    a = build_assets("volcano temple", "intense", "#ff4400", 99)
    b = build_assets("volcano temple", "intense", "#ff4400", 99)
    assert a.model_dump() == b.model_dump()


def test_different_seeds_differ():
    """Different seeds should produce different URLs."""
    a = build_assets("forest", "calm", "#334455", 10)
    b = build_assets("forest", "calm", "#334455", 20)
    assert a.floor != b.floor


def test_floor_wall_tile_dimensions():
    """floor and wall tiles must request 64x64 images."""
    a = build_assets("dungeon", "dark", "#000000", 5)
    for field in ("floor", "wall"):
        url = getattr(a, field)
        qs = parse_qs(urlparse(url).query)
        assert qs.get("width") == ["64"], f"{field} width wrong: {url}"
        assert qs.get("height") == ["64"], f"{field} height wrong: {url}"


def test_background_dimensions():
    """background must request 512x512 images."""
    a = build_assets("ocean cave", "mysterious", "#223344", 3)
    qs = parse_qs(urlparse(a.background).query)
    assert qs.get("width") == ["512"]
    assert qs.get("height") == ["512"]


def test_seed_param_present_and_deterministic():
    """Each URL should carry a seed query param derived from the world seed."""
    a = build_assets("sky fortress", "grand", "#aabbcc", 77)
    b = build_assets("sky fortress", "grand", "#aabbcc", 77)
    for field in ("floor", "wall", "player", "npc", "background"):
        qs_a = parse_qs(urlparse(getattr(a, field)).query)
        qs_b = parse_qs(urlparse(getattr(b, field)).query)
        assert qs_a.get("seed") == qs_b.get("seed")


def test_nologo_param():
    """All URLs must include nologo=true."""
    a = build_assets("robot garden", "serene", "#112233", 2)
    for field in ("floor", "wall", "player", "npc", "background"):
        qs = parse_qs(urlparse(getattr(a, field)).query)
        assert qs.get("nologo") == ["true"], f"{field} missing nologo=true"


def test_style_field_contains_theme_and_mood():
    """Assets.style should reference the theme and mood strings."""
    theme = "neon jungle"
    mood = "chaotic"
    a = build_assets(theme, mood, "#102030", 0)
    assert theme in a.style
    assert mood in a.style
