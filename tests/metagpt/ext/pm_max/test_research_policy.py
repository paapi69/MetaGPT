from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
RESEARCH_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "research.py"


def load_research_module():
    spec = spec_from_file_location("pm_max_research", RESEARCH_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_research_policy_returns_none_for_clear_low_risk_brief():
    research = load_research_module()

    decision = research.decide_research(
        research.ResearchPolicyInput(
            category_is_novel=False,
            differentiation_is_unclear=False,
            needs_pricing_facts=False,
            needs_competitor_facts=False,
            needs_workflow_facts=False,
            needs_regulatory_facts=False,
            high_risk_domain=False,
        )
    )

    assert decision.mode == research.ResearchMode.NONE
    assert decision.is_required is False
    assert decision.requested_topics == []
    assert decision.reasons == ["No outside research required for the current brief."]


def test_explicit_user_request_returns_light_research():
    research = load_research_module()

    decision = research.decide_research(
        research.ResearchPolicyInput(explicit_user_request=True)
    )

    assert decision.mode == research.ResearchMode.LIGHT
    assert decision.is_required is True
    assert "User explicitly requested research." in decision.reasons
    assert "requested validation" in decision.requested_topics


def test_fact_needs_return_light_research_with_requested_topics():
    research = load_research_module()

    decision = research.decide_research(
        research.ResearchPolicyInput(
            needs_pricing_facts=True,
            needs_competitor_facts=True,
            needs_workflow_facts=True,
        )
    )

    assert decision.mode == research.ResearchMode.LIGHT
    assert decision.is_required is True
    assert decision.requested_topics == ["pricing", "competitors", "workflow"]
    assert "Outside facts are needed for pricing, competitors, and workflow." in decision.reasons


def test_regulatory_or_high_risk_need_returns_deep_research():
    research = load_research_module()

    decision = research.decide_research(
        research.ResearchPolicyInput(
            needs_regulatory_facts=True,
            high_risk_domain=True,
        )
    )

    assert decision.mode == research.ResearchMode.DEEP
    assert decision.is_required is True
    assert "Regulatory or high-risk constraints require deeper validation." in decision.reasons
    assert decision.requested_topics == ["regulatory", "risk"]


def test_novel_weak_category_returns_deep_research():
    research = load_research_module()

    decision = research.decide_research(
        research.ResearchPolicyInput(
            category_is_novel=True,
            category_definition_is_weak=True,
            differentiation_is_unclear=True,
        )
    )

    assert decision.mode == research.ResearchMode.DEEP
    assert decision.is_required is True
    assert "Novel or weakly defined category needs deeper market validation." in decision.reasons
    assert decision.requested_topics == ["category", "differentiation"]


def test_research_decision_serializes_for_ui_contracts():
    research = load_research_module()

    decision = research.ResearchDecision(
        mode=research.ResearchMode.LIGHT,
        is_required=True,
        requested_topics=["pricing"],
        reasons=["Outside facts are needed for pricing."],
    )

    assert decision.model_dump(mode="json") == {
        "mode": "light",
        "is_required": True,
        "requested_topics": ["pricing"],
        "reasons": ["Outside facts are needed for pricing."],
    }
