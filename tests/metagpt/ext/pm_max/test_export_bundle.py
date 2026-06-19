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


def artifact(schema, artifact_id, title, kind, include_in_export=True):
    return schema.ArtifactDocument(
        artifact_id=artifact_id,
        title=title,
        kind=kind,
        sections=[schema.ArtifactSection(section_id="summary", heading="Summary", body=f"{title} body.")],
        include_in_export=include_in_export,
    )


def test_export_bundle_manifest_respects_artifact_inclusion_flag(tmp_path):
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    store_module = load_module("pm_max_store", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)
    store.save_run(schema.RunSession(run_id="run-001", stage=schema.RunStage.EXPORT_READY))
    store.save_artifact("run-001", artifact(schema, "brief-001", "Brief", schema.ArtifactKind.BRIEF))
    store.save_artifact(
        "run-001",
        artifact(schema, "research-001", "Research", schema.ArtifactKind.RESEARCH, include_in_export=False),
    )

    manifest = store.assemble_export_bundle("run-001", bundle_id="bundle-001")

    assert manifest.bundle_id == "bundle-001"
    assert manifest.run_id == "run-001"
    assert manifest.included_artifact_ids == ["brief-001"]
    assert manifest.artifact_files == {"brief-001": "brief-001.md"}
    assert (tmp_path / "run-001" / "exports" / "bundle-001" / "manifest.json").exists()
    assert (tmp_path / "run-001" / "exports" / "bundle-001" / "brief-001.md").read_text(
        encoding="utf-8"
    ) == "# Brief\n\n## Summary\n\nBrief body."


def test_export_bundle_writes_handoff_pack_markdown(tmp_path):
    schema = load_module("pm_max_schema_handoff", SCHEMA_PATH)
    store_module = load_module("pm_max_store_handoff", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)
    store.save_run(schema.RunSession(run_id="run-001", stage=schema.RunStage.EXPORT_READY))
    store.save_artifact("run-001", artifact(schema, "brief-001", "Brief", schema.ArtifactKind.BRIEF))
    store.save_artifact("run-001", artifact(schema, "prd-001", "PRD", schema.ArtifactKind.PRD))

    manifest = store.assemble_export_bundle("run-001", bundle_id="bundle-001")
    handoff = tmp_path / "run-001" / "exports" / "bundle-001" / "handoff-pack.md"

    assert manifest.handoff_pack_file == "handoff-pack.md"
    assert handoff.exists()
    assert handoff.read_text(encoding="utf-8") == (
        "# PM Max Handoff Pack\n\n"
        "## Brief\n\n"
        "# Brief\n\n## Summary\n\nBrief body.\n\n"
        "## PRD\n\n"
        "# PRD\n\n## Summary\n\nPRD body."
    )


def test_export_bundle_blocks_when_run_is_missing(tmp_path):
    store_module = load_module("pm_max_store", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)

    try:
        store.assemble_export_bundle("missing-run", bundle_id="bundle-001")
    except store_module.PMMaxStoreError as error:
        assert str(error) == "Run missing-run was not found."
    else:
        raise AssertionError("Expected missing run to raise PMMaxStoreError")


def test_export_bundle_blocks_when_run_is_not_export_ready(tmp_path):
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    store_module = load_module("pm_max_store", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)
    store.save_run(schema.RunSession(run_id="run-001", stage=schema.RunStage.REVIEW))

    try:
        store.assemble_export_bundle("run-001", bundle_id="bundle-001")
    except store_module.PMMaxStoreError as error:
        assert str(error) == "Run run-001 is not export-ready."
    else:
        raise AssertionError("Expected non export-ready run to raise PMMaxStoreError")
