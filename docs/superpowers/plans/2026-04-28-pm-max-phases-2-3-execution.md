# PM Max Phases 2-3 Execution Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Complete PM Max decision logic, orchestration, persistence, and backend service surface enough to drive the frontend with real run state.

**Architecture:** Keep product logic inside `metagpt/ext/pm_max`. Build canonical policy/state/store modules first, then route/view-model contracts on top. Use local filesystem persistence for MVP while preserving shapes that can later map to Supabase.

**Tech Stack:** Python, Pydantic, aiohttp, pytest, local JSON/Markdown storage, MetaGPT adapter boundary.

---

## Current Baseline

Completed:

- `Ticket 3.1` clarification dimensions
- `Ticket 3.2` gate evaluation logic
- `Ticket 3.3` gate test coverage
- `Ticket 7.1` HTTP app bootstrap
- frontend shell baseline accepted and locked

Current verification command:

```powershell
uv run --with pytest --with pytest-asyncio --with aiohttp --with pydantic pytest --noconftest -o addopts='' tests/metagpt/ext/pm_max -q
```

Current known passing count:

```text
33 passed
```

## Review Loop

Every implementation batch must do:

- [ ] Write failing targeted tests first
- [ ] Implement smallest passing slice
- [ ] Run targeted tests
- [ ] Run full PM Max test command
- [ ] Review diff for scope drift
- [ ] Update `checklist.md` and `session-summary.md`
- [ ] Run `graphify update .`
- [ ] Report changed files, test result, and next risk

## User Checkpoints

No user checkpoint needed for pure backend model/policy tickets unless a product taste decision appears.

User checkpoint required after:

- [ ] route/view-model contracts expose real clarification state
- [ ] frontend can preview readiness/research/gate data
- [ ] any UI layout or visual hierarchy changes
- [ ] export bundle contents and artifact language first become visible

## Parallel Agent Strategy

Use parallel agents only for disjoint ownership.

Good parallel splits:

- Research policy can be implemented while store design is explored.
- Store/export persistence can be implemented while route contract tests are drafted.
- Adapter exploration can happen separately from orchestrator implementation.

Avoid:

- Two agents editing `web/static/app.js` or `web/static/app.css`.
- Two agents editing `orchestrator.py`.
- Frontend state work before backend response contracts settle.

## Batch 1: Research Policy

Tickets:

- `Ticket 4.1` Implement research policy
- `Ticket 4.3` research policy tests for no/light/deep/user-request paths

Files:

- Create: `metagpt/ext/pm_max/research.py`
- Create: `tests/metagpt/ext/pm_max/test_research_policy.py`
- Modify: `checklist.md`
- Modify: `session-summary.md`

Scope:

- Add `ResearchMode` enum: `none`, `light`, `deep`
- Add `ResearchDecision` model with mode, reasons, requested topics, and `is_required`
- Add input shape for explicit request, category novelty, differentiation uncertainty, pricing/competitor/regulatory/workflow fact needs
- Keep implementation deterministic; no external web calls yet

Acceptance:

- [ ] No-research path returns `none`
- [ ] Explicit user request returns at least `light`
- [ ] Pricing/competitor/workflow fact needs return `light`
- [ ] Regulatory/high-risk/novel weak category returns `deep`
- [ ] Decision includes human-readable reasons

## Batch 2: Research Flow And Orchestrator Core

Tickets:

- `Ticket 4.2` Wire research into run flow
- `Ticket 5.1` Build MetaGPT adapter boundary
- `Ticket 5.2` Build orchestrator state machine
- `Ticket 5.4` orchestration tests for transition integrity

Files:

- Create: `metagpt/ext/pm_max/orchestrator.py`
- Create: `metagpt/ext/pm_max/agents.py`
- Create: `tests/metagpt/ext/pm_max/test_orchestrator_flow.py`
- Modify: `metagpt/ext/pm_max/schema.py` if run state needs research/job fields
- Modify: `checklist.md`
- Modify: `session-summary.md`

Scope:

- Add deterministic orchestration methods for run creation, answer submission, gate evaluation, research transition, synthesis transition, and generation blocking
- Add adapter interfaces/stubs for Product Manager, Architect, Project Manager, and Research Helper
- Do not call live LLMs in tests

Acceptance:

- [ ] `intake -> clarification` after run creation
- [ ] `clarification -> research` when research required
- [ ] `clarification -> synthesis` when gate passes and no research required
- [ ] generation blocked before gate passes
- [ ] run resume/load behavior has a stable interface, even if persistence lands in Batch 3

## Batch 3: Artifact Store And Export Model

Tickets:

- `Ticket 5.3` Normalize specialist outputs
- `Ticket 6.1` Build persistent artifact storage
- `Ticket 6.2` Add artifact version handling
- `Ticket 6.3` Build export bundle model
- `Ticket 6.4` Add store tests

