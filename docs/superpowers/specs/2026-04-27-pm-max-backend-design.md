# PM Max Backend Design

Date: 2026-04-27
Status: Locked for MVP implementation

## Purpose

This document defines the implementation-ready backend design for PM Max. It turns the approved product direction into concrete module boundaries, workflow contracts, state handling, artifact schemas, persistence behavior, and service/API surfaces.

## Product Boundary

PM Max should be implemented as a product extension on top of MetaGPT, not as scattered changes across MetaGPT core. MetaGPT is the orchestration substrate. PM Max owns the product workflow, canonical artifacts, web delivery, and product-specific adapters.

Locked code root:

```text
metagpt/
  ext/
    pm_max/
```

Core supporting areas:

```text
tests/metagpt/ext/pm_max/
examples/pm_max.py
```

## Locked Production Stack

For MVP and first live SaaS release, PM Max should use:

1. `Supabase Postgres` for canonical relational data
2. `Supabase Auth` for user authentication
3. `Supabase Storage` for exported handoff packs and file-like artifact outputs
4. `Render Web Service` for hosting the Python `aiohttp` application
5. A `background job / worker path` for long-running orchestration, research, and generation work

This is the locked default production direction unless the architecture changes materially.

### Why this is the locked choice

1. The current PM Max backend is a Python-first `aiohttp` app with long-lived workflow state, structured artifacts, and a unified web surface
2. `Render` is a better fit for a long-running Python web service than `Vercel` for this architecture
3. `Supabase` covers database, auth, and storage cleanly in one product family
4. This keeps MVP operational complexity low while still being production-credible
5. Background execution prevents long-running PM Max runs from being tightly coupled to a single request/response cycle

### Why not Vercel as the primary host right now

Vercel can support Python, but PM Max is currently designed as a unified Python application, not a split frontend plus serverless-function backend. Unless we intentionally re-architecture around that model, `Render` is the better operational fit for MVP.

## Runtime Execution Model

PM Max should not rely on a purely synchronous request/response model for the core run lifecycle in production.

### Locked runtime pattern

Production runtime should use:

1. A web service for UI delivery, auth-aware APIs, and run state reads/writes
2. A background execution path for long-running clarification follow-ups, research, synthesis, specialist generation, and revision jobs
3. Persisted run state so the UI can poll or refresh without losing progress

### Why this is required

PM Max runs can involve:

1. multi-step orchestration
2. external research calls
3. multiple specialist generations
4. revision/regeneration passes

These are not ideal to keep inside a single foreground HTTP request in production.

### MVP-friendly implementation direction

The simplest acceptable production direction is:

1. `aiohttp` web app accepts the action
2. the action creates or updates a persisted job/run task record
3. background worker processes the task
4. UI fetches updated run state from the API

This keeps the product architecture compatible with later queue upgrades without forcing a heavyweight distributed system on day one.

## Locked Folder Structure

```text
metagpt/
  ext/
    pm_max/
      __init__.py
      README.md
      schema.py
      clarification.py
      research.py
      orchestrator.py
      agents.py
      store.py
      prompts/
        clarification_prompt.py
        synthesis_prompt.py
      web/
        app.py
        routes.py
        view_models.py
        static/
          index.html
          app.js
          app.css
```

Structure rules:

1. Product logic stays in `metagpt/ext/pm_max`
2. MetaGPT-specific invocation is concentrated in `agents.py`
3. Web delivery stays grouped under `web/`
4. Product prompts stay grouped under `prompts/`
5. Avoid introducing heavy layered folders for MVP

## Core Modules

### `schema.py`

Owns canonical product types:

1. Run/session state
2. Brief/product definition state
3. Artifact document model
4. Approval state
5. Attribution
6. Export metadata

### `clarification.py`

Owns:

1. Clarification dimensions
2. Score model
3. Blocker model
4. Gate evaluation
5. Transition eligibility

### `research.py`

Owns:

1. Research trigger policy
2. Research mode selection (`none`, `light`, `deep`)
3. Research request shape
4. Research finding normalization

### `orchestrator.py`

Owns:

1. Main workflow state machine
2. Run progression
3. When to ask, research, synthesize, generate, revise, approve, and export
4. Coordination between schemas, store, and agent adapters
5. Job-safe orchestration entrypoints for foreground triggers and background execution

### `agents.py`

Owns:

1. PM Max to MetaGPT role/tool adapters
2. Product Manager invocation
3. Architect invocation
4. Project Manager invocation
5. Research helper invocation

### `store.py`

Owns:

1. Canonical JSON storage
2. Markdown rendering/export persistence
3. Run-level metadata
4. Artifact versioning
5. Load/update behavior
6. Background job state persistence or compatible task-state storage hooks

### `web/`

Owns:

1. HTTP app bootstrap
2. Routes
3. Request/response view models
4. Static asset serving

## Workflow State Machine

Runs move through these states:

1. `intake`
2. `clarification`
3. `research`
4. `synthesis`
5. `generation`
6. `review`
7. `export_ready`
8. `exported`

### Transition rules

1. `intake -> clarification`
   After the initial prompt or structured brief is accepted
2. `clarification -> research`
   Only when external validation is required before synthesis
3. `clarification -> synthesis`
   Only when the clarification gate passes and research is not required
4. `research -> synthesis`
   After findings are attached or research is explicitly concluded
5. `synthesis -> generation`
   After product definition is approved
6. `generation -> review`
   After required artifacts are produced or partially produced with surfaced failure state
7. `review -> export_ready`
   After required artifacts are approved and no export-blocking dependency warnings remain
8. `export_ready -> exported`
   After export bundle is successfully generated

## Canonical Artifact Contracts

### Required artifact kinds

