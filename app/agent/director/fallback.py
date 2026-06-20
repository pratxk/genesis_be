"""Deterministic themed fallback when no LLM API key is configured.

Generates a valid :class:`DirectorSpec` from word pools and a seeded RNG —
no network calls, $0 cost.
"""
from __future__ import annotations

import random

from app.schemas.world import Palette

from app.agent.director.palettes import (
    ADJECTIVES,
    MOODS,
    NPC_NAMES,
    NPC_ROLES,
    NOUNS,
    PALETTE_THEMES,
)
from app.agent.director.spec import DirectorSpec


def build_fallback(theme: str, rng: random.Random) -> DirectorSpec:
    """Build a deterministic :class:`DirectorSpec` without calling an LLM.

    The *theme* argument is accepted for API symmetry but not used directly;
    all content is derived from the seeded *rng*.

    Args:
        theme: World theme string (unused; present for signature parity).
        rng:   Seeded :class:`random.Random` for reproducible output.

    Returns:
        A fully populated :class:`DirectorSpec` with ``model="fallback"``.
    """
    adj = rng.choice(ADJECTIVES)
    noun = rng.choice(NOUNS)

    title = f"The {adj.title()} {noun.title()}"
    mood = ", ".join(rng.sample(MOODS, 3))
    palette = Palette(**rng.choice(PALETTE_THEMES))
    objective_label = f"Reach the {noun} core"

    npcs = _build_npc_blueprints(noun, rng)
    entities = [{"kind": "terminal", "label": f"{adj.title()} console"}]

    return DirectorSpec(
        title=title,
        mood=mood,
        palette=palette,
        objective_label=objective_label,
        npc_blueprints=npcs,
        entity_blueprints=entities,
    )


def _build_npc_blueprints(noun: str, rng: random.Random) -> list[dict]:
    """Generate 2-3 NPC blueprint dicts using the seeded RNG.

    Args:
        noun: The chosen setting noun, used in each NPC's persona text.
        rng:  Seeded :class:`random.Random`.

    Returns:
        List of NPC attribute dicts with keys: name, role, persona, greeting.
    """
    n_npcs = rng.randint(2, 3)
    npcs: list[dict] = []
    used_names: set[str] = set()

    for _ in range(n_npcs):
        name = rng.choice([n for n in NPC_NAMES if n not in used_names])
        used_names.add(name)
        role = rng.choice(NPC_ROLES)

        npcs.append({
            "name": name,
            "role": role,
            "persona": (
                f"A {role} who has seen things in this {noun} that defy explanation."
            ),
            "greeting": "You shouldn't be here. But since you are... watch yourself.",
        })

    return npcs
