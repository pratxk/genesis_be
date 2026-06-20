"""Pollinations asset URL builder — pure string construction, no network calls.

Produces a deterministic :class:`~app.schemas.world.Assets` manifest for a
given (theme, mood, palette, seed) combination.  The same inputs always yield
the same URLs so worlds are byte-identical across calls.
"""
from __future__ import annotations

from urllib.parse import quote

from app.gen.art_prompts import (
    background_prompt,
    floor_prompt,
    npc_prompt,
    player_prompt,
    wall_prompt,
)
from app.schemas.world import Assets

_BASE = "https://image.pollinations.ai/prompt/"


def _url(prompt: str, width: int, height: int, seed: int) -> str:
    """Assemble a Pollinations image URL from prompt and dimension params.

    Args:
        prompt: Human-readable image description (will be percent-encoded).
        width:  Requested image width in pixels.
        height: Requested image height in pixels.
        seed:   Integer seed for deterministic image generation.

    Returns:
        Fully-formed Pollinations URL string.
    """
    encoded = quote(prompt, safe="")
    return f"{_BASE}{encoded}?width={width}&height={height}&seed={seed}&nologo=true"


def _derive_seed(world_seed: int, offset: int) -> int:
    """Derive a unique per-asset seed from the world seed.

    Args:
        world_seed: The master world integer seed.
        offset:     Small integer to differentiate asset types.

    Returns:
        An integer seed unique to this asset type.
    """
    return (world_seed * 31 + offset) & 0x7FFF_FFFF


def build_assets(theme: str, mood: str, palette: str, seed: int) -> Assets:
    """Build a deterministic :class:`~app.schemas.world.Assets` for a world.

    All URLs are constructed from string templates — no network access occurs.
    The same (theme, mood, palette, seed) always produces identical output.

    Args:
        theme:   World theme string (e.g. "cyberpunk city").
        mood:    Emotional tone string (e.g. "eerie").
        palette: Comma-separated palette hint (first colour used as hint).
        seed:    Integer world seed for deterministic image seeds.

    Returns:
        :class:`~app.schemas.world.Assets` with 6 populated string fields.
    """
    hint = palette.split(",")[0].strip()
    style = f"{mood} {theme} pixel art world"

    return Assets(
        style=style,
        floor=_url(floor_prompt(theme, mood, hint), 64, 64, _derive_seed(seed, 1)),
        wall=_url(wall_prompt(theme, mood, hint), 64, 64, _derive_seed(seed, 2)),
        player=_url(player_prompt(theme), 64, 64, _derive_seed(seed, 3)),
        npc=_url(npc_prompt(theme), 64, 64, _derive_seed(seed, 4)),
        background=_url(background_prompt(theme, mood), 512, 512, _derive_seed(seed, 5)),
    )
