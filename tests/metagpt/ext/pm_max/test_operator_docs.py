from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
OPERATOR_DOC_PATH = REPO_ROOT / "docs" / "superpowers" / "plans" / "2026-04-29-pm-max-operator-developer-guide.md"
README_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "README.md"


def test_operator_developer_guide_covers_local_dev_production_troubleshooting_and_updates():
    content = OPERATOR_DOC_PATH.read_text(encoding="utf-8")

    assert "PM Max Operator And Developer Guide" in content
    assert "Local Development" in content
    assert "PM_MAX_AUTH_MODE=disabled" in content
    assert "PM_MAX_AUTH_MODE=supabase" in content
    assert "pm-max-web" in content
    assert "Render Web Service" in content
    assert "Troubleshooting" in content
    assert "401 Unauthorized" in content
    assert "Supabase Auth" in content
    assert "Release And Update Workflow" in content
    assert "graphify update ." in content
    assert "137 passed" not in content


def test_operator_developer_guide_keeps_secret_values_out_of_docs():
    content = OPERATOR_DOC_PATH.read_text(encoding="utf-8")

    assert "sb_publishable_" not in content
    assert "sb_secret_" not in content
    assert "OPENAI_API_KEY=" not in content


def test_pm_max_readme_links_operator_guide():
    content = README_PATH.read_text(encoding="utf-8")

    assert "Operator And Developer Guide" in content
    assert "2026-04-29-pm-max-operator-developer-guide.md" in content
