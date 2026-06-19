"""FastAPI application assembly.

Wiring only — logic lives in the packages:
  - api/         HTTP routers (health now; world-build + play later)
  - agent/       World Director graph + NPC runtime + LLM gateway + SSE events
  - gen/         level / art / audio / vision generators
  - rag/         per-NPC hybrid memory (dense + BM25 -> RRF -> rerank)
  - db/          Postgres + Qdrant
  - mcp_server/  FastMCP tools, mounted at /mcp
  - core/        settings, SSE headers

Run: `uvicorn app.main:app --port 7860`
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.health import router as health_router
from .mcp_server.server import mcp

app = FastAPI(title="Genesis API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: restrict to the deployed frontend origin
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the Genesis MCP server (Streamable HTTP) so external MCP clients reuse
# the same tools the agent uses.
app.mount("/mcp", mcp.streamable_http_app())

app.include_router(health_router)
