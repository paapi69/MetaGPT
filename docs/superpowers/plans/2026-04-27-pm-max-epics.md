# PM Max Epics And Engineering Breakdown

Date: 2026-04-27
Status: Drafted from approved product, frontend, backend, and implementation docs

## Purpose

This document translates PM Max into product epics and engineering subtasks. Epics are written from a senior product leader perspective. Subtasks are written from an engineering lead perspective and ordered so the build can move with clear dependencies.

## Epic 1: PM Max Run Foundation

### Product objective

Create the run/session foundation so PM Max can accept an idea, track its current stage, persist its state, and resume work reliably.

### User value

Users can start a product-definition run and trust that PM Max knows where they are in the workflow.

### Success criteria

1. A run can be created from a prompt or structured brief
2. A run has a stable id and stage
3. A run can be reloaded with its current status and artifacts

### Engineering subtasks

1. Create `metagpt/ext/pm_max` package scaffold
2. Define run/session schema
3. Define stage enum/state model
4. Add persistent run metadata storage
5. Add basic load/save tests

## Epic 2: Clarification And Readiness Gate

### Product objective

Make PM Max ask the right questions before generating artifacts and prevent fake confidence from weak input.

### User value

Users get a more rigorous product-definition experience instead of generic prompt expansion.

### Success criteria

1. Clarification dimensions are scored consistently
2. The system blocks generation when readiness is too low
3. Blocking unknowns are surfaced clearly

### Engineering subtasks

1. Implement clarification dimensions and scoring
2. Implement blocker model
3. Implement gate evaluation output
4. Add tests for low-score, blocker, and pass conditions
5. Expose readiness state to UI view models

## Epic 3: Autonomous Research Triggering

### Product objective

Trigger market validation automatically when outside facts materially improve the quality of the handoff.

### User value

Users get better positioning and scope decisions without needing to know when research is required.

### Success criteria

1. Research mode can resolve to `none`, `light`, or `deep`
2. Research findings attach to the run and the `research` artifact
3. The user can see why research ran

### Engineering subtasks

1. Implement research trigger inputs and policy
2. Implement research mode decision object
3. Implement research findings normalization
4. Attach research output into run state
5. Add no-research, light, and deep tests

## Epic 4: Specialist Artifact Generation

### Product objective

Turn the approved product definition into a consistent handoff pack using specialized backend roles.

### User value

Users receive real builder-facing outputs rather than only a single generic document.

### Success criteria

1. Required MVP artifacts are generated from shared source state
2. Artifacts carry attribution
3. Generation does not run before prerequisites pass

### Engineering subtasks

1. Implement MetaGPT adapter boundary in `agents.py`
2. Normalize specialist outputs into canonical artifact schemas
3. Build orchestration methods for synthesis and generation
4. Create tests for generation success and blocked generation
5. Surface partial failure states

## Epic 5: Canonical Artifact Store And Export Model

### Product objective

Store PM Max outputs as structured source-of-truth artifacts and export them as Markdown handoff documents.

### User value

Users can trust the system internally while still taking outputs into other LLMs and tools.

### Success criteria

1. Every artifact is stored as canonical JSON
2. Every artifact is renderable as Markdown
3. Export bundle can be assembled from approved artifacts

### Engineering subtasks

1. Implement artifact schema fields for status, version, attribution, and sections
2. Add JSON persistence
3. Add Markdown rendering and persistence
4. Add artifact version metadata
5. Add export bundle manifest/output logic

## Epic 6: Artifact Command Center Workspace

### Product objective

Deliver the PM Max command-center UI that guides the user through a run and makes artifacts reviewable.

### User value

Users get a high-trust workspace instead of a generic chat app.

### Success criteria

1. `Current Run` is the default home
2. The shell uses left nav, center canvas, and right intelligence rail
3. The workspace reflects run state clearly

### Engineering subtasks

1. Build `aiohttp` app bootstrap and route registration
2. Serve static frontend assets
3. Build shell HTML/CSS/JS
4. Implement top status strip
5. Implement left nav and stage summary
6. Implement right intelligence rail
7. Add shell structure tests

## Epic 7: Hybrid Clarification Workspace

### Product objective

Make the center canvas evolve from intake to clarification to structured synthesis without feeling like disconnected screens.

### User value

Users keep context as PM Max transitions from conversation into product-definition work.

### Success criteria

1. The center canvas supports intake, clarification, synthesis, and review states
2. Readiness, blockers, and why-this-question signals stay visible
3. The clarification experience feels guided, not generic

### Engineering subtasks

1. Define center-canvas UI state model
2. Render current question and prior answer thread
3. Render evolving brief summary
4. Wire readiness and blocker data into side rail
5. Add research-trigger state in the clarification flow
6. Test stage transitions and UI-state serialization

## Epic 8: Artifact Review, Approval, And Revise Flow

### Product objective

Make artifacts reviewable, approvable, and revisable without full inline editing complexity.

### User value

Users can pressure-test the outputs and request changes while keeping trust in provenance and state.

### Success criteria

1. Artifact cards show status, attribution, blockers, and action state
2. Users can approve eligible artifacts
3. Users can request revisions through guided prompts
4. Dependency warnings appear when downstream artifacts are stale

### Engineering subtasks

1. Build artifact card view models
2. Build artifact board/list rendering
3. Implement approve endpoint and transition logic
4. Implement revise endpoint and request payload
5. Add dependency warning logic
6. Add tests for approval and revision flows

## Epic 9: Export Review And Handoff Pack

### Product objective

Give the user one final place to validate handoff quality before export.

### User value

Users can confidently move the pack into builders, LLMs, or downstream tools.

### Success criteria

1. Export readiness is visible
2. Export is blocked if required approvals or blockers remain
3. Final bundle contains the required MVP artifacts

### Engineering subtasks

1. Build export review panel/screen
2. Gate export on approval/dependency readiness
3. Implement export route and output generation
4. Add tests for blocked and successful export
5. Add local smoke test for end-to-end run

## Epic 10: Quality, Resilience, And Delivery Workflow

### Product objective

Make PM Max reliable enough to build on without hidden failure states or untestable flows.

### User value

Users get a system that behaves predictably, especially when runs fail, block, or need revision.

### Success criteria

1. Critical happy and unhappy paths are covered by tests
2. Partial failures surface clearly
3. Session state and export paths are reliable

### Engineering subtasks

1. Add unit tests for schema/gate/research/store
2. Add integration tests for orchestration and route flows
3. Add failure-path tests for research, generation, and export
4. Add run-state reload coverage
5. Add packaging/runtime smoke checks

## Delivery Order

Recommended execution order:

1. Epic 1: PM Max Run Foundation
2. Epic 2: Clarification And Readiness Gate
3. Epic 3: Autonomous Research Triggering
4. Epic 4: Specialist Artifact Generation
5. Epic 5: Canonical Artifact Store And Export Model
6. Epic 6: Artifact Command Center Workspace
7. Epic 7: Hybrid Clarification Workspace
8. Epic 8: Artifact Review, Approval, And Revise Flow
9. Epic 9: Export Review And Handoff Pack
10. Epic 10: Quality, Resilience, And Delivery Workflow

## Parallelization Notes

Parallel work becomes safe after the foundation epics land:

1. Backend storage/orchestration work can run in parallel with shell UI work after schemas are stable
2. Artifact board UI can proceed in parallel with export logic after artifact view models are stable
3. Quality and failure-path testing can start once the first end-to-end orchestration slice exists
