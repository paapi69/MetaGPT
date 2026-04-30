from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[4]
CLARIFICATION_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "clarification.py"


def load_clarification_module():
    spec = spec_from_file_location("pm_max_clarification", CLARIFICATION_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def full_scores(clarification, value=2):
    return {dimension: value for dimension in clarification.CLARIFICATION_DIMENSION_ORDER}


def test_gate_allows_synthesis_when_scores_clear_and_no_blockers():
    clarification = load_clarification_module()

    result = clarification.evaluate_clarification_gate(
        clarification.ClarificationGateInput(
            scores=full_scores(clarification),
        )
    )

    assert result.is_allowed is True
    assert result.total_score == 14
    assert result.dimension_scores[clarification.ClarificationDimension.USER].score == 2
    assert result.blockers == []
    assert result.reasons == ["Clarification gate passed."]


def test_gate_blocks_when_total_score_below_floor():
    clarification = load_clarification_module()
    scores = full_scores(clarification, value=1)
    scores[clarification.ClarificationDimension.CONSTRAINTS] = 2
    scores[clarification.ClarificationDimension.RISKS_UNKNOWNS] = 2

    result = clarification.evaluate_clarification_gate(
        clarification.ClarificationGateInput(scores=scores)
    )

    assert result.is_allowed is False
    assert result.total_score == 9
    assert "Total clarification score 9/14 is below the 10/14 floor." in result.reasons


def test_gate_blocks_when_required_dimension_is_missing():
    clarification = load_clarification_module()
    scores = full_scores(clarification)
    scores[clarification.ClarificationDimension.PROBLEM] = 0

    result = clarification.evaluate_clarification_gate(
        clarification.ClarificationGateInput(scores=scores)
    )

    assert result.is_allowed is False
    assert result.dimension_scores[clarification.ClarificationDimension.PROBLEM].score == 0
    assert "Problem must score at least 1 before synthesis." in result.reasons


def test_gate_blocks_when_blocking_unknowns_remain():
    clarification = load_clarification_module()

    result = clarification.evaluate_clarification_gate(
        clarification.ClarificationGateInput(
            scores=full_scores(clarification),
            blocking_unknowns=["Pricing source of truth is unresolved."],
        )
    )

    assert result.is_allowed is False
    assert result.blockers == ["Pricing source of truth is unresolved."]
    assert "1 blocking unknown remains unresolved." in result.reasons


def test_gate_blocks_when_required_research_is_incomplete():
    clarification = load_clarification_module()

    result = clarification.evaluate_clarification_gate(
        clarification.ClarificationGateInput(
            scores=full_scores(clarification),
            research_required=True,
            research_completed=False,
        )
    )

    assert result.is_allowed is False
    assert result.research_required is True
    assert result.research_completed is False
    assert "Required research must complete before synthesis." in result.reasons


def test_gate_normalizes_missing_scores_to_zero():
    clarification = load_clarification_module()

    result = clarification.evaluate_clarification_gate(
        clarification.ClarificationGateInput(scores={})
    )

    assert result.total_score == 0
    assert result.dimension_scores[clarification.ClarificationDimension.USER].score == 0
    assert result.dimension_scores[clarification.ClarificationDimension.CONSTRAINTS].score == 0


def test_gate_rejects_scores_outside_locked_zero_one_two_model():
    clarification = load_clarification_module()

    with pytest.raises(ValueError):
        clarification.evaluate_clarification_gate(
            clarification.ClarificationGateInput(
                scores={clarification.ClarificationDimension.USER: 3}
            )
        )
