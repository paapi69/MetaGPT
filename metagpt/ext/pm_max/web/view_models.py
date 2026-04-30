"""View-model helpers for PM Max web responses."""

CLARIFICATION_DIMENSIONS = (
    {
        "dimension": "user",
        "label": "User",
        "prompt": "Who is this for?",
        "why": "Clarifies user so PM Max can safely pass the synthesis gate.",
    },
    {
        "dimension": "problem",
        "label": "Problem",
        "prompt": "What painful problem must be solved?",
        "why": "Clarifies problem so PM Max can safely pass the synthesis gate.",
    },
    {
        "dimension": "outcome",
        "label": "Outcome",
        "prompt": "What result should the product create?",
        "why": "Clarifies outcome so PM Max can safely pass the synthesis gate.",
    },
    {
        "dimension": "scope",
        "label": "Scope boundary",
        "prompt": "What is in scope and out of scope?",
        "why": "Clarifies scope boundary so PM Max can safely pass the synthesis gate.",
    },
    {
        "dimension": "workflow",
        "label": "Workflow",
        "prompt": "What is the core workflow?",
        "why": "Clarifies workflow so PM Max can safely pass the synthesis gate.",
    },
    {
        "dimension": "constraints",
        "label": "Constraints",
        "prompt": "What constraints shape the solution?",
        "why": "Clarifies constraints so PM Max can avoid brittle recommendations.",
    },
    {
        "dimension": "risks_unknowns",
        "label": "Risks and unknowns",
        "prompt": "What could block, invalidate, or materially change the plan?",
        "why": "Clarifies risks so PM Max can protect downstream artifacts.",
    },
)

