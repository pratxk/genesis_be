from app.main import app
from app.mcp_server.server import mcp


def test_mcp_server_named_genesis():
    assert mcp.name == "genesis"


def test_mcp_mounted_at_slash_mcp():
    # The streamable-http sub-app is mounted; its path prefix should be present.
    mounted = [r.path for r in app.routes if getattr(r, "path", "").startswith("/mcp")]
    assert mounted, "expected an app mounted under /mcp"
