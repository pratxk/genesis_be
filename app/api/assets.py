"""Server-side image proxy for AI-generated textures.

Problem: Browsers receive HTTP 403 when loading Pollinations image URLs directly
(concurrent/anonymous request throttling).  A server-side fetch returns 200, so
proxying through this endpoint makes the AI textures load correctly in the
3-D frontend.

Route:
    GET /assets/image?u={url-encoded source URL}

Security:
    Only URLs whose host is exactly ``image.pollinations.ai`` are allowed.
    All other hosts are rejected with HTTP 400 to prevent SSRF / open-proxy abuse.
"""
from __future__ import annotations

from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

ALLOWED_HOST = "image.pollinations.ai"
UPSTREAM_TIMEOUT = 20.0  # seconds
CACHE_CONTROL = "public, max-age=86400"

# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

router = APIRouter(tags=["assets"])


# ---------------------------------------------------------------------------
# Route
# ---------------------------------------------------------------------------

@router.get("/assets/image")
async def proxy_image(
    u: str = Query(..., description="URL-encoded source image URL to proxy"),
) -> Response:
    """Fetch an image from an allowlisted upstream host and stream it back.

    Args:
        u: The source image URL.  Must have host ``image.pollinations.ai``.

    Returns:
        A :class:`fastapi.responses.Response` carrying the upstream image bytes
        with the original ``Content-Type`` and a long ``Cache-Control`` header.

    Raises:
        HTTPException 400: The source URL host is not in the allowlist.
        HTTPException 502: The upstream request failed or returned a non-2xx status.
    """
    _validate_host(u)

    try:
        async with httpx.AsyncClient(timeout=UPSTREAM_TIMEOUT) as client:
            upstream = await client.get(u)
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Upstream request timed out: {exc}",
        ) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Upstream request failed: {exc}",
        ) from exc

    if upstream.status_code < 200 or upstream.status_code >= 300:
        raise HTTPException(
            status_code=502,
            detail=(
                f"Upstream returned {upstream.status_code} "
                f"for {u!r}"
            ),
        )

    content_type = upstream.headers.get("content-type", "application/octet-stream")

    return Response(
        content=upstream.content,
        media_type=content_type,
        headers={"Cache-Control": CACHE_CONTROL},
    )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _validate_host(url: str) -> None:
    """Ensure *url* is an HTTP/HTTPS URL whose host is exactly the allowed host.

    Args:
        url: The raw source URL supplied by the caller.

    Raises:
        HTTPException 400: The host does not match :data:`ALLOWED_HOST`.
    """
    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid URL: {exc}",
        ) from exc

    if host != ALLOWED_HOST:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Source URL host {host!r} is not allowed. "
                f"Only '{ALLOWED_HOST}' is in the allowlist."
            ),
        )
