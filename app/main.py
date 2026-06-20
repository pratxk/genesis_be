"""FastAPI application assembly.

Wiring only — logic lives in the packages:
  - api/         HTTP routers (health, worlds)
  - agent/       World Director graph + NPC runtime + LLM gateway
  - gen/         Level / art / audio / vision generators
  - rag/         Per-NPC hybrid memory (dense + BM25 → RRF → rerank)
  - db/          Postgres + Qdrant
  - mcp_server/  FastMCP tools, mounted at /mcp
  - core/        Settings, SSE headers

Run: ``uvicorn app.main:app --port 7860``
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.assets import router as assets_router
from .api.health import router as health_router
from .api.play import router as play_router
from .api.worlds import router as worlds_router
from .mcp_server.server import mcp

# Build the MCP ASGI app once.  The session manager is lazily created here and
# must be running (see lifespan) before /mcp can serve requests.
mcp_app = mcp.streamable_http_app()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run the MCP StreamableHTTP session manager for the app's lifetime.

    Starlette does not propagate a mounted sub-app's lifespan, so the session
    manager's task group is started here.  Without it, /mcp requests fail with
    ``'Task group is not initialized'``.
    """
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="Genesis API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: restrict to the deployed frontend origin
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the Genesis MCP server at /mcp.  The FastMCP app serves at its internal
# root ("/", set via streamable_http_path), so the external URL is /mcp.
app.mount("/mcp", mcp_app)

app.include_router(health_router)
app.include_router(worlds_router)
app.include_router(play_router)
app.include_router(assets_router)
