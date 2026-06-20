"""LLM-backed world spec generation via litellm.

Calls the configured LLM (NIM or OpenRouter), parses the strict-JSON
response into a :class:`DirectorSpec`.  Any error propagates to the caller
so the orchestrator can fall back gracefully.
"""
from __future__ import annotations

import json
import random

import litellm

from app.schemas.world import Palette

from app.agent.director.spec import DirectorSpec


_PROMPT_TEMPLATE = (
    'Generate a JSON world spec for theme: "{theme}". '
    "Return ONLY JSON with keys: title (str), mood (str, 2-3 adjectives), "
    "biome (one of: forest/meadow/town/ruins/islands/caves/desert), "
    "palette (obj with grass/terrain/rock/water/sky/accent/player/npc/objective as hex colors), "
    "objective_label (str), npc_blueprints (array of 2-3 objs with name/role/persona/greeting), "
    "entity_blueprints (array of 1-2 objs with kind/label)."
)


def call_llm(
    theme: str,
    rng: random.Random,
    *,
    model: str,
    api_key: str,
    api_base: str | None = None,
) -> DirectorSpec:
    """Call the LLM and parse its JSON response into a :class:`DirectorSpec`.

    Args:
        theme:    World theme string passed to the model.
        rng:      Seeded RNG (unused here but accepted for API symmetry).
        model:    litellm model identifier string.
        api_key:  Provider API key.
        api_base: Optional base URL (required for NIM; omit for OpenRouter).

    Returns:
        A populated :class:`DirectorSpec` with real ``model`` and ``tokens``.

    Raises:
        Exception: Re-raises any litellm or JSON parsing error so callers
                   can apply a fallback.
    """
    kwargs: dict = {"api_key": api_key}
    if api_base is not None:
        kwargs["api_base"] = api_base

    prompt = _PROMPT_TEMPLATE.format(theme=theme)
    resp = litellm.completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800,
        **kwargs,
    )

    raw = resp.choices[0].message.content
    data = _parse_json(raw)

    palette = Palette(**data["palette"])
    biome = data.get("biome", "forest")
    return DirectorSpec(
        title=data["title"],
        mood=data["mood"],
        biome=biome,
        palette=palette,
        objective_label=data["objective_label"],
        npc_blueprints=data.get("npc_blueprints", []),
        entity_blueprints=data.get("entity_blueprints", []),
        model=model,
        tokens=resp.usage.total_tokens if resp.usage else 0,
    )


def _parse_json(raw: str) -> dict:
    """Strip markdown fences from *raw* and parse as JSON.

    Args:
        raw: Raw string output from the LLM (may contain ```json fences).

    Returns:
        Parsed dictionary.

    Raises:
        json.JSONDecodeError: If the string is not valid JSON after stripping.
    """
    cleaned = raw.strip().strip("```json").strip("```").strip()
    return json.loads(cleaned)
