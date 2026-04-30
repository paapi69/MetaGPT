"""Workflow orchestration for PM Max runs."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from pydantic import BaseModel


def _load_sibling(module_name: str):
    module_path = Path(__file__).with_name(f"{module_name}.py")
    spec = spec_from_file_location(f"pm_max_{module_name}", module_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


if __package__:
    from .clarification import (
        CLARIFICATION_DIMENSION_ORDER,
        ClarificationGateInput,
        ClarificationGateResult,
        evaluate_clarification_gate,
    )
    from .research import (
        ResearchDecision,
        ResearchMode,
        ResearchPolicyInput,
        build_research_artifact,
        decide_research,
        normalize_research_findings,
    )
    from .schema import (
        ApprovalMetadata,
        ArtifactDocument,
        ArtifactKind,
        ArtifactSection,
        ArtifactStatus,
        ClarificationAnswer,
        DependencyWarning,
        JobKind,
        JobRecord,
        JobStatus,
        RunMetadata,
        RunResearchState,
        RunSession,
        RunStage,
        utc_now,
    )
else:
    _schema = _load_sibling("schema")
    _clarification = _load_sibling("clarification")
    _research = _load_sibling("research")

    JobKind = _schema.JobKind
    ApprovalMetadata = _schema.ApprovalMetadata
    ArtifactDocument = _schema.ArtifactDocument
    ArtifactKind = _schema.ArtifactKind
    ArtifactSection = _schema.ArtifactSection
    ArtifactStatus = _schema.ArtifactStatus
    DependencyWarning = _schema.DependencyWarning
    JobRecord = _schema.JobRecord
    JobStatus = _schema.JobStatus
    ClarificationAnswer = _schema.ClarificationAnswer
    RunMetadata = _schema.RunMetadata
    RunResearchState = _schema.RunResearchState
    RunSession = _schema.RunSession
    RunStage = _schema.RunStage
    utc_now = _schema.utc_now

    CLARIFICATION_DIMENSION_ORDER = _clarification.CLARIFICATION_DIMENSION_ORDER
    ClarificationGateInput = _clarification.ClarificationGateInput
    ClarificationGateResult = _clarification.ClarificationGateResult
    evaluate_clarification_gate = _clarification.evaluate_clarification_gate

    ResearchDecision = _research.ResearchDecision
    ResearchMode = _research.ResearchMode
    ResearchPolicyInput = _research.ResearchPolicyInput
    build_research_artifact = _research.build_research_artifact
    decide_research = _research.decide_research
    normalize_research_findings = _research.normalize_research_findings


class OrchestrationResult(BaseModel):
    """Result returned by PM Max workflow actions."""

    run: RunSession
    reasons: list[str]
    gate_result: ClarificationGateResult | None = None
    research_decision: ResearchDecision | None = None
    artifacts: list = []
    is_blocked: bool = False


class PMMaxOrchestrator:
    """Deterministic PM Max workflow state machine."""

    def start_run(self, run_id: str, initial_prompt: str, title: str = "") -> OrchestrationResult:
        """Create a run and move it to clarification."""
        now = utc_now()
        run = RunSession(
            run_id=run_id,
            stage=RunStage.CLARIFICATION,
            metadata=RunMetadata(title=title, initial_prompt=initial_prompt),
            created_at=now,
            updated_at=now,
            last_resumed_at=now,
        )
        return OrchestrationResult(run=run, reasons=["Run accepted. Clarification started."])

    def submit_clarification(
        self,
        run: RunSession,
        gate_input: ClarificationGateInput,
        research_input: ResearchPolicyInput,
    ) -> OrchestrationResult:
        """Evaluate clarification and move to research or synthesis when eligible."""
        gate_result = evaluate_clarification_gate(gate_input)
        if not gate_result.is_allowed:
            return OrchestrationResult(
                run=_touch_run(run, stage=RunStage.CLARIFICATION),
                reasons=gate_result.reasons,
                gate_result=gate_result,
                is_blocked=True,
            )

        research_decision = decide_research(research_input)
        research_state = _research_state_from_decision(research_decision)

        if research_decision.is_required:
            next_run = _touch_run(run, stage=RunStage.RESEARCH, research=research_state)
            return OrchestrationResult(
                run=next_run,
                reasons=gate_result.reasons + research_decision.reasons,
                gate_result=gate_result,
                research_decision=research_decision,
            )

        research_state.completed = True
        next_run = _touch_run(run, stage=RunStage.SYNTHESIS, research=research_state)
        return OrchestrationResult(
            run=next_run,
            reasons=gate_result.reasons + ["No required research. Synthesis is ready."],
            gate_result=gate_result,
            research_decision=research_decision,
        )

    def complete_research(self, run: RunSession, findings: list[dict] | None = None) -> OrchestrationResult:
        """Mark research complete and move the run to synthesis."""
        normalized_findings = normalize_research_findings(findings or [])
        research = run.research.model_copy(
            update={
                "completed": True,
                "findings": [finding.model_dump(mode="json") for finding in normalized_findings],
            }
        )
        next_run = _touch_run(run, stage=RunStage.SYNTHESIS, research=research)
        decision = ResearchDecision(
            mode=ResearchMode(run.research.mode),
            is_required=run.research.is_required,
            requested_topics=run.research.requested_topics,
            reasons=run.research.reasons,
        )
        artifact = build_research_artifact(next_run.run_id, decision, normalized_findings)
        return OrchestrationResult(
            run=next_run,
            reasons=[
                "Research completed. Synthesis is ready.",
                "Research findings attached for synthesis.",
            ],
            artifacts=[artifact],
        )

    def begin_generation(self, run: RunSession) -> OrchestrationResult:
        """Move a synthesis-ready run to generation."""
        if run.stage != RunStage.SYNTHESIS:
            return OrchestrationResult(
                run=run,
                reasons=["Generation requires synthesis-ready run state."],
                is_blocked=True,
            )

        return OrchestrationResult(
            run=_touch_run(run, stage=RunStage.GENERATION),
            reasons=["Generation started."],
        )

    def complete_generation(self, run: RunSession) -> OrchestrationResult:
        """Create draft artifacts and move the run to review."""
        if run.stage != RunStage.GENERATION:
            return OrchestrationResult(
                run=run,
                reasons=["Artifact review requires generation state."],
                is_blocked=True,
            )

        return OrchestrationResult(
            run=_touch_run(run, stage=RunStage.REVIEW),
            reasons=["Generation completed. Artifacts are ready for review."],
            artifacts=_draft_artifacts_for_review(run),
        )

    def start_job(
        self,
        run: RunSession,
        job_id: str,
        kind: JobKind,
        message: str,
    ) -> OrchestrationResult:
        """Attach an in-progress job to the run activity state."""
        job = JobRecord(
            job_id=job_id,
            run_id=run.run_id,
            kind=kind,
            status=JobStatus.IN_PROGRESS,
            message=message,
        )
        activity = run.activity.model_copy(update={"current_job": job})
        return OrchestrationResult(
            run=run.model_copy(update={"activity": activity, "updated_at": utc_now()}),
            reasons=[message],
        )

    def complete_current_job(self, run: RunSession) -> OrchestrationResult:
        """Mark the current job succeeded and move it to completed history."""
        if run.activity.current_job is None:
            return OrchestrationResult(run=run, reasons=["No active job to complete."], is_blocked=True)

        completed_job = run.activity.current_job.model_copy(
            update={"status": JobStatus.SUCCEEDED, "updated_at": utc_now()}
        )
        activity = run.activity.model_copy(
            update={
                "current_job": None,
                "completed_jobs": run.activity.completed_jobs + [completed_job],
            }
        )
        return OrchestrationResult(
            run=run.model_copy(update={"activity": activity, "updated_at": utc_now()}),
            reasons=["Job completed."],
        )

    def fail_current_job(self, run: RunSession, error: str) -> OrchestrationResult:
        """Mark the current job failed and surface the reason."""
        if run.activity.current_job is None:
            return OrchestrationResult(run=run, reasons=["No active job to fail."], is_blocked=True)

        failed_job = run.activity.current_job.model_copy(
            update={"status": JobStatus.FAILED, "error": error, "updated_at": utc_now()}
        )
        activity = run.activity.model_copy(
            update={
                "current_job": None,
                "failed_jobs": run.activity.failed_jobs + [failed_job],
            }
        )
        return OrchestrationResult(
            run=run.model_copy(update={"activity": activity, "updated_at": utc_now()}),
            reasons=[error],
            is_blocked=True,
        )

    def resume_run(self, run: RunSession) -> OrchestrationResult:
        """Resume a run without changing its current workflow stage."""
        return OrchestrationResult(
            run=run.model_copy(update={"last_resumed_at": utc_now()}),
            reasons=["Run resumed at current stage."],
        )


def _research_state_from_decision(decision: ResearchDecision) -> RunResearchState:
    return RunResearchState(
        mode=decision.mode.value,
        is_required=decision.is_required,
        completed=not decision.is_required,
        requested_topics=decision.requested_topics,
        reasons=decision.reasons,
    )


def _touch_run(
    run: RunSession,
    stage: RunStage,
    research: RunResearchState | None = None,
) -> RunSession:
    updates = {"stage": stage, "updated_at": utc_now()}
    if research is not None:
        updates["research"] = research
    return run.model_copy(update=updates)


def _draft_artifacts_for_review(run: RunSession) -> list[ArtifactDocument]:
    artifact_specs = (
        (ArtifactKind.BRIEF, "Founder Brief", "Brief", "Problem framing, user signal, outcome, constraints, and risks."),
        (ArtifactKind.PRD, "Product Requirements", "Requirements", "Goals, workflows, acceptance criteria, and scope boundaries."),
        (ArtifactKind.ARCHITECTURE, "Architecture", "Architecture", "System shape, integration boundaries, and storage assumptions."),
        (ArtifactKind.EXECUTION, "Execution Plan", "Execution", "Sequenced tickets, dependencies, and delivery order."),
        (ArtifactKind.QA, "QA Plan", "Quality", "Verification strategy, acceptance checks, and failure paths."),
        (ArtifactKind.DECISION_LOG, "Decision Log", "Decisions", "Captured assumptions, tradeoffs, and open decisions."),
    )
    return [
        ArtifactDocument(
            artifact_id=f"{kind.value}-{run.run_id}",
            title=title,
            kind=kind,
            status=ArtifactStatus.IN_REVIEW,
            sections=[
                ArtifactSection(
                    section_id=heading.lower().replace(" ", "_"),
                    heading=heading,
                    body=body,
                )
            ],
            attributed_to=["PM Max"],
        )
        for kind, title, heading, body in artifact_specs
    ]
