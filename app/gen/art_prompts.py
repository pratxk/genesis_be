"""Prompt-text builders for each Pollinations asset type.

Kept separate from URL assembly so each concern is small and testable.
All functions are pure string builders — no network calls.
"""
from __future__ import annotations


def floor_prompt(theme: str, mood: str, palette_hint: str) -> str:
    """Build a Pollinations prompt for a seamless floor tile.

    Args:
        theme:        World theme (e.g. "cyberpunk city").
        mood:         Emotional tone (e.g. "eerie").
        palette_hint: Representative colour hex string for the palette.

    Returns:
        Prompt string ready for URL encoding.
    """
    return (
        f"seamless top-down {mood} {theme} floor tile texture, "
        f"pixel art, {palette_hint}"
    )


def wall_prompt(theme: str, mood: str, palette_hint: str) -> str:
    """Build a Pollinations prompt for a seamless wall tile.

    Args:
        theme:        World theme.
        mood:         Emotional tone.
        palette_hint: Representative colour hex string.

    Returns:
        Prompt string ready for URL encoding.
    """
    return (
        f"seamless top-down {mood} {theme} wall tile texture, "
        f"pixel art, {palette_hint}"
    )


def player_prompt(theme: str) -> str:
    """Build a Pollinations prompt for the player sprite.

    Args:
        theme: World theme providing visual context.

    Returns:
        Prompt string ready for URL encoding.
    """
    return (
        f"top-down 2D game character sprite, {theme}, player hero, "
        "transparent background, pixel art"
    )


def npc_prompt(theme: str) -> str:
    """Build a Pollinations prompt for the NPC sprite.

    Args:
        theme: World theme providing visual context.

    Returns:
        Prompt string ready for URL encoding.
    """
    return (
        f"top-down 2D game character sprite, {theme}, friendly NPC, "
        "transparent background, pixel art"
    )


def background_prompt(theme: str, mood: str) -> str:
    """Build a Pollinations prompt for the ambient background.

    Args:
        theme: World theme.
        mood:  Emotional tone.

    Returns:
        Prompt string ready for URL encoding.
    """
    return f"atmospheric {mood} {theme} backdrop, painterly"
