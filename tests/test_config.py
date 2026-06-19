from app.core.config import Settings, get_settings


def test_defaults_load_without_env():
    s = Settings(_env_file=None)
    assert s.port == 7860
    assert s.image_provider == "pollinations"
    assert s.audio_enabled is False
    assert s.world_seed == 1234
    assert s.qdrant_url.startswith("http")
    # Optional secrets degrade gracefully (blank, not crash).
    assert s.nim_api_key == ""
    assert s.database_url == ""


def test_get_settings_is_cached():
    assert get_settings() is get_settings()
