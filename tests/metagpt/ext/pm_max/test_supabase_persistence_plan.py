from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
PLAN_PATH = REPO_ROOT / "docs" / "superpowers" / "plans" / "2026-04-29-pm-max-supabase-persistence.md"


def test_supabase_persistence_plan_covers_run_artifact_job_and_export_storage():
    content = PLAN_PATH.read_text(encoding="utf-8")

    assert "Supabase Persistence Strategy" in content
    assert "pm_max_runs" in content
    assert "pm_max_artifacts" in content
    assert "pm_max_jobs" in content
    assert "pm-max-exports" in content
    assert "owner_id" in content
    assert "Row Level Security" in content
    assert "local-vs-production storage behavior" in content
