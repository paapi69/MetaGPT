from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
SCHEMA_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "schema.py"
VIEW_MODELS_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "web" / "view_models.py"


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_run_view_model_contains_ui_ready_state():
    schema = load_module("pm_max_schema", SCHEMA_PATH)
    view_models = load_module("pm_max_web_view_models", VIEW_MODELS_PATH)
    run = schema.RunSession(
        run_id="run-001",
        stage=schema.RunStage.SYNTHESIS,
        metadata=schema.RunMetadata(title="Founder SaaS", initial_prompt="Build it"),
        research=schema.RunResearchState(
            mode="light",
            is_required=True,
            completed=True,
            requested_topics=["pricing"],
            reasons=["Outside facts are needed for pricing."],
        ),
    )
    run.activity.current_job = schema.JobRecord(
        job_id="job-001",
        run_id="run-001",
        kind=schema.JobKind.GENERATION,
        status=schema.JobStatus.IN_PROGRESS,
        message="Generating artifacts.",
    )
    run.activity.completed_jobs = [
        schema.JobRecord(
            job_id="job-000",
            run_id="run-001",
            kind=schema.JobKind.RESEARCH,
            status=schema.JobStatus.SUCCEEDED,
            message="Research completed.",
        )
    ]
    run.activity.failed_jobs = [
        schema.JobRecord(
            job_id="job-err",
            run_id="run-001",
            kind=schema.JobKind.REVISION,
            status=schema.JobStatus.FAILED,
            message="Revising artifact.",
            error="Revision failed.",
        )
    ]
    artifact = schema.ArtifactDocument(
        artifact_id="prd-001",
        title="PRD",
        kind=schema.ArtifactKind.PRD,
        status=schema.ArtifactStatus.DRAFT,
        attributed_to=["Product Manager"],
        blockers=["Needs pricing decision"],
    )

    payload = view_models.build_run_view_model(run, artifacts=[artifact])

    assert payload["run"]["run_id"] == "run-001"
    assert payload["run"]["stage"] == "synthesis"
    assert payload["run"]["title"] == "Founder SaaS"
    assert payload["readiness"]["stage"] == "synthesis"
    assert payload["research"]["mode"] == "light"
    assert payload["artifact_cards"] == [
        {
            "artifact_id": "prd-001",
            "title": "PRD",
            "kind": "prd",
            "status": "draft",
            "attributed_to": ["Product Manager"],
            "blocker_count": 1,
            "version": 1,
            "include_in_export": True,
            "approval": {
                "is_approved": False,
                "approved_by": "",
                "approved_at": None,
            },
            "treatment": {
                "label": "PRD",
                "short_label": "PRD",
                "tone": "cyan",
                "review_focus": "Goals, workflows, acceptance criteria, and scope boundaries.",
            },
        }
    ]
    assert payload["export_state"]["is_export_ready"] is False
    assert payload["activity"]["current_job"] == {
        "job_id": "job-001",
        "kind": "generation",
        "status": "in_progress",
        "message": "Generating artifacts.",
        "error": "",
    }
    assert payload["activity"]["completed_jobs"][0]["status"] == "succeeded"
    assert payload["activity"]["completed_jobs"][0]["kind"] == "research"
    assert payload["activity"]["failed_jobs"][0]["status"] == "failed"
    assert payload["activity"]["failed_jobs"][0]["error"] == "Revision failed."


def test_run_view_model_contains_clarification_workspace_state():
    schema = load_module("pm_max_schema_clarification", SCHEMA_PATH)
    view_models = load_module("pm_max_web_view_models_clarification", VIEW_MODELS_PATH)
    run = schema.RunSession(
        run_id="run-clarify",
        stage=schema.RunStage.CLARIFICATION,
        metadata=schema.RunMetadata(
            title="Founder SaaS",
            initial_prompt="Build a tool for founders to turn ideas into build-ready plans.",
        ),
    )
    run.clarification.answers = [
        schema.ClarificationAnswer(
            dimension="user",
            answer="Solo founders with fuzzy product ideas.",
            rationale="Locks primary user before scope.",
        )
    ]

    payload = view_models.build_run_view_model(run)

    assert payload["clarification"]["is_active"] is True
    assert payload["clarification"]["current_question"] == {
        "dimension": "problem",
        "label": "Problem",
        "prompt": "What painful problem must be solved?",
        "why": "Clarifies problem so PM Max can safely pass the synthesis gate.",
    }
    assert payload["clarification"]["answers"][0]["answer"] == "Solo founders with fuzzy product ideas."
    assert payload["clarification"]["brief_summary"][0] == {
        "label": "Initial idea",
        "value": "Build a tool for founders to turn ideas into build-ready plans.",
    }


