"""Clarification dimensions and gate metadata for PM Max."""

from enum import Enum

from pydantic import BaseModel, Field


class ClarificationDimension(str, Enum):
    """Canonical dimensions used to clarify a PM Max run."""

    USER = "user"
    PROBLEM = "problem"
    OUTCOME = "outcome"
    SCOPE = "scope"
    WORKFLOW = "workflow"
    CONSTRAINTS = "constraints"
    RISKS_UNKNOWNS = "risks_unknowns"


class ClarificationDimensionDefinition(BaseModel):
    """UI-ready metadata for one clarification dimension."""

    dimension: ClarificationDimension
    label: str
    question_focus: str
    required_for_gate: bool = False


class ClarificationScore(BaseModel):
    """Score for one clarification dimension."""

    dimension: ClarificationDimension
    score: int = Field(ge=0, le=2)
    rationale: str = ""


class ClarificationGateInput(BaseModel):
    """Inputs needed to evaluate the clarification gate."""

    scores: dict[ClarificationDimension, int | ClarificationScore]
    blocking_unknowns: list[str] = Field(default_factory=list)
    research_required: bool = False
    research_completed: bool = False


class ClarificationGateResult(BaseModel):
    """Decision returned by the clarification gate."""

    is_allowed: bool
    total_score: int
    dimension_scores: dict[ClarificationDimension, ClarificationScore]
    blockers: list[str]
    research_required: bool
    research_completed: bool
    reasons: list[str]


CLARIFICATION_DIMENSION_ORDER: tuple[ClarificationDimension, ...] = (
    ClarificationDimension.USER,
    ClarificationDimension.PROBLEM,
    ClarificationDimension.OUTCOME,
    ClarificationDimension.SCOPE,
    ClarificationDimension.WORKFLOW,
    ClarificationDimension.CONSTRAINTS,
    ClarificationDimension.RISKS_UNKNOWNS,
)


REQUIRED_GATE_DIMENSIONS: tuple[ClarificationDimension, ...] = (
    ClarificationDimension.USER,
    ClarificationDimension.PROBLEM,
    ClarificationDimension.OUTCOME,
    ClarificationDimension.SCOPE,
    ClarificationDimension.WORKFLOW,
)


CLARIFICATION_DIMENSIONS: tuple[ClarificationDimensionDefinition, ...] = (
    ClarificationDimensionDefinition(
        dimension=ClarificationDimension.USER,
        label="User",
        question_focus="Who is this for?",
        required_for_gate=True,
    ),
    ClarificationDimensionDefinition(
        dimension=ClarificationDimension.PROBLEM,
        label="Problem",
        question_focus="What painful problem must be solved?",
        required_for_gate=True,
    ),
    ClarificationDimensionDefinition(
        dimension=ClarificationDimension.OUTCOME,
        label="Outcome",
        question_focus="What result should the product create?",
        required_for_gate=True,
    ),
    ClarificationDimensionDefinition(
        dimension=ClarificationDimension.SCOPE,
        label="Scope boundary",
        question_focus="What is in scope and out of scope?",
        required_for_gate=True,
    ),
    ClarificationDimensionDefinition(
        dimension=ClarificationDimension.WORKFLOW,
        label="Workflow",
        question_focus="What is the core workflow?",
        required_for_gate=True,
    ),
    ClarificationDimensionDefinition(
        dimension=ClarificationDimension.CONSTRAINTS,
        label="Constraints",
        question_focus="What constraints shape the solution?",
    ),
    ClarificationDimensionDefinition(
        dimension=ClarificationDimension.RISKS_UNKNOWNS,
        label="Risks and unknowns",
        question_focus="What could block, invalidate, or materially change the plan?",
    ),
)


def dimensions_by_key() -> dict[ClarificationDimension, ClarificationDimensionDefinition]:
    """Return clarification definitions keyed by dimension enum."""
    return {definition.dimension: definition for definition in CLARIFICATION_DIMENSIONS}


def evaluate_clarification_gate(gate_input: ClarificationGateInput) -> ClarificationGateResult:
    """Evaluate whether a PM Max run can move beyond clarification."""
    dimension_scores = _normalize_scores(gate_input.scores)
    total_score = sum(score.score for score in dimension_scores.values())
    reasons: list[str] = []

    for dimension in REQUIRED_GATE_DIMENSIONS:
        score = dimension_scores[dimension]
        if score.score < 1:
            label = dimensions_by_key()[dimension].label
            reasons.append(f"{label} must score at least 1 before synthesis.")

    if total_score < 10:
        reasons.append(f"Total clarification score {total_score}/14 is below the 10/14 floor.")

    blockers = list(gate_input.blocking_unknowns)
    if blockers:
        noun = "unknown" if len(blockers) == 1 else "unknowns"
        verb = "remains" if len(blockers) == 1 else "remain"
        reasons.append(f"{len(blockers)} blocking {noun} {verb} unresolved.")

    if gate_input.research_required and not gate_input.research_completed:
        reasons.append("Required research must complete before synthesis.")

    if not reasons:
        reasons.append("Clarification gate passed.")

    return ClarificationGateResult(
        is_allowed=reasons == ["Clarification gate passed."],
        total_score=total_score,
        dimension_scores=dimension_scores,
        blockers=blockers,
        research_required=gate_input.research_required,
        research_completed=gate_input.research_completed,
        reasons=reasons,
    )


def _normalize_scores(
    raw_scores: dict[ClarificationDimension, int | ClarificationScore],
) -> dict[ClarificationDimension, ClarificationScore]:
    normalized: dict[ClarificationDimension, ClarificationScore] = {}

    for dimension in CLARIFICATION_DIMENSION_ORDER:
        raw_score = raw_scores.get(dimension, 0)
        if isinstance(raw_score, ClarificationScore):
            score = raw_score
        else:
            score = ClarificationScore(dimension=dimension, score=raw_score)
        if score.dimension != dimension:
            score = ClarificationScore(
                dimension=dimension,
                score=score.score,
                rationale=score.rationale,
            )
        normalized[dimension] = score

    return normalized
