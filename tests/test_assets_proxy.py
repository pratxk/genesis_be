"""Tests for the server-side image proxy at GET /assets/image.

Covers:
  - Non-allowlisted host → 400
  - Allowlisted pollinations URL → 200 with proxied bytes + content-type
  - Missing ``u`` query param → 422 (FastAPI validation)
  - Upstream failure → 502
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

ALLOWED_URL = "https://image.pollinations.ai/prompt/a-red-cube"
EVIL_URL = "https://evil.com/x.png"
FAKE_BYTES = b"\xff\xd8\xff\xe0fake-jpeg-bytes"
FAKE_CONTENT_TYPE = "image/jpeg"


def _make_mock_response(
    content: bytes = FAKE_BYTES,
    content_type: str = FAKE_CONTENT_TYPE,
    status_code: int = 200,
) -> MagicMock:
    """Build a mock httpx.Response with the given attributes."""
    mock_resp = MagicMock(spec=httpx.Response)
    mock_resp.status_code = status_code
    mock_resp.content = content
    mock_resp.headers = {"content-type": content_type}
    return mock_resp


# ---------------------------------------------------------------------------
# security: host allowlist
# ---------------------------------------------------------------------------

def test_non_allowlisted_host_returns_400():
    """A URL whose host is not image.pollinations.ai must be rejected with 400."""
    res = client.get("/assets/image", params={"u": EVIL_URL})
    assert res.status_code == 400
    detail = res.json()["detail"]
    assert "not allowed" in detail.lower() or "allowlist" in detail.lower() or "evil.com" in detail


def test_http_non_allowlisted_host_returns_400():
    """HTTP scheme variant of a blocked host is also rejected."""
    res = client.get("/assets/image", params={"u": "http://evil.com/image.png"})
    assert res.status_code == 400


def test_subdomain_bypass_rejected():
    """A subdomain-spoofed URL (e.g. evil.com.image.pollinations.ai.evil.com) is rejected."""
    spoof = "https://image.pollinations.ai.evil.com/photo.jpg"
    res = client.get("/assets/image", params={"u": spoof})
    assert res.status_code == 400


# ---------------------------------------------------------------------------
# happy path: allowlisted pollinations URL
# ---------------------------------------------------------------------------

def test_allowlisted_url_returns_200_with_proxied_bytes():
    """A valid pollinations URL is fetched server-side and bytes are streamed back."""
    mock_resp = _make_mock_response()

    with patch("app.api.assets.httpx.AsyncClient") as mock_client_cls:
        mock_async_client = AsyncMock()
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_async_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)
        mock_async_client.get = AsyncMock(return_value=mock_resp)

        res = client.get("/assets/image", params={"u": ALLOWED_URL})

    assert res.status_code == 200
    assert res.content == FAKE_BYTES
    assert res.headers["content-type"].startswith("image/jpeg")


def test_allowlisted_url_has_cache_control_header():
    """Response from an allowlisted URL includes a long Cache-Control header."""
    mock_resp = _make_mock_response()

    with patch("app.api.assets.httpx.AsyncClient") as mock_client_cls:
        mock_async_client = AsyncMock()
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_async_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)
        mock_async_client.get = AsyncMock(return_value=mock_resp)

        res = client.get("/assets/image", params={"u": ALLOWED_URL})

    assert "cache-control" in res.headers
    assert "max-age" in res.headers["cache-control"]


def test_png_content_type_forwarded():
    """PNG content-type from upstream is forwarded correctly."""
    mock_resp = _make_mock_response(
        content=b"\x89PNGfakepng",
        content_type="image/png",
    )

    with patch("app.api.assets.httpx.AsyncClient") as mock_client_cls:
        mock_async_client = AsyncMock()
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_async_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)
        mock_async_client.get = AsyncMock(return_value=mock_resp)

        res = client.get("/assets/image", params={"u": ALLOWED_URL})

    assert res.status_code == 200
    assert res.headers["content-type"].startswith("image/png")


# ---------------------------------------------------------------------------
# upstream error handling
# ---------------------------------------------------------------------------

def test_upstream_http_error_returns_502():
    """Non-2xx upstream response must return 502 with detail, not crash."""
    mock_resp = _make_mock_response(status_code=403, content=b"Forbidden")

    with patch("app.api.assets.httpx.AsyncClient") as mock_client_cls:
        mock_async_client = AsyncMock()
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_async_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)
        mock_async_client.get = AsyncMock(return_value=mock_resp)

        res = client.get("/assets/image", params={"u": ALLOWED_URL})

    assert res.status_code == 502
    assert "detail" in res.json()


def test_upstream_timeout_returns_502():
    """httpx.TimeoutException must return 502 with detail, not crash."""
    with patch("app.api.assets.httpx.AsyncClient") as mock_client_cls:
        mock_async_client = AsyncMock()
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_async_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)
        mock_async_client.get = AsyncMock(
            side_effect=httpx.TimeoutException("timed out")
        )

        res = client.get("/assets/image", params={"u": ALLOWED_URL})

    assert res.status_code == 502
    assert "detail" in res.json()


def test_missing_u_param_returns_422():
    """Missing required ``u`` query parameter triggers FastAPI 422 validation."""
    res = client.get("/assets/image")
    assert res.status_code == 422
