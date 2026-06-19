"""Shared Server-Sent Events response headers (avoids import cycles)."""
from __future__ import annotations

SSE_HEADERS = {
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "X-Accel-Buffering": "no",  # disable proxy buffering (nginx / HF Spaces)
}
