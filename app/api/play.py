"""REST endpoint for NPC conversations: POST /worlds/{world_id}/npc/{npc_id}/say."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.agent import npc_runtime
from app.db import world_store
from app.schemas.play import SayRequest, SayResponse

router = APIRouter()


@router.post(
    "/worlds/{world_id}/npc/{npc_id}/say",
    response_model=SayResponse,
)
def say(world_id: str, npc_id: str, req: SayRequest) -> SayResponse:
    """Send a player message to an NPC and receive an in-character reply.

    Runs the full perceive→retrieve→decide→reflect pipeline via
    :func:`~app.agent.npc_runtime.converse`.

    Args:
        world_id: Unique identifier of the world containing the NPC.
        npc_id:   Identifier of the NPC to address.
        req:      Request body with the player's message.

    Returns:
        :class:`~app.schemas.play.SayResponse` with the NPC's reply.

    Raises:
        HTTPException: 404 when the world or NPC is not found.
    """
    world = world_store.load(world_id)
    if world is None:
        raise HTTPException(status_code=404, detail="World not found")

    npc = next((n for n in world.npcs if n.id == npc_id), None)
    if npc is None:
        raise HTTPException(status_code=404, detail="NPC not found")

    result = npc_runtime.converse(world, npc, req.message)

    return SayResponse(
        npc_id=npc_id,
        reply=result["reply"],
        thought=result.get("thought"),
        model=result["model"],
        memory_used=result.get("memory_used", []),
    )
