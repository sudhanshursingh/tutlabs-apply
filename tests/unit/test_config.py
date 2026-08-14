from jobpilot_core.config import Settings

def test_settings_load():
    settings = Settings()
    assert settings.ENVIRONMENT in ["development", "testing", "production"]
    assert settings.API_PORT > 0
    assert "sqlite" in settings.DATABASE_URL
