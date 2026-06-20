"""Pydantic models for the Genesis world contract.

These models are shared between the REST API, MCP tools, and the file-store
serialisation layer.  Any change here is a breaking contract change.
"""
from __future__ import annotations

from pydantic import BaseModel, Field


class Palette(BaseModel):
    """Colour palette controlling the visual appearance of a world's tileset.

    All values are CSS-style hex colour strings (e.g. ``"#1b2733"``).
    """

    floor: str
    wall: str
    accent: str
    player: str
    objective: str
    npc: str
    entity: str


class Grid(BaseModel):
    """Tile dimensions of a generated world grid."""

    width: int
    height: int


class Pos(BaseModel):
    """A 2-D tile position."""

    x: int
    y: int


class Objective(BaseModel):
    """The goal position a player must reach to complete the world."""

    x: int
    y: int
    label: str


class Entity(BaseModel):
    """A non-NPC interactive object placed on the map."""

    id: str
    kind: str
    x: int
    y: int
    label: str


class NPC(BaseModel):
    """A named character the player can interact with."""

    id: str
    name: str
    role: str
    x: int
    y: int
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
    """Complete, serialisable world produced by the generation pipeline."""

    id: str
    theme: str
    seed: int
    title: str
    mood: str
    palette: Palette
    grid: Grid
    tiles: list[list[int]]
    spawn: Pos
    objective: Objective
    entities: list[Entity] = Field(default_factory=list)
    npcs: list[NPC] = Field(default_factory=list)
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
