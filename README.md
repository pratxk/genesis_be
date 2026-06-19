# Genesis — Backend

A generative micro-world engine: type a theme, get a playable web world with
AI-made art, music, and LLM-brained NPCs that remember. This is the FastAPI
backend (World Director graph + NPC runtime + FastMCP tools).

## Stack
FastAPI · uv · LangGraph · LiteLLM (NIM + OpenRouter `:free`) · FastMCP ·
Qdrant (per-NPC memory) · Supabase Postgres. $0 / free-tier. Deploys to HF Spaces.

## Quickstart
```bash
cp .env.example .env        # fill in keys (all optional; blanks degrade gracefully)
make install                # uv sync
make dev                    # http://localhost:7860 ; GET /health
make test                   # run the suite
```

## Docker
```bash
make docker-up              # API + local Qdrant ; GET http://localhost:7860/health
```

## Database
Paste `setup.sql` into the Supabase SQL editor. `/health/deps` reports
Qdrant + Postgres readiness.

## MCP
The FastMCP server mounts at `/mcp` (Streamable HTTP) — the same generation
tools the agent uses are callable by external MCP clients.
