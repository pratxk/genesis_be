"""Placeholder — tile layout removed in v2. Tests kept as import guards."""


def test_layout_module_importable():
    """gen.layout submodules should still import without error."""
    from app.gen.layout import generate_tilemap, is_reachable  # noqa: F401
    assert callable(generate_tilemap)
    assert callable(is_reachable)