def test_run_view_model_contains_synthesis_workspace_state():
    schema = load_module("pm_max_schema_synthesis", SCHEMA_PATH)
    view_models = load_module("pm_max_web_view_models_synthesis", VIEW_MODELS_PATH)
    run = schema.RunSession(
        run_id="run-synthesis",
        stage=schema.RunStage.SYNTHESIS,
        metadata=schema.RunMetadata(
            title="Founder SaaS",
            initial_prompt="Build a tool for founders to turn ideas into build-ready plans.",
        ),
        research=schema.RunResearchState(
            mode="light",
            completed=True,
            findings=[{"topic": "market", "summary": "Founders compare tools by time-to-plan."}],
        ),
    )
    run.clarification.answers = [
        schema.ClarificationAnswer(dimension="user", answer="Solo founders planning MVPs."),
        schema.ClarificationAnswer(dimension="problem", answer="Ideas stay too vague for engineers."),
        schema.ClarificationAnswer(dimension="outcome", answer="A build-ready handoff pack."),
    ]

    payload = view_models.build_run_view_model(run)

    assert payload["synthesis"]["is_active"] is True
    assert payload["synthesis"]["definition_sections"][0] == {
        "label": "User",
        "value": "Solo founders planning MVPs.",
    }
    assert payload["synthesis"]["definition_sections"][2]["label"] == "Outcome"
    assert payload["synthesis"]["research_notes"] == ["market: Founders compare tools by time-to-plan."]
    assert "Scope boundary still needs synthesis-ready detail." in payload["synthesis"]["unresolved_gaps"]
    assert payload["synthesis"]["generation_action"] == {
        "label": "Generate Artifacts",
        "enabled": True,
        "endpoint": "/api/runs/run-synthesis/generate",
    }


def test_run_view_model_contains_right_rail_diagnostics():
    schema = load_module("pm_max_schema_diagnostics", SCHEMA_PATH)
    view_models = load_module("pm_max_web_view_models_diagnostics", VIEW_MODELS_PATH)
    run = schema.RunSession(
        run_id="run-diagnostics",
        stage=schema.RunStage.REVIEW,
        metadata=schema.RunMetadata(initial_prompt="Build a task planner."),
    )
    run.clarification.answers = [
        schema.ClarificationAnswer(dimension="user", answer="Solo founders."),
        schema.ClarificationAnswer(dimension="problem", answer="Planning is vague."),
    ]
    artifact = schema.ArtifactDocument(
        artifact_id="prd-001",
        title="PRD",
        kind=schema.ArtifactKind.PRD,
        status=schema.ArtifactStatus.IN_REVIEW,
        blockers=["Outcome metric missing"],
        dependency_warnings=[
            schema.DependencyWarning(
                artifact_id="brief-001",
                message="Brief changed after PRD draft.",
            )
        ],
    )

    payload = view_models.build_run_view_model(run, artifacts=[artifact])

    assert payload["diagnostics"]["assumptions"] == [
        "Clarification gate before generation",
        "Desktop-first workspace",
        "Artifacts center workflow",
    ]
    assert payload["diagnostics"]["dependency_warnings"] == ["PRD: Brief changed after PRD draft."]
    assert payload["diagnostics"]["risk_matrix"]["unresolved_dimensions"][0] == {
        "dimension": "user",
        "label": "User",
        "state": "resolved",
    }
    assert payload["diagnostics"]["risk_matrix"]["unresolved_dimensions"][2]["state"] == "unresolved"
    assert payload["diagnostics"]["risk_matrix"]["dependency_health"][0] == {
        "artifact_id": "prd-001",
        "label": "PRD",
        "state": "warning",
    }


