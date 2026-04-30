from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
RESEARCH_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "research.py"
SCHEMA_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "schema.py"
ORCHESTRATOR_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "orchestrator.py"


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_research_findings_normalize_to_canonical_shape():
    research = load_module("pm_max_research", RESEARCH_PATH)

    findings = research.normalize_research_findings(
        [
            {
                "topic": "pricing",
                "summary": "Competitors charge monthly.",
                "source": "manual note",
                "confidence": "medium",
            },
            {
                "topic": "risk",
                "summary": "Payment data needs compliance review.",
            },
        ]
    )

    assert [finding.model_dump(mode="json") for finding in findings] == [
        {
            "topic": "pricing",
            "summary": "Competitors charge monthly.",
            "source": "manual note",
            "confidence": "medium",
        },
        {
            "topic": "risk",
            "summary": "Payment data needs compliance review.",
            "source": "",
            "confidence": "unknown",
        },
    ]


def test_research_artifact_contains_decision_and_findings_sections():
    research = load_module("pm_max_research", RESEARCH_PATH)
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    decision = research.ResearchDecision(
        mode=research.ResearchMode.LIGHT,
        is_required=True,
        requested_topics=["pricing"],
        reasons=["Outside facts are needed for pricing."],
    )
    findings = research.normalize_research_findings(
        [{"topic": "pricing", "summary": "Competitors charge monthly.", "source": "manual note"}]
    )

    artifact = research.build_research_artifact(
        run_id="run-001",
        decision=decision,
        findings=findings,
    )

    assert artifact.artifact_id == "research-run-001"
    assert artifact.kind == schema.ArtifactKind.RESEARCH
    assert artifact.title == "Research Findings"
    assert artifact.attributed_to == ["Research Helper"]
    assert [(section.heading, section.body) for section in artifact.sections] == [
        ("Research Mode", "light"),
        ("Why Research Ran", "- Outside facts are needed for pricing."),
        ("Findings", "- pricing: Competitors charge monthly. (source: manual note; confidence: unknown)"),
    ]


def test_orchestrator_attaches_research_artifact_and_recommendation_context():
    orchestrator = load_module("pm_max_orchestrator", ORCHESTRATOR_PATH)
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build clinic fintech.").run
    run = run.model_copy(
        update={
            "research": orchestrator.RunResearchState(
                mode="light",
                is_required=True,
                completed=False,
                requested_topics=["pricing"],
                reasons=["Outside facts are needed for pricing."],
            )
        }
    )

    result = service.complete_research(
        run,
        findings=[{"topic": "pricing", "summary": "Competitors charge monthly.", "source": "manual note"}],
    )

    assert result.run.stage == orchestrator.RunStage.SYNTHESIS
    assert result.run.research.completed is True
    assert result.artifacts[0].artifact_id == "research-run-001"
    assert result.artifacts[0].sections[-1].body.startswith("- pricing:")
    assert "Research findings attached for synthesis." in result.reasons