ARTIFACT_TREATMENTS = {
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


def build_health_view_model(config=None) -> dict:
    """Return basic health payload."""
    payload = {"status": "ok", "product": "pm_max"}
    if config is not None and config.auth_mode == "supabase":
        payload["auth"] = {
            "mode": config.auth_mode,
            "supabase_url": config.supabase_url,
            "supabase_anon_key": config.supabase_anon_key,
        }
    return payload


def build_run_view_model(run, artifacts=None, readiness=None) -> dict:
    """Return UI-ready run payload."""
    artifacts = artifacts or []
    readiness = readiness or {}
    blockers = _collect_blockers(artifacts)

    return {
        "run": {
            "run_id": run.run_id,
            "stage": run.stage.value,
            "title": run.metadata.title,
            "initial_prompt": run.metadata.initial_prompt,
            "updated_at": run.updated_at.isoformat().replace("+00:00", "Z"),
        },
        "readiness": {
            "stage": run.stage.value,
            "is_blocked": readiness.get("is_blocked", False),
            "score": readiness.get("score"),
            "reasons": readiness.get("reasons", []),
            "blocker_count": len(blockers),
        },
        "blockers": blockers,
        "research": {
            "mode": run.research.mode,
            "is_required": run.research.is_required,
            "completed": run.research.completed,
            "requested_topics": run.research.requested_topics,
            "reasons": run.research.reasons,
            "findings": run.research.findings,
        },
        "clarification": build_clarification_view_model(run),
        "synthesis": build_synthesis_view_model(run),
        "artifact_cards": [build_artifact_card_view_model(artifact) for artifact in artifacts],
        "artifact_board": build_artifact_board_view_model(artifacts),
        "diagnostics": build_diagnostics_view_model(run, artifacts),
        "export_state": build_export_state_view_model(run, artifacts),
        "activity": build_activity_view_model(run.activity),
    }


def build_artifact_card_view_model(artifact) -> dict:
    """Return compact artifact card payload."""
    kind = artifact.kind.value
    return {
        "artifact_id": artifact.artifact_id,
        "title": artifact.title,
        "kind": kind,
        "status": artifact.status.value,
        "attributed_to": artifact.attributed_to,
        "blocker_count": len(artifact.blockers),
        "version": artifact.version,
        "include_in_export": artifact.include_in_export,
        "approval": _approval_view_model(artifact.approval),
        "treatment": _artifact_treatment(kind),
    }


def build_artifact_board_view_model(artifacts) -> dict:
    """Return full artifact board and detail payload."""
    grouped_statuses = sorted({artifact.status.value for artifact in artifacts})
    groups = [
        {
            "status": status,
            "label": _title_case(status),
            "artifacts": [
                build_artifact_card_view_model(artifact)
                for artifact in artifacts
                if artifact.status.value == status
            ],
        }
        for status in grouped_statuses
    ]

    return {
        "summary": {
            "total_count": len(artifacts),
            "blocked_count": len([artifact for artifact in artifacts if artifact.status.value == "blocked" or artifact.blockers]),
            "approved_count": len([artifact for artifact in artifacts if artifact.status.value == "approved"]),
            "export_included_count": len([artifact for artifact in artifacts if artifact.include_in_export]),
        },
        "filters": {
            "kinds": sorted({artifact.kind.value for artifact in artifacts}),
            "statuses": grouped_statuses,
        },
        "groups": groups,
        "artifacts": [build_artifact_detail_view_model(artifact) for artifact in artifacts],
        "selected_artifact": build_artifact_detail_view_model(artifacts[0]) if artifacts else None,
    }


def build_artifact_detail_view_model(artifact) -> dict:
    """Return artifact detail payload for the review surface."""
    kind = artifact.kind.value
    return {
        "artifact_id": artifact.artifact_id,
        "title": artifact.title,
        "kind": kind,
        "status": artifact.status.value,
        "attributed_to": artifact.attributed_to,
        "version": artifact.version,
        "include_in_export": artifact.include_in_export,
        "treatment": _artifact_treatment(kind),
        "approval": _approval_view_model(artifact.approval),
        "review_actions": {
            "approve_endpoint": f"/api/artifacts/{artifact.artifact_id}/approve",
            "revise_endpoint": f"/api/artifacts/{artifact.artifact_id}/revise",
            "can_approve": not artifact.blockers and not artifact.dependency_warnings and artifact.status.value != "stale",
            "can_revise": artifact.status.value in {"draft", "in_review", "approved", "stale"},
        },
        "blockers": artifact.blockers,
        "dependency_warnings": [
            {
                "artifact_id": warning.artifact_id,
                "message": warning.message,
            }
            for warning in artifact.dependency_warnings
        ],
        "sections": [
            {
                "section_id": section.section_id,
                "heading": section.heading,
                "body": section.body,
            }
            for section in artifact.sections
        ],
    }


def build_error_view_model(code: str, message: str) -> dict:
    """Return stable error payload."""
    return {"error": {"code": code, "message": message}}


def build_clarification_view_model(run) -> dict:
    """Return current clarification workspace state."""
    answers = [
        {
            "dimension": answer.dimension,
            "answer": answer.answer,
            "rationale": answer.rationale,
        }
        for answer in run.clarification.answers
    ]
    answered_dimensions = {answer["dimension"] for answer in answers}
    current_question = next(
        (dimension for dimension in CLARIFICATION_DIMENSIONS if dimension["dimension"] not in answered_dimensions),
        CLARIFICATION_DIMENSIONS[-1],
    )
    brief_summary = [{"label": "Initial idea", "value": run.metadata.initial_prompt}]
    for answer in answers:
        label = _clarification_label(answer["dimension"])
        brief_summary.append({"label": label, "value": answer["answer"]})

    return {
        "is_active": run.stage.value == "clarification",
        "current_question": current_question,
        "answers": answers,
        "brief_summary": brief_summary,
    }


def build_synthesis_view_model(run) -> dict:
    """Return structured synthesis workspace state."""
    answers_by_dimension = {
        answer.dimension: answer.answer
        for answer in run.clarification.answers
        if answer.answer
    }
    definition_sections = [
        {"label": definition["label"], "value": answers_by_dimension[definition["dimension"]]}
        for definition in CLARIFICATION_DIMENSIONS
        if definition["dimension"] in answers_by_dimension
    ]
    unresolved_gaps = [
        f"{definition['label']} still needs synthesis-ready detail."
        for definition in CLARIFICATION_DIMENSIONS
        if definition["dimension"] not in answers_by_dimension
    ]
    research_notes = [
        _research_note(finding)
        for finding in run.research.findings
    ]

    return {
        "is_active": run.stage.value == "synthesis",
        "definition_sections": definition_sections,
        "unresolved_gaps": unresolved_gaps,
        "research_notes": research_notes,
        "generation_action": {
            "label": "Generate Artifacts",
            "enabled": run.stage.value == "synthesis",
            "endpoint": f"/api/runs/{run.run_id}/generate",
        },
    }


def build_diagnostics_view_model(run, artifacts) -> dict:
    """Return right-rail diagnostics and risk matrix state."""
    answered_dimensions = {
        answer.dimension
        for answer in run.clarification.answers
        if answer.answer
    }
    unresolved_dimensions = [
        {
            "dimension": definition["dimension"],
            "label": definition["label"],
            "state": "resolved" if definition["dimension"] in answered_dimensions else "unresolved",
        }
        for definition in CLARIFICATION_DIMENSIONS
    ]
    dependency_warnings = [
        f"{artifact.title}: {warning.message}"
        for artifact in artifacts
        for warning in artifact.dependency_warnings
    ]
    dependency_health = [
        {
            "artifact_id": artifact.artifact_id,
            "label": artifact.title,
            "state": "warning" if artifact.dependency_warnings else "healthy",
        }
        for artifact in artifacts
    ]

    return {
        "assumptions": [
            "Clarification gate before generation",
            "Desktop-first workspace",
            "Artifacts center workflow",
        ],
        "dependency_warnings": dependency_warnings,
        "risk_matrix": {
            "unresolved_dimensions": unresolved_dimensions,
            "dependency_health": dependency_health,
        },
    }


def build_activity_view_model(activity) -> dict:
    """Return visible run activity state for polling UI."""
    return {
        "current_job": _job_view_model(activity.current_job),
        "completed_jobs": [_job_view_model(job) for job in activity.completed_jobs],
        "failed_jobs": [_job_view_model(job) for job in activity.failed_jobs],
    }


def build_export_state_view_model(run, artifacts) -> dict:
    """Return pre-export review state."""
    included_artifacts = [artifact for artifact in artifacts if artifact.include_in_export]
    approved_artifacts = [
        artifact
        for artifact in included_artifacts
        if artifact.status.value == "approved" and artifact.approval.is_approved
    ]
    blocker_count = sum(len(artifact.blockers) for artifact in included_artifacts)
    dependency_warning_count = sum(len(artifact.dependency_warnings) for artifact in included_artifacts)
    return {
        "is_export_ready": run.stage.value == "export_ready",
        "included_artifact_count": len(included_artifacts),
        "approved_artifact_count": len(approved_artifacts),
        "required_artifact_count": len(included_artifacts),
        "blocker_count": blocker_count,
        "dependency_warning_count": dependency_warning_count,
        "included_artifacts": [
            {
                "artifact_id": artifact.artifact_id,
                "title": artifact.title,
                "status": artifact.status.value,
            }
            for artifact in included_artifacts
        ],
        "can_export": (
            run.stage.value == "export_ready"
            and len(approved_artifacts) == len(included_artifacts)
            and blocker_count == 0
            and dependency_warning_count == 0
        ),
        "export_endpoint": f"/api/runs/{run.run_id}/export",
    }


def _job_view_model(job) -> dict | None:
    if job is None:
        return None
    return {
        "job_id": job.job_id,
        "kind": job.kind.value,
        "status": job.status.value,
        "message": job.message,
        "error": job.error,
    }


def _approval_view_model(approval) -> dict:
    return {
        "is_approved": approval.is_approved,
        "approved_by": approval.approved_by,
        "approved_at": approval.approved_at.isoformat().replace("+00:00", "Z") if approval.approved_at else None,
    }


def _collect_blockers(artifacts) -> list[str]:
    blockers: list[str] = []
    for artifact in artifacts:
        blockers.extend(artifact.blockers)
    return blockers


def _clarification_label(dimension: str) -> str:
    for definition in CLARIFICATION_DIMENSIONS:
        if definition["dimension"] == dimension:
            return definition["label"]
    return dimension.replace("_", " ").title()


def _research_note(finding: dict) -> str:
    topic = finding.get("topic") or finding.get("title") or "research"
    summary = finding.get("summary") or finding.get("finding") or ""
    return f"{topic}: {summary}" if summary else topic


def _title_case(value: str) -> str:
    return value.replace("_", " ").title()


def _artifact_treatment(kind: str) -> dict:
    return ARTIFACT_TREATMENTS.get(
        kind,
        {
            "label": _title_case(kind),
            "short_label": _title_case(kind),
            "tone": "violet",
            "review_focus": "Review artifact body, metadata, dependencies, and export readiness.",
        },
    )
