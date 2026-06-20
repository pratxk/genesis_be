"""NPC conversation runtime: perceive → retrieve → decide → reflect.

Pipeline for each player message:
1. **Perceive** — extract NPC persona, role, greeting, and the player message.
2. **Remember** — retrieve up to K relevant past snippets from memory.
3. **Decide** — call the LLM with persona + memory + message; fall back to a
   deterministic template when no key is present or the call fails.
4. **Write back** — append both the player message and NPC reply to memory.

Never raises; the fallback path guarantees a reply even with an empty ``.env``.
"""
from __future__ import annotations

from app.core.config import get_settings  # imported at module level for patching
from app.rag import memory
from app.schemas.world import NPC, World

_MEMORY_K = 5
_FALLBACK_MODEL = "fallback"


def converse(world: World, npc: NPC, message: str) -> dict:
    """Run one conversation turn between the player and *npc*.

    Executes the full perceive→retrieve→decide→reflect pipeline.  Returns a
    dict shaped like :class:`~app.schemas.play.SayResponse`.

    Args:
        world:   The world context (provides world_id for scoped memory).
        npc:     The NPC being addressed (provides persona, role, greeting).
        message: The player's input text.

    Returns:
        Dict with keys: ``reply`` (str), ``thought`` (str | None),
        ``model`` (str), ``memory_used`` (list[str]).
    """
    # 1. Perceive
    world_id = world.id
    npc_id = npc.id
    memory_snippets = memory.retrieve(world_id, npc_id, message, k=_MEMORY_K)

    # 2. Decide — try LLM, fall back to template
    reply, thought, model = _decide(npc, message, memory_snippets)

    # 3. Write back (best-effort — never raises)
    try:
        memory.write(world_id, npc_id, "player", message)
        memory.write(world_id, npc_id, "npc", reply)
    except Exception:
        pass

    return {
        "reply": reply,
        "thought": thought,
        "model": model,
        "memory_used": memory_snippets,
    }


def _decide(
    npc: NPC,
    message: str,
    memory_snippets: list[str],
) -> tuple[str, str | None, str]:
    """Choose a reply via LLM or deterministic fallback.

    Args:
        npc:             The NPC being addressed.
        message:         Player's input text.
        memory_snippets: Retrieved memory context snippets.

    Returns:
        Tuple of (reply, thought, model_id).
    """
    cfg = get_settings()
    has_nim = bool(cfg.nim_api_key)
    has_openrouter = bool(cfg.openrouter_api_key)

    if has_nim or has_openrouter:
        try:
            return _llm_decide(npc, message, memory_snippets, cfg)
        except Exception:
            pass

    return _fallback_decide(npc, message)


def _build_system_prompt(npc: NPC, memory_snippets: list[str]) -> str:
    """Build the system prompt from the NPC persona and past memory.

    Args:
        npc:             The NPC providing persona/role context.
        memory_snippets: Past conversation snippets to include.

    Returns:
        System prompt string for the LLM.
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


def _llm_decide(
    npc: NPC,
    message: str,
    memory_snippets: list[str],
    cfg: object,
) -> tuple[str, str | None, str]:
    """Attempt an LLM reply via NIM or OpenRouter.

    Args:
        npc:             The NPC being addressed.
        message:         Player's input text.
        memory_snippets: Retrieved memory context.
        cfg:             Application settings with API keys.

    Returns:
        Tuple of (reply, thought, model_id).

    Raises:
        Exception: Propagated on API or parse failure so caller can fall back.
    """
    import json
    from openai import OpenAI

    if cfg.nim_api_key:
        client = OpenAI(api_key=cfg.nim_api_key, base_url=cfg.nim_base_url)
        model_id = cfg.strong_model
    else:
        client = OpenAI(
            api_key=cfg.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
        )
        model_id = cfg.openrouter_llm_model

    system = _build_system_prompt(npc, memory_snippets)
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
    return (
        str(parsed.get("reply", "")),
        parsed.get("thought") or None,
        model_id,
    )


def _fallback_decide(
    npc: NPC,
    message: str,
) -> tuple[str, None, str]:
    """Return a templated in-character reply without calling any LLM.

    Uses the NPC's greeting as a persona anchor so the reply feels consistent
    with the character's established voice.

    Args:
        npc:     The NPC being addressed.
        message: Player's input text (used for length-based branching).

    Returns:
        Tuple of (reply, None, "fallback").
    """
    greeting = npc.greeting or f"I am {npc.name}."
    role = npc.role

    if "?" in message:
        reply = f"{greeting} As a {role}, I find your question... curious."
    else:
        reply = f"{greeting} Remember who you are dealing with."

    return reply, None, _FALLBACK_MODEL
