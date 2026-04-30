from datetime import UTC, datetime
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
SCHEMA_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "schema.py"
STORE_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "store.py"


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def sample_artifact(schema, artifact_id="prd-001", include_in_export=True):
    return schema.ArtifactDocument(
        artifact_id=artifact_id,
        title="PRD",
        kind=schema.ArtifactKind.PRD,
        sections=[schema.ArtifactSection(section_id="scope", heading="Scope", body="Founder-only MVP.")],
        include_in_export=include_in_export,
    )


def test_store_saves_and_loads_run_metadata(tmp_path):
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    store_module = load_module("pm_max_store", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)
    run = schema.RunSession(
        run_id="run-001",
        stage=schema.RunStage.SYNTHESIS,
        metadata=schema.RunMetadata(title="Founder SaaS"),
    )

    store.save_run(run)
    loaded = store.load_run("run-001")

    assert (tmp_path / "run-001" / "run.json").exists()
    assert loaded.run_id == "run-001"
    assert loaded.stage == schema.RunStage.SYNTHESIS
    assert loaded.metadata.title == "Founder SaaS"


def test_store_saves_artifact_json_and_markdown(tmp_path):
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    store_module = load_module("pm_max_store", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)
    artifact = sample_artifact(schema)

    store.save_artifact("run-001", artifact)
    loaded = store.load_artifact("run-001", "prd-001")

    assert (tmp_path / "run-001" / "artifacts" / "prd-001.json").exists()
    assert (tmp_path / "run-001" / "markdown" / "prd-001.md").read_text(encoding="utf-8") == (
        "# PRD\n\n## Scope\n\nFounder-only MVP."
    )
    assert loaded.artifact_id == "prd-001"
    assert loaded.sections[0].body == "Founder-only MVP."


def test_store_lists_artifacts_by_run(tmp_path):
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    store_module = load_module("pm_max_store", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)
    store.save_artifact("run-001", sample_artifact(schema, artifact_id="prd-001"))
    store.save_artifact("run-001", sample_artifact(schema, artifact_id="prd-002"))

    artifacts = store.load_artifacts("run-001")

    assert [artifact.artifact_id for artifact in artifacts] == ["prd-001", "prd-002"]


def test_revision_increments_version_resets_approval_and_preserves_prior_version(tmp_path):
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    store_module = load_module("pm_max_store", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)
    approved_at = datetime(2026, 4, 28, 9, 0, tzinfo=UTC)
    artifact = sample_artifact(schema)
    artifact.version = 1
    artifact.status = schema.ArtifactStatus.APPROVED
    artifact.approval = schema.ApprovalMetadata(
        is_approved=True,
        approved_by="sahil",
        approved_at=approved_at,
    )
    store.save_artifact("run-001", artifact)

    revised = store.revise_artifact(
        "run-001",
        "prd-001",
        sections=[schema.ArtifactSection(section_id="scope", heading="Scope", body="Revised scope.")],
    )

    prior = store.load_artifact_version("run-001", "prd-001", 1)
    assert revised.version == 2
    assert revised.status == schema.ArtifactStatus.DRAFT
    assert revised.approval.is_approved is False
    assert revised.sections[0].body == "Revised scope."
    assert prior.approval.is_approved is True
    assert prior.approval.approved_by == "sahil"


def test_missing_run_or_artifact_raises_visible_store_error(tmp_path):
    store_module = load_module("pm_max_store", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)

    try:
        store.load_run("missing-run")
    except store_module.PMMaxStoreError as error:
        assert str(error) == "Run missing-run was not found."
    else:
        raise AssertionError("Expected missing run to raise PMMaxStoreError")

    try:
        store.load_artifact("missing-run", "missing-artifact")
    except store_module.PMMaxStoreError as error:
        assert str(error) == "Artifact missing-artifact for run missing-run was not found."
    else:
        raise AssertionError("Expected missing artifact to raise PMMaxStoreError")
