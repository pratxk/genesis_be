"""Pydantic schemas for the NPC conversation (play) endpoint.

Shared between the REST router and any future MCP tool.
"""
from __future__ import annotations

from pydantic import BaseModel, Field


class SayRequest(BaseModel):
    """Request body for ``POST /worlds/{world_id}/npc/{npc_id}/say``.

    Args:
        message: The player's message text to send to the NPC.
    """

    message: str


class SayResponse(BaseModel):
    """Response body for the NPC say endpoint.

    Args:
        npc_id:      Identifier of the NPC that replied.
        reply:       The NPC's in-character response text.
        thought:     A short first-person reasoning line (may be None).
        model:       Model identifier used, or ``"fallback"``.
        memory_used: Memory snippets that informed the reply (may be empty).
    """

    npc_id: str
    reply: str
    thought: str | None = None
    model: str
    memory_used: list[str] = Field(default_factory=list)
