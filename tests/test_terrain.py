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
