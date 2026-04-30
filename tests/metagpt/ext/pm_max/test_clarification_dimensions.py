from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
CLARIFICATION_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "clarification.py"


def load_clarification_module():
    spec = spec_from_file_location("pm_max_clarification", CLARIFICATION_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_clarification_dimensions_cover_locked_gate_order():
    clarification = load_clarification_module()

    assert [dimension.value for dimension in clarification.CLARIFICATION_DIMENSION_ORDER] == [
        "user",
        "problem",
        "outcome",
        "scope",
        "workflow",
        "constraints",
        "risks_unknowns",
    ]


def test_clarification_dimension_definitions_are_ui_ready():
    clarification = load_clarification_module()

    definitions = clarification.CLARIFICATION_DIMENSIONS

    assert definitions[0].dimension == clarification.ClarificationDimension.USER
    assert definitions[0].label == "User"
    assert definitions[0].question_focus == "Who is this for?"
    assert definitions[0].required_for_gate is True

    assert definitions[5].dimension == clarification.ClarificationDimension.CONSTRAINTS
    assert definitions[5].label == "Constraints"
    assert definitions[5].required_for_gate is False

    assert definitions[6].dimension == clarification.ClarificationDimension.RISKS_UNKNOWNS
    assert definitions[6].label == "Risks and unknowns"
    assert definitions[6].question_focus == "What could block, invalidate, or materially change the plan?"


def test_required_gate_dimensions_match_locked_minimum_checks():
    clarification = load_clarification_module()

    assert clarification.REQUIRED_GATE_DIMENSIONS == (
        clarification.ClarificationDimension.USER,
        clarification.ClarificationDimension.PROBLEM,
        clarification.ClarificationDimension.OUTCOME,
        clarification.ClarificationDimension.SCOPE,
        clarification.ClarificationDimension.WORKFLOW,
    )


def test_dimension_lookup_returns_definitions_by_dimension():
    clarification = load_clarification_module()

    by_dimension = clarification.dimensions_by_key()

    assert by_dimension[clarification.ClarificationDimension.PROBLEM].label == "Problem"
    assert by_dimension[clarification.ClarificationDimension.WORKFLOW].question_focus == "What is the core workflow?"
