# PM Max Build Checklist

Status key:

- [ ] Not started
- [x] Completed

This checklist covers the full PM Max MVP build across backend, frontend, orchestration, review flow, export flow, and quality work. Epics are the top-level sections. Ticket-sized work items sit beneath each epic and should be checked off as they are completed.

Goal alignment:

- Local goal: run PM Max on a dev server and validate the end-to-end workflow in the browser
- Release goal: make PM Max deployable and operable as a live SaaS product, not only a local prototype
- This checklist therefore covers both build work and ship-to-production work

Coverage:

- Backend build is covered by Epics 1-7, 12-13, and 15
- Frontend build is covered by Epics 8-14 and parts of Epics 7, 12, and 13
- Frontend design polish/review is covered by Epic 19 and is used as a Phase 6 overlay on frontend-visible work
- Shared product/workflow logic is covered by Epics 3-6
- SaaS release and production-readiness work is covered by Epics 16-18

Ticketing note:

- Each `Ticket X.Y` section is intended to map cleanly into a delivery ticket
- The checkbox items under each ticket are the acceptance checklist for that ticket
- Check items as work is completed; check the ticket heading in your tracker when its acceptance list is done

Execution ordering:

- `Must-build-first` means the ticket sits on the critical path and unlocks major downstream work
- `Parallelizable` means the ticket can run alongside other work once its dependencies are met
- `Deployment/ship-later` means the ticket is important for release, but should not block core product implementation unless noted

Locked frontend target:

- The approved PM Max component-map screenshot is the frontend source of truth for MVP
- The first accepted implementation baseline is captured in `pmmax-fidelity-check.png` and is now the lock point for the current shell
- Frontend implementation must explicitly build these components:
  `Workspace Shell`, `Run Status Strip`, `Intelligence Rail`, `Artifact Cards`, `Pre-Export Review`, `Typography Mood`, `Mini KPI Cards`, `Readiness Widget`, `Risk Matrix`, and premium dark `Surface Styling`
- Do not substitute a generic chat UI, generic docs UI, or generic admin dashboard for these components
- Do not materially change layout, spacing rhythm, panel hierarchy, or visual density without explicit approval against the locked screenshot baseline

Locked backend target:

- Backend implementation must explicitly follow the locked PM Max module boundary under `metagpt/ext/pm_max`
- Backend implementation must explicitly cover:
  `schema.py`, `clarification.py`, `research.py`, `orchestrator.py`, `agents.py`, `store.py`, `web/app.py`, `web/routes.py`, and `web/view_models.py`
- Backend implementation must preserve the locked workflow:
  `intake -> clarification -> research -> synthesis -> generation -> review -> export_ready -> exported`
- Do not substitute hidden ad hoc logic for the canonical schema, gate, research policy, orchestrator, artifact store, or API/view-model contracts

Locked infrastructure target:

- Production database: `Supabase Postgres`
- Production auth: `Supabase Auth`
- Production file/export storage: `Supabase Storage`
- Production app hosting: `Render Web Service`
- Production execution model: `web service + background job / worker path`
- `Vercel` is not the default MVP host for the current unified Python `aiohttp` architecture

## Build Sequence

### Phase 1: Core foundation and state model

Must-build-first:

- `Ticket 1.1` Create PM Max extension package
- `Ticket 1.2` Lock package structure
- `Ticket 1.3` Add local runner and package wiring
- `Ticket 2.1` Build run/session schema
- `Ticket 2.2` Build artifact schema
- `Ticket 2.3` Add Markdown rendering
- `Ticket 2.4` Add schema serialization contract coverage

Parallelizable after package scaffold exists:

- `Ticket 3.1` Implement clarification dimensions
- `Ticket 4.1` Implement research policy

### Phase 2: Decision logic and orchestration

Must-build-first:

- `Ticket 3.2` Implement gate evaluation logic
- `Ticket 3.3` Add gate test coverage
- `Ticket 4.2` Wire research into run flow
- `Ticket 4.3` Add research tests
- `Ticket 5.1` Build MetaGPT adapter boundary
- `Ticket 5.2` Build orchestrator state machine
- `Ticket 5.3` Normalize specialist outputs
- `Ticket 5.4` Add orchestration tests
- `Ticket 6.1` Build persistent artifact storage
- `Ticket 6.2` Add artifact version handling
- `Ticket 6.3` Build export bundle model
- `Ticket 6.4` Add store tests

