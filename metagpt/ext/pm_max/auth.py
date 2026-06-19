"""Authentication helpers for PM Max web access."""

import base64
import hashlib
import hmac
import json
import logging
import time
from dataclasses import dataclass
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from aiohttp import ClientError, ClientSession, web


USER_CONTEXT_KEY = "pm_max_user"
LOG = logging.getLogger("pm_max.auth")


def _load_local_observability():
    observability_path = Path(__file__).with_name("observability.py")
    spec = spec_from_file_location("pm_max_observability", observability_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


if __package__:
    from .observability import log_event
else:
    log_event = _load_local_observability().log_event


@dataclass(frozen=True)
class AuthUser:
    """Authenticated PM Max user context."""

    user_id: str
    email: str = ""


class AuthError(ValueError):
    """Stable authentication failure."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


def build_auth_middleware(config):
    """Build auth middleware from runtime configuration."""

    @web.middleware
    async def auth_middleware(request: web.Request, handler):
        if _is_public_path(request.path):
            return await handler(request)

        try:
            request[USER_CONTEXT_KEY] = await authenticate_request(request, config)
        except AuthError as error:
            return web.json_response(
                {"error": {"code": "unauthorized", "message": error.message}},
                status=401,
            )
        return await handler(request)

    return auth_middleware


async def authenticate_request(request: web.Request, config) -> AuthUser:
    """Authenticate one request."""
    if config.auth_mode == "disabled":
        return AuthUser(user_id="local-dev", email="")
    if config.auth_mode != "supabase":
        raise AuthError("Authentication is not configured.")

    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise AuthError("Authentication is required.")
    token = header.removeprefix("Bearer ").strip()

    if config.supabase_jwt_secret:
        return _authenticate_legacy_hs256_token(token, config.supabase_jwt_secret)

    if not config.supabase_url or not config.supabase_anon_key:
        log_event(
            LOG,
            "pm_max.supabase_auth_config_error",
            level="error",
            auth_mode=config.auth_mode,
            supabase_url=config.supabase_url,
        )
        raise AuthError("Authentication is not configured.")
    payload = await _verify_with_supabase_auth_server(token, config)
    user_id = str(payload.get("id") or payload.get("sub") or "").strip()
    if not user_id:
        raise AuthError("Authentication is required.")
    return AuthUser(user_id=user_id, email=str(payload.get("email") or ""))


def _authenticate_legacy_hs256_token(token: str, secret: str) -> AuthUser:
    payload = _decode_hs256_jwt(token, secret)
    user_id = str(payload.get("sub") or "").strip()
    if not user_id:
        raise AuthError("Authentication is required.")
    expires_at = payload.get("exp")
    if expires_at is not None and int(expires_at) < int(time.time()):
        raise AuthError("Session expired.")
    return AuthUser(user_id=user_id, email=str(payload.get("email") or ""))


async def _verify_with_supabase_auth_server(token: str, config) -> dict:
    url = f"{config.supabase_url.rstrip('/')}/auth/v1/user"
    headers = {
        "apikey": config.supabase_anon_key,
        "Authorization": f"Bearer {token}",
    }
    try:
        async with ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                if response.status != 200:
                    raise AuthError("Authentication is required.")
                return await response.json()
    except AuthError:
        raise
    except (ClientError, TimeoutError, ValueError) as error:
        raise AuthError("Authentication is required.") from error


def current_user(request: web.Request) -> AuthUser:
    """Return authenticated user stored on request."""
    user = request.get(USER_CONTEXT_KEY)
    if user is None:
        return AuthUser(user_id="local-dev")
    return user


def _decode_hs256_jwt(token: str, secret: str) -> dict:
    parts = token.split(".")
    if len(parts) != 3:
        raise AuthError("Authentication is required.")
    signing_input = ".".join(parts[:2]).encode("ascii")
    expected = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    actual = _b64_decode(parts[2])
    if not hmac.compare_digest(expected, actual):
        raise AuthError("Authentication is required.")
    header = json.loads(_b64_decode(parts[0]).decode("utf-8"))
    if header.get("alg") != "HS256":
        raise AuthError("Authentication is required.")
    return json.loads(_b64_decode(parts[1]).decode("utf-8"))


def _b64_decode(value: str) -> bytes:
    padded = value + "=" * (-len(value) % 4)
    try:
        return base64.urlsafe_b64decode(padded.encode("ascii"))
    except Exception as error:
        raise AuthError("Authentication is required.") from error


def _is_public_path(path: str) -> bool:
    return path in {"/", "/health"} or path.startswith("/static/")
