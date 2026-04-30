from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
ORCHESTRATOR_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "orchestrator.py"


def load_orchestrator_module():
    spec = spec_from_file_location("pm_max_orchestrator", ORCHESTRATOR_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def passing_scores(orchestrator):
    return {dimension: 2 for dimension in orchestrator.CLARIFICATION_DIMENSION_ORDER}


def test_start_run_moves_intake_prompt_to_clarification():
    orchestrator = load_orchestrator_module()
    service = orchestrator.PMMaxOrchestrator()

    result = service.start_run(
        run_id="run-001",
        initial_prompt="Build a SaaS for solo founders.",
        title="Founder SaaS",
    )

    assert result.run.run_id == "run-001"
    assert result.run.stage == orchestrator.RunStage.CLARIFICATION
    assert result.run.metadata.initial_prompt == "Build a SaaS for solo founders."
    assert result.run.metadata.title == "Founder SaaS"
    assert result.reasons == ["Run accepted. Clarification started."]


def test_clarification_stays_blocked_when_gate_fails():
    orchestrator = load_orchestrator_module()
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build an app.").run

    result = service.submit_clarification(
        run=run,
        gate_input=orchestrator.ClarificationGateInput(scores={}),
        research_input=orchestrator.ResearchPolicyInput(),
    )

    assert result.run.stage == orchestrator.RunStage.CLARIFICATION
    assert result.gate_result is not None
    assert result.gate_result.is_allowed is False
    assert "Total clarification score 0/14 is below the 10/14 floor." in result.reasons


def test_clarification_moves_to_research_when_required():
    orchestrator = load_orchestrator_module()
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build fintech for clinics.").run

    result = service.submit_clarification(
        run=run,
        gate_input=orchestrator.ClarificationGateInput(scores=passing_scores(orchestrator)),
        research_input=orchestrator.ResearchPolicyInput(needs_regulatory_facts=True),
    )

    assert result.run.stage == orchestrator.RunStage.RESEARCH
    assert result.run.research.mode == "deep"
    assert result.run.research.is_required is True
    assert result.run.research.completed is False
    assert result.research_decision is not None
    assert result.research_decision.mode == orchestrator.ResearchMode.DEEP


def test_clarification_moves_to_synthesis_when_gate_passes_without_research():
    orchestrator = load_orchestrator_module()
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build a task planner.").run

    result = service.submit_clarification(
        run=run,
        gate_input=orchestrator.ClarificationGateInput(scores=passing_scores(orchestrator)),
        research_input=orchestrator.ResearchPolicyInput(),
    )

    assert result.run.stage == orchestrator.RunStage.SYNTHESIS
    assert result.run.research.mode == "none"
    assert result.run.research.completed is True
    assert result.reasons == ["Clarification gate passed.", "No required research. Synthesis is ready."]


def test_research_completion_moves_run_to_synthesis():
    orchestrator = load_orchestrator_module()
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build fintech for clinics.").run
    research_result = service.submit_clarification(
        run=run,
        gate_input=orchestrator.ClarificationGateInput(scores=passing_scores(orchestrator)),
        research_input=orchestrator.ResearchPolicyInput(needs_regulatory_facts=True),
    )

    result = service.complete_research(research_result.run)

    assert result.run.stage == orchestrator.RunStage.SYNTHESIS
    assert result.run.research.completed is True
    assert result.reasons == [
        "Research completed. Synthesis is ready.",
        "Research findings attached for synthesis.",
    ]


def test_generation_is_blocked_before_synthesis_stage():
    orchestrator = load_orchestrator_module()
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build an app.").run

    result = service.begin_generation(run)

    assert result.run.stage == orchestrator.RunStage.CLARIFICATION
    assert result.is_blocked is True
    assert result.reasons == ["Generation requires synthesis-ready run state."]


def test_generation_starts_after_synthesis_stage():
    orchestrator = load_orchestrator_module()
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build a task planner.").run
    synthesis_result = service.submit_clarification(
        run=run,
        gate_input=orchestrator.ClarificationGateInput(scores=passing_scores(orchestrator)),
        research_input=orchestrator.ResearchPolicyInput(),
    )

    result = service.begin_generation(synthesis_result.run)

    assert result.run.stage == orchestrator.RunStage.GENERATION
    assert result.is_blocked is False
    assert result.reasons == ["Generation started."]


def test_generation_completion_moves_run_to_review_with_artifacts():
    orchestrator = load_orchestrator_module()
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build a task planner.").run
    synthesis_result = service.submit_clarification(
        run=run,
        gate_input=orchestrator.ClarificationGateInput(scores=passing_scores(orchestrator)),
        research_input=orchestrator.ResearchPolicyInput(),
    )
    generation_result = service.begin_generation(synthesis_result.run)

    result = service.complete_generation(generation_result.run)

    assert result.run.stage == orchestrator.RunStage.REVIEW
    assert result.reasons == ["Generation completed. Artifacts are ready for review."]
    assert [artifact.kind.value for artifact in result.artifacts] == [
        "brief",
        "prd",
        "architecture",
        "execution",
        "qa",
        "decision_log",
    ]


def test_resume_run_updates_resume_timestamp_without_changing_stage():
    orchestrator = load_orchestrator_module()
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build an app.").run

    result = service.resume_run(run)

    assert result.run.run_id == "run-001"
    assert result.run.stage == orchestrator.RunStage.CLARIFICATION
    assert result.run.last_resumed_at >= run.last_resumed_at
    assert result.reasons == ["Run resumed at current stage."]
