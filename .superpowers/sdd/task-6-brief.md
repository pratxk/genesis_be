# Task 6: app/mcp_server/server.py — Drop generate_layout, Keep Rest

## Context
Genesis backend. The MCP server needs one change: remove the `generate_layout` tool (tile-based)
and remove its imports. Everything else stays the same.

## File to modify
`/Users/kgen/Documents/GenAI/genesis_be/app/mcp_server/server.py`

## Current state (from git)
The file has 4 tools: ping, generate_world_spec, generate_art, generate_layout.

## What to change
1. REMOVE the `generate_layout` tool function entirely
2. REMOVE these imports (no longer needed):
   - `from app.gen.layout import generate_tilemap, is_reachable`
   - `import random` (only needed by generate_layout)
3. KEEP: ping, generate_world_spec, generate_art tools unchanged
4. KEEP: the mcp init line `mcp = FastMCP("genesis", streamable_http_path="/")`
5. KEEP: all imports needed by the remaining tools

## After removing generate_layout, the file should look like:
```python
"""The Genesis MCP server — every capability is a typed ``@mcp.tool()``.
...
"""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from app.agent.worldgen import generate_world
from app.gen.art import build_assets

mcp = FastMCP("genesis", streamable_http_path="/")


@mcp.tool()
def ping() -> dict:
    ...

@mcp.tool()
def generate_world_spec(theme: str, seed: int | None = None) -> dict:
    ...

@mcp.tool()
def generate_art(...) -> dict:
    ...
```

## Constraints
- Do not change lifespan or mount logic in main.py
- Do not change how generate_world_spec or generate_art work
- File <= 80 lines after the removal

## Verify:
```
cd /Users/kgen/Documents/GenAI/genesis_be && uv run python -c "
from app.mcp_server.server import mcp, ping, generate_world_spec, generate_art
print('tools loaded OK')
# generate_layout must not exist
import app.mcp_server.server as s
assert not hasattr(s, 'generate_layout'), 'generate_layout should be removed'
print('generate_layout gone OK')
"
```

Also run: `uv run --with pytest --with httpx pytest -q tests/test_mcp_mounted.py 2>&1 | tail -5`

Commit: `git commit -m "feat: mcp server v2 — remove tile-based generate_layout tool"`

## Report
Write to: `/Users/kgen/Documents/GenAI/genesis_be/.superpowers/sdd/task-6-report.md`
Return: status, commit hash, verify output.
