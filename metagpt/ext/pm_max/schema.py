"""Canonical schema models for PM Max."""

from datetime import UTC, datetime
from enum import Enum

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(UTC)


class RunStage(str, Enum):
    """Workflow stages for a PM Max run."""

    INTAKE = "intake"
    CLARIFICATION = "clarification"
    RESEARCH = "research"
    SYNTHESIS = "synthesis"
    GENERATION = "generation"
    REVIEW = "review"
    EXPORT_READY = "export_ready"
    EXPORTED = "exported"


class ArtifactKind(str, Enum):
    """Artifact kinds produced by PM Max."""

    BRIEF = "brief"
    RESEARCH = "research"
    PRD = "prd"
    ARCHITECTURE = "architecture"
    EXECUTION = "execution"
    QA = "qa"
    DECISION_LOG = "decision_log"


class ArtifactStatus(str, Enum):
    """Lifecycle states for PM Max artifacts."""

    DRAFT = "draft"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    BLOCKED = "blocked"
    STALE = "stale"


class JobKind(str, Enum):
    """Background-capable PM Max job kinds."""

    RESEARCH = "research"
    GENERATION = "generation"
    REVISION = "revision"
    EXPORT = "export"


class JobStatus(str, Enum):
    """Lifecycle states for background-capable jobs."""

    IN_PROGRESS = "in_progress"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class ArtifactReference(BaseModel):
    """Lightweight artifact reference stored on run state."""

    artifact_id: str
    label: str = ""


class ArtifactSection(BaseModel):
    """Ordered content section within an artifact."""

    section_id: str
    heading: str
    body: str


class ApprovalMetadata(BaseModel):
    """Approval state stored with each artifact version."""

    is_approved: bool = False
    approved_by: str = ""
    approved_at: datetime | None = None


class DependencyWarning(BaseModel):
    """Warning about upstream/downstream dependency drift."""

    artifact_id: str
    message: str


class RunMetadata(BaseModel):
    """Run-level metadata that supports resume and ownership."""

    title: str = ""
    initial_prompt: str = ""
    owner_id: str = ""
    session_id: str = ""
    tags: list[str] = Field(default_factory=list)


class RunResearchState(BaseModel):
    """Research state attached to a PM Max run."""

    mode: str = "none"
    is_required: bool = False
    completed: bool = True
    requested_topics: list[str] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)
    findings: list[dict[str, str]] = Field(default_factory=list)


class ClarificationAnswer(BaseModel):
    """One user answer captured during clarification."""

    dimension: str
    answer: str
    rationale: str = ""


class RunClarificationState(BaseModel):
    """Clarification thread and current focus for a run."""

    answers: list[ClarificationAnswer] = Field(default_factory=list)


class JobRecord(BaseModel):
    """Persistable job/task state for long-running PM Max work."""

    job_id: str
    run_id: str
    kind: JobKind
    status: JobStatus = JobStatus.IN_PROGRESS
    message: str = ""
    error: str = ""
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class RunActivityState(BaseModel):
    """Current and historical activity visible to the UI."""

    current_job: JobRecord | None = None
    completed_jobs: list[JobRecord] = Field(default_factory=list)
    failed_jobs: list[JobRecord] = Field(default_factory=list)


class ExportMetadata(BaseModel):
    """Serialized metadata for an export bundle."""

    bundle_id: str
    exported_at: datetime
    included_artifact_ids: list[str] = Field(default_factory=list)
    format: str = "markdown"


class ArtifactDocument(BaseModel):
    """Canonical artifact document stored by PM Max."""

    artifact_id: str
    title: str
    kind: ArtifactKind
    status: ArtifactStatus = ArtifactStatus.DRAFT
    sections: list[ArtifactSection] = Field(default_factory=list)
    attributed_to: list[str] = Field(default_factory=list)
    version: int = 1
    blockers: list[str] = Field(default_factory=list)
    approval: ApprovalMetadata = Field(default_factory=ApprovalMetadata)
    include_in_export: bool = True
    last_updated_at: datetime = Field(default_factory=utc_now)
    dependency_warnings: list[DependencyWarning] = Field(default_factory=list)

    def render_markdown(self) -> str:
        """Render artifact sections into Markdown."""
        parts = [f"# {self.title}"]

        for section in self.sections:
            parts.extend([f"## {section.heading}", section.body])

        return "\n\n".join(parts)


class RunSession(BaseModel):
    """Canonical PM Max run/session state."""

    run_id: str
    stage: RunStage = RunStage.INTAKE
    artifact_refs: list[ArtifactReference] = Field(default_factory=list)
    metadata: RunMetadata = Field(default_factory=RunMetadata)
    clarification: RunClarificationState = Field(default_factory=RunClarificationState)
    research: RunResearchState = Field(default_factory=RunResearchState)
    activity: RunActivityState = Field(default_factory=RunActivityState)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    last_resumed_at: datetime = Field(default_factory=utc_now)
    exported_at: datetime | None = None
