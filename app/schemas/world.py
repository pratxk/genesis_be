"""Pydantic models for the Genesis world contract.

These models are shared between the REST API, MCP tools, and the file-store
serialisation layer.  Any change here is a breaking contract change.
"""
from __future__ import annotations

from pydantic import BaseModel, Field


class Palette(BaseModel):
    """Colour palette controlling the visual appearance of a biome world.

    All values are CSS-style hex colour strings (e.g. ``"#1b2733"``).
    """

    grass: str
    terrain: str
    rock: str
    water: str
    sky: str
    accent: str
    player: str
    npc: str
    objective: str


class TerrainSpec(BaseModel):
    """Parameters driving procedural terrain generation for a biome world."""

    size: int
    hilliness: float
    water_level: float | None
    seed: int


class Placement(BaseModel):
    """A 3-D scene object placed at continuous coordinates in the world."""

    id: str
    kind: str
    x: float
    z: float
    scale: float
    rot_y: float
    collide: bool


class Pos(BaseModel):
    """A 2-D continuous position in world-space coordinates."""

    x: float
    z: float


class Objective(BaseModel):
    """The goal position a player must reach to complete the world."""

    x: float
    z: float
    label: str


class Entity(BaseModel):
    """A non-NPC interactive object placed in the world."""

    id: str
    kind: str
    x: float
    z: float
    label: str


class NPC(BaseModel):
    """A named character the player can interact with."""

    id: str
    name: str
    role: str
    x: float
    z: float
    persona: str
    greeting: str


class Assets(BaseModel):
    """AI-generated art manifest produced by the Pollinations image service.

    All URL fields are deterministic for a given (theme, seed) and reference
    ready-to-use images.  The ``assets`` field on :class:`World` is optional
    so that older worlds and art-disabled deployments degrade gracefully.
    """

    style: str
    floor: str
    wall: str
    player: str
    npc: str
    background: str


class GenReport(BaseModel):
    """Generation metadata attached to each world for observability."""

    model: str
    tokens: int = 0
    ms: int = 0
    reachable: bool = True


class World(BaseModel):
    """Complete, serialisable biome world produced by the generation pipeline."""

    id: str
    theme: str
    seed: int
    title: str
    mood: str
    palette: Palette
    biome: str
    terrain: TerrainSpec
    placements: list[Placement] = Field(default_factory=list)
    spawn: Pos
    objective: Objective
    npcs: list[NPC] = Field(default_factory=list)
    entities: list[Entity] = Field(default_factory=list)
    report: GenReport
    assets: Assets | None = None


class CreateWorldRequest(BaseModel):
    """Request body for ``POST /worlds``.

    Args:
        theme: Human-readable world theme string.
        seed:  Optional integer seed; derived from theme when omitted.
    """

    theme: str
    seed: int | None = None
