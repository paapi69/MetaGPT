"""Runtime configuration for PM Max."""

import os

from pydantic import BaseModel


class PMMaxConfigError(ValueError):
    """Visible runtime configuration error."""


class PMMaxRuntimeConfig(BaseModel):
    """Environment-derived PM Max runtime settings."""

    environment: str = "development"
    host: str = "127.0.0.1"
    port: int = 8080
    public_base_url: str = "http://127.0.0.1:8080"
    auth_mode: str = "disabled"
    storage_backend: str = "local"
    static_cache_seconds: int = 0
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_secret_key: str = ""
    supabase_jwt_secret: str = ""


def load_runtime_config(environ: dict[str, str] | None = None) -> PMMaxRuntimeConfig:
    """Load PM Max runtime settings from environment variables."""
    env = environ or os.environ
    environment = env.get("PM_MAX_ENV", "development").strip().lower() or "development"
    host = env.get("PM_MAX_HOST") or ("0.0.0.0" if environment == "production" else "127.0.0.1")
    port = _parse_port(env)
    public_base_url = env.get("PM_MAX_PUBLIC_BASE_URL") or f"http://{host}:{port}"

    return PMMaxRuntimeConfig(
        environment=environment,
        host=host,
        port=port,
        public_base_url=public_base_url,
        auth_mode=env.get("PM_MAX_AUTH_MODE", "disabled").strip().lower() or "disabled",
        storage_backend=env.get("PM_MAX_STORAGE_BACKEND", "local").strip().lower() or "local",
        static_cache_seconds=_parse_int(env, "PM_MAX_STATIC_CACHE_SECONDS", 0),
        supabase_url=env.get("PM_MAX_SUPABASE_URL", "").strip(),
        supabase_anon_key=env.get("PM_MAX_SUPABASE_ANON_KEY", "").strip(),
        supabase_secret_key=env.get("PM_MAX_SUPABASE_SECRET_KEY", "").strip(),
        supabase_jwt_secret=env.get("PM_MAX_SUPABASE_JWT_SECRET", "").strip(),
    )


def _parse_port(env: dict[str, str]) -> int:
    raw_port = env.get("PM_MAX_PORT") or env.get("PORT") or "8080"
    try:
        return int(raw_port)
    except ValueError as error:
        source = "PM_MAX_PORT" if env.get("PM_MAX_PORT") else "PORT"
        raise PMMaxConfigError(f"{source} must be an integer.") from error


def _parse_int(env: dict[str, str], key: str, default: int) -> int:
    raw_value = env.get(key)
    if raw_value is None:
        return default
    try:
        return int(raw_value)
    except ValueError as error:
        raise PMMaxConfigError(f"{key} must be an integer.") from error
