"""Director package: generates world spec from theme via LLM or deterministic fallback.

Public API::

    from app.agent.director import direct, DirectorSpec

Tests patch ``app.agent.director.get_settings`` — that attribute lives here
so the monkeypatch intercepts the call made inside ``direct()``.
"""
from __future__ import annotations

import random

from app.core.config import get_settings  # noqa: F401 — monkeypatch target

from app.agent.director.fallback import build_fallback
from app.agent.director.llm import call_llm
from app.agent.director.spec import DirectorSpec

__all__ = [
    "direct",
    "DirectorSpec",
    "get_settings",
]


def direct(theme: str, rng: random.Random) -> DirectorSpec:
    """Generate a :class:`DirectorSpec` for *theme* using the best available path.

    Uses the LLM when an API key is configured (NIM takes priority over
    OpenRouter); falls back to the deterministic word-pool generator when no
    keys are present or on any LLM error.

    Args:
        theme: Human-readable world theme string.
        rng:   Seeded :class:`random.Random` for reproducible fallback output.

    Returns:
        A :class:`DirectorSpec` describing the world's content and palette.
    """
    settings = get_settings()
    has_nim = bool(settings.nim_api_key)
    has_openrouter = bool(settings.openrouter_api_key)

    if not has_nim and not has_openrouter:
        return build_fallback(theme, rng)

    return _try_llm(theme, rng, settings, has_nim)


def _try_llm(
    theme: str,
    rng: random.Random,
    settings,
    has_nim: bool,
) -> DirectorSpec:
    """Attempt the LLM call, falling back to deterministic generation on error.

    Args:
        theme:    World theme string.
        rng:      Seeded RNG forwarded to fallback on any error.
        settings: Application settings instance.
        has_nim:  True when a NIM API key is available (takes priority).

    Returns:
        A :class:`DirectorSpec` from the LLM or the deterministic fallback.
    """
    try:
        if has_nim:
            return call_llm(
                theme,
                rng,
                model=settings.strong_model,
                api_key=settings.nim_api_key,
                api_base=settings.nim_base_url,
            )
        else:
            return call_llm(
                theme,
                rng,
                model=f"openrouter/{settings.openrouter_llm_model}",
                api_key=settings.openrouter_api_key,
            )
    except Exception:
        return build_fallback(theme, rng)
