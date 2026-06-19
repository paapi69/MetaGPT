from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
RELEASE_CHECKLIST_PATH = REPO_ROOT / "docs" / "superpowers" / "plans" / "2026-04-29-pm-max-release-checklist.md"
OPERATOR_DOC_PATH = REPO_ROOT / "docs" / "superpowers" / "plans" / "2026-04-29-pm-max-operator-developer-guide.md"


def test_release_checklist_covers_mvp_features_approval_export_frontend_and_config():
    content = RELEASE_CHECKLIST_PATH.read_text(encoding="utf-8")

    assert "PM Max Product Release Checklist" in content
    assert "MVP Feature Completion" in content
    assert "Approval And Export Stability" in content
    assert "Desktop Browser Verification" in content
    assert "Production Configuration" in content
    assert "Supabase Auth" in content
    assert "Render Web Service" in content
    assert "handoff-pack.md" in content
    assert "PM_MAX_SUPABASE_SECRET_KEY" in content
    assert "Do Not Ship Until" in content


def test_release_checklist_keeps_live_secret_values_out_of_docs():
    content = RELEASE_CHECKLIST_PATH.read_text(encoding="utf-8")

    assert "sb_publishable_" not in content
    assert "sb_secret_" not in content
    assert "ypnofxjauldjxybvesbq" not in content


def test_operator_guide_links_product_release_checklist():
    content = OPERATOR_DOC_PATH.read_text(encoding="utf-8")

    assert "PM Max Product Release Checklist" in content
    assert "2026-04-29-pm-max-release-checklist.md" in content
