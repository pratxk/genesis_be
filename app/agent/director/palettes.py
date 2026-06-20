"""Themed word pools for deterministic world generation.

Colour palettes are now handled by ``app.gen.biome_palettes`` (biome-keyed).
All data here is pure constant — no runtime side effects.
"""
from __future__ import annotations


# ---------------------------------------------------------------------------
# Word pools for deterministic name/mood generation
# ---------------------------------------------------------------------------

ADJECTIVES: list[str] = [
    "abandoned", "ancient", "crystalline", "derelict", "eerie",
    "forgotten", "glowing", "haunted", "icy", "labyrinthine",
    "mysterious", "neon", "overgrown", "ruined", "silent",
]

NOUNS: list[str] = [
    "archive", "bunker", "cavern", "citadel", "facility",
    "forest", "labyrinth", "outpost", "ruins", "sanctum",
    "station", "temple", "vault", "wasteland", "world",
]

MOODS: list[str] = [
    "atmospheric", "brooding", "desolate", "eerie", "enigmatic",
    "foreboding", "melancholic", "mysterious", "otherworldly", "serene",
    "strange", "tense", "uncanny",
]

NPC_NAMES: list[str] = [
    "Unit 7", "Rho", "Sable", "Echo", "Kira",
    "Zephyr", "Atlas", "Nova", "Cipher", "Vex",
]

NPC_ROLES: list[str] = [
    "archivist", "guardian", "guide", "janitor",
    "merchant", "oracle", "sentinel", "wanderer",
]
