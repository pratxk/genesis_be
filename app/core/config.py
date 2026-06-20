"""Central settings, loaded from environment (.env locally, Secrets on HF).

All secrets are optional strings that default to ``""``; the application
degrades gracefully when they are absent (fallback generation, no Qdrant/PG).
"""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application-wide configuration, populated from the process environment.

    Pydantic-settings reads values from (in priority order): the process
    environment, then the ``.env`` file, then the field defaults below.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # ------------------------------------------------------------------
    # LLM / VLM — NVIDIA NIM (primary)
    # ------------------------------------------------------------------
    nim_api_key: str = ""
    nim_base_url: str = "https://integrate.api.nvidia.com/v1"
    strong_model: str = "meta/llama-3.3-70b-instruct"
    cheap_model: str = "meta/llama-3.1-8b-instruct"
    vlm_model: str = "meta/llama-3.2-11b-vision-instruct"
    embed_model: str = "nvidia/nv-embedqa-e5-v5"
    rerank_model: str = "nvidia/rerank-qa-mistral-4b"
    rerank_url: str = "https://ai.api.nvidia.com/v1/retrieval/nvidia/reranking"

    # ------------------------------------------------------------------
    # OpenRouter (fallback LLM provider)
    # ------------------------------------------------------------------
    openrouter_api_key: str = ""
    openrouter_llm_model: str = "deepseek/deepseek-v4-flash:free"
    openrouter_vlm_model: str = "google/gemma-4-31b-it:free"

    # ------------------------------------------------------------------
    # Qdrant vector store
    # ------------------------------------------------------------------
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    qdrant_npc_collection: str = "npc_memory"
    qdrant_lore_collection: str = "lore_library"

    # ------------------------------------------------------------------
    # Postgres (Supabase session pooler)
    # ------------------------------------------------------------------
    database_url: str = ""

    # ------------------------------------------------------------------
    # Generation guardrails + providers
    # ------------------------------------------------------------------
    image_provider: str = "pollinations"
    audio_enabled: bool = False
    world_seed: int = 1234
    max_gen_tokens: int = 120_000
    max_gen_seconds: int = 180
    max_assets: int = 12
    npc_tick_budget: int = 6
    npc_near_radius: int = 6
    object_store_dir: str = "./data/worlds"

    # ------------------------------------------------------------------
    # Runtime
    # ------------------------------------------------------------------
    port: int = 7860


@lru_cache
def get_settings() -> Settings:
    """Return the cached singleton :class:`Settings` instance.

    The result is cached via :func:`functools.lru_cache` so the settings
    object is only constructed once per process.

    Returns:
        Application-wide :class:`Settings`.
    """
    return Settings()
