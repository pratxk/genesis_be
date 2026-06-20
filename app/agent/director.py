"""World Director: generates world spec from theme using LLM (or deterministic fallback).

When no API key is configured, generates a fully deterministic spec using
word pools and the provided RNG — no network calls, $0 cost.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

from app.core.config import get_settings
from app.schemas.world import Palette

_PALETTE_THEMES = [
    {
        "floor": "#1b2733", "wall": "#0c151d", "accent": "#6ea8fe",
        "player": "#ffd166", "objective": "#4ade80", "npc": "#f78fb3", "entity": "#9aa3b2",
    },
    {
        "floor": "#2d1b33", "wall": "#15091d", "accent": "#c47aff",
        "player": "#ffd166", "objective": "#4ade80", "npc": "#f78fb3", "entity": "#9aa3b2",
    },
    {
        "floor": "#1a2e1a", "wall": "#0d1a0d", "accent": "#4ade80",
        "player": "#ffd166", "objective": "#60a5fa", "npc": "#f78fb3", "entity": "#9aa3b2",
    },
    {
        "floor": "#2e2210", "wall": "#1a130a", "accent": "#f59e0b",
        "player": "#ffd166", "objective": "#4ade80", "npc": "#f78fb3", "entity": "#9aa3b2",
    },
]
_ADJECTIVES = [
    "abandoned", "ancient", "crystalline", "derelict", "eerie",
    "forgotten", "glowing", "haunted", "icy", "labyrinthine",
    "mysterious", "neon", "overgrown", "ruined", "silent",
]
_NOUNS = [
    "archive", "bunker", "cavern", "citadel", "facility",
    "forest", "labyrinth", "outpost", "ruins", "sanctum",
    "station", "temple", "vault", "wasteland", "world",
]
_MOODS = [
    "atmospheric", "brooding", "desolate", "eerie", "enigmatic",
    "foreboding", "melancholic", "mysterious", "otherworldly", "serene",
    "strange", "tense", "uncanny",
]
_NPC_NAMES = ["Unit 7", "Rho", "Sable", "Echo", "Kira", "Zephyr", "Atlas", "Nova", "Cipher", "Vex"]
_NPC_ROLES = ["archivist", "guardian", "guide", "janitor", "merchant", "oracle", "sentinel", "wanderer"]


@dataclass
class DirectorSpec:
    title: str
    mood: str
    palette: Palette
    objective_label: str
    npc_blueprints: list[dict] = field(default_factory=list)
    entity_blueprints: list[dict] = field(default_factory=list)
    model: str = "fallback"
    tokens: int = 0


def _fallback(theme: str, rng: random.Random) -> DirectorSpec:
    adj = rng.choice(_ADJECTIVES)
    noun = rng.choice(_NOUNS)
    title = f"The {adj.title()} {noun.title()}"
    mood = ", ".join(rng.sample(_MOODS, 3))
    palette_data = rng.choice(_PALETTE_THEMES)
    palette = Palette(**palette_data)
    objective_label = f"Reach the {noun} core"
    n_npcs = rng.randint(2, 3)
    npcs = []
    used_names: set[str] = set()
    for _ in range(n_npcs):
        name = rng.choice([n for n in _NPC_NAMES if n not in used_names])
        used_names.add(name)
        role = rng.choice(_NPC_ROLES)
        npcs.append({
            "name": name,
            "role": role,
            "persona": f"A {role} who has seen things in this {noun} that defy explanation.",
            "greeting": "You shouldn't be here. But since you are... watch yourself.",
        })
    entities = [{"kind": "terminal", "label": f"{adj.title()} console"}]
    return DirectorSpec(
        title=title,
        mood=mood,
        palette=palette,
        objective_label=objective_label,
        npc_blueprints=npcs,
        entity_blueprints=entities,
    )


def direct(theme: str, rng: random.Random) -> DirectorSpec:
    """Generate a DirectorSpec for the given theme and rng.

    Uses LLM when an API key is configured; falls back to deterministic
    generation when no keys are present (or on any LLM error).
    """
    settings = get_settings()
    has_nim = bool(settings.nim_api_key)
    has_openrouter = bool(settings.openrouter_api_key)

    if not has_nim and not has_openrouter:
        return _fallback(theme, rng)

    try:
        import json as _json

        import litellm

        if has_nim:
            model = settings.strong_model
            kwargs: dict = {"api_key": settings.nim_api_key, "api_base": settings.nim_base_url}
        else:
            model = f"openrouter/{settings.openrouter_llm_model}"
            kwargs = {"api_key": settings.openrouter_api_key}

        prompt = (
            f'Generate a JSON world spec for theme: "{theme}". '
            "Return ONLY JSON with keys: title (str), mood (str, 2-3 adjectives), "
            "palette (obj with floor/wall/accent/player/objective/npc/entity as hex colors), "
            "objective_label (str), npc_blueprints (array of 2-3 objs with name/role/persona/greeting), "
            "entity_blueprints (array of 1-2 objs with kind/label)."
        )
        resp = litellm.completion(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
            **kwargs,
        )
        raw = resp.choices[0].message.content
        data = _json.loads(raw.strip().strip("```json").strip("```").strip())
        palette = Palette(**data["palette"])
        return DirectorSpec(
            title=data["title"],
            mood=data["mood"],
            palette=palette,
            objective_label=data["objective_label"],
            npc_blueprints=data.get("npc_blueprints", []),
            entity_blueprints=data.get("entity_blueprints", []),
            model=model,
            tokens=resp.usage.total_tokens if resp.usage else 0,
        )
    except Exception:
        return _fallback(theme, rng)
