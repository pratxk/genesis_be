from fastapi.testclient import TestClient
from mcp.types import LATEST_PROTOCOL_VERSION

from app.main import app
from app.mcp_server import server
from app.mcp_server.server import mcp


def test_mcp_server_named_genesis():
    assert mcp.name == "genesis"


def test_mcp_mounted_at_slash_mcp():
    # The streamable-http sub-app is mounted; its path prefix should be present.
    mounted = [r.path for r in app.routes if getattr(r, "path", "").startswith("/mcp")]
    assert mounted, "expected an app mounted under /mcp"


def test_mcp_initialize_handshake_reaches_server_at_slash_mcp():
    """A real MCP initialize request reaches the server at /mcp and succeeds.

    Uses TestClient as a context manager so the app lifespan (which starts the
    MCP session manager) runs. Guards against the regression where the mount was
    dead: 404 at /mcp (wrong path) or 500 'Task group is not initialized'.
    """
    body = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": LATEST_PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "0.0.0"},
        },
    }
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    with TestClient(app, base_url="http://localhost:8000") as client:
        res = client.post("/mcp", json=body, headers=headers)
    assert res.status_code == 200, res.text
    assert "genesis" in res.text  # server identifies itself in the initialize result


def test_mcp_world_tools_registered(monkeypatch):
    """Check that both world tools are registered and callable."""
    monkeypatch.setattr("app.agent.director.get_settings", lambda: _NoKeys())
    # Check the callables exist
    assert callable(server.generate_world_spec)
    assert callable(server.generate_layout)
    # Smoke test: generate_world_spec returns a valid world dict
    result = server.generate_world_spec("test theme", 999)
    assert result["report"]["reachable"] is True
    assert "tiles" in result and "spawn" in result


class _NoKeys:
    nim_api_key = ""
    openrouter_api_key = ""
    strong_model = "x"
    openrouter_llm_model = "y"
    nim_base_url = "z"