MVP artifact kinds:

1. `brief`
2. `research`
3. `prd`
4. `architecture`
5. `execution`
6. `qa`
7. `decision_log`

### Shared artifact fields

Every artifact should support:

1. Stable artifact id
2. Artifact kind
3. Title
4. Status
5. Version number
6. Specialist attribution
7. Structured sections/content
8. Blocking dependency warnings
9. Approval metadata
10. Last updated timestamp

### Approval states

Artifact states:

1. `draft`
2. `needs_review`
3. `approved`
4. `revised`
5. `blocked`

### Export model

Each artifact has:

1. Canonical structured representation
2. Rendered Markdown output
3. Inclusion flag for export bundle

## Clarification Gate Logic

### Dimensions

The gate uses these dimensions:

1. User
2. Problem
3. Outcome
4. Scope boundary
5. Workflow/core use case
6. Constraints
7. Risks and unknowns

### Score values

1. `0` = missing or too vague
2. `1` = usable but weak
3. `2` = clear and decision-ready

### Gate conditions

Generation is blocked unless:

1. User, Problem, Outcome, Scope boundary, and Workflow each score at least `1`
2. Total score is at least `10/14`
3. No blocking unknown remains unresolved
4. Required research has completed if outside validation is materially necessary

### Threshold behavior

1. `< 8`
   Continue clarification
2. `8-9`
   Allow brief refinement only; block artifact generation
3. `10+`
   Allow synthesis or generation if no blockers remain

The gate should return:

1. total score
2. per-dimension scores
3. blocker list
4. allowed/blocked decision
5. human-readable reasons

## Research Logic

### Research modes

1. `none`
2. `light`
3. `deep`

### Trigger inputs

The trigger system should consider:

1. explicit user request
2. novel or weakly defined category
3. unclear differentiation
4. need for pricing/competitor/workflow/regulatory facts
5. outside facts materially affecting handoff quality

### Research output behavior

Research findings should:

1. attach to the run state
2. create or update the `research` artifact
3. influence synthesis recommendations
4. remain visible as evidence during review

## Service / API Surface

MVP should expose a minimal but concrete web/API surface.

### Required operations

1. `start_run`
   Create a run from a prompt or structured brief
2. `submit_answer`
   Save a clarification answer and return next-step state
3. `get_run`
   Return current run status, summary, artifacts, and stage
4. `trigger_research`
   Run or confirm research mode for the current run
5. `generate_artifacts`
   Generate the handoff pack once prerequisites are satisfied
6. `request_revision`
   Record revision instructions for a selected artifact
7. `approve_artifact`
   Change artifact approval state when valid
8. `export_bundle`
   Return or write the final handoff pack

### Suggested HTTP shape

MVP route set:

1. `POST /api/runs`
2. `GET /api/runs/{run_id}`
3. `POST /api/runs/{run_id}/answers`
4. `POST /api/runs/{run_id}/research`
5. `POST /api/runs/{run_id}/generate`
6. `POST /api/artifacts/{artifact_id}/revise`
7. `POST /api/artifacts/{artifact_id}/approve`
8. `POST /api/runs/{run_id}/export`

Responses should return view-model-ready state:

1. current stage
2. readiness score
3. blockers
4. artifact summaries
5. active research state
6. revision/approval outcomes
7. current job/run activity state when background execution is in progress

## Persistence Model

### Storage responsibilities

Store:

1. Run/session metadata
2. Canonical JSON artifacts
3. Markdown-rendered artifacts
4. Revision history metadata
5. Export bundle metadata

### Local vs production persistence

Local development can use filesystem-backed storage for speed.

Production should use:

1. `Supabase Postgres` for run/session state, artifact metadata, approvals, blockers, and revision tracking
2. `Supabase Storage` for generated export bundles and larger file-like outputs
3. Optional filesystem temp storage only for transient runtime needs, not as the primary source of truth

### Background work persistence

Production should also persist enough job/task state to support:

1. in-progress generation visibility
2. retryable failed work
3. resumed UI sessions while work continues
4. post-failure debugging

### Directory behavior

Each run should have a stable directory under PM Max storage with:

1. run metadata
2. per-artifact JSON
3. per-artifact Markdown
4. export output folder or manifest

In production, the logical structure should remain the same even if physical storage moves from local directories into database rows plus storage buckets.

### Versioning

Artifact revisions should increment version and preserve prior approved version metadata even if only current version stays as primary load target.

## Failure Modes

The backend should explicitly handle:

1. Clarification gate blocked
2. Required research missing
3. Research tool failure
4. Partial specialist generation failure
5. Approval attempted while dependencies remain unresolved
6. Export attempted before required approvals
7. Missing stored run/artifact state
8. Background job failure or timeout
9. UI observing a stale or in-progress run state

Behavior rule:

Failures should degrade into visible state and actionable error messages, not silent no-ops.

## Testing Requirements

### Unit tests

1. Schema serialization/rendering
2. Clarification gate pass/fail cases
3. Research mode selection
4. Store read/write behavior

### Integration tests

1. Run progression through major states
2. Generation blocked by low readiness
3. Research-required flow
4. Artifact generation path
5. Revision request path
6. Approval path
7. Export-ready gating
8. Background job progress/update path

### Failure-path tests

1. Research tool failure
2. Partial artifact generation
3. Blocked export
4. Missing run state recovery errors
5. Background job failure visibility

## Implementation Acceptance Criteria

The backend design is ready for implementation when:

1. An engineer can build module boundaries without inventing new package structure
2. API operations are clear enough to implement web routes directly
3. Artifact schemas are concrete enough to support storage and rendering
4. Workflow states and transition rules are explicit
5. Failure handling and tests are specified well enough to avoid hidden behavior
