from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest
from aiohttp.test_utils import TestClient, TestServer


REPO_ROOT = Path(__file__).resolve().parents[4]
APP_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "web" / "app.py"


def load_app_module():
    spec = spec_from_file_location("pm_max_web_app", APP_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.mark.asyncio
async def test_run_creation_and_fetch_response_shape():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            create_response = await client.post(
                "/api/runs",
                json={
                    "run_id": "run-001",
                    "initial_prompt": "Build a SaaS for founders.",
                    "title": "Founder SaaS",
                },
            )
            payload = await create_response.json()

            assert create_response.status == 201
            assert payload["run"]["run_id"] == "run-001"
            assert payload["run"]["stage"] == "clarification"
            assert payload["run"]["title"] == "Founder SaaS"
            assert payload["research"]["mode"] == "none"

            fetch_response = await client.get("/api/runs/run-001")
            fetched = await fetch_response.json()

            assert fetch_response.status == 200
            assert fetched["run"]["run_id"] == "run-001"
            assert fetched["artifact_cards"] == []


@pytest.mark.asyncio
async def test_structured_brief_run_creation_response_shape():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            response = await client.post(
                "/api/runs",
                json={
                    "run_id": "run-structured",
                    "structured_brief": {
                        "title": "Clinic Fintech",
                        "summary": "Workflow for clinic payments.",
                    },
                },
            )
            payload = await response.json()

            assert response.status == 201
            assert payload["run"]["run_id"] == "run-structured"
            assert payload["run"]["title"] == "Clinic Fintech"
            assert payload["run"]["initial_prompt"] == "Workflow for clinic payments."


@pytest.mark.asyncio
async def test_missing_run_error_response_shape():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            response = await client.get("/api/runs/missing-run")

            assert response.status == 404
            assert await response.json() == {
                "error": {
                    "code": "not_found",
                    "message": "Run missing-run was not found.",
                }
            }


@pytest.mark.asyncio
async def test_submit_answer_can_advance_to_synthesis():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                json={"run_id": "run-001", "initial_prompt": "Build a task planner."},
            )
            response = await client.post(
                "/api/runs/run-001/answers",
                json={
                    "scores": {
                        "user": 2,
                        "problem": 2,
                        "outcome": 2,
                        "scope": 2,
                        "workflow": 2,
                        "constraints": 2,
                        "risks_unknowns": 2,
                    },
                    "research": {},
                },
            )
            payload = await response.json()

            assert response.status == 200
            assert payload["run"]["stage"] == "synthesis"
            assert payload["readiness"]["is_blocked"] is False


@pytest.mark.asyncio
async def test_submit_answer_returns_clarification_thread_when_gate_blocks():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                json={"run_id": "run-clarify", "initial_prompt": "Build a task planner."},
            )
            response = await client.post(
                "/api/runs/run-clarify/answers",
                json={
                    "answers": [
                        {
                            "dimension": "user",
                            "answer": "Solo founders planning MVPs.",
                            "rationale": "User segment now specific.",
                        }
                    ],
                    "scores": {"user": 2},
                    "research": {},
                },
            )
            payload = await response.json()

            assert response.status == 200
            assert payload["run"]["stage"] == "clarification"
            assert payload["clarification"]["answers"][0]["answer"] == "Solo founders planning MVPs."
            assert payload["clarification"]["current_question"]["dimension"] == "problem"


@pytest.mark.asyncio
async def test_generation_blocked_response_shape():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                json={"run_id": "run-001", "initial_prompt": "Build an app."},
            )
            response = await client.post("/api/runs/run-001/generate")
            payload = await response.json()

            assert response.status == 409
            assert payload["error"] == {
                "code": "blocked",
                "message": "Generation requires synthesis-ready run state.",
            }
            assert payload["run"]["stage"] == "clarification"