Parallelizable once schemas are stable:

- `Ticket 5.1` Build MetaGPT adapter boundary
- `Ticket 6.1` Build persistent artifact storage

Must be complete before calling the backend production-ready:

- `Ticket 5.5` Add background job execution path
- `Ticket 5.6` Add background execution tests

### Phase 3: Backend service surface

Must-build-first:

- `Ticket 7.1` Build HTTP app bootstrap
- `Ticket 7.2` Build route layer
- `Ticket 7.3` Define API request and response contracts
- `Ticket 7.4` Build view models
- `Ticket 7.5` Add web tests

Parallelizable after route contracts are stable:

- route implementation details
- serializer/view-model refinement
- static shell boot wiring

Must be complete before production deployment:

- `Ticket 7.6` Expose job/run activity state to the UI

### Phase 4: Frontend shell and current-run experience

First visible prototype milestone:

- Browser-loadable PM Max shell with intake view, placeholder run state, and command-center styling
- Target completion point: `Ticket 7.1` + `Ticket 8.1` + `Ticket 8.2` + `Ticket 8.3` + `Ticket 9.1`

Must-build-first:

- `Ticket 8.1` Build shell HTML structure
- `Ticket 8.2` Build shell styling
- `Ticket 8.3` Build shell client boot logic
- `Ticket 8.4` Build compact summary card system
- `Ticket 9.1` Build intake state
- `Ticket 9.2` Build clarification state
- `Ticket 9.3` Build synthesis state
- `Ticket 9.4` Build hybrid morph behavior
- `Ticket 10.1` Build readiness widget
- `Ticket 10.2` Build blocker and assumption modules
- `Ticket 10.4` Build research and specialist modules

Parallelizable once shell structure exists:

- `Ticket 10.3` Build risk matrix
- typography and component polish within `Ticket 8.2`
- placeholder states for rails and center-canvas modules

### Phase 5: Artifact review and export workflow

Must-build-first:

- `Ticket 11.1` Build inline artifact strip in Current Run
- `Ticket 11.2` Build full Artifacts view
- `Ticket 11.3` Build artifact detail view
- `Ticket 11.4` Build full artifact set coverage
- `Ticket 12.1` Implement approval flow
- `Ticket 12.2` Implement revise flow
- `Ticket 12.3` Add review-flow test coverage
- `Ticket 13.1` Build export review surface
- `Ticket 13.2` Implement export gating
- `Ticket 13.3` Implement export output

Parallelizable once artifact contracts and view models are stable:

- artifact card rendering
- artifact detail rendering
- approval/revise UI actions
- export review visual polish

### Phase 6: UX completeness and verification

Must-build-first before calling MVP complete:

- `Ticket 19.1` Install/prepare Huashu Design review workflow
- `Ticket 19.2` Create PM Max Huashu review brief
- `Ticket 14.1` Build tablet behavior
- `Ticket 14.2` Build mobile review mode
- `Ticket 14.3` Build empty/loading/error states
- `Ticket 19.3` Run Huashu-style side-by-side visual review checkpoints
- `Ticket 14.4` Frontend visual fidelity review
- `Ticket 19.4` Apply approved polish pass
- `Ticket 19.5` Final anti-slop and visual QA pass
- `Ticket 15.1` Complete unit test suite
- `Ticket 15.2` Complete integration test suite
- `Ticket 15.3` Add local verification workflow
- `Ticket 15.5` Complete failure-path backend coverage

Parallelizable across the build:

- `Ticket 15.4` Keep graph current during implementation
- Huashu review can run in parallel after any frontend-visible milestone, but approved fixes should be applied by the main frontend owner to avoid visual drift

### Phase 7: SaaS release and go-live

Deployment/ship-later:

- `Ticket 16.1` Add deployable runtime configuration
- `Ticket 16.2` Add basic user access control
- `Ticket 16.3` Move persistence beyond local-only assumptions
- `Ticket 16.4` Add SaaS foundation tests
- `Ticket 17.1` Create deployment packaging
- `Ticket 17.2` Add environment and secret management
- `Ticket 17.3` Add observability basics
- `Ticket 17.4` Add deploy-and-smoke workflow
- `Ticket 18.1` Create operator and developer docs
- `Ticket 18.2` Create product release checklist
- `Ticket 18.3` Complete final launch verification

Release gate:

- Do not mark PM Max live until Phases 1-6 are complete and the Phase 7 deploy-and-smoke path passes

