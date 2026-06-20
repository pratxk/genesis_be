"""The Genesis MCP server — every capability is a typed ``@mcp.tool()``.

Mounted into FastAPI over Streamable HTTP (see ``app/main.py``) so the same
tools are callable by the Genesis agent AND external clients (Claude Desktop,
IDEs, etc.).
"""
from __future__ import annotations

import random

from mcp.server.fastmcp import FastMCP

from app.agent.worldgen import generate_world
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