Files:

- Create: `metagpt/ext/pm_max/store.py`
- Create: `tests/metagpt/ext/pm_max/test_store.py`
- Create: `tests/metagpt/ext/pm_max/test_export_bundle.py`
- Modify: `metagpt/ext/pm_max/orchestrator.py`
- Modify: `metagpt/ext/pm_max/schema.py` if export manifest fields need expansion
- Modify: `checklist.md`
- Modify: `session-summary.md`

Scope:

- Filesystem-backed run directory
- Save/load run JSON
- Save/load artifact JSON
- Save Markdown render output
- Increment artifact versions on revision
- Assemble export manifest and Markdown bundle

Acceptance:

- [ ] Run metadata writes and loads
- [ ] Artifact JSON writes and loads
- [ ] Markdown artifact writes
- [ ] Revision increments version and resets approval state
- [ ] Export manifest respects `include_in_export`
- [ ] Missing run/artifact returns visible errors, not silent empty state

## Batch 4: Backend Route Contracts And View Models

Tickets:

- `Ticket 7.2` Build route layer
- `Ticket 7.3` Define API request and response contracts
- `Ticket 7.4` Build view models
- `Ticket 7.5` Add web tests

Files:

- Modify: `metagpt/ext/pm_max/web/routes.py`
- Modify: `metagpt/ext/pm_max/web/view_models.py`
- Modify: `metagpt/ext/pm_max/web/app.py` only if app state/store injection is needed
- Create: `tests/metagpt/ext/pm_max/test_web_routes.py`
- Create: `tests/metagpt/ext/pm_max/test_view_models.py`
- Modify: `checklist.md`
- Modify: `session-summary.md`

Scope:

- `POST /api/runs`
- `GET /api/runs/{run_id}`
- `POST /api/runs/{run_id}/answers`
- `POST /api/runs/{run_id}/research`
- `POST /api/runs/{run_id}/generate`
- `POST /api/artifacts/{artifact_id}/revise`
- `POST /api/artifacts/{artifact_id}/approve`
- `POST /api/runs/{run_id}/export`

Acceptance:

- [ ] Prompt run creation works
- [ ] Structured brief run creation works
- [ ] Missing run returns stable error shape
- [ ] Gate-blocked generation returns stable blocked response
- [ ] Run payload contains current stage, readiness, blockers, research state, artifact cards, and export state

## Batch 5: Job/Activity State MVP

Tickets:

- `Ticket 5.5` Add background job execution path
- `Ticket 5.6` Add background execution tests
- `Ticket 7.6` Expose job/run activity state to UI

Files:

- Modify: `metagpt/ext/pm_max/schema.py`
- Modify: `metagpt/ext/pm_max/orchestrator.py`
- Modify: `metagpt/ext/pm_max/store.py`
- Modify: `metagpt/ext/pm_max/web/view_models.py`
- Create: `tests/metagpt/ext/pm_max/test_job_state.py`
- Modify: `tests/metagpt/ext/pm_max/test_web_routes.py`
- Modify: `checklist.md`
- Modify: `session-summary.md`

Scope:

- Add persisted job/task model with in-progress, succeeded, failed states
- Keep execution local/synchronous internally for MVP if needed, but expose job state as if background-safe
- Make UI polling contract stable

Acceptance:

- [ ] Research/generation/revision actions can return activity state
- [ ] Failed job reason is visible in run payload
- [ ] Completed job state can be surfaced for UI refresh
- [ ] Background design remains compatible with later real queue/worker

## Execution Recommendation

Recommended order:

1. Batch 1 inline with TDD.
2. Batch 2 inline or one worker for adapter exploration only.
3. Batch 3 can use a worker for store/export while main session reviews orchestrator integration.
4. Batch 4 should be mostly inline because route contracts affect frontend.
5. Batch 5 after route payload shape is stable.

After Batch 4, pause for a frontend preview checkpoint before building detailed frontend state screens.

## Verification Commands

Targeted examples:

```powershell
uv run --with pytest --with pytest-asyncio --with aiohttp --with pydantic pytest --noconftest -o addopts='' tests/metagpt/ext/pm_max/test_research_policy.py -q
```

```powershell
uv run --with pytest --with pytest-asyncio --with aiohttp --with pydantic pytest --noconftest -o addopts='' tests/metagpt/ext/pm_max/test_orchestrator_flow.py -q
```

Full PM Max suite:

```powershell
uv run --with pytest --with pytest-asyncio --with aiohttp --with pydantic pytest --noconftest -o addopts='' tests/metagpt/ext/pm_max -q
```

Graph refresh:

```powershell
graphify update .
```
