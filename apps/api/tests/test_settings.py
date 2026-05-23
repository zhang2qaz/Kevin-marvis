from src.settings import Settings


ENV_KEYS = [
    "APP_NAME",
    "APP_ENV",
    "APP_HOST",
    "APP_PORT",
    "APP_VERSION",
    "DATA_DIR",
    "DATABASE_URL",
    "ALLOWLIST_DIRS",
    "USER_ALLOWLIST",
]


def test_settings_defaults(monkeypatch):
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)

    settings = Settings(_env_file=None)

    assert settings.app_name == "KevinHomeAIOS"
    assert settings.app_env == "local"
    assert settings.app_host == "127.0.0.1"
    assert settings.app_port == 8765
    assert settings.app_version == "0.1.0"
    assert settings.home_assistant_mock is True
    assert settings.llm_provider == "none"
    assert settings.confirmation_required is True


def test_allowlist_dirs_parse_semicolon_env(monkeypatch):
    monkeypatch.setenv("ALLOWLIST_DIRS", "/tmp/HomeAI;/tmp/KevinHomeLab")

    settings = Settings(_env_file=None)

    assert settings.allowlist_dirs == ["/tmp/HomeAI", "/tmp/KevinHomeLab"]

