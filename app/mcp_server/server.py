"""The custom Genesis MCP server. Every capability is a typed @mcp.tool().

Mounted into FastAPI over Streamable HTTP (see app/main.py) so the SAME tools
are callable by the Genesis agent AND external clients (Claude Desktop, IDEs).
Generation tools (generate_world_spec, generate_layout, generate_art, cast_npcs,
npc_decide, retrieve_memory, write_memory, package_world) land in later phases.
"""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("genesis", streamable_http_path="/")


@mcp.tool()
def ping() -> dict:
    """Health check for the Genesis MCP server."""
    return {"status": "ok", "server": "genesis"}
