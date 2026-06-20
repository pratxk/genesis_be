"""Biome-keyed colour palette presets for Genesis v2 worlds.

Each biome maps to a 9-key palette dict compatible with app.schemas.world.Palette.
Fixed actor colours (player/npc/objective) are the same across all biomes.
"""
from __future__ import annotations

_ACTOR_COLORS = {
    "player": "#ffd166",
    "npc": "#f78fb3",
    "objective": "#4ade80",
}

BIOME_PALETTES: dict[str, dict[str, str]] = {
    "forest": {
        "grass": "#2d5016",
        "terrain": "#8b6f47",
        "rock": "#7a7a7a",
        "water": "#4a90e2",
        "sky": "#87ceeb",
        "accent": "#ffd700",
        "player": "#ffd166",
        "npc": "#f78fb3",
        "objective": "#4ade80",
    },
    "meadow": {
        "grass": "#7cb342",
        "terrain": "#d2b48c",
        "rock": "#c0c0c0",
        "water": "#4a90e2",
        "sky": "#00bfff",
        "accent": "#ffff00",
        "player": "#ffd166",
        "npc": "#f78fb3",
        "objective": "#4ade80",
    },
    "town": {
        "grass": "#6b8e23",
        "terrain": "#a9a9a9",
        "rock": "#696969",
        "water": "#4169e1",
        "sky": "#b0c4de",
        "accent": "#daa520",
        "player": "#ffd166",
        "npc": "#f78fb3",
        "objective": "#4ade80",
    },
    "ruins": {
        "grass": "#8b7355",
        "terrain": "#b0b0b0",
        "rock": "#808080",
        "water": "#3a5f7f",
        "sky": "#708090",
        "accent": "#ffb347",
        "player": "#ffd166",
        "npc": "#f78fb3",
        "objective": "#4ade80",
    },
    "islands": {
        "grass": "#4caf50",
        "terrain": "#f4a460",
        "rock": "#ff7f50",
        "water": "#20b2aa",
        "sky": "#00d4ff",
        "accent": "#20b2aa",
        "player": "#ffd166",
        "npc": "#f78fb3",
        "objective": "#4ade80",
    },
    "caves": {
        "grass": "#2d5016",
        "terrain": "#1a1a1a",
        "rock": "#708090",
        "water": "#0a2540",
        "sky": "#1a0a2e",
        "accent": "#9370db",
        "player": "#ffd166",
        "npc": "#f78fb3",
        "objective": "#4ade80",
    },
    "desert": {
        "grass": "#daa520",
        "terrain": "#cd5c5c",
        "rock": "#ff8c00",
        "water": "#40e0d0",
        "sky": "#fffacd",
        "accent": "#ff4500",
        "player": "#ffd166",
        "npc": "#f78fb3",
        "objective": "#4ade80",
    },
}

BIOMES: list[str] = list(BIOME_PALETTES.keys())


def get_palette(biome: str) -> dict[str, str]:
    """Return palette dict for *biome*, defaulting to forest if unknown.

    Args:
        biome: Biome name string.
    Returns:
        9-key palette dict with grass/terrain/rock/water/sky/accent/player/npc/objective.
    """
    return BIOME_PALETTES.get(biome, BIOME_PALETTES["forest"])
