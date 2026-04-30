# PM Max Product Release Checklist

Use this checklist before shipping PM Max to first real users.

## MVP Feature Completion

- [ ] Intake flow starts a new run from a fuzzy product idea.
- [ ] Clarification gate captures user, problem, outcome, scope, workflow, constraints, and risks.
- [ ] Research state supports no-research, light, deep, and required-research paths.
- [ ] Synthesis state shows structured product definition and unresolved gaps.
- [ ] Generation creates the MVP artifact set: Brief, PRD, Architecture, Execution, QA, and Decision Log.
- [ ] Review surface supports approve and revise.
- [ ] Artifact board shows status, kind, blockers, dependency warnings, and detail view.
- [ ] Export surface shows readiness, approval completeness, blockers, included artifacts, and export action.

## Approval And Export Stability

- [ ] Approval is blocked when blockers or dependency warnings remain.
- [ ] Revision increments artifact version and resets approval.
- [ ] Upstream revision marks downstream artifacts stale.
- [ ] Run reaches `export_ready` only after all export-included artifacts are approved.
- [ ] Export route blocks incomplete or stale bundles.
- [ ] Export route returns manifest plus Markdown files.
- [ ] Export route returns `handoff-pack.md`.
- [ ] Store export path writes manifest, artifacts, and handoff pack.

## Desktop Browser Verification

- [ ] Shell loads in target desktop browser.
- [ ] Supabase Auth login screen loads when unauthenticated.
- [ ] Signed-in user can create a run.
- [ ] Signed-in user can only see own runs.
- [ ] Status strip, command canvas, intelligence rail, artifact board, and pre-export review render without overlap.
- [ ] Tablet behavior keeps center canvas readable.
- [ ] Mobile review mode remains usable for review/export checks.
- [ ] Browser console has no uncaught errors during run creation, generation, approval, and export.

## Production Configuration

- [ ] Render Web Service exists.
- [ ] Render uses `pm-max-web` as the start command.
- [ ] Render health check path is `/health`.
- [ ] `PM_MAX_ENV=production`.
- [ ] `PM_MAX_AUTH_MODE=supabase`.
- [ ] `PM_MAX_STORAGE_BACKEND=supabase`.
- [ ] `PM_MAX_PUBLIC_BASE_URL` points at the deployed service.
- [ ] `PM_MAX_SUPABASE_URL` points at the Supabase project.
- [ ] `PM_MAX_SUPABASE_ANON_KEY` is configured as a publishable key.
- [ ] `PM_MAX_SUPABASE_SECRET_KEY` is configured only in backend environment variables.
- [ ] `OPENAI_API_KEY` or selected provider key is configured only in backend environment variables.
- [ ] No secret values are committed to source, docs, screenshots, logs, or frontend payloads.

## Supabase Auth

- [ ] Email/password provider is enabled or chosen production provider is configured.
- [ ] Test user can sign in.
- [ ] Supabase Auth token validates through PM Max API.
- [ ] Unauthenticated `/api/*` request returns `401 Unauthorized`.
- [ ] Authenticated user can create and resume own run.
- [ ] Authenticated user cannot access another user's run.
- [ ] Per-user private runs remain MVP Access policy.

## Supabase Persistence And Storage

- [ ] `pm_max_runs` table exists or equivalent production persistence is implemented.
- [ ] `pm_max_artifacts` table exists or equivalent production persistence is implemented.
- [ ] `pm_max_jobs` table exists or equivalent production persistence is implemented.
- [ ] Export storage bucket exists.
- [ ] Row Level Security restricts run, artifact, job, and export access to `auth.uid()`.
- [ ] Supabase Storage policy restricts users to own export paths.

## Observability

- [ ] Startup logs include `pm_max.startup`.
- [ ] Configuration failures log `pm_max.config_error`.
- [ ] Supabase Auth config failures log `pm_max.supabase_auth_config_error`.
- [ ] Research failures log `pm_max.research_failed`.
- [ ] Generation failures log `pm_max.generation_failed`.
- [ ] Export blocks log `pm_max.export_blocked`.
- [ ] Logs redact authorization, token, secret, password, and API key fields.

## Verification Commands

- [ ] PM Max tests pass:

```powershell
uv run --python C:\Users\Sahil\AppData\Local\Programs\Python\Python312\python.exe --with pytest --with pytest-asyncio --with pyyaml --with aiohttp --with pydantic pytest --noconftest -o addopts="" tests/metagpt/ext/pm_max -q
```

- [ ] Frontend script parses:

```powershell
node --check metagpt/ext/pm_max/web/static/app.js
```

- [ ] Graph is fresh:

```powershell
graphify update .
```

## Do Not Ship Until

- [ ] Production Supabase RLS is enabled and verified.
- [ ] Render deployment passes `/health`.
- [ ] Browser shell loads on the deployed URL.
- [ ] One authenticated deployed run reaches export.
- [ ] Export returns `handoff-pack.md`.
- [ ] Secret values have been rotated if they were ever pasted into chat, logs, screenshots, or docs.
- [ ] Session storage auth hardening decision is accepted or replaced with httpOnly cookie/session helper flow.