@pytest.mark.asyncio
async def test_generation_response_moves_to_review_with_artifacts_and_completed_activity():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                json={"run_id": "run-001", "initial_prompt": "Build a task planner."},
            )
            await client.post(
                "/api/runs/run-001/answers",
                json={
                    "scores": {
                        "user": 2,
                        "problem": 2,
                        "outcome": 2,
                        "scope": 2,
                        "workflow": 2,
                        "constraints": 2,
                        "risks_unknowns": 2,
                    },
                    "research": {},
                },
            )

            response = await client.post("/api/runs/run-001/generate")
            payload = await response.json()

            assert response.status == 200
            assert payload["run"]["stage"] == "review"
            assert payload["activity"]["current_job"] is None
            assert payload["activity"]["completed_jobs"][0]["kind"] == "generation"
            assert payload["activity"]["completed_jobs"][0]["status"] == "succeeded"
            assert [artifact["kind"] for artifact in payload["artifact_cards"]] == [
                "brief",
                "prd",
                "architecture",
                "execution",
                "qa",
                "decision_log",
            ]


@pytest.mark.asyncio
async def test_research_response_includes_completed_activity_state():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                json={"run_id": "run-001", "initial_prompt": "Build clinic fintech."},
            )
            await client.post(
                "/api/runs/run-001/answers",
                json={
                    "scores": {
                        "user": 2,
                        "problem": 2,
                        "outcome": 2,
                        "scope": 2,
                        "workflow": 2,
                        "constraints": 2,
                        "risks_unknowns": 2,
                    },
                    "research": {"needs_regulatory_facts": True},
                },
            )

            response = await client.post(
                "/api/runs/run-001/research",
                json={
                    "findings": [
                        {
                            "topic": "pricing",
                            "summary": "Competitors charge monthly.",
                            "source": "manual note",
                        }
                    ]
                },
            )
            payload = await response.json()

            assert response.status == 200
            assert payload["run"]["stage"] == "synthesis"
            assert payload["activity"]["current_job"] is None
            assert payload["activity"]["completed_jobs"][0]["kind"] == "research"
            assert payload["activity"]["completed_jobs"][0]["status"] == "succeeded"
            assert payload["research"]["findings"][0]["topic"] == "pricing"
            assert payload["artifact_cards"][0]["kind"] == "research"


@pytest.mark.asyncio
async def test_generation_blocks_when_required_research_is_missing():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                json={"run_id": "run-research-required", "initial_prompt": "Build clinic fintech."},
            )
            await client.post(
                "/api/runs/run-research-required/answers",
                json={
                    "scores": {
                        "user": 2,
                        "problem": 2,
                        "outcome": 2,
                        "scope": 2,
                        "workflow": 2,
                        "constraints": 2,
                        "risks_unknowns": 2,
                    },
                    "research": {"needs_regulatory_facts": True},
                },
            )

            response = await client.post("/api/runs/run-research-required/generate")
            payload = await response.json()

            assert response.status == 409
            assert payload["error"] == {
                "code": "blocked",
                "message": "Required research must complete before generation.",
            }
            assert payload["run"]["stage"] == "research"


@pytest.mark.asyncio
async def test_research_failure_state_is_visible_in_run_payload():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                json={"run_id": "run-research-fail", "initial_prompt": "Build clinic fintech."},
            )
            await client.post(
                "/api/runs/run-research-fail/answers",
                json={
                    "scores": {
                        "user": 2,
                        "problem": 2,
                        "outcome": 2,
                        "scope": 2,
                        "workflow": 2,
                        "constraints": 2,
                        "risks_unknowns": 2,
                    },
                    "research": {"needs_regulatory_facts": True},
                },
            )

            response = await client.post(
                "/api/runs/run-research-fail/research",
                json={"error": "Research provider failed."},
            )
            payload = await response.json()

            assert response.status == 502
            assert payload["error"] == {
                "code": "job_failed",
                "message": "Research provider failed.",
            }
            assert payload["activity"]["failed_jobs"][0]["kind"] == "research"
            assert payload["activity"]["failed_jobs"][0]["error"] == "Research provider failed."


