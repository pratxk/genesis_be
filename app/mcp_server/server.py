"""The Genesis MCP server — every capability is a typed ``@mcp.tool()``.

Mounted into FastAPI over Streamable HTTP (see ``app/main.py``) so the same
tools are callable by the Genesis agent AND external clients (Claude Desktop,
IDEs, etc.).
"""
from __future__ import annotations

import random

from mcp.server.fastmcp import FastMCP

from app.agent.worldgen import generate_world
from app.gen.art import build_assets
from app.gen.layout import generate_tilemap, is_reachable

mcp = FastMCP("genesis", streamable_http_path="/")


@mcp.tool()
def ping() -> dict:
    """Health check for the Genesis MCP server.

    Returns:
        ``{"status": "ok", "server": "genesis"}``
    """
    return {"status": "ok", "server": "genesis"}


@mcp.tool()
def generate_world_spec(theme: str, seed: int | None = None) -> dict:
    """Generate a complete world spec for *theme* and return it as a dict.

    Args:
        theme: Human-readable world theme string.
        seed:  Optional integer seed; derived from theme when omitted.

    Returns:
        Serialised :class:`~app.schemas.world.World` as a plain dict.
    """
    return generate_world(theme, seed).model_dump()


@mcp.tool()
def generate_art(
    theme: str,
    seed: int = 0,
    mood: str = "mysterious",
    palette: str = "#1b2733",
) -> dict:
    """Generate a Pollinations asset manifest for *theme* and return it as a dict.

    Builds deterministic image URLs for floor, wall, player, NPC, and background
    assets without making any network requests.

    Args:
        theme:   Human-readable world theme string.
        seed:    Integer seed for deterministic image generation (default 0).
        mood:    Emotional tone for the art style (default "mysterious").
        palette: Colour hint as a hex string or comma-separated hex list.

    Returns:
        Serialised :class:`~app.schemas.world.Assets` as a plain dict.
    """
    return build_assets(theme, mood, palette, seed).model_dump()


@mcp.tool()
def generate_layout(width: int, height: int, seed: int = 0) -> dict:
    """Generate a procedural tilemap layout and return it as a dict.

    Args:
        width:  Grid width in tiles.
        height: Grid height in tiles.
        seed:   Integer seed for deterministic output (default 0).

    Returns:
        Dict with keys ``tiles``, ``spawn``, and ``objective``.
    """
    rng = random.Random(seed)
    tiles, spawn, objective = generate_tilemap(width, height, rng)
    return {
        "tiles": tiles,
        "spawn": {"x": spawn[0], "y": spawn[1]},
        "objective": {"x": objective[0], "y": objective[1]},
    }
