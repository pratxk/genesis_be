"""REST endpoints for world generation and retrieval."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.agent.worldgen import generate_world
from app.db import world_store
from app.schemas.world import CreateWorldRequest, World

router = APIRouter()


@router.post("/worlds", response_model=World)
def post_world(req: CreateWorldRequest) -> World:
    """Generate a new world and persist it."""
    world = generate_world(req.theme, req.seed)
    world_store.save(world)
    return world


@router.get("/worlds/{world_id}/world.json", response_model=World)
def get_world(world_id: str) -> World:
    """Retrieve a previously generated world by ID."""
    world = world_store.load(world_id)
    if world is None:
        raise HTTPException(status_code=404, detail="World not found")
    return world
