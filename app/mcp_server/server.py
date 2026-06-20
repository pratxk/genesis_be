"""The custom Genesis MCP server. Every capability is a typed @mcp.tool().

Mounted into FastAPI over Streamable HTTP (see app/main.py) so the SAME tools
are callable by the Genesis agent AND external clients (Claude Desktop, IDEs).
"""
from __future__ import annotations

import random

from mcp.server.fastmcp import FastMCP

from app.agent.worldgen import generate_world
from app.gen.layout import generate_tilemap, is_reachable

mcp = FastMCP("genesis", streamable_http_path="/")


@mcp.tool()
def ping() -> dict:
    """Health check for the Genesis MCP server."""
    return {"status": "ok", "server": "genesis"}


@mcp.tool()
def generate_world_spec(theme: str, seed: int | None = None) -> dict:
    """Generate a complete world spec for the given theme and seed."""
    return generate_world(theme, seed).model_dump()


@mcp.tool()
def generate_layout(width: int, height: int, seed: int = 0) -> dict:
    """Generate a procedural tilemap layout."""
    rng = random.Random(seed)
    tiles, spawn, objective = generate_tilemap(width, height, rng)
    return {
        "tiles": tiles,
        "spawn": {"x": spawn[0], "y": spawn[1]},
        "objective": {"x": objective[0], "y": objective[1]},
    }
