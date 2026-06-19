from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
SCHEMA_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "schema.py"
STORE_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "store.py"
ORCHESTRATOR_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "orchestrator.py"


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_job_record_serializes_for_activity_contract():
    schema = load_module("pm_max_schema", SCHEMA_PATH)

    job = schema.JobRecord(
        job_id="job-001",
        run_id="run-001",
        kind=schema.JobKind.GENERATION,
        status=schema.JobStatus.IN_PROGRESS,
        message="Generating artifacts.",
    )

    payload = job.model_dump(mode="json")

    assert payload["job_id"] == "job-001"
    assert payload["run_id"] == "run-001"
    assert payload["kind"] == "generation"
    assert payload["status"] == "in_progress"
    assert payload["message"] == "Generating artifacts."
    assert payload["error"] == ""


def test_store_persists_job_lifecycle(tmp_path):
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    store_module = load_module("pm_max_store", STORE_PATH)
    store = store_module.PMMaxStore(tmp_path)
    job = schema.JobRecord(
        job_id="job-001",
        run_id="run-001",
        kind=schema.JobKind.RESEARCH,
        status=schema.JobStatus.IN_PROGRESS,
        message="Running research.",
    )

    store.save_job(job)
    loaded = store.load_jobs("run-001")

    assert (tmp_path / "run-001" / "jobs" / "job-001.json").exists()
    assert loaded[0].job_id == "job-001"
    assert loaded[0].status == schema.JobStatus.IN_PROGRESS

    failed = job.model_copy(update={"status": schema.JobStatus.FAILED, "error": "Research provider failed."})
    store.save_job(failed)

    assert store.load_jobs("run-001")[0].status == schema.JobStatus.FAILED
    assert store.load_jobs("run-001")[0].error == "Research provider failed."


def test_orchestrator_tracks_current_completed_and_failed_jobs_on_run():
    orchestrator = load_module("pm_max_orchestrator", ORCHESTRATOR_PATH)
    service = orchestrator.PMMaxOrchestrator()
    run = service.start_run(run_id="run-001", initial_prompt="Build an app.").run

    started = service.start_job(
        run,
        job_id="job-001",
        kind=orchestrator.JobKind.GENERATION,
        message="Generating artifacts.",
    ).run
    completed = service.complete_current_job(started).run
    failed = service.start_job(
        completed,
        job_id="job-002",
        kind=orchestrator.JobKind.REVISION,
        message="Revising artifact.",
    ).run
    failed = service.fail_current_job(failed, error="Revision failed.").run

    assert started.activity.current_job.job_id == "job-001"
    assert completed.activity.current_job is None
    assert completed.activity.completed_jobs[0].status == orchestrator.JobStatus.SUCCEEDED
    assert failed.activity.failed_jobs[0].job_id == "job-002"
    assert failed.activity.failed_jobs[0].error == "Revision failed."
