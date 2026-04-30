from datetime import UTC, datetime
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
SCHEMA_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "schema.py"


def load_schema_module():
    spec = spec_from_file_location("pm_max_schema", SCHEMA_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_run_stage_supports_full_pm_max_workflow():
    schema = load_schema_module()

    assert schema.RunStage.INTAKE.value == "intake"
    assert schema.RunStage.CLARIFICATION.value == "clarification"
    assert schema.RunStage.RESEARCH.value == "research"
    assert schema.RunStage.SYNTHESIS.value == "synthesis"
    assert schema.RunStage.GENERATION.value == "generation"
    assert schema.RunStage.REVIEW.value == "review"
    assert schema.RunStage.EXPORT_READY.value == "export_ready"
    assert schema.RunStage.EXPORTED.value == "exported"


def test_run_session_tracks_artifacts_metadata_and_timestamps():
    schema = load_schema_module()
    created_at = datetime(2026, 4, 27, 12, 0, tzinfo=UTC)

    run = schema.RunSession(
        run_id="run-001",
        artifact_refs=[schema.ArtifactReference(artifact_id="brief-001", label="Brief")],
        metadata=schema.RunMetadata(
            title="Clarify founder idea",
            initial_prompt="Build me a SaaS app",
            owner_id="user-123",
            tags=["saas", "mvp"],
        ),
        created_at=created_at,
        updated_at=created_at,
        last_resumed_at=created_at,
    )

    assert run.stage == schema.RunStage.INTAKE
    assert run.artifact_refs[0].artifact_id == "brief-001"
    assert run.metadata.title == "Clarify founder idea"
    assert run.metadata.initial_prompt == "Build me a SaaS app"
    assert run.metadata.owner_id == "user-123"
    assert run.metadata.tags == ["saas", "mvp"]
    assert run.created_at == created_at
    assert run.updated_at == created_at
    assert run.last_resumed_at == created_at
    assert run.exported_at is None


def test_run_session_supports_exported_end_state():
    schema = load_schema_module()
    exported_at = datetime(2026, 4, 27, 14, 0, tzinfo=UTC)

    run = schema.RunSession(
        run_id="run-exported",
        stage=schema.RunStage.EXPORTED,
        exported_at=exported_at,
    )

    assert run.stage == schema.RunStage.EXPORTED
    assert run.exported_at == exported_at
