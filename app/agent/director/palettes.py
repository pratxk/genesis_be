"""Palette presets and themed word pools for deterministic world generation.

All data here is pure constant — no runtime side effects.
"""
from __future__ import annotations


# ---------------------------------------------------------------------------
# Colour palette presets (one per visual theme)
# ---------------------------------------------------------------------------

PALETTE_THEMES: list[dict[str, str]] = [
    {
        "floor": "#1b2733", "wall": "#0c151d", "accent": "#6ea8fe",
        "player": "#ffd166", "objective": "#4ade80", "npc": "#f78fb3",
        "entity": "#9aa3b2",
    },
    {
        "floor": "#2d1b33", "wall": "#15091d", "accent": "#c47aff",
        "player": "#ffd166", "objective": "#4ade80", "npc": "#f78fb3",
        "entity": "#9aa3b2",
    },
    {
        "floor": "#1a2e1a", "wall": "#0d1a0d", "accent": "#4ade80",
        "player": "#ffd166", "objective": "#60a5fa", "npc": "#f78fb3",
        "entity": "#9aa3b2",
    },
    {
        "floor": "#2e2210", "wall": "#1a130a", "accent": "#f59e0b",
        "player": "#ffd166", "objective": "#4ade80", "npc": "#f78fb3",
        "entity": "#9aa3b2",
    },
]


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
