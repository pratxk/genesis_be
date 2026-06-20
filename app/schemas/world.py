from __future__ import annotations
from pydantic import BaseModel, Field


class Palette(BaseModel):
    floor: str
    wall: str
    accent: str
    player: str
    objective: str
    npc: str
    entity: str


class Grid(BaseModel):
    width: int
    height: int


class Pos(BaseModel):
    x: int
    y: int


class Objective(BaseModel):
    x: int
    y: int
    label: str


class Entity(BaseModel):
    id: str
    kind: str
    x: int
    y: int
    label: str


class NPC(BaseModel):
    id: str
    name: str
    role: str
    x: int
    y: int
    persona: str
    greeting: str


class GenReport(BaseModel):
    model: str
    tokens: int = 0
    ms: int = 0
    reachable: bool = True


class World(BaseModel):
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


class CreateWorldRequest(BaseModel):
    theme: str
    seed: int | None = None