## Parallel Work Guidance

Safe parallel tracks after Phase 1:

1. Clarification gate work and research policy work can proceed together after schema foundations exist
2. Artifact store work can proceed in parallel with orchestrator work once artifact contracts stabilize
3. Web route and view-model work can proceed in parallel with early shell markup/styling once API shapes stabilize
4. Right-rail widgets and artifact-card rendering can proceed in parallel once the shell and serializers exist
5. Review/export UI work can proceed in parallel with backend approval/export logic once artifact status contracts are stable

Avoid parallelizing these too early:

1. Do not build detailed frontend state handling before route and view-model contracts exist
2. Do not build export UI before export gating and manifest behavior are defined
3. Do not build production deployment flow before the local end-to-end run works reliably

## Epic 1: PM Max Product Foundation

### Ticket 1.1: Create PM Max extension package
- [x] Create `metagpt/ext/pm_max/`
- [x] Add `__init__.py`
- [x] Add `README.md`
- [x] Add package-level usage notes

### Ticket 1.2: Lock package structure
- [x] Create `prompts/`
- [x] Create `web/`
- [x] Create `web/static/`
- [x] Add `prompts/clarification_prompt.py`
- [x] Add `prompts/synthesis_prompt.py`
- [x] Add `web/app.py`
- [x] Add `web/routes.py`
- [x] Add `web/view_models.py`
- [x] Mirror package path under `tests/metagpt/ext/pm_max/`

### Ticket 1.3: Add local runner and package wiring
- [x] Add `examples/pm_max.py`
- [x] Add `pm-max` console entry point
- [x] Include frontend static files in package manifest

## Epic 2: Canonical Schemas And Run State

### Ticket 2.1: Build run/session schema
- [x] Add run/session model
- [x] Add stage enum/state fields
- [x] Add artifact reference fields
- [x] Add run metadata fields
- [x] Add resumable run identity and timestamps
- [x] Add `exported` end-state support

### Ticket 2.2: Build artifact schema
- [x] Add artifact kind enum
- [x] Add artifact status enum
- [x] Add artifact section model
- [x] Add attribution, version, blockers, approval metadata
- [x] Add stable artifact id and title fields
- [x] Add inclusion flag for export bundle
- [x] Add last-updated timestamp field
- [x] Add dependency warning fields

### Ticket 2.3: Add Markdown rendering
- [x] Add Markdown render method for artifact documents
- [x] Verify rendered output matches artifact sections
- [x] Add schema tests

### Ticket 2.4: Add schema serialization contract coverage
- [x] Verify run/session serialization shape
- [x] Verify artifact serialization shape
- [x] Verify approval metadata serialization
- [x] Verify export metadata serialization

## Epic 3: Clarification Gate

### Ticket 3.1: Implement clarification dimensions
- [x] Add user dimension
- [x] Add problem dimension
- [x] Add outcome dimension
- [x] Add scope dimension
- [x] Add workflow dimension
- [x] Add constraints dimension
- [x] Add risks/unknowns dimension

### Ticket 3.2: Implement gate evaluation logic
- [x] Add `0/1/2` scoring model
- [x] Add total score calculation
- [x] Add required-dimension minimum checks
- [x] Add blocker check
- [x] Add research-required check
- [x] Return per-dimension scores
- [x] Return allowed/blocked decision
- [x] Return human-readable reasons for UI

### Ticket 3.3: Add gate test coverage
- [x] Add pass-case tests
- [x] Add low-score tests
- [x] Add missing-core-dimension tests
- [x] Add blocking-unknown tests
- [x] Add research-required-but-incomplete test

## Epic 4: Autonomous Research Triggering

### Ticket 4.1: Implement research policy
- [x] Add `none` mode
- [x] Add `light` mode
- [x] Add `deep` mode
- [x] Add human-readable reasons
- [x] Add research decision/request shape

### Ticket 4.2: Wire research into run flow
- [x] Store research mode on run state
- [x] Attach findings to research artifact
- [x] Expose research reason to UI
- [x] Normalize research findings into canonical structure
- [x] Feed research findings into synthesis recommendations

### Ticket 4.3: Add research tests
- [x] Test no-research path
- [x] Test light-scan path
- [x] Test deep-research path
- [x] Test explicit user-request path

## Epic 5: MetaGPT Adapters And Orchestration

