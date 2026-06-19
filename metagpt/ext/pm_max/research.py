"""Research trigger policy for PM Max."""

from enum import Enum
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from pydantic import BaseModel, Field


def _load_local_schema():
    schema_path = Path(__file__).with_name("schema.py")
    spec = spec_from_file_location("pm_max_schema", schema_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


if __package__:
    from .schema import ArtifactDocument, ArtifactKind, ArtifactSection
else:
    _schema = _load_local_schema()
    ArtifactDocument = _schema.ArtifactDocument
    ArtifactKind = _schema.ArtifactKind
    ArtifactSection = _schema.ArtifactSection


class ResearchMode(str, Enum):
    """Research depth chosen before PM Max synthesis."""

    NONE = "none"
    LIGHT = "light"
    DEEP = "deep"


class ResearchPolicyInput(BaseModel):
    """Signals used to choose whether PM Max should research."""

    explicit_user_request: bool = False
    category_is_novel: bool = False
    category_definition_is_weak: bool = False
    differentiation_is_unclear: bool = False
    needs_pricing_facts: bool = False
    needs_competitor_facts: bool = False
    needs_workflow_facts: bool = False
    needs_regulatory_facts: bool = False
    high_risk_domain: bool = False


class ResearchDecision(BaseModel):
    """Research decision returned to orchestration and UI layers."""

    mode: ResearchMode
    is_required: bool = False
    requested_topics: list[str] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)


class ResearchFinding(BaseModel):
    """Normalized research finding attached to a PM Max run."""

    topic: str
    summary: str
    source: str = ""
    confidence: str = "unknown"


def decide_research(policy_input: ResearchPolicyInput) -> ResearchDecision:
    """Return deterministic research depth and reasons for a run."""
    requested_topics: list[str] = []
    reasons: list[str] = []

    if policy_input.explicit_user_request:
        requested_topics.append("requested validation")
        reasons.append("User explicitly requested research.")

    fact_topics = _fact_topics(policy_input)
    requested_topics.extend(fact_topics)
    if fact_topics:
        reasons.append(f"Outside facts are needed for {_join_topics(fact_topics)}.")

    needs_deep_risk_check = policy_input.needs_regulatory_facts or policy_input.high_risk_domain
    if needs_deep_risk_check:
        if policy_input.needs_regulatory_facts and "regulatory" not in requested_topics:
            requested_topics.append("regulatory")
        if policy_input.high_risk_domain and "risk" not in requested_topics:
            requested_topics.append("risk")
        reasons.append("Regulatory or high-risk constraints require deeper validation.")

    needs_deep_category_check = policy_input.category_is_novel and (
        policy_input.category_definition_is_weak or policy_input.differentiation_is_unclear
    )
    if needs_deep_category_check:
        if "category" not in requested_topics:
            requested_topics.append("category")
        if policy_input.differentiation_is_unclear and "differentiation" not in requested_topics:
            requested_topics.append("differentiation")
        reasons.append("Novel or weakly defined category needs deeper market validation.")
    elif policy_input.category_is_novel or policy_input.differentiation_is_unclear:
        if policy_input.category_is_novel:
            requested_topics.append("category")
        if policy_input.differentiation_is_unclear:
            requested_topics.append("differentiation")
        reasons.append("Category or differentiation uncertainty needs light validation.")

    if needs_deep_risk_check or needs_deep_category_check:
        mode = ResearchMode.DEEP
    elif requested_topics:
        mode = ResearchMode.LIGHT
    else:
        mode = ResearchMode.NONE
        reasons.append("No outside research required for the current brief.")

    return ResearchDecision(
        mode=mode,
        is_required=mode != ResearchMode.NONE,
        requested_topics=_dedupe(requested_topics),
        reasons=reasons,
    )


def normalize_research_findings(raw_findings: list[dict]) -> list[ResearchFinding]:
    """Normalize raw research notes into canonical finding records."""
    return [
        ResearchFinding(
            topic=str(finding.get("topic", "")).strip(),
            summary=str(finding.get("summary", "")).strip(),
            source=str(finding.get("source", "")).strip(),
            confidence=str(finding.get("confidence", "unknown")).strip() or "unknown",
        )
        for finding in raw_findings
    ]


def build_research_artifact(
    run_id: str,
    decision: ResearchDecision,
    findings: list[ResearchFinding],
) -> ArtifactDocument:
    """Create or update the canonical research artifact."""
    return ArtifactDocument(
        artifact_id=f"research-{run_id}",
        title="Research Findings",
        kind=ArtifactKind.RESEARCH,
        sections=[
            ArtifactSection(section_id="research_mode", heading="Research Mode", body=decision.mode.value),
            ArtifactSection(
                section_id="why_research_ran",
                heading="Why Research Ran",
                body=_bullet_list(decision.reasons),
            ),
            ArtifactSection(
                section_id="findings",
                heading="Findings",
                body=_format_findings(findings),
            ),
        ],
        attributed_to=["Research Helper"],
    )


def _fact_topics(policy_input: ResearchPolicyInput) -> list[str]:
    topics: list[str] = []
    if policy_input.needs_pricing_facts:
        topics.append("pricing")
    if policy_input.needs_competitor_facts:
        topics.append("competitors")
    if policy_input.needs_workflow_facts:
        topics.append("workflow")
    return topics


def _join_topics(topics: list[str]) -> str:
    if len(topics) == 1:
        return topics[0]
    return f"{', '.join(topics[:-1])}, and {topics[-1]}"


def _dedupe(values: list[str]) -> list[str]:
    deduped: list[str] = []
    for value in values:
        if value not in deduped:
            deduped.append(value)
    return deduped


def _bullet_list(values: list[str]) -> str:
    if not values:
        return "No research reason recorded."
    return "\n".join(f"- {value}" for value in values)


def _format_findings(findings: list[ResearchFinding]) -> str:
    if not findings:
        return "No findings recorded."
    return "\n".join(
        f"- {finding.topic}: {finding.summary} (source: {finding.source}; confidence: {finding.confidence})"
        for finding in findings
    )
