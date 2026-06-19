# PM Max Session Summary

Status: Active build log in chronological order

## How To Use This File

This file is the running PM Max chronicle.

Rules:

1. Add new work under the actual calendar date it happened
2. Keep dates in ascending order
3. Record decisions, implementation milestones, and lock points
4. Do not rewrite old history unless correcting facts

## 2026-04-24

Planning foundation created.

Completed:

1. PM Max MVP planning doc created:
   `docs/superpowers/plans/2026-04-24-pm-max-mvp.md`
2. PM Max design/spec direction created:
   `docs/superpowers/specs/2026-04-24-pm-max-design.md`

Key product direction:

1. PM Max is a clarification-first AI product team built on top of MetaGPT
2. Core promise:
   `Bring a fuzzy idea. Leave with build-ready scope.`
3. Primary user:
   `Solo founders`
4. Secondary user:
   `Internal product teams`
5. Primary outputs:
   `PRD`, `User stories`, `Acceptance criteria`, `Architecture draft`, `Execution-ready tasks`, `QA/test plan`, `Decision log / assumptions`

## 2026-04-27

Planning locked. Build path defined.

Completed:

1. Frontend design spec created:
   `docs/superpowers/specs/2026-04-27-pm-max-frontend-design.md`
2. Backend design spec created:
   `docs/superpowers/specs/2026-04-27-pm-max-backend-design.md`
3. Epic breakdown created:
   `docs/superpowers/plans/2026-04-27-pm-max-epics.md`
4. Execution checklist created:
   `checklist.md`
5. Graphify installed and run

Locked workflow:

1. `intake -> clarification -> optional research -> synthesis -> specialist generation -> review -> export`

Clarification gate:

1. Seven dimensions:
   `user`, `problem`, `outcome`, `scope boundary`, `workflow`, `constraints`, `risks/unknowns`
2. Scoring:
   `0 = missing`, `1 = usable but weak`, `2 = clear`
3. Minimum gate:
   `user/problem/outcome/scope/workflow >= 1`
4. Total score floor:
   `10/14`
5. No blocking unknown may remain
6. Required research must be completed

Artifact model locked:

1. Internal source of truth is structured documents
2. External human/export format is Markdown
3. Core artifact kinds:
   `Brief`, `Research`, `PRD`, `Architecture`, `Execution`, `QA`, `Decision Log`

Frontend direction locked:

1. Product surface:
   `Artifact Command Center`
2. Default home:
   `Current Run`
3. Center canvas behavior:
   `hybrid thread-to-doc morph`
4. Artifact editing MVP:
   `review + revise prompts`
5. Responsive priority:
   `desktop-first, tablet-good`, simplified mobile review mode

Frontend source of truth:

1. Approved PM Max component-map screenshot
2. Locked components:
   `Workspace Shell`, `Run Status Strip`, `Intelligence Rail`, `Artifact Cards`, `Pre-Export Review`, `Typography Mood`, `Mini KPI Cards`, `Readiness Widget`, `Risk Matrix`, `Premium dark Surface Styling`
3. Non-negotiable:
   do not drift into generic admin dashboard, generic chat UI, or generic docs UI

Design polish overlay:

1. Huashu Design can be used as a frontend critique and polish layer
2. It fits as Epic 19 and primarily belongs to Phase 6 UX completeness and verification
3. It may also run as a checkpoint after frontend-visible milestones:
   `Ticket 9.2`, `Ticket 10.1`, `Ticket 10.3`, `Ticket 11.1`, `Ticket 13.1`
4. Locked guardrail:
   Huashu must preserve the PM Max command-center layout and can recommend polish, anti-slop fixes, visual hierarchy improvements, typography/surface/color refinements, and Keep/Fix/Quick Wins

Backend direction locked:

1. Code root:
   `metagpt/ext/pm_max`
2. Locked modules:
   `schema.py`, `clarification.py`, `research.py`, `orchestrator.py`, `agents.py`, `store.py`, `web/app.py`, `web/routes.py`, `web/view_models.py`
3. Locked workflow state machine:
   `intake`, `clarification`, `research`, `synthesis`, `generation`, `review`, `export_ready`, `exported`

Infrastructure locked:

1. `Supabase Postgres`
2. `Supabase Auth`
3. `Supabase Storage`
4. `Render Web Service`
5. `web service + background job / worker path`

Graphify state:

1. `uv tool install graphifyy`
2. `graphify codex install`
3. `graphify update .`
4. Generated:
   `graphify-out/graph.json`