### Ticket 5.1: Build MetaGPT adapter boundary
- [x] Implement Product Manager adapter
- [x] Implement Architect adapter
- [x] Implement Project Manager adapter
- [x] Implement research helper adapter

### Ticket 5.2: Build orchestrator state machine
- [x] Implement intake -> clarification transition
- [x] Implement clarification -> research transition
- [x] Implement clarification -> synthesis transition
- [x] Implement research -> synthesis transition
- [x] Implement synthesis -> generation transition
- [x] Implement generation -> review transition
- [ ] Implement review -> export_ready transition
- [ ] Implement export_ready -> exported transition
- [ ] Implement run resume/load behavior by current stage

### Ticket 5.3: Normalize specialist outputs
- [x] Map PRD output into canonical artifact schema
- [x] Map architecture output into canonical artifact schema
- [x] Map execution output into canonical artifact schema
- [x] Map QA output into canonical artifact schema
- [x] Map research output into canonical artifact schema
- [x] Map decision log output into canonical artifact schema

### Ticket 5.4: Add orchestration tests
- [x] Test generation blocked before gate passes
- [x] Test generation success after gate passes
- [ ] Test partial failure behavior
- [x] Test transition integrity
- [ ] Test run reload resumes correct stage

### Ticket 5.5: Add background job execution path
- [x] Define persisted job/task model for long-running work
- [ ] Route generation/research/revision work through background execution
- [x] Persist in-progress, succeeded, and failed job states
- [x] Ensure UI-triggered actions can return quickly while work continues

### Ticket 5.6: Add background execution tests
- [x] Test background generation job lifecycle
- [x] Test background research job lifecycle
- [ ] Test background revision job lifecycle
- [x] Test failed background job state is visible

## Epic 6: Artifact Store And Export Persistence

### Ticket 6.1: Build persistent artifact storage
- [x] Create per-run storage directory model
- [x] Save canonical JSON artifacts
- [x] Save Markdown artifacts
- [x] Save run metadata
- [x] Load stored run metadata
- [x] Load stored artifacts by run
- [x] Persist background job/task state or compatible execution metadata

### Ticket 6.2: Add artifact version handling
- [x] Increment version on revision
- [x] Preserve current artifact metadata
- [x] Keep approval state tied to version
- [x] Preserve prior approved version metadata
- [x] Keep current version as primary load target

### Ticket 6.3: Build export bundle model
- [x] Add export manifest structure
- [x] Add bundle assembly logic
- [x] Add export-ready checks
- [x] Respect per-artifact export inclusion flag

### Ticket 6.4: Add store tests
- [x] Test JSON write path
- [x] Test Markdown write path
- [x] Test run-level storage
- [x] Test export manifest behavior

## Epic 7: Web App Foundation

### Ticket 7.1: Build HTTP app bootstrap
- [x] Add `web/app.py`
- [x] Add app factory
- [x] Add health route
- [x] Add static asset serving

### Ticket 7.2: Build route layer
- [x] Add run creation route
- [x] Add run fetch route
- [x] Add clarification answer route
- [x] Add research route
- [x] Add generation route
- [x] Add revise route
- [x] Add approve route
- [x] Add export route

### Ticket 7.3: Define API request and response contracts
- [x] Define `start_run` request shape for prompt input
- [x] Define `start_run` request shape for structured brief input
- [x] Define `submit_answer` response shape for next-step state
- [x] Define run/artifact response payloads for view-model use
- [x] Define error response shape for blocked/failure states

### Ticket 7.4: Build view models
- [x] Add run summary serializer
- [x] Add artifact card serializer
- [x] Add right-rail state serializer
- [x] Add export state serializer

### Ticket 7.6: Expose job/run activity state to the UI
- [x] Return in-progress job state in run payloads
- [x] Return failed job state and reason in run payloads
- [x] Return completed job state transitions for UI refresh logic

### Ticket 7.5: Add web tests
- [x] Test index shell loads
- [x] Test health route
- [x] Test run creation response
- [x] Test generation response shape
- [x] Test export blocked response
- [x] Test structured-brief run creation response
- [x] Test missing-run error response
- [x] Test job/activity state appears in run responses

## Epic 8: Frontend Command Center Shell

### Ticket 8.1: Build shell HTML structure
- [x] Add left navigation rail
- [x] Add top status strip
- [x] Add center canvas container
- [x] Add right intelligence rail
- [x] Match the approved three-column command-center shell hierarchy