@pytest.mark.asyncio
async def test_generation_failure_state_is_visible_in_run_payload():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                json={"run_id": "run-generation-fail", "initial_prompt": "Build a task planner."},
            )
            await client.post(
                "/api/runs/run-generation-fail/answers",
                json={
                    "scores": {
                        "user": 2,
                        "problem": 2,
                        "outcome": 2,
                        "scope": 2,
                        "workflow": 2,
                        "constraints": 2,
                        "risks_unknowns": 2,
                    },
                    "research": {},
                },
            )

            response = await client.post(
                "/api/runs/run-generation-fail/generate",
                json={"error": "Architect artifact generation failed."},
            )
            payload = await response.json()

            assert response.status == 502
            assert payload["error"] == {
                "code": "job_failed",
                "message": "Architect artifact generation failed.",
            }
            assert payload["run"]["stage"] == "generation"
            assert payload["activity"]["failed_jobs"][0]["kind"] == "generation"


@pytest.mark.asyncio
async def test_export_blocked_response_shape():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await client.post(
                "/api/runs",
                json={"run_id": "run-001", "initial_prompt": "Build an app."},
            )
            response = await client.post("/api/runs/run-001/export")
            payload = await response.json()

            assert response.status == 409
            assert payload["error"] == {
                "code": "blocked",
                "message": "Run run-001 is not export-ready.",
            }


@pytest.mark.asyncio
async def test_export_blocks_when_required_artifacts_are_unapproved():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await _create_review_run(client, run_id="run-export")

            response = await client.post("/api/runs/run-export/export")
            payload = await response.json()

            assert response.status == 409
            assert payload["error"] == {
                "code": "blocked",
                "message": "Export requires all included artifacts to be approved.",
            }
            assert payload["export_state"]["approved_artifact_count"] == 0


@pytest.mark.asyncio
async def test_export_blocks_when_artifact_blockers_remain():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await _create_review_run(client, run_id="run-export")
            await client.post(
                "/api/artifacts/brief-run-export/revise",
                json={"instruction": "Change target user.", "requested_by": "sahil"},
            )

            response = await client.post("/api/runs/run-export/export")
            payload = await response.json()

            assert response.status == 409
            assert payload["error"] == {
                "code": "blocked",
                "message": "Export is blocked by artifact blockers or dependency warnings.",
            }
            assert payload["export_state"]["dependency_warning_count"] > 0


@pytest.mark.asyncio
async def test_export_returns_bundle_and_marks_run_exported_when_ready():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            generated = await _create_review_run(client, run_id="run-export")
            for artifact in generated["artifact_cards"]:
                await client.post(
                    f"/api/artifacts/{artifact['artifact_id']}/approve",
                    json={"approved_by": "sahil"},
                )

            response = await client.post("/api/runs/run-export/export")
            payload = await response.json()

            assert response.status == 200
            assert payload["run"]["stage"] == "exported"
            assert payload["bundle"]["run_id"] == "run-export"
            assert payload["bundle"]["format"] == "markdown"
            assert payload["bundle"]["manifest"]["included_artifact_ids"] == [
                "brief-run-export",
                "prd-run-export",
                "architecture-run-export",
                "execution-run-export",
                "qa-run-export",
                "decision_log-run-export",
            ]
            assert payload["bundle"]["files"]["handoff-pack.md"].startswith("# PM Max Handoff Pack")


@pytest.mark.asyncio
async def test_revise_and_approve_routes_exist_with_missing_artifact_errors():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            revise_response = await client.post(
                "/api/artifacts/missing-artifact/revise",
                json={"instruction": "Tighten scope."},
            )
            approve_response = await client.post("/api/artifacts/missing-artifact/approve")

            assert revise_response.status == 404
            assert approve_response.status == 404
            assert (await revise_response.json())["error"]["code"] == "not_found"
            assert (await approve_response.json())["error"]["code"] == "not_found"