def test_run_view_model_contains_artifact_board_and_detail_state():
    schema = load_module("pm_max_schema_artifact_board", SCHEMA_PATH)
    view_models = load_module("pm_max_web_view_models_artifact_board", VIEW_MODELS_PATH)
    run = schema.RunSession(
        run_id="run-artifacts",
        stage=schema.RunStage.REVIEW,
        metadata=schema.RunMetadata(initial_prompt="Build a PM cockpit."),
    )
    artifacts = [
        schema.ArtifactDocument(
            artifact_id="brief-001",
            title="Founder Brief",
            kind=schema.ArtifactKind.BRIEF,
            status=schema.ArtifactStatus.IN_REVIEW,
            attributed_to=["Product Manager"],
            sections=[
                schema.ArtifactSection(
                    section_id="brief-summary",
                    heading="Summary",
                    body="Founder problem and success outcome.",
                )
            ],
        ),
        schema.ArtifactDocument(
            artifact_id="prd-001",
            title="PRD",
            kind=schema.ArtifactKind.PRD,
            status=schema.ArtifactStatus.BLOCKED,
            attributed_to=["Product Manager"],
            blockers=["Outcome metric missing"],
            dependency_warnings=[
                schema.DependencyWarning(
                    artifact_id="brief-001",
                    message="Brief changed after PRD draft.",
                )
            ],
        ),
    ]

    payload = view_models.build_run_view_model(run, artifacts=artifacts)

    assert payload["artifact_board"]["summary"] == {
        "total_count": 2,
        "blocked_count": 1,
        "approved_count": 0,
        "export_included_count": 2,
    }
    assert payload["artifact_board"]["filters"] == {
        "kinds": ["brief", "prd"],
        "statuses": ["blocked", "in_review"],
    }
    assert payload["artifact_board"]["groups"][0]["status"] == "blocked"
    assert payload["artifact_board"]["groups"][0]["artifacts"][0]["artifact_id"] == "prd-001"
    assert payload["artifact_board"]["groups"][1]["status"] == "in_review"
    assert payload["artifact_board"]["selected_artifact"] == {
        "artifact_id": "brief-001",
        "title": "Founder Brief",
        "kind": "brief",
        "status": "in_review",
        "attributed_to": ["Product Manager"],
        "version": 1,
            "include_in_export": True,
            "treatment": {
                "label": "Brief",
                "short_label": "Brief",
                "tone": "violet",
                "review_focus": "Problem framing, user signal, outcome, constraints, and risks.",
            },
            "approval": {
                "is_approved": False,
                "approved_by": "",
                "approved_at": None,
            },
            "review_actions": {
                "approve_endpoint": "/api/artifacts/brief-001/approve",
                "revise_endpoint": "/api/artifacts/brief-001/revise",
                "can_approve": True,
                "can_revise": True,
            },
            "blockers": [],
            "dependency_warnings": [],
            "sections": [
            {
                "section_id": "brief-summary",
                "heading": "Summary",
                "body": "Founder problem and success outcome.",
            }
        ],
    }