### Ticket 8.2: Build shell styling
- [x] Add dark command-center shell styling
- [x] Add panel/card styling
- [x] Add typography hierarchy
- [x] Add status-chip styling
- [x] Match the approved premium dark surface styling
- [x] Match the approved typography mood for workspace headings and section titles

### Ticket 8.3: Build shell client boot logic
- [x] Fetch health/run state on load
- [x] Render shell placeholders
- [x] Handle missing run state gracefully

### Ticket 8.4: Build compact summary card system
- [x] Build mini KPI card component
- [x] Use KPI cards for run state summaries where appropriate
- [x] Keep summary cards compact, high-contrast, and scannable

## Epic 9: Current Run Workspace

### Ticket 9.1: Build intake state
- [x] Add prompt input view
- [x] Add structured brief entry affordance
- [x] Add starter guidance

### Ticket 9.2: Build clarification state
- [x] Render current question
- [x] Render prior answer thread
- [x] Render evolving brief summary
- [x] Render `why this question` explanation

### Ticket 9.3: Build synthesis state
- [x] Render structured product definition sections
- [x] Render unresolved gaps
- [x] Render transition to generation

### Ticket 9.4: Build hybrid morph behavior
- [x] Switch center canvas from intake -> clarification
- [x] Switch clarification -> synthesis
- [x] Switch synthesis -> artifact review

## Epic 10: Right Intelligence Rail

### Ticket 10.1: Build readiness widget
- [x] Render readiness score
- [x] Render pass/fail state
- [x] Render blocker count
- [x] Match the approved circular readiness-widget treatment

### Ticket 10.2: Build blocker and assumption modules
- [x] Render blocking unknowns
- [x] Render inferred assumptions
- [x] Render dependency warnings

### Ticket 10.3: Build risk matrix
- [x] Render unresolved-dimension matrix state
- [x] Render artifact dependency-health matrix state
- [x] Use matrix styling as a compact visual diagnostic, not decorative filler

### Ticket 10.4: Build research and specialist modules
- [x] Render research mode and reason
- [x] Render research summary/findings preview
- [x] Render specialist activity timeline

## Epic 11: Artifact Board And Artifact Detail

### Ticket 11.1: Build inline artifact strip in Current Run
- [x] Render generated artifact summaries
- [x] Show status on each artifact
- [x] Show attribution on each artifact
- [x] Show blocker count on each artifact
- [x] Match the approved modular artifact-card rhythm

### Ticket 11.2: Build full Artifacts view
- [x] Add artifact board/list layout
- [x] Add group-by-status behavior
- [x] Add filter-by-kind behavior
- [x] Add filter-to-blocked behavior

### Ticket 11.3: Build artifact detail view
- [x] Render selected artifact body
- [x] Render status/attribution/version metadata
- [x] Render related-artifact links
- [x] Render dependency warning if stale

### Ticket 11.4: Build full artifact set coverage
- [x] Render `Brief` card treatment
- [x] Render `Research` card treatment
- [x] Render `PRD` card treatment
- [x] Render `Architecture` card treatment
- [x] Render `Execution` card treatment
- [x] Render `QA` card treatment
- [x] Render `Decision Log` card treatment

## Epic 12: Review, Approve, And Revise Flow

### Ticket 12.1: Implement approval flow
- [x] Enable approve action on eligible artifacts
- [x] Block approval when dependencies are unresolved
- [x] Persist approval state

### Ticket 12.2: Implement revise flow
- [x] Add revise prompt action in UI
- [x] Accept revision instruction payload
- [x] Route revision requests through orchestrator
- [x] Update artifact version/status after revision

### Ticket 12.3: Add review-flow test coverage
- [x] Test approval happy path
- [x] Test approval blocked path
- [x] Test revision request path
- [x] Test downstream stale warning after upstream revision

## Epic 13: Export Review And Handoff Pack

### Ticket 13.1: Build export review surface
- [x] Render final bundle summary
- [x] Render approval completeness
- [x] Render blocker/dependency state
- [x] Render included artifacts list
- [x] Match the approved dense pre-export review composition

### Ticket 13.2: Implement export gating
- [x] Block export if required artifacts are unapproved
- [x] Block export if blockers remain
- [x] Allow export when run reaches export-ready state

### Ticket 13.3: Implement export output
- [x] Generate export bundle manifest
- [x] Generate Markdown handoff pack outputs
- [x] Return/export package from route

## Epic 14: Responsive And UX States

