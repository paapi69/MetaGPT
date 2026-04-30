import base64
import hashlib
import hmac
import json
import time
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest
from aiohttp.test_utils import TestClient, TestServer


REPO_ROOT = Path(__file__).resolve().parents[4]
APP_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "web" / "app.py"
AUTH_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "auth.py"
CONFIG_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "config.py"


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def supabase_config():
    config = load_module("pm_max_config_auth", CONFIG_PATH)
    return config.PMMaxRuntimeConfig(
        auth_mode="supabase",
        supabase_url="https://example.supabase.co",
        supabase_jwt_secret="test-secret",
    )


def auth_headers(user_id: str, secret: str = "test-secret", exp: int | None = None) -> dict[str, str]:
    token = _jwt({"sub": user_id, "email": f"{user_id}@example.com", "exp": exp or int(time.time()) + 3600}, secret)
    return {"Authorization": f"Bearer {token}"}


def supabase_auth_server_config():
    config = load_module("pm_max_config_auth_server", CONFIG_PATH)
    return config.PMMaxRuntimeConfig(
        auth_mode="supabase",
        supabase_url="https://example.supabase.co",
        supabase_anon_key="sb_publishable_test",
    )


@pytest.mark.asyncio
async def test_supabase_auth_mode_allows_shell_but_blocks_unauthenticated_api():
    app_module = load_module("pm_max_web_app_auth_block", APP_PATH)
    app = app_module.create_app(config=supabase_config())

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            shell_response = await client.get("/")
            api_response = await client.get("/api/runs/current")
            shell_text = await shell_response.text()

            assert shell_response.status == 200
            assert 'id="auth-gate"' in shell_text
            assert api_response.status == 401
            assert await api_response.json() == {
                "error": {"code": "unauthorized", "message": "Authentication is required."}
            }


@pytest.mark.asyncio
async def test_authenticated_user_can_create_and_resume_own_run():
    app_module = load_module("pm_max_web_app_auth_resume", APP_PATH)
    app = app_module.create_app(config=supabase_config())

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            response = await client.post(
                "/api/runs",
                headers=auth_headers("user-001"),
                json={"run_id": "run-owned", "initial_prompt": "Build a SaaS."},
            )
            payload = await response.json()
            fetch_response = await client.get("/api/runs/run-owned", headers=auth_headers("user-001"))
            fetched = await fetch_response.json()

            assert response.status == 201
            assert payload["run"]["run_id"] == "run-owned"
            assert fetch_response.status == 200
            assert fetched["run"]["run_id"] == "run-owned"


@pytest.mark.asyncio
async def test_authenticated_user_cannot_access_another_users_run():
    app_module = load_module("pm_max_web_app_auth_scope", APP_PATH)
    app = app_module.create_app(config=supabase_config())

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                headers=auth_headers("owner-001"),
                json={"run_id": "run-private", "initial_prompt": "Build a private SaaS."},
            )

            response = await client.get("/api/runs/run-private", headers=auth_headers("intruder-001"))

            assert response.status == 404
            assert await response.json() == {
                "error": {"code": "not_found", "message": "Run run-private was not found."}
            }


@pytest.mark.asyncio
async def test_expired_supabase_session_returns_stable_auth_error():
    app_module = load_module("pm_max_web_app_auth_expired", APP_PATH)
    app = app_module.create_app(config=supabase_config())

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            response = await client.get("/api/runs/current", headers=auth_headers("user-001", exp=1))

            assert response.status == 401
            assert await response.json() == {
                "error": {"code": "unauthorized", "message": "Session expired."}
            }


@pytest.mark.asyncio
async def test_supabase_auth_server_verification_uses_publishable_key_when_jwt_secret_is_absent(monkeypatch):
    auth = load_module("pm_max_auth_server_verify", AUTH_PATH)
    request = FakeRequest({"Authorization": "Bearer user-access-token"})
    config = supabase_auth_server_config()
    calls = []

    async def fake_verify(token, runtime_config):
        calls.append((token, runtime_config.supabase_anon_key, runtime_config.supabase_url))
        return {"id": "user-remote", "email": "remote@example.com"}

    monkeypatch.setattr(auth, "_verify_with_supabase_auth_server", fake_verify)

    user = await auth.authenticate_request(request, config)

    assert user.user_id == "user-remote"
    assert user.email == "remote@example.com"
    assert calls == [("user-access-token", "sb_publishable_test", "https://example.supabase.co")]


@pytest.mark.asyncio
async def test_supabase_auth_server_verification_requires_url_and_publishable_key():
    auth = load_module("pm_max_auth_server_config_error", AUTH_PATH)
    config = load_module("pm_max_config_missing_auth_server", CONFIG_PATH)
    request = FakeRequest({"Authorization": "Bearer user-access-token"})

    try:
        await auth.authenticate_request(request, config.PMMaxRuntimeConfig(auth_mode="supabase"))
    except auth.AuthError as error:
        assert str(error) == "Authentication is not configured."
    else:
        raise AssertionError("Expected missing Supabase auth server config to raise AuthError")


class FakeRequest:
    def __init__(self, headers: dict[str, str]):
        self.headers = headers


def _jwt(payload: dict, secret: str) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    signing_input = ".".join([_b64_json(header), _b64_json(payload)])
    signature = hmac.new(secret.encode("utf-8"), signing_input.encode("ascii"), hashlib.sha256).digest()
    return f"{signing_input}.{_b64(signature)}"


def _b64_json(payload: dict) -> str:
    return _b64(json.dumps(payload, separators=(",", ":")).encode("utf-8"))


def _b64(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")