def test_artifact_card_treatments_cover_all_artifact_kinds():
    schema = load_module("pm_max_schema_artifact_treatments", SCHEMA_PATH)
    view_models = load_module("pm_max_web_view_models_artifact_treatments", VIEW_MODELS_PATH)
    run = schema.RunSession(
        run_id="run-treatments",
        stage=schema.RunStage.REVIEW,
        metadata=schema.RunMetadata(initial_prompt="Build a PM cockpit."),
    )
    artifacts = [
        schema.ArtifactDocument(artifact_id=f"{kind.value}-001", title=kind.value, kind=kind)
        for kind in schema.ArtifactKind
    ]

    payload = view_models.build_run_view_model(run, artifacts=artifacts)
    treatments = {
        artifact["kind"]: artifact["treatment"]
        for artifact in payload["artifact_cards"]
    }

    assert treatments == {
        "brief": {
            "label": "Brief",
            "short_label": "Brief",
            "tone": "violet",
            "review_focus": "Problem framing, user signal, outcome, constraints, and risks.",
        },
        "research": {
            "label": "Research",
            "short_label": "Research",
            "tone": "amber",
            "review_focus": "Outside facts, sources, assumptions, and confidence notes.",
        },
        "prd": {
            "label": "PRD",
            "short_label": "PRD",
            "tone": "cyan",
            "review_focus": "Goals, workflows, acceptance criteria, and scope boundaries.",
        },
        "architecture": {
            "label": "Architecture",
            "short_label": "Arch",
            "tone": "indigo",
            "review_focus": "System shape, integration boundaries, and storage assumptions.",
        },
        "execution": {
            "label": "Execution",
            "short_label": "Exec",
            "tone": "lime",
            "review_focus": "Sequenced tickets, dependencies, and delivery order.",
        },
        "qa": {
            "label": "QA",
            "short_label": "QA",
            "tone": "rose",
            "review_focus": "Verification strategy, acceptance checks, and failure paths.",
        },
        "decision_log": {
            "label": "Decision Log",
            "short_label": "Log",
            "tone": "silver",
            "review_focus": "Captured assumptions, tradeoffs, and open decisions.",
        },
    }
    assert payload["artifact_board"]["artifacts"][0]["treatment"] == treatments["brief"]
    assert payload["artifact_board"]["groups"][0]["artifacts"][0]["treatment"] == treatments["brief"]


def test_run_view_model_contains_export_review_surface_state():
    schema = load_module("pm_max_schema_export_review", SCHEMA_PATH)
    view_models = load_module("pm_max_web_view_models_export_review", VIEW_MODELS_PATH)
    run = schema.RunSession(run_id="run-export", stage=schema.RunStage.REVIEW)
    approved = schema.ArtifactDocument(
        artifact_id="brief-001",
        title="Founder Brief",
        kind=schema.ArtifactKind.BRIEF,
        status=schema.ArtifactStatus.APPROVED,
        approval=schema.ApprovalMetadata(is_approved=True, approved_by="sahil"),
    )
    blocked = schema.ArtifactDocument(
        artifact_id="prd-001",
        title="PRD",
        kind=schema.ArtifactKind.PRD,
        status=schema.ArtifactStatus.IN_REVIEW,
        blockers=["Acceptance criteria missing"],
        dependency_warnings=[
            schema.DependencyWarning(
                artifact_id="brief-001",
                message="Brief changed after PRD draft.",
            )
        ],
    )

    payload = view_models.build_run_view_model(run, artifacts=[approved, blocked])

    assert payload["export_state"] == {
        "is_export_ready": False,
        "included_artifact_count": 2,
        "approved_artifact_count": 1,
        "required_artifact_count": 2,
        "blocker_count": 1,
        "dependency_warning_count": 1,
        "included_artifacts": [
            {"artifact_id": "brief-001", "title": "Founder Brief", "status": "approved"},
            {"artifact_id": "prd-001", "title": "PRD", "status": "in_review"},
        ],
        "can_export": False,
        "export_endpoint": "/api/runs/run-export/export",
    }


def test_error_view_model_has_stable_shape():
    view_models = load_module("pm_max_web_view_models", VIEW_MODELS_PATH)

    assert view_models.build_error_view_model("not_found", "Run missing-run was not found.") == {
        "error": {
            "code": "not_found",
            "message": "Run missing-run was not found.",
        }
    }


def test_health_view_model_exposes_only_public_supabase_auth_config():
    config = load_module("pm_max_config_health_auth", REPO_ROOT / "metagpt" / "ext" / "pm_max" / "config.py")
    view_models = load_module("pm_max_web_view_models_health_auth", VIEW_MODELS_PATH)
    runtime_config = config.PMMaxRuntimeConfig(
        auth_mode="supabase",
        supabase_url="https://example.supabase.co",
        supabase_anon_key="sb_publishable_test",
        supabase_secret_key="sb_secret_test",
        supabase_jwt_secret="legacy-secret",
    )

    payload = view_models.build_health_view_model(runtime_config)

    assert payload == {
        "status": "ok",
        "product": "pm_max",
        "auth": {
            "mode": "supabase",
            "supabase_url": "https://example.supabase.co",
            "supabase_anon_key": "sb_publishable_test",
        },
    }
    assert "sb_secret_test" not in str(payload)
    assert "legacy-secret" not in str(payload)