async def _create_review_run(client, run_id="run-review"):
    await client.post(
        "/api/runs",
        json={"run_id": run_id, "initial_prompt": "Build a task planner."},
    )
    await client.post(
        f"/api/runs/{run_id}/answers",
        json={
            "scores": {
                "user": 2,
                "problem": 2,
                "outcome": 2,
                "scope": 2,
                "workflow": 2,
                "constraints": 2,
                "risks_unknowns": 2,
            },
            "research": {},
        },
    )
    response = await client.post(f"/api/runs/{run_id}/generate")
    return await response.json()


@pytest.mark.asyncio
async def test_approval_happy_path_persists_state_and_unlocks_export_ready():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            generated = await _create_review_run(client)

            for artifact in generated["artifact_cards"]:
                response = await client.post(
                    f"/api/artifacts/{artifact['artifact_id']}/approve",
                    json={"approved_by": "sahil"},
                )
                payload = await response.json()

                assert response.status == 200
                approved = next(
                    item
                    for item in payload["artifact_board"]["artifacts"]
                    if item["artifact_id"] == artifact["artifact_id"]
                )
                assert approved["status"] == "approved"
                assert approved["approval"]["is_approved"] is True
                assert approved["approval"]["approved_by"] == "sahil"

            assert payload["run"]["stage"] == "export_ready"
            assert payload["export_state"]["is_export_ready"] is True
            assert payload["artifact_board"]["summary"]["approved_count"] == len(generated["artifact_cards"])


@pytest.mark.asyncio
async def test_approval_blocks_when_dependencies_are_unresolved():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await _create_review_run(client)
            await client.post(
                "/api/artifacts/brief-run-review/revise",
                json={"instruction": "Add sharper scope boundary.", "requested_by": "sahil"},
            )

            response = await client.post(
                "/api/artifacts/prd-run-review/approve",
                json={"approved_by": "sahil"},
            )
            payload = await response.json()

            assert response.status == 409
            assert payload["error"] == {
                "code": "blocked",
                "message": "Artifact prd-run-review has unresolved dependencies.",
            }
            stale_prd = next(
                artifact
                for artifact in payload["artifact_board"]["artifacts"]
                if artifact["artifact_id"] == "prd-run-review"
            )
            assert stale_prd["status"] == "stale"
            assert stale_prd["approval"]["is_approved"] is False


@pytest.mark.asyncio
async def test_revision_request_updates_version_status_and_activity():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await _create_review_run(client)

            response = await client.post(
                "/api/artifacts/prd-run-review/revise",
                json={"instruction": "Make acceptance criteria measurable.", "requested_by": "sahil"},
            )
            payload = await response.json()

            assert response.status == 200
            revised = next(
                artifact
                for artifact in payload["artifact_board"]["artifacts"]
                if artifact["artifact_id"] == "prd-run-review"
            )
            assert revised["version"] == 2
            assert revised["status"] == "in_review"
            assert revised["approval"]["is_approved"] is False
            assert "Make acceptance criteria measurable." in revised["sections"][-1]["body"]
            assert payload["activity"]["completed_jobs"][-1]["kind"] == "revision"


@pytest.mark.asyncio
async def test_upstream_revision_marks_downstream_artifacts_stale():
    app_module = load_app_module()
    app = app_module.create_app()

    async with TestServer(app) as server:
        async with TestClient(server) as client:
            await _create_review_run(client)

            response = await client.post(
                "/api/artifacts/prd-run-review/revise",
                json={"instruction": "Change MVP scope.", "requested_by": "sahil"},
            )
            payload = await response.json()

            architecture = next(
                artifact
                for artifact in payload["artifact_board"]["artifacts"]
                if artifact["artifact_id"] == "architecture-run-review"
            )
            execution = next(
                artifact
                for artifact in payload["artifact_board"]["artifacts"]
                if artifact["artifact_id"] == "execution-run-review"
            )
            assert architecture["status"] == "stale"
            assert execution["status"] == "stale"
            assert architecture["dependency_warnings"][0]["artifact_id"] == "prd-run-review"