5. Generated:
   `graphify-out/GRAPH_REPORT.md`

## 2026-04-28

Implementation started. First prototype baseline locked.

Completed foundation tickets:

1. `Ticket 1.1` Create PM Max extension package
2. `Ticket 1.2` Lock package structure
3. `Ticket 1.3` Add local runner and package wiring
4. `Ticket 2.1` Build run/session schema
5. `Ticket 2.2` Build artifact schema
6. `Ticket 2.3` Add Markdown rendering
7. `Ticket 2.4` Add schema serialization contract coverage
8. `Ticket 7.1` Build HTTP app bootstrap
9. `Ticket 8.1`
10. `Ticket 8.2`
11. `Ticket 8.3`
12. `Ticket 9.1`

Implemented files include:

1. `metagpt/ext/pm_max/schema.py`
2. `metagpt/ext/pm_max/web/app.py`
3. `metagpt/ext/pm_max/web/routes.py`
4. `metagpt/ext/pm_max/web/view_models.py`
5. `metagpt/ext/pm_max/web/static/index.html`
6. `metagpt/ext/pm_max/web/static/app.css`
7. `metagpt/ext/pm_max/web/static/app.js`
8. `examples/pm_max.py`

Prototype milestone:

1. Local PM Max shell runs at:
   `http://127.0.0.1:8080/`
2. Health endpoint works
3. Static frontend shell works
4. First visible prototype achieved

Frontend correction + lock:

1. Initial generic shell was rejected as visually off-target
2. Root cause identified:
   implementation drifted into generic admin-shell patterns instead of strict PM Max visual grammar
3. Frontend rebuilt toward dense command-center layout based on approved references
4. Accepted first implementation baseline:
   `pmmax-fidelity-check.png`
5. Locked rule:
   do not materially change layout, spacing rhythm, panel hierarchy, or visual density without explicit approval

Verification:

1. PM Max tests run:
   `uv run --with pytest --with pytest-asyncio --with aiohttp --with pydantic pytest --noconftest -o addopts='' tests/metagpt/ext/pm_max -q`
2. Result:
   `22 passed`

Current next priority:

1. Continue `Ticket 5.2` later transitions after artifact generation/export exists
2. Complete revision job lifecycle when revise flow lands
3. Start frontend live-state wiring and preview path

Additional completed ticket:

1. `Ticket 3.1` Implement clarification dimensions
2. `Ticket 3.2` Implement gate evaluation logic
3. `Ticket 3.3` Add gate test coverage
4. `Ticket 4.1` Implement research policy
5. `Ticket 4.3` Add research tests
6. `Ticket 5.1` Build MetaGPT adapter boundary
7. `Ticket 5.3` Normalize specialist outputs
8. `Ticket 6.2` Add artifact version handling
9. `Ticket 6.3` Build export bundle model
10. `Ticket 6.4` Add store tests
11. `Ticket 7.2` Build route layer
12. `Ticket 7.3` Define API request and response contracts
13. `Ticket 7.4` Build view models
14. `Ticket 7.6` Expose job/run activity state to the UI
15. `Ticket 4.2` Wire research into run flow

Additional partial milestones:

1. `Ticket 4.2` now stores research mode/reasons on run state
2. `Ticket 5.2` now supports:
   `intake -> clarification`, `clarification -> research`, `clarification -> synthesis`, `research -> synthesis`, `synthesis -> generation`
3. `Ticket 5.4` now covers early transition integrity and generation blocking
4. `Ticket 6.1` now has local run/artifact JSON and Markdown storage; background job persistence remains for the job/activity batch
5. `Ticket 7.5` now covers shell/health, run creation, structured brief creation, missing runs, generation blocked responses, and export blocked responses; job/activity response coverage remains for the job/activity batch
6. `Ticket 5.5` now has persisted job/task schema, store persistence, and generation/research route activity; revision work remains for the revise-flow batch
7. `Ticket 5.6` now covers generation/research job lifecycle and failed job visibility; revision job lifecycle remains
8. Research findings are normalized, attached to run research state, exposed in route/view-model payloads, and converted into the canonical research artifact for synthesis context
9. Frontend live-state wiring now connects the locked command-center shell to real API payloads:
   run creation, current-run fetch, readiness widget, blocker/assumption lists, research preview, specialist activity, KPI cards, and inline artifact strip

Additional completed frontend tickets:

1. `Ticket 8.4` Build compact summary card system
2. `Ticket 10.1` Build readiness widget
3. `Ticket 10.4` Build research and specialist modules
4. `Ticket 11.1` Build inline artifact strip in Current Run

