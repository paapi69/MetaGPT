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


def test_run_session_serialization_shape():
    schema = load_schema_module()
    timestamp = datetime(2026, 4, 27, 16, 0, tzinfo=UTC)
    run = schema.RunSession(
        run_id="run-001",
        stage=schema.RunStage.RESEARCH,
        artifact_refs=[schema.ArtifactReference(artifact_id="brief-001", label="Brief")],
        metadata=schema.RunMetadata(
            title="Founding brief",
            initial_prompt="Help me scope SaaS",
            owner_id="user-123",
            session_id="session-001",
            tags=["saas"],
        ),
        created_at=timestamp,
        updated_at=timestamp,
        last_resumed_at=timestamp,
        exported_at=None,
    )

    payload = run.model_dump(mode="json")

    assert payload == {
        "run_id": "run-001",
        "stage": "research",
        "artifact_refs": [{"artifact_id": "brief-001", "label": "Brief"}],
        "metadata": {
            "title": "Founding brief",
            "initial_prompt": "Help me scope SaaS",
            "owner_id": "user-123",
            "session_id": "session-001",
            "tags": ["saas"],
        },
            "research": {
                "mode": "none",
                "is_required": False,
                "completed": True,
                "requested_topics": [],
                "reasons": [],
                "findings": [],
            },
            "clarification": {
                "answers": [],
            },
            "activity": {
                "current_job": None,
                "completed_jobs": [],
            "failed_jobs": [],
        },
        "created_at": "2026-04-27T16:00:00Z",
        "updated_at": "2026-04-27T16:00:00Z",
        "last_resumed_at": "2026-04-27T16:00:00Z",
        "exported_at": None,
    }


def test_artifact_serialization_shape():
    schema = load_schema_module()
    timestamp = datetime(2026, 4, 27, 16, 30, tzinfo=UTC)
    artifact = schema.ArtifactDocument(
        artifact_id="prd-001",
        title="PRD",
        kind=schema.ArtifactKind.PRD,
        status=schema.ArtifactStatus.APPROVED,
        sections=[schema.ArtifactSection(section_id="scope", heading="Scope", body="Scope text")],
        attributed_to=["Product Manager"],
        version=2,
        blockers=[],
        approval=schema.ApprovalMetadata(
            is_approved=True,
            approved_by="sahil",
            approved_at=timestamp,
        ),
        include_in_export=True,
        last_updated_at=timestamp,
        dependency_warnings=[],
    )

    payload = artifact.model_dump(mode="json")

    assert payload["artifact_id"] == "prd-001"
    assert payload["title"] == "PRD"
    assert payload["kind"] == "prd"
    assert payload["status"] == "approved"
    assert payload["sections"] == [{"section_id": "scope", "heading": "Scope", "body": "Scope text"}]
    assert payload["attributed_to"] == ["Product Manager"]
    assert payload["version"] == 2
    assert payload["approval"] == {
        "is_approved": True,
        "approved_by": "sahil",
        "approved_at": "2026-04-27T16:30:00Z",
    }
    assert payload["include_in_export"] is True
    assert payload["last_updated_at"] == "2026-04-27T16:30:00Z"


def test_approval_metadata_serialization_shape():
    schema = load_schema_module()
    timestamp = datetime(2026, 4, 27, 17, 0, tzinfo=UTC)
    approval = schema.ApprovalMetadata(
        is_approved=True,
        approved_by="reviewer-1",
        approved_at=timestamp,
    )

    assert approval.model_dump(mode="json") == {
        "is_approved": True,
        "approved_by": "reviewer-1",
        "approved_at": "2026-04-27T17:00:00Z",
    }


def test_export_metadata_serialization_shape():
    schema = load_schema_module()
    timestamp = datetime(2026, 4, 27, 17, 30, tzinfo=UTC)
    export = schema.ExportMetadata(
        bundle_id="bundle-001",
        exported_at=timestamp,
        included_artifact_ids=["brief-001", "prd-001"],
        format="markdown",
    )

    assert export.model_dump(mode="json") == {
        "bundle_id": "bundle-001",
        "exported_at": "2026-04-27T17:30:00Z",
        "included_artifact_ids": ["brief-001", "prd-001"],
        "format": "markdown",
    }
