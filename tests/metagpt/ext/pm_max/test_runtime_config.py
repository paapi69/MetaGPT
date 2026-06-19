from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
CONFIG_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "config.py"
README_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "README.md"


def load_config_module():
    spec = spec_from_file_location("pm_max_config", CONFIG_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_runtime_config_defaults_to_local_development(monkeypatch):
    config = load_config_module()
    monkeypatch.delenv("PM_MAX_ENV", raising=False)
    monkeypatch.delenv("PM_MAX_HOST", raising=False)
    monkeypatch.delenv("PM_MAX_PORT", raising=False)
    monkeypatch.delenv("PORT", raising=False)

    settings = config.load_runtime_config()

    assert settings.environment == "development"
    assert settings.host == "127.0.0.1"
    assert settings.port == 8080
    assert settings.public_base_url == "http://127.0.0.1:8080"
    assert settings.auth_mode == "disabled"
    assert settings.storage_backend == "local"


def test_runtime_config_uses_render_port_and_public_host_in_production(monkeypatch):
    config = load_config_module()
    monkeypatch.setenv("PM_MAX_ENV", "production")
    monkeypatch.setenv("PORT", "10000")
    monkeypatch.delenv("PM_MAX_HOST", raising=False)
    monkeypatch.setenv("PM_MAX_PUBLIC_BASE_URL", "https://pm-max.onrender.com")
    monkeypatch.setenv("PM_MAX_AUTH_MODE", "supabase")
    monkeypatch.setenv("PM_MAX_STORAGE_BACKEND", "supabase")
    monkeypatch.setenv("PM_MAX_SUPABASE_ANON_KEY", "sb_publishable_test")
    monkeypatch.setenv("PM_MAX_SUPABASE_SECRET_KEY", "sb_secret_test")

    settings = config.load_runtime_config()

    assert settings.environment == "production"
    assert settings.host == "0.0.0.0"
    assert settings.port == 10000
    assert settings.public_base_url == "https://pm-max.onrender.com"
    assert settings.auth_mode == "supabase"
    assert settings.storage_backend == "supabase"
    assert settings.supabase_anon_key == "sb_publishable_test"
    assert settings.supabase_secret_key == "sb_secret_test"


def test_runtime_config_rejects_invalid_port(monkeypatch):
    config = load_config_module()
    monkeypatch.setenv("PM_MAX_PORT", "not-a-port")

    try:
        config.load_runtime_config()
    except config.PMMaxConfigError as error:
        assert str(error) == "PM_MAX_PORT must be an integer."
    else:
        raise AssertionError("Expected invalid port to raise PMMaxConfigError")


def test_runtime_configuration_is_documented():
    content = README_PATH.read_text(encoding="utf-8")

    assert "Runtime Configuration" in content
    assert "PM_MAX_ENV" in content
    assert "PM_MAX_HOST" in content
    assert "PM_MAX_PORT" in content
    assert "PORT" in content
    assert "PM_MAX_PUBLIC_BASE_URL" in content
    assert "PM_MAX_AUTH_MODE" in content
    assert "PM_MAX_STORAGE_BACKEND" in content
    assert "PM_MAX_SUPABASE_URL" in content
    assert "PM_MAX_SUPABASE_ANON_KEY" in content
    assert "PM_MAX_SUPABASE_SECRET_KEY" in content
    assert "PM_MAX_SUPABASE_JWT_SECRET" in content
