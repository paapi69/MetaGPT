"""Structured logging helpers for PM Max operations."""

import json
from datetime import datetime, timezone
from typing import Any


REDACTED = "[redacted]"
SENSITIVE_KEY_PARTS = ("authorization", "secret", "token", "password", "api_key")


def build_log_event(event: str, level: str = "info", **fields: Any) -> dict[str, Any]:
    """Build a JSON-ready structured log event with recursive secret redaction."""
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "level": level,
        "event": event,
    }
    payload.update(_redact_mapping(fields))
    return payload


def log_event(logger, event: str, level: str = "info", **fields: Any) -> None:
    """Emit one structured log line through a standard-library logger."""
    payload = build_log_event(event, level=level, **fields)
    message = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    log_method = getattr(logger, level, None) or getattr(logger, "info")
    log_method(message)


def _redact_mapping(value: dict[str, Any]) -> dict[str, Any]:
    return {
        key: REDACTED if _is_sensitive_key(key) else _redact_value(raw_value)
        for key, raw_value in value.items()
    }


def _redact_value(value: Any) -> Any:
    if isinstance(value, dict):
        return _redact_mapping(value)
    if isinstance(value, list):
        return [_redact_value(item) for item in value]
    if isinstance(value, tuple):
        return [_redact_value(item) for item in value]
    return value


def _is_sensitive_key(key: str) -> bool:
    lowered = key.lower()
    return any(part in lowered for part in SENSITIVE_KEY_PARTS)