### Ticket 14.1: Build tablet behavior
- [x] Collapse right rail into drawer
- [x] Preserve center-canvas readability
- [x] Preserve artifact strip usability

### Ticket 14.2: Build mobile review mode
- [x] Add single-column stage view
- [x] Add top progress/status bar
- [x] Add bottom-sheet blocker/readiness access
- [x] Add stacked artifact list

### Ticket 14.3: Build empty/loading/error states
- [x] Add no-run empty state
- [x] Add no-artifact empty state
- [x] Add clarification loading state
- [x] Add research loading state
- [x] Add generation loading state
- [x] Add export blocked state
- [x] Add inline error panels

### Ticket 14.4: Frontend visual fidelity review
- [x] Compare implemented shell against locked component-map screenshot
- [x] Compare implemented status strip against locked component-map screenshot
- [x] Compare implemented intelligence rail against locked component-map screenshot
- [x] Compare implemented artifact cards against locked component-map screenshot
- [x] Compare implemented readiness widget and risk matrix against locked component-map screenshot
- [x] Compare implemented pre-export review surface against locked component-map screenshot

## Epic 15: Quality, Testing, And Developer Workflow

### Ticket 15.1: Complete unit test suite
- [x] Schema tests
- [x] Clarification tests
- [x] Research tests
- [x] Store tests

### Ticket 15.2: Complete integration test suite
- [x] Orchestrator flow tests
- [x] Route tests
- [x] Review/approval tests
- [x] Export tests
- [x] Resume/reload tests
- [x] Background job progress tests

### Ticket 15.3: Add local verification workflow
- [x] Run `pytest tests/metagpt/ext/pm_max -v`
- [x] Run local PM Max server
- [x] Validate shell load
- [x] Validate end-to-end run creation and export path

### Ticket 15.4: Keep graph current during implementation
- [x] Run `graphify update .` after code changes that affect architecture navigation
- [x] Review `graphify-out/GRAPH_REPORT.md` when architecture context shifts

### Ticket 15.5: Complete failure-path backend coverage
- [x] Test clarification gate blocked behavior
- [x] Test required research missing behavior
- [x] Test research tool failure behavior
- [x] Test partial specialist generation failure behavior
- [x] Test approval while dependencies remain unresolved
- [x] Test export before required approvals
- [x] Test missing stored run/artifact state behavior
- [x] Test background job failure or timeout behavior

## Epic 16: SaaS Runtime And Access Foundation

### Ticket 16.1: Add deployable runtime configuration
- [x] Add environment-based app configuration
- [x] Add host/port/runtime settings
- [x] Add production-safe static asset serving configuration
- [x] Document required environment variables
- [x] Add Render-compatible runtime configuration
- [x] Bind public HTTP service to `0.0.0.0:$PORT`

### Ticket 16.2: Add basic user access control
- [x] Choose MVP auth model
- [x] Add login/session protection for PM Max workspace
- [x] Restrict run/artifact access to authenticated user scope
- [x] Add auth failure/expired-session behavior
- [x] Implement Supabase Auth integration for MVP user access

### Ticket 16.3: Move persistence beyond local-only assumptions
- [x] Review current run/artifact storage assumptions
- [x] Add Supabase Postgres strategy for run data
- [x] Add Supabase Postgres strategy for artifact metadata
- [x] Add Supabase Postgres strategy for background job/task state
- [x] Add Supabase Storage strategy for exported artifacts
- [x] Document local-vs-production storage behavior

### Ticket 16.4: Add SaaS foundation tests
- [x] Test config boot in development mode
- [x] Test config boot in production mode
- [x] Test unauthenticated access is blocked where required
- [x] Test authenticated user can resume own run
- [x] Test Supabase-backed auth/session flow
- [x] Test Supabase-backed persistence wiring

## Epic 17: Deployment And Operations

### Ticket 17.1: Create deployment packaging
- [x] Add production server start command
- [x] Add dependency/runtime install instructions
- [x] Add deployable app entrypoint documentation
- [x] Add static asset packaging verification
- [x] Add Render deploy blueprint or equivalent deployment config

### Ticket 17.2: Add environment and secret management
- [x] Define required app secrets
- [x] Define required model/provider secrets
- [x] Add `.env` or equivalent configuration template
- [x] Document secret injection for deployment
- [x] Define Supabase URL and key environment variables
- [x] Define Render environment configuration variables

