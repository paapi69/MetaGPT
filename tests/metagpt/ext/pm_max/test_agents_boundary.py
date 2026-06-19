from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[4]
AGENTS_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "agents.py"


def load_agents_module():
    spec = spec_from_file_location("pm_max_agents", AGENTS_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_agent_roles_cover_locked_specialists():
    agents = load_agents_module()

    assert agents.AgentRole.PRODUCT_MANAGER.value == "product_manager"
    assert agents.AgentRole.ARCHITECT.value == "architect"
    assert agents.AgentRole.PROJECT_MANAGER.value == "project_manager"
    assert agents.AgentRole.RESEARCH_HELPER.value == "research_helper"


def test_agent_request_and_result_serialize_for_adapter_contract():
    agents = load_agents_module()

    request = agents.AgentRequest(
        run_id="run-001",
        role=agents.AgentRole.PRODUCT_MANAGER,
        prompt="Create a PRD.",
        context={"stage": "synthesis"},
    )
    result = agents.AgentResult(
        run_id="run-001",
        role=agents.AgentRole.PRODUCT_MANAGER,
        content="PRD draft",
        metadata={"source": "test"},
    )

    assert request.model_dump(mode="json") == {
        "run_id": "run-001",
        "role": "product_manager",
        "prompt": "Create a PRD.",
        "context": {"stage": "synthesis"},
    }
    assert result.model_dump(mode="json") == {
        "run_id": "run-001",
        "role": "product_manager",
        "content": "PRD draft",
        "metadata": {"source": "test"},
    }


def test_default_agent_boundary_exposes_locked_methods_without_live_calls():
    agents = load_agents_module()
    boundary = agents.MetaGPTAgentBoundary()
    request = agents.AgentRequest(
        run_id="run-001",
        role=agents.AgentRole.ARCHITECT,
        prompt="Draft architecture.",
    )

    with pytest.raises(NotImplementedError, match="Architect adapter is not configured"):
        boundary.architect(request)

    assert callable(boundary.product_manager)
    assert callable(boundary.project_manager)
    assert callable(boundary.research_helper)
