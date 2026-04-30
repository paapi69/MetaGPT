from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer


REPO_ROOT = Path(__file__).resolve().parents[4]
APP_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "web" / "app.py"
CONFIG_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "config.py"


def load_app_module():
    spec = spec_from_file_location("pm_max_web_app", APP_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def load_config_module():
    spec = spec_from_file_location("pm_max_config", CONFIG_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.mark.asyncio
async def test_create_app_serves_health_shell_and_static_assets():
    app_module = load_app_module()
    app = app_module.create_app()

    assert isinstance(app, web.Application)

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            health_response = await client.get("/health")
            assert health_response.status == 200
            assert await health_response.json() == {"status": "ok", "product": "pm_max"}

            index_response = await client.get("/")
            index_text = await index_response.text()
            assert index_response.status == 200
            assert "PM Max" in index_text
            assert "Current Run" in index_text

            css_response = await client.get("/static/app.css")
            assert css_response.status == 200

            js_response = await client.get("/static/app.js")
            assert js_response.status == 200


@pytest.mark.asyncio
async def test_create_app_stores_runtime_config_and_applies_static_cache_headers():
    app_module = load_app_module()
    config_module = load_config_module()
    config = config_module.PMMaxRuntimeConfig(
        environment="production",
        host="0.0.0.0",
        port=10000,
        public_base_url="https://pm-max.onrender.com",
        static_cache_seconds=3600,
    )
    app = app_module.create_app(config=config)

    assert app[app_module.RUNTIME_CONFIG_KEY].public_base_url == "https://pm-max.onrender.com"

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            css_response = await client.get("/static/app.css")

            assert css_response.status == 200
            assert css_response.headers["Cache-Control"] == "public, max-age=3600"


@pytest.mark.asyncio
async def test_health_exposes_public_supabase_auth_config_without_secrets():
    app_module = load_app_module()
    config_module = load_config_module()
    config = config_module.PMMaxRuntimeConfig(
        auth_mode="supabase",
        supabase_url="https://example.supabase.co",
        supabase_anon_key="sb_publishable_test",
        supabase_secret_key="sb_secret_test",
        supabase_jwt_secret="legacy-secret",
    )
    app = app_module.create_app(config=config)

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            response = await client.get("/health")
            payload = await response.json()

            assert response.status == 200
            assert payload["auth"] == {
                "mode": "supabase",
                "supabase_url": "https://example.supabase.co",
                "supabase_anon_key": "sb_publishable_test",
            }
            assert "sb_secret_test" not in str(payload)
            assert "legacy-secret" not in str(payload)
