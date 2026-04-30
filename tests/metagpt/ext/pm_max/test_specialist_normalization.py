from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[4]
AGENTS_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "agents.py"
SCHEMA_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "schema.py"


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_normalize_product_manager_output_to_prd_artifact():
    agents = load_module("pm_max_agents", AGENTS_PATH)
    schema = load_module("pm_max_schema", SCHEMA_PATH)

    result = agents.AgentResult(
        run_id="run-001",
        role=agents.AgentRole.PRODUCT_MANAGER,
        content="## Goals\nShip an MVP.\n\n## Scope\nFounder workflow only.",
    )

    artifact = agents.normalize_agent_result(
        result,
        artifact_id="prd-001",
        title="Product Requirements",
        kind=schema.ArtifactKind.PRD,
    )

    assert artifact.artifact_id == "prd-001"
    assert artifact.kind == schema.ArtifactKind.PRD
    assert artifact.status == schema.ArtifactStatus.DRAFT
    assert artifact.attributed_to == ["Product Manager"]
    assert [(section.heading, section.body) for section in artifact.sections] == [
        ("Goals", "Ship an MVP."),
        ("Scope", "Founder workflow only."),
    ]


def test_normalize_plain_output_to_single_summary_section():
    agents = load_module("pm_max_agents", AGENTS_PATH)
    schema = load_module("pm_max_schema", SCHEMA_PATH)

    result = agents.AgentResult(
        run_id="run-001",
        role=agents.AgentRole.ARCHITECT,
        content="Use aiohttp plus local storage.",
    )

    artifact = agents.normalize_agent_result(
        result,
        artifact_id="architecture-001",
        title="Architecture",
        kind=schema.ArtifactKind.ARCHITECTURE,
    )

    assert artifact.attributed_to == ["Architect"]
    assert len(artifact.sections) == 1
    assert artifact.sections[0].heading == "Summary"
    assert artifact.sections[0].body == "Use aiohttp plus local storage."


@pytest.mark.parametrize(
    ("role_name", "kind_name", "expected_attribution"),
    [
        ("PRODUCT_MANAGER", "PRD", "Product Manager"),
        ("ARCHITECT", "ARCHITECTURE", "Architect"),
        ("PROJECT_MANAGER", "EXECUTION", "Project Manager"),
        ("PRODUCT_MANAGER", "QA", "Product Manager"),
        ("RESEARCH_HELPER", "RESEARCH", "Research Helper"),
        ("PROJECT_MANAGER", "DECISION_LOG", "Project Manager"),
    ],
)
def test_normalize_specialist_outputs_for_required_artifact_kinds(role_name, kind_name, expected_attribution):
    agents = load_module("pm_max_agents", AGENTS_PATH)
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    role = getattr(agents.AgentRole, role_name)
    kind = getattr(schema.ArtifactKind, kind_name)

    artifact = agents.normalize_agent_result(
        agents.AgentResult(run_id="run-001", role=role, content="Output body."),
        artifact_id=f"{kind.value}-001",
        title=kind.value,
        kind=kind,
    )

    assert artifact.kind == kind
    assert artifact.attributed_to == [expected_attribution]
    assert artifact.sections[0].body == "Output body."
