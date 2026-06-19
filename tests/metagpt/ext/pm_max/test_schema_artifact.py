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


def test_artifact_kind_and_status_enums_cover_pm_max_outputs():
    schema = load_schema_module()

    assert schema.ArtifactKind.BRIEF.value == "brief"
    assert schema.ArtifactKind.RESEARCH.value == "research"
    assert schema.ArtifactKind.PRD.value == "prd"
    assert schema.ArtifactKind.ARCHITECTURE.value == "architecture"
    assert schema.ArtifactKind.EXECUTION.value == "execution"
    assert schema.ArtifactKind.QA.value == "qa"
    assert schema.ArtifactKind.DECISION_LOG.value == "decision_log"

    assert schema.ArtifactStatus.DRAFT.value == "draft"
    assert schema.ArtifactStatus.IN_REVIEW.value == "in_review"
    assert schema.ArtifactStatus.APPROVED.value == "approved"
    assert schema.ArtifactStatus.BLOCKED.value == "blocked"
    assert schema.ArtifactStatus.STALE.value == "stale"


def test_artifact_document_tracks_sections_approval_and_export_flags():
    schema = load_schema_module()
    updated_at = datetime(2026, 4, 27, 15, 30, tzinfo=UTC)

    artifact = schema.ArtifactDocument(
        artifact_id="prd-001",
        title="Core PRD",
        kind=schema.ArtifactKind.PRD,
        status=schema.ArtifactStatus.IN_REVIEW,
        sections=[schema.ArtifactSection(section_id="summary", heading="Summary", body="Build-ready scope.")],
        attributed_to=["Product Manager"],
        version=3,
        blockers=["Pricing unknown"],
        approval=schema.ApprovalMetadata(
            is_approved=False,
            approved_by="",
            approved_at=None,
        ),
        include_in_export=True,
        last_updated_at=updated_at,
        dependency_warnings=[
            schema.DependencyWarning(
                artifact_id="brief-001",
                message="Brief changed after PRD generation.",
            )
        ],
    )

    assert artifact.artifact_id == "prd-001"
    assert artifact.title == "Core PRD"
    assert artifact.sections[0].heading == "Summary"
    assert artifact.sections[0].body == "Build-ready scope."
    assert artifact.attributed_to == ["Product Manager"]
    assert artifact.version == 3
    assert artifact.blockers == ["Pricing unknown"]
    assert artifact.approval.is_approved is False
    assert artifact.include_in_export is True
    assert artifact.last_updated_at == updated_at
    assert artifact.dependency_warnings[0].artifact_id == "brief-001"


def test_artifact_document_defaults_to_current_timestamp_and_export_inclusion():
    schema = load_schema_module()

    artifact = schema.ArtifactDocument(
        artifact_id="brief-001",
        title="Brief",
        kind=schema.ArtifactKind.BRIEF,
    )

    assert artifact.status == schema.ArtifactStatus.DRAFT
    assert artifact.include_in_export is True
    assert artifact.last_updated_at is not None
