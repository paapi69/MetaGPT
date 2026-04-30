from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
FINAL_VERIFICATION_PATH = REPO_ROOT / "docs" / "superpowers" / "plans" / "2026-04-29-pm-max-final-launch-verification.md"


def test_final_launch_verification_records_completed_local_checks_and_blockers():
    content = FINAL_VERIFICATION_PATH.read_text(encoding="utf-8")

    assert "PM Max Final Launch Verification" in content
    assert "Full Test Suite" in content
    assert "143 passed" in content
    assert "JavaScript Syntax" in content
    assert "Local Supabase Mode HTTP Smoke" in content
    assert "shell=200" in content
    assert "api=401" in content
    assert "Browser Automation Status" in content
    assert "blocked" in content.lower()
    assert "Render Deployment Status" in content
    assert "pending" in content.lower()


def test_final_launch_verification_keeps_live_secret_values_out_of_docs():
    content = FINAL_VERIFICATION_PATH.read_text(encoding="utf-8")

    assert "sb_publishable_" not in content
    assert "sb_secret_" not in content
    assert "ypnofxjauldjxybvesbq" not in content