Latest verification:

1. PM Max tests run:
   `uv run --with pytest --with pytest-asyncio --with aiohttp --with pydantic pytest --noconftest -o addopts='' tests/metagpt/ext/pm_max -q`
2. Result:
   `85 passed`
3. Graphify updated after frontend code changes

Clarification workspace batch:

1. Canonical run state now includes a clarification answer thread
2. Run payloads now include UI-ready clarification state:
   current question, prior answers, evolving brief summary, and `why this question`
3. `/api/runs/{run_id}/answers` now preserves submitted clarification answers when the gate blocks
4. Locked center canvas now morphs from intake map into clarification workspace without changing shell layout
5. `Ticket 9.2` completed
6. `Ticket 9.4` started:
   `intake -> clarification` switch complete; `clarification -> synthesis` and `synthesis -> artifact review` remain
7. Latest PM Max test result:
   `87 passed`

Synthesis workspace batch:

1. Run payloads now include UI-ready synthesis state:
   structured definition sections, unresolved gaps, research notes, and generate-artifacts action metadata
2. Locked center canvas now morphs from clarification into synthesis
3. Synthesis workspace renders definition cards, gap list, research notes, and generation CTA
4. `Ticket 9.3` completed
5. `Ticket 9.4` now has:
   `intake -> clarification` and `clarification -> synthesis` complete; `synthesis -> artifact review` remains
6. Latest PM Max test result:
   `88 passed`

Artifact review morph batch:

1. Orchestrator now supports `generation -> review`
2. Generation now creates deterministic draft artifacts for:
   `Brief`, `PRD`, `Architecture`, `Execution`, `QA`, and `Decision Log`
3. Generation route now completes the generation job, stores generated artifacts in app state, and returns review-stage payload
4. Locked center canvas now morphs from synthesis into artifact review
5. `Ticket 9.4` completed
6. `Ticket 5.2` now has `generation -> review` complete; review/export transitions still remain
7. Latest PM Max test result:
   `89 passed`

Right-rail diagnostics batch:

1. Run payloads now include `diagnostics`:
   assumptions, dependency warnings, unresolved-dimension matrix, and artifact dependency-health matrix
2. Right rail now renders inferred assumptions and dependency warnings from live payloads
3. Risk matrix now renders semantic cell states instead of static filler
4. `Ticket 10.2` completed
5. `Ticket 10.3` completed
6. Latest PM Max test result:
   `90 passed`

Artifact board/detail batch:

1. Run payloads now include `artifact_board`:
   summary counts, kind/status filters, status groups, full artifact detail payloads, and selected artifact state
2. Locked shell now includes a full Artifacts board below the inline artifact strip without changing the command-center layout
3. Artifact board supports group-by-status, filter-by-kind, filter-by-status, and blocked-only review
4. Detail view renders selected artifact sections, status/kind/version/export metadata, blockers, dependency warnings, and related artifact selectors
5. `Ticket 11.2` completed
6. `Ticket 11.3` completed
7. Latest PM Max test result:
   `91 passed`
8. Graphify updated after artifact board/detail changes
9. Preview server refreshed:
   `http://127.0.0.1:8081/`

Full artifact set coverage batch:

1. Artifact card/detail payloads now include canonical `treatment` metadata:
   label, short label, tone, and review focus
2. Frontend artifact strip, board, and detail view now use artifact-kind treatments
3. Coverage now includes:
   `Brief`, `Research`, `PRD`, `Architecture`, `Execution`, `QA`, and `Decision Log`
4. `Ticket 11.4` completed
5. Latest PM Max test result:
   `92 passed`
6. Graphify updated after treatment changes
7. Preview server refreshed:
   `http://127.0.0.1:8081/`

Review approve/revise batch:

1. Artifact detail payloads now include approval metadata and review action endpoints
2. Approval route now approves eligible artifacts, blocks stale/dependency-warning artifacts, and moves runs to `export_ready` when all export-included artifacts are approved
3. Revision route now accepts reviewer instructions, records a revision job lifecycle, increments artifact version, resets approval, and returns the artifact to review
4. Upstream revisions now mark downstream artifacts stale with dependency warnings
5. Frontend artifact detail now exposes approve and revise controls without changing the locked command-center layout
6. `Ticket 12.1` completed
7. `Ticket 12.2` completed
8. `Ticket 12.3` completed
9. Latest PM Max test result:
   `96 passed`

Export review and handoff batch:

1. Run payloads now include export review state:
   approval completeness, blocker/dependency counts, included artifact list, export endpoint, and export readiness
2. Pre-export review surface now renders live required/approved/blocker/export state and included artifacts
3. Export route now blocks unapproved artifacts and unresolved blockers/dependency warnings with stable error payloads
4. Export route now transitions `export_ready -> exported` and returns a Markdown bundle payload
5. Store export bundle now writes individual artifact Markdown files, manifest JSON, and `handoff-pack.md`
6. `Ticket 13.1` completed
7. `Ticket 13.2` completed
8. `Ticket 13.3` completed
9. Latest PM Max test result:
   `101 passed`

Responsive and UX states batch:

1. Tablet behavior now includes a right-rail drawer toggle while preserving center-canvas readability and artifact strip scrolling
2. Mobile review mode now uses a single-column flow, top stage bar, compact review sheet, and stacked artifact/review surfaces
3. Frontend now includes no-run/no-artifact empty states, loading affordances for clarification/generation/export actions, export blocked messaging, and inline error panels
4. Visual QA screenshots captured:
   `pmmax-epic14-visual/desktop.png`,
   `pmmax-epic14-visual/tablet.png`,
   `pmmax-epic14-visual/mobile.png`
5. Mobile screenshot overlap issue fixed after first review pass
6. `Ticket 14.1` completed
7. `Ticket 14.2` completed
8. `Ticket 14.3` completed
9. `Ticket 14.4` completed
10. Latest PM Max test result:
   `104 passed`

Quality and local verification batch:

1. Failure-path route coverage added for:
   required research blocking generation, research job failure, and generation job failure
2. Local verification workflow documented:
   `docs/superpowers/plans/2026-04-28-pm-max-local-verification.md`
3. Local preview server verified at:
   `http://127.0.0.1:8084/`
4. End-to-end API flow verified:
   `clarification -> synthesis -> review -> export_ready -> exported`
5. Export verification produced `handoff-pack.md` with 6 included artifacts
6. `Ticket 15.1` completed
7. `Ticket 15.2` completed
8. `Ticket 15.3` completed
9. `Ticket 15.4` completed
10. `Ticket 15.5` completed
11. Latest PM Max test result:
   `108 passed`

SaaS runtime configuration batch:

1. Runtime configuration module added:
   `metagpt/ext/pm_max/config.py`
2. Environment-driven settings now cover:
   `PM_MAX_ENV`, `PM_MAX_HOST`, `PM_MAX_PORT`, `PORT`, `PM_MAX_PUBLIC_BASE_URL`, `PM_MAX_AUTH_MODE`, `PM_MAX_STORAGE_BACKEND`, and `PM_MAX_STATIC_CACHE_SECONDS`
3. Production defaults now support Render-style binding:
   `0.0.0.0:$PORT`
4. App bootstrap now stores runtime config and applies configured static cache headers
5. PM Max README now documents runtime environment variables
6. `Ticket 16.1` completed
7. Latest PM Max test result:
   `113 passed`
8. Initial `Ticket 16.2` dependency noted:
   Supabase project details remain needed only for live deployment secrets

SaaS access and persistence strategy batch:

1. MVP access policy chosen:
   per-user private runs, with local dev mode defaulting to `local-dev`
2. Supabase auth mode added through server-side Bearer JWT verification using `PM_MAX_SUPABASE_JWT_SECRET`
3. Workspace and API routes now require authentication when `PM_MAX_AUTH_MODE=supabase`
4. Run creation stamps `owner_id`, and run/artifact access is scoped to the authenticated user
5. Stable auth errors added for missing/invalid/expired sessions
6. Supabase persistence strategy documented:
   `docs/superpowers/plans/2026-04-29-pm-max-supabase-persistence.md`
7. PM Max README now includes Supabase URL, anon key, and JWT secret environment variables
8. `Ticket 16.2` completed
9. `Ticket 16.3` completed
10. `Ticket 16.4` completed
11. Latest PM Max test result:
   `118 passed`

Deployment and operations packaging batch:

1. Production web entrypoint added:
   `pm-max-web=metagpt.ext.pm_max.web.server:main`
2. Render blueprint added:
   `render.yaml`
3. Environment template added:
   `.env.pm-max.example`
4. Deploy-and-smoke workflow documented:
   `docs/superpowers/plans/2026-04-29-pm-max-deploy-and-smoke.md`
5. Structured JSON logging helper added:
   `metagpt/ext/pm_max/observability.py`
