import json
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
OBSERVABILITY_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "observability.py"
ROUTES_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "web" / "routes.py"
SERVER_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "web" / "server.py"


def load_observability_module():
    spec = spec_from_file_location("pm_max_observability_test", OBSERVABILITY_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_build_log_event_returns_json_ready_structured_payload():
    observability = load_observability_module()

    event = observability.build_log_event(
        "pm_max.run_failed",
        level="error",
        run_id="run-001",
        stage="generation",
        detail={"reason": "model timeout"},
    )

    assert event["event"] == "pm_max.run_failed"
    assert event["level"] == "error"
    assert event["run_id"] == "run-001"
    assert event["stage"] == "generation"
    assert event["detail"] == {"reason": "model timeout"}
    assert event["timestamp"].endswith("Z")
    json.dumps(event)


def test_build_log_event_redacts_secret_values_recursively():
    observability = load_observability_module()

    event = observability.build_log_event(
        "pm_max.config",
        authorization="Bearer test-token",
        supabase_jwt_secret="secret-value",
        nested={
            "PM_MAX_SUPABASE_JWT_SECRET": "another-secret",
            "safe": "visible",
        },
    )

    assert event["authorization"] == "[redacted]"
    assert event["supabase_jwt_secret"] == "[redacted]"
    assert event["nested"]["PM_MAX_SUPABASE_JWT_SECRET"] == "[redacted]"
    assert event["nested"]["safe"] == "visible"


def test_log_event_emits_single_json_line_to_logger():
    observability = load_observability_module()
    logger = CapturingLogger()

    observability.log_event(logger, "pm_max.export_failed", level="error", run_id="run-001")

    assert len(logger.lines) == 1
    payload = json.loads(logger.lines[0])
    assert payload["event"] == "pm_max.export_failed"
    assert payload["level"] == "error"
    assert payload["run_id"] == "run-001"


def test_routes_log_run_generation_research_and_export_failures():
    source = ROUTES_PATH.read_text(encoding="utf-8")

    assert "pm_max.research_failed" in source
    assert "pm_max.generation_failed" in source
    assert "pm_max.export_blocked" in source


def test_server_logs_startup_and_config_errors():
    source = SERVER_PATH.read_text(encoding="utf-8")

    assert "pm_max.startup" in source
    assert "pm_max.config_error" in source


class CapturingLogger:
    def __init__(self):
        self.lines = []

    def error(self, message):
        self.lines.append(message)
