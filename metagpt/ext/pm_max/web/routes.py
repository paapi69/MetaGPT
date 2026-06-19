"""Route definitions for PM Max web app."""

import logging
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from uuid import uuid4

from aiohttp import web


def _load_local_view_models():
    view_model_path = Path(__file__).with_name("view_models.py")
    spec = spec_from_file_location("pm_max_web_view_models", view_model_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _load_local_pm_max_module(module_name: str):
    module_path = Path(__file__).resolve().parents[1] / f"{module_name}.py"
    spec = spec_from_file_location(f"pm_max_{module_name}", module_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


if __package__:
    from ..auth import current_user
    from ..orchestrator import (
        ApprovalMetadata,
        ArtifactSection,
        ArtifactStatus,
        CLARIFICATION_DIMENSION_ORDER,
        ClarificationAnswer,
        ClarificationGateInput,
        DependencyWarning,
        JobKind,
        JobStatus,
        PMMaxOrchestrator,
        ResearchPolicyInput,
        RunStage,
        utc_now,
    )
    from ..observability import log_event
    from .view_models import build_error_view_model, build_health_view_model, build_run_view_model
else:
    _auth = _load_local_pm_max_module("auth")
    _observability = _load_local_pm_max_module("observability")
    _view_models = _load_local_view_models()
    _orchestrator = _load_local_pm_max_module("orchestrator")

    current_user = _auth.current_user
    log_event = _observability.log_event
    CLARIFICATION_DIMENSION_ORDER = _orchestrator.CLARIFICATION_DIMENSION_ORDER
    ApprovalMetadata = _orchestrator.ApprovalMetadata
    ArtifactSection = _orchestrator.ArtifactSection
    ArtifactStatus = _orchestrator.ArtifactStatus
    ClarificationAnswer = _orchestrator.ClarificationAnswer
    ClarificationGateInput = _orchestrator.ClarificationGateInput
    DependencyWarning = _orchestrator.DependencyWarning
    JobKind = _orchestrator.JobKind
    JobStatus = _orchestrator.JobStatus
    PMMaxOrchestrator = _orchestrator.PMMaxOrchestrator
    ResearchPolicyInput = _orchestrator.ResearchPolicyInput
    RunStage = _orchestrator.RunStage
    utc_now = _orchestrator.utc_now
    build_error_view_model = _view_models.build_error_view_model
    build_health_view_model = _view_models.build_health_view_model
    build_run_view_model = _view_models.build_run_view_model

STATIC_DIR_KEY = web.AppKey("pm_max_static_dir", Path)
RUNS_KEY = web.AppKey("pm_max_runs", dict)
ARTIFACTS_KEY = web.AppKey("pm_max_artifacts", dict)
PUBLIC_RUNTIME_CONFIG_KEY = web.AppKey("pm_max_public_runtime_config", object)
LOG = logging.getLogger("pm_max.web")


async def index(request: web.Request) -> web.Response:
    """Serve PM Max shell."""
    static_dir: Path = request.app[STATIC_DIR_KEY]
    index_path = static_dir / "index.html"
    return web.Response(text=index_path.read_text(encoding="utf-8"), content_type="text/html")


async def health(request: web.Request) -> web.Response:
    """Return basic app health."""
    return web.json_response(build_health_view_model(request.app.get(PUBLIC_RUNTIME_CONFIG_KEY)))


async def bootstrap_state(request: web.Request) -> web.Response:
    """Return minimal bootstrap payload."""
    run = _current_run(request)
    if run is None:
        return web.json_response({"run": None})
    return web.json_response(build_run_view_model(run, artifacts=_artifacts_for_run(request, run.run_id)))


async def current_run(request: web.Request) -> web.Response:
    """Return current run placeholder."""
    run = _current_run(request)
    if run is None:
        return web.json_response({"run": None})
    return web.json_response(build_run_view_model(run, artifacts=_artifacts_for_run(request, run.run_id)))


async def start_run(request: web.Request) -> web.Response:
    """Create a PM Max run."""
    payload = await request.json()
    run_id = payload.get("run_id") or f"run-{uuid4().hex}"
    initial_prompt = payload.get("initial_prompt", "")
    title = payload.get("title", "")

    if "structured_brief" in payload:
        brief = payload["structured_brief"]
        title = brief.get("title", title)
        initial_prompt = brief.get("summary", initial_prompt)

    result = PMMaxOrchestrator().start_run(
        run_id=run_id,
        initial_prompt=initial_prompt,
        title=title,
    )
    result.run.metadata.owner_id = current_user(request).user_id
    request.app[RUNS_KEY][run_id] = result.run

    return web.json_response(build_run_view_model(result.run), status=201)


async def get_run(request: web.Request) -> web.Response:
    """Fetch a run by id."""
    run_id = request.match_info["run_id"]
    run = request.app[RUNS_KEY].get(run_id)
    if run is None or not _run_is_visible_to_request(request, run):
        return _error_response("not_found", f"Run {run_id} was not found.", status=404)
    return web.json_response(build_run_view_model(run, artifacts=_artifacts_for_run(request, run_id)))


async def submit_answer(request: web.Request) -> web.Response:
    """Submit clarification answers and return next run state."""
    run_id = request.match_info["run_id"]
    run = request.app[RUNS_KEY].get(run_id)
    if run is None or not _run_is_visible_to_request(request, run):
        return _error_response("not_found", f"Run {run_id} was not found.", status=404)

    payload = await request.json()
    run = _run_with_clarification_answers(run, payload.get("answers", []))
    scores = _parse_scores(payload.get("scores", {}))
    research_payload = payload.get("research", {})
    result = PMMaxOrchestrator().submit_clarification(
        run=run,
        gate_input=ClarificationGateInput(scores=scores),
        research_input=ResearchPolicyInput(**research_payload),
    )
    request.app[RUNS_KEY][run_id] = result.run

    readiness = {
        "is_blocked": result.is_blocked,
        "score": result.gate_result.total_score if result.gate_result else None,
        "reasons": result.reasons,
    }
    return web.json_response(
        build_run_view_model(
            result.run,
            artifacts=_artifacts_for_run(request, run_id),
            readiness=readiness,
        )
    )


async def trigger_research(request: web.Request) -> web.Response:
    """Mark required research complete for a run."""
    run_id = request.match_info["run_id"]
    run = request.app[RUNS_KEY].get(run_id)
    if run is None or not _run_is_visible_to_request(request, run):
        return _error_response("not_found", f"Run {run_id} was not found.", status=404)
    payload = await _json_or_empty(request)
    orchestrator = PMMaxOrchestrator()
    research_job = orchestrator.start_job(
        run,
        job_id=f"job-{uuid4().hex}",
        kind=JobKind.RESEARCH,
        message="Running research.",
    )
    if payload.get("error"):
        failed_job = orchestrator.fail_current_job(research_job.run, payload["error"])
        request.app[RUNS_KEY][run_id] = failed_job.run
        log_event(
            LOG,
            "pm_max.research_failed",
            level="error",
            run_id=run_id,
            stage=failed_job.run.stage.value,
            error=payload["error"],
        )
        response_payload = build_run_view_model(failed_job.run, artifacts=_artifacts_for_run(request, run_id))
        response_payload.update(build_error_view_model("job_failed", payload["error"]))
        return web.json_response(response_payload, status=502)
    completed_job = orchestrator.complete_current_job(research_job.run)
    result = orchestrator.complete_research(completed_job.run, findings=payload.get("findings", []))
    request.app[RUNS_KEY][run_id] = result.run
    if result.artifacts:
        request.app[ARTIFACTS_KEY].setdefault(run_id, [])
        request.app[ARTIFACTS_KEY][run_id] = [
            artifact for artifact in request.app[ARTIFACTS_KEY][run_id]
            if artifact.artifact_id != result.artifacts[0].artifact_id
        ] + result.artifacts
    return web.json_response(build_run_view_model(result.run, artifacts=_artifacts_for_run(request, run_id)))


async def generate_artifacts(request: web.Request) -> web.Response:
    """Start artifact generation if run is synthesis-ready."""
    run_id = request.match_info["run_id"]
    run = request.app[RUNS_KEY].get(run_id)
    if run is None or not _run_is_visible_to_request(request, run):
        return _error_response("not_found", f"Run {run_id} was not found.", status=404)
    payload = await _json_or_empty(request)
    result = PMMaxOrchestrator().begin_generation(run)
    if result.is_blocked:
        request.app[RUNS_KEY][run_id] = result.run
        payload = build_run_view_model(result.run, artifacts=_artifacts_for_run(request, run_id))
        message = result.reasons[0]
        if run.stage == RunStage.RESEARCH and run.research.is_required and not run.research.completed:
            message = "Required research must complete before generation."
        payload.update(build_error_view_model("blocked", message))
        return web.json_response(payload, status=409)

    orchestrator = PMMaxOrchestrator()
    job_result = orchestrator.start_job(
        result.run,
        job_id=f"job-{uuid4().hex}",
        kind=JobKind.GENERATION,
        message="Generating artifacts.",
    )
    if payload.get("error"):
        failed_job = orchestrator.fail_current_job(job_result.run, payload["error"])
        request.app[RUNS_KEY][run_id] = failed_job.run
        log_event(
            LOG,
            "pm_max.generation_failed",
            level="error",
            run_id=run_id,
            stage=failed_job.run.stage.value,
            error=payload["error"],
        )
        response_payload = build_run_view_model(failed_job.run, artifacts=_artifacts_for_run(request, run_id))
        response_payload.update(build_error_view_model("job_failed", payload["error"]))
        return web.json_response(response_payload, status=502)
    completed_job = orchestrator.complete_current_job(job_result.run)
    review_result = orchestrator.complete_generation(completed_job.run)
    request.app[RUNS_KEY][run_id] = review_result.run
    if review_result.artifacts:
        request.app[ARTIFACTS_KEY][run_id] = _upsert_artifacts(
            _artifacts_for_run(request, run_id),
            review_result.artifacts,
        )
    return web.json_response(build_run_view_model(review_result.run, artifacts=_artifacts_for_run(request, run_id)))


async def revise_artifact(request: web.Request) -> web.Response:
    """Record artifact revision instruction."""
    artifact_id = request.match_info["artifact_id"]
    found = _find_artifact(request, artifact_id)
    if found is None:
        return _error_response("not_found", f"Artifact {artifact_id} was not found.", status=404)

    run_id, artifact = found
    run = request.app[RUNS_KEY][run_id]
    payload = await _json_or_empty(request)
    instruction = payload.get("instruction", "").strip()
    requested_by = payload.get("requested_by", "").strip() or "reviewer"
    if not instruction:
        return _error_response("invalid_request", "Revision instruction is required.", status=400)

    orchestrator = PMMaxOrchestrator()
    revision_job = orchestrator.start_job(
        run,
        job_id=f"job-{uuid4().hex}",
        kind=JobKind.REVISION,
        message="Revising artifact.",
    )
    completed_job = orchestrator.complete_current_job(revision_job.run)
    revised = _revised_artifact(artifact, instruction, requested_by)
    artifacts = _mark_downstream_stale(
        _upsert_artifacts(_artifacts_for_run(request, run_id), [revised]),
        revised,
    )
    request.app[ARTIFACTS_KEY][run_id] = artifacts
    request.app[RUNS_KEY][run_id] = completed_job.run.model_copy(
        update={"stage": RunStage.REVIEW, "updated_at": utc_now()}
    )
    return web.json_response(
        build_run_view_model(
            request.app[RUNS_KEY][run_id],
            artifacts=_artifacts_for_run(request, run_id),
        )
    )


async def approve_artifact(request: web.Request) -> web.Response:
    """Approve an artifact."""
    artifact_id = request.match_info["artifact_id"]
    found = _find_artifact(request, artifact_id)
    if found is None:
        return _error_response("not_found", f"Artifact {artifact_id} was not found.", status=404)

    run_id, artifact = found
    artifacts = _artifacts_for_run(request, run_id)
    if _approval_is_blocked(artifact):
        payload = build_run_view_model(request.app[RUNS_KEY][run_id], artifacts=artifacts)
        payload.update(
            build_error_view_model(
                "blocked",
                f"Artifact {artifact_id} has unresolved dependencies.",
            )
        )
        return web.json_response(payload, status=409)

    payload = await _json_or_empty(request)
    approved = artifact.model_copy(
        update={
            "status": ArtifactStatus.APPROVED,
            "approval": ApprovalMetadata(
                is_approved=True,
                approved_by=payload.get("approved_by", "") or "reviewer",
                approved_at=utc_now(),
            ),
            "last_updated_at": utc_now(),
        }
    )
    artifacts = _upsert_artifacts(artifacts, [approved])
    request.app[ARTIFACTS_KEY][run_id] = artifacts
    run = request.app[RUNS_KEY][run_id]
    if _all_export_included_artifacts_approved(artifacts):
        run = run.model_copy(update={"stage": RunStage.EXPORT_READY, "updated_at": utc_now()})
    request.app[RUNS_KEY][run_id] = run
    return web.json_response(build_run_view_model(run, artifacts=artifacts))


async def export_bundle(request: web.Request) -> web.Response:
    """Export a run when export-ready."""
    run_id = request.match_info["run_id"]
    run = request.app[RUNS_KEY].get(run_id)
    if run is None or not _run_is_visible_to_request(request, run):
        return _error_response("not_found", f"Run {run_id} was not found.", status=404)
    artifacts = _artifacts_for_run(request, run_id)
    if _has_export_blockers(artifacts):
        log_event(LOG, "pm_max.export_blocked", level="warning", run_id=run_id, stage=run.stage.value, reason="blockers")
        payload = build_run_view_model(run, artifacts=artifacts)
        payload.update(
            build_error_view_model(
                "blocked",
                "Export is blocked by artifact blockers or dependency warnings.",
            )
        )
        return web.json_response(payload, status=409)
    if artifacts and not _all_export_included_artifacts_approved(artifacts):
        log_event(LOG, "pm_max.export_blocked", level="warning", run_id=run_id, stage=run.stage.value, reason="approvals")
        payload = build_run_view_model(run, artifacts=artifacts)
        payload.update(
            build_error_view_model(
                "blocked",
                "Export requires all included artifacts to be approved.",
            )
        )
        return web.json_response(payload, status=409)
    if run.stage != RunStage.EXPORT_READY:
        log_event(LOG, "pm_max.export_blocked", level="warning", run_id=run_id, stage=run.stage.value, reason="stage")
        return _error_response("blocked", f"Run {run_id} is not export-ready.", status=409)
    exported = run.model_copy(update={"stage": RunStage.EXPORTED, "exported_at": utc_now(), "updated_at": utc_now()})
    request.app[RUNS_KEY][run_id] = exported
    payload = build_run_view_model(exported, artifacts=artifacts)
    payload["bundle"] = _assemble_export_bundle_payload(run_id, artifacts)
    return web.json_response(payload)


def build_routes(static_dir: Path) -> list[web.RouteDef]:
    """Build route table for app bootstrap."""
    return [
        web.get("/", index),
        web.get("/health", health),
        web.get("/api/bootstrap", bootstrap_state),
        web.get("/api/runs/current", current_run),
        web.post("/api/runs", start_run),
        web.get("/api/runs/{run_id}", get_run),
        web.post("/api/runs/{run_id}/answers", submit_answer),
        web.post("/api/runs/{run_id}/research", trigger_research),
        web.post("/api/runs/{run_id}/generate", generate_artifacts),
        web.post("/api/artifacts/{artifact_id}/revise", revise_artifact),
        web.post("/api/artifacts/{artifact_id}/approve", approve_artifact),
        web.post("/api/runs/{run_id}/export", export_bundle),
    ]


def _parse_scores(raw_scores: dict) -> dict:
    return {
        dimension: raw_scores.get(dimension.value, 0)
        for dimension in CLARIFICATION_DIMENSION_ORDER
    }


def _current_run(request: web.Request):
    runs = [
        run
        for run in request.app[RUNS_KEY].values()
        if _run_is_visible_to_request(request, run)
    ]
    if not runs:
        return None
    return runs[-1]


def _artifacts_for_run(request: web.Request, run_id: str) -> list:
    return request.app[ARTIFACTS_KEY].get(run_id, [])


def _run_with_clarification_answers(run, raw_answers: list[dict]):
    if not raw_answers:
        return run
    answers = [
        ClarificationAnswer(
            dimension=answer.get("dimension", ""),
            answer=answer.get("answer", ""),
            rationale=answer.get("rationale", ""),
        )
        for answer in raw_answers
    ]
    clarification = run.clarification.model_copy(
        update={"answers": run.clarification.answers + answers}
    )
    return run.model_copy(update={"clarification": clarification})


def _upsert_artifacts(existing: list, incoming: list) -> list:
    incoming_ids = {artifact.artifact_id for artifact in incoming}
    return [artifact for artifact in existing if artifact.artifact_id not in incoming_ids] + incoming


def _find_artifact(request: web.Request, artifact_id: str):
    for run_id, artifacts in request.app[ARTIFACTS_KEY].items():
        run = request.app[RUNS_KEY].get(run_id)
        if run is None or not _run_is_visible_to_request(request, run):
            continue
        for artifact in artifacts:
            if artifact.artifact_id == artifact_id:
                return run_id, artifact
    return None


def _run_is_visible_to_request(request: web.Request, run) -> bool:
    owner_id = run.metadata.owner_id
    return not owner_id or owner_id == current_user(request).user_id


def _approval_is_blocked(artifact) -> bool:
    return (
        bool(artifact.blockers)
        or bool(artifact.dependency_warnings)
        or artifact.status in {ArtifactStatus.BLOCKED, ArtifactStatus.STALE}
    )


def _all_export_included_artifacts_approved(artifacts: list) -> bool:
    included = [artifact for artifact in artifacts if artifact.include_in_export]
    return bool(included) and all(artifact.status == ArtifactStatus.APPROVED for artifact in included)


def _has_export_blockers(artifacts: list) -> bool:
    included = [artifact for artifact in artifacts if artifact.include_in_export]
    return any(artifact.blockers or artifact.dependency_warnings for artifact in included)


def _assemble_export_bundle_payload(run_id: str, artifacts: list) -> dict:
    included = [artifact for artifact in artifacts if artifact.include_in_export]
    files = {
        f"{artifact.artifact_id}.md": artifact.render_markdown()
        for artifact in included
    }
    files["handoff-pack.md"] = _render_handoff_markdown(included)
    artifact_files = {
        artifact.artifact_id: f"{artifact.artifact_id}.md"
        for artifact in included
    }
    return {
        "bundle_id": f"bundle-{run_id}",
        "run_id": run_id,
        "format": "markdown",
        "manifest": {
            "bundle_id": f"bundle-{run_id}",
            "run_id": run_id,
            "included_artifact_ids": list(artifact_files.keys()),
            "artifact_files": artifact_files,
            "handoff_pack_file": "handoff-pack.md",
            "format": "markdown",
        },
        "files": files,
    }


def _render_handoff_markdown(artifacts: list) -> str:
    parts = ["# PM Max Handoff Pack"]
    for artifact in artifacts:
        parts.extend([f"## {artifact.title}", artifact.render_markdown()])
    return "\n\n".join(parts)


def _revised_artifact(artifact, instruction: str, requested_by: str):
    revision_section = ArtifactSection(
        section_id=f"revision_{artifact.version + 1}",
        heading="Revision Request",
        body=f"{requested_by}: {instruction}",
    )
    return artifact.model_copy(
        update={
            "sections": artifact.sections + [revision_section],
            "version": artifact.version + 1,
            "status": ArtifactStatus.IN_REVIEW,
            "approval": ApprovalMetadata(),
            "dependency_warnings": [],
            "last_updated_at": utc_now(),
        }
    )


def _mark_downstream_stale(artifacts: list, revised):
    revised_rank = _artifact_dependency_rank(revised.kind.value)
    warning = DependencyWarning(
        artifact_id=revised.artifact_id,
        message=f"{revised.title} changed after this artifact was drafted.",
    )
    updated = []
    for artifact in artifacts:
        if artifact.artifact_id == revised.artifact_id:
            updated.append(artifact)
            continue
        if _artifact_dependency_rank(artifact.kind.value) > revised_rank:
            warnings = [
                existing
                for existing in artifact.dependency_warnings
                if existing.artifact_id != revised.artifact_id
            ] + [warning]
            updated.append(
                artifact.model_copy(
                    update={
                        "status": ArtifactStatus.STALE,
                        "approval": ApprovalMetadata(),
                        "dependency_warnings": warnings,
                        "last_updated_at": utc_now(),
                    }
                )
            )
        else:
            updated.append(artifact)
    return updated


def _artifact_dependency_rank(kind: str) -> int:
    ranks = {
        "research": 0,
        "brief": 1,
        "prd": 2,
        "architecture": 3,
        "execution": 4,
        "qa": 5,
        "decision_log": 6,
    }
    return ranks.get(kind, 99)


def _error_response(code: str, message: str, status: int) -> web.Response:
    return web.json_response(build_error_view_model(code, message), status=status)


async def _json_or_empty(request: web.Request) -> dict:
    if not request.can_read_body:
        return {}
    try:
        return await request.json()
    except Exception:
        return {}
