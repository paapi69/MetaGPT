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


def test_artifact_document_renders_markdown_from_sections():
    schema = load_schema_module()
    artifact = schema.ArtifactDocument(
        artifact_id="brief-001",
        title="Founder Brief",
        kind=schema.ArtifactKind.BRIEF,
        sections=[
            schema.ArtifactSection(
                section_id="problem",
                heading="Problem",
                body="Founders need build-ready scope.",
            ),
            schema.ArtifactSection(
                section_id="outcome",
                heading="Outcome",
                body="Generate PRD, architecture, and tasks.",
            ),
        ],
    )

    markdown = artifact.render_markdown()

    assert markdown.startswith("# Founder Brief")
    assert "## Problem" in markdown
    assert "Founders need build-ready scope." in markdown
    assert "## Outcome" in markdown
    assert "Generate PRD, architecture, and tasks." in markdown