6. Startup/config, Supabase auth config, research failure, generation failure, and export blocked events now have structured log coverage
7. `Ticket 17.1` completed
8. `Ticket 17.2` completed
9. `Ticket 17.3` completed
10. `Ticket 17.4` target environment definition completed; live Render deploy and deployed smoke checks remain pending on external deploy access and production secrets
11. Latest PM Max test result:
   `133 passed`
12. Graphify updated:
   `7992 nodes`, `23966 edges`

Supabase key model update:

1. Supabase Auth verification now supports current publishable-key flow:
   server validates user access tokens through Supabase Auth `/auth/v1/user` when no legacy JWT secret is configured
2. Legacy HS256 JWT-secret verification remains available for local tests/older Supabase projects
3. Runtime config now includes backend-only `PM_MAX_SUPABASE_SECRET_KEY`
4. Local `.env` created and git-ignored with provided Supabase publishable/secret keys; project URL and optional legacy JWT secret remain blank until supplied
5. Live key scan confirmed no provided Supabase key copies outside `.env`
6. Latest PM Max test result:
   `135 passed`
7. Graphify updated:
   `8001 nodes`, `23993 edges`

Supabase login screen batch:

1. PM Max shell now remains public in Supabase auth mode so unauthenticated users can see the login gate
2. PM Max APIs remain protected and return stable `401` responses without a Bearer token
3. Health payload now exposes only public auth configuration:
   `auth.mode`, `auth.supabase_url`, and `auth.supabase_anon_key`
4. Frontend login gate added with email/password sign-in against Supabase Auth `/auth/v1/token?grant_type=password`
5. Frontend stores the short-lived access token in `sessionStorage`, attaches it through `apiFetch`, and supports sign out
6. Secret keys and legacy JWT secrets are not exposed in health or frontend payloads
7. Local Supabase-mode preview verified at:
   `http://127.0.0.1:8086/`
8. Latest PM Max test result:
   `137 passed`
9. Graphify updated:
   `8031 nodes`, `24047 edges`

Operator and developer docs batch:

1. Operator/developer guide added:
   `docs/superpowers/plans/2026-04-29-pm-max-operator-developer-guide.md`
2. Guide covers:
   local development, Supabase local smoke mode, production Render deployment, Supabase Auth behavior, troubleshooting, and release/update workflow
3. PM Max README now links to the operator/developer guide
4. `Ticket 18.1` completed
5. Latest PM Max test result:
   `140 passed`
6. Graphify updated:
   `8035 nodes`, `24050 edges`

Product release checklist batch:

1. Product release checklist added:
   `docs/superpowers/plans/2026-04-29-pm-max-release-checklist.md`
2. Checklist covers:
   MVP feature completion, approval/export stability, desktop browser verification, production configuration, Supabase Auth, Supabase persistence/storage, observability, verification commands, and do-not-ship gates
3. Operator/developer guide now links the release checklist
4. `Ticket 18.2` completed
5. Latest PM Max test result:
   `143 passed`
6. Graphify updated:
   `8039 nodes`, `24053 edges`

Final launch verification batch:

1. Final launch verification note added:
   `docs/superpowers/plans/2026-04-29-pm-max-final-launch-verification.md`
2. Verification note records completed local checks:
   full PM Max suite, frontend JavaScript syntax check, and local Supabase-mode HTTP smoke evidence
3. Verification note records open launch blockers:
   browser automation blocked, Render deployed smoke pending, deployed browser validation pending, and production Supabase RLS/storage verification pending
4. `Ticket 18.3` full test suite checklist item completed; remaining 18.3 launch gates stay open
5. Latest PM Max test result:
   `145 passed`
6. Frontend JavaScript syntax check:
   `node --check metagpt/ext/pm_max/web/static/app.js` exited `0`
7. Graphify updated:
   `8042 nodes`, `24055 edges`

Render smoke attempt batch:

1. User provided deployed URL:
   `https://pm-max.onrender.com`
2. Deployed smoke attempt failed because the service did not return HTTP:
   `/health` timed out after 120 seconds, `/` timed out after 120 seconds, and `curl -I /health` timed out after 30 seconds with 0 bytes received
3. Render packaging fix prepared:
   `render.yaml` now pins `PYTHON_VERSION=3.11.11`, matching this repo's `<3.12` Python requirement
4. Operator/developer and deploy-and-smoke docs now list the required `PYTHON_VERSION`
5. `Ticket 18.3` deployed browser/health gates remain open until Render is redeployed from the latest branch and `/health` returns successfully
