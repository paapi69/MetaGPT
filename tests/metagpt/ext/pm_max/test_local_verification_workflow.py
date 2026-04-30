from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
WORKFLOW_PATH = REPO_ROOT / "docs" / "superpowers" / "plans" / "2026-04-28-pm-max-local-verification.md"


def test_local_verification_workflow_documents_mvp_checks():
    content = WORKFLOW_PATH.read_text(encoding="utf-8")

    assert "PM Max Local Verification Workflow" in content
    assert "uv run --with pytest --with pytest-asyncio --with aiohttp --with pydantic pytest" in content
    assert "http://127.0.0.1:8084/" in content
    assert "end-to-end run creation and export path" in content
    assert "graphify update ." in content