### Ticket 17.3: Add observability basics
- [x] Add structured application logging
- [x] Add startup/config error logging
- [x] Add run-level failure logging
- [x] Add export/generation failure logging
- [x] Add Supabase integration failure logging

### Ticket 17.4: Add deploy-and-smoke workflow
- [x] Define target deploy environment
- [ ] Deploy PM Max to target environment
- [ ] Verify health route in deployed environment
- [ ] Verify browser shell loads in deployed environment
- [ ] Verify one complete run can reach export in deployed environment
- [ ] Verify Render deployment can reach Supabase services successfully

## Epic 18: Launch Readiness And SaaS Release

### Ticket 18.1: Create operator and developer docs
- [x] Add local dev server run instructions
- [x] Add production deployment instructions
- [x] Add troubleshooting notes for common failures
- [x] Add release/update workflow notes

### Ticket 18.2: Create product release checklist
- [x] Verify required MVP features are complete
- [x] Verify approval/export flow is stable
- [x] Verify frontend works in target desktop browser set
- [x] Verify production configuration is documented

### Ticket 18.3: Complete final launch verification
- [x] Run full test suite
- [ ] Run end-to-end browser validation on dev server
- [ ] Run end-to-end browser validation on deployed SaaS environment
- [ ] Confirm PM Max is ready for first real users

## Epic 19: Huashu Design Polish And Review Overlay

Product objective:

Use Huashu Design as a disciplined design-review and polish layer for PM Max without replacing the locked command-center layout.

Fit in build:

- Primary phase: Phase 6, UX completeness and verification
- Secondary usage: checkpoint after frontend-visible milestones in Phases 4 and 5
- It should run after route/view-model contracts expose real UI state and before final `Ticket 14.4` fidelity signoff

Guardrails:

- Preserve the locked PM Max component-map screenshot and `pmmax-fidelity-check.png` baseline
- Do not materially change layout, spacing rhythm, panel hierarchy, or visual density without explicit approval
- Use Huashu for critique, variants, typography/surface/color polish, anti-slop checks, and Playwright-backed visual review
- Do not let Huashu convert PM Max into a cinematic landing page, portfolio piece, generic admin dashboard, generic chat UI, or generic docs UI

### Ticket 19.1: Install/prepare Huashu Design review workflow
- [ ] Confirm installation path or usage method for `alchaincyf/huashu-design`
- [ ] Record exact invocation workflow for this repo
- [ ] Confirm whether Huashu runs as a local skill, copied reference, or external review prompt
- [ ] Add a short local note for how to run a PM Max design review

### Ticket 19.2: Create PM Max Huashu review brief
- [ ] Include locked PM Max frontend spec
- [ ] Include `pmmax-fidelity-check.png`
- [ ] Include current live app screenshot at each review point
- [ ] Include non-negotiable layout-preservation constraints
- [ ] Include anti-slop constraints: no generic purple gradients, emoji-like iconography, decorative blobs, generic rounded-card admin patterns, or one-note dark-blue palettes
- [ ] Ask for Keep/Fix/Quick Wins, not a full redesign

### Ticket 19.3: Run Huashu-style side-by-side visual review checkpoints
- [ ] Review clarification workspace after `Ticket 9.2`
- [ ] Review readiness widget after `Ticket 10.1`
- [ ] Review risk matrix after `Ticket 10.3`
- [ ] Review artifact strip/cards after `Ticket 11.1`
- [ ] Review export surface after `Ticket 13.1`
- [ ] Save review outputs or summaries under `docs/superpowers/specs/` or `docs/superpowers/plans/`

### Ticket 19.4: Apply approved polish pass
- [ ] Apply only approved polish items from the review output
- [ ] Preserve locked shell layout and density
- [ ] Improve typography hierarchy where review identifies weak hierarchy
- [ ] Improve surface styling where review identifies flat or generic panels
- [ ] Improve color semantics where review identifies unclear state meaning
- [ ] Improve micro-spacing where review identifies crowding or misalignment

### Ticket 19.5: Final anti-slop and visual QA pass
- [ ] Run side-by-side browser review against `pmmax-fidelity-check.png`
- [ ] Run desktop screenshot review
- [ ] Run tablet screenshot review
- [ ] Run mobile review-mode screenshot review
- [ ] Verify text does not overlap or overflow
- [ ] Verify PM Max still reads as a dense command-center product workspace
- [ ] Confirm final review findings are resolved or explicitly deferred
