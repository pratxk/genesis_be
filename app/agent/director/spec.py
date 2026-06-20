"""DirectorSpec dataclass — the structured output of the Director."""
from __future__ import annotations

from dataclasses import dataclass, field

from app.schemas.world import Palette


@dataclass
class DirectorSpec:
    """Structured specification produced by the Director for a world.

    Args:
        title:             Human-readable world title.
        mood:              Comma-separated mood adjectives (2-3 words).
        biome:             Biome name (one of the keys in BIOME_PALETTES).
        palette:           Colour palette for the world's tileset.
        objective_label:   Short description of what the player must reach.
        npc_blueprints:    List of NPC attribute dicts (name/role/persona/greeting).
        entity_blueprints: List of entity attribute dicts (kind/label).
        model:             LLM model identifier; ``"fallback"`` when no LLM used.
        tokens:            Total tokens consumed (0 for the fallback path).
    """

    title: str
    mood: str
    biome: str
    palette: Palette
    objective_label: str
    npc_blueprints: list[dict] = field(default_factory=list)
    entity_blueprints: list[dict] = field(default_factory=list)
    model: str = "fallback"
    tokens: int = 0
