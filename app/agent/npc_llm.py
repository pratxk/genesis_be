"""LLM decision path for NPC conversations (NIM primary, OpenRouter fallback).

Separated from :mod:`app.agent.npc_runtime` so the runtime stays focused on the
perceive→retrieve→decide→reflect orchestration while this module owns prompt
construction and the provider call. ``llm_decide`` raises on any failure so the
runtime can fall back to a deterministic templated reply.
"""
from __future__ import annotations

import json

from app.schemas.world import NPC


def build_system_prompt(npc: NPC, memory_snippets: list[str]) -> str:
    """Build the system prompt from the NPC persona and past memory.

    Args:
        npc:             The NPC providing persona/role context.
        memory_snippets: Past conversation snippets to include for continuity.

    Returns:
        The system prompt string for the LLM.
    """
    memory_block = (
        "\n".join(memory_snippets)
        if memory_snippets
        else "(no prior conversation)"
    )

    return (
        f"You are {npc.name}, a {npc.role}.\n"
        f"Persona: {npc.persona}\n\n"
        f"Recent conversation memory:\n{memory_block}\n\n"
        "Reply in character. Be concise (1-3 sentences). "
        'Respond with JSON: {"reply": "...", "thought": "..."}'
    )


def _make_client(cfg):
    """Build an OpenAI-compatible client + model id from settings.

    Prefers NIM when a key is present, otherwise OpenRouter.

    Args:
        cfg: Application settings with API keys + model ids.

    Returns:
        Tuple of (client, model_id).
    """
    from openai import OpenAI

    if cfg.nim_api_key:
        client = OpenAI(api_key=cfg.nim_api_key, base_url=cfg.nim_base_url)
        return client, cfg.strong_model

    client = OpenAI(api_key=cfg.openrouter_api_key, base_url="https://openrouter.ai/api/v1")
    return client, cfg.openrouter_llm_model


def llm_decide(
    npc: NPC,
    message: str,
    memory_snippets: list[str],
    cfg,
) -> tuple[str, str | None, str]:
    """Generate an in-character reply via the configured LLM provider.

    Args:
        npc:             The NPC being addressed.
        message:         The player's input text.
        memory_snippets: Retrieved memory context for continuity.
        cfg:             Application settings with API keys.

    Returns:
        Tuple of (reply, thought, model_id).

    Raises:
        Exception: Propagated on API or JSON-parse failure so the caller can
            fall back to a templated reply.
    """
    client, model_id = _make_client(cfg)
    system = build_system_prompt(npc, memory_snippets)

    response = client.chat.completions.create(
        model=model_id,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": message},
        ],
        max_tokens=256,
        temperature=0.7,
    )
    raw = response.choices[0].message.content or ""

    parsed = json.loads(raw)
    return str(parsed.get("reply", "")), parsed.get("thought") or None, model_id
