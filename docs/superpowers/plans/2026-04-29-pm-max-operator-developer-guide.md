# PM Max Operator And Developer Guide

This guide covers local development, production deployment, troubleshooting, and release/update workflow for PM Max.

## Local Development

Use local mode when building PM Max without Supabase authentication:

Set `PM_MAX_AUTH_MODE=disabled` for this mode.

```powershell
$env:PM_MAX_ENV = "development"
$env:PM_MAX_HOST = "127.0.0.1"
$env:PM_MAX_PORT = "8084"
$env:PM_MAX_AUTH_MODE = "disabled"
$env:PM_MAX_STORAGE_BACKEND = "local"
uv run --with aiohttp --with pydantic python metagpt/ext/pm_max/web/server.py
```

Open:

```text
http://127.0.0.1:8084/
```

Use Supabase local smoke mode when testing auth:

Set `PM_MAX_AUTH_MODE=supabase` for this mode.

```powershell
$env:PM_MAX_ENV = "development"
$env:PM_MAX_HOST = "127.0.0.1"
$env:PM_MAX_PORT = "8086"
$env:PM_MAX_AUTH_MODE = "supabase"
$env:PM_MAX_STORAGE_BACKEND = "supabase"
$env:PM_MAX_SUPABASE_URL = "https://<project-ref>.supabase.co"
$env:PM_MAX_SUPABASE_ANON_KEY = "<supabase-publishable-key>"
$env:PM_MAX_SUPABASE_SECRET_KEY = "<supabase-secret-key>"
uv run --with aiohttp --with pydantic python metagpt/ext/pm_max/web/server.py
```

In Supabase mode, `/` serves the login shell and `/api/*` routes require a signed-in user access token. The browser login uses Supabase Auth and sends a Bearer token to PM Max APIs.

Run tests:

```powershell
uv run --python C:\Users\Sahil\AppData\Local\Programs\Python\Python312\python.exe --with pytest --with pytest-asyncio --with pyyaml --with aiohttp --with pydantic pytest --noconftest -o addopts="" tests/metagpt/ext/pm_max -q
```

Check frontend JavaScript syntax:

```powershell
node --check metagpt/ext/pm_max/web/static/app.js
```

Refresh graph:

```powershell
graphify update .
```

## Production Deployment

Target host: Render Web Service.

Production entrypoint:

```bash
pm-max-web
```

Render blueprint:

```text
render.yaml
```

Core Render settings:

- Runtime: Python
- Build command: `pip install -e .`
- Start command: `pm-max-web`
- Health check path: `/health`

Required production environment variables:

- `PYTHON_VERSION=3.11.11`
- `PM_MAX_ENV=production`
- `PM_MAX_PUBLIC_BASE_URL=https://<render-service>.onrender.com`
- `PM_MAX_AUTH_MODE=supabase`
- `PM_MAX_STORAGE_BACKEND=supabase`
- `PM_MAX_STATIC_CACHE_SECONDS=86400`
- `PM_MAX_SUPABASE_URL=https://<project-ref>.supabase.co`
- `PM_MAX_SUPABASE_ANON_KEY=<supabase-publishable-key>`
- `PM_MAX_SUPABASE_SECRET_KEY=<supabase-secret-key>`
- `OPENAI_API_KEY`

Optional legacy setting:

- `PM_MAX_SUPABASE_JWT_SECRET=<legacy-jwt-secret>`

Prefer Supabase Auth server verification with publishable keys. Use the legacy JWT secret only for older HS256 local verification needs.

Never put secret values in source, screenshots, docs, command history, or frontend payloads.

## Supabase Auth

MVP access policy: per-user private runs.

Current behavior:

- The shell is public so unauthenticated users can see the login screen.
- API routes require an authenticated Bearer token in Supabase mode.
- Run creation stamps `owner_id`.
- Run and artifact access is scoped to the authenticated user.
- The frontend stores the short-lived access token in `sessionStorage` for MVP smoke testing.

Production hardening ticket:

- Move browser session handling to httpOnly cookies or Supabase hosted/session helpers before first broad production use.

## Troubleshooting

### 401 Unauthorized

Likely causes:

- User is not signed in.
- Supabase access token expired.
- `PM_MAX_SUPABASE_URL` is missing or wrong.
- `PM_MAX_SUPABASE_ANON_KEY` is missing or wrong.
- Browser has an old token in `sessionStorage`.

Fix:

1. Sign out and sign in again.
2. Confirm `/health` includes `auth.mode = supabase`.
3. Confirm `/health` includes the expected Supabase URL and publishable key.
4. Confirm the user exists in Supabase Auth.

### Login Screen Does Not Load

Likely causes:

- Root route `/` is no longer public.
- Static assets failed to package.
- Browser cached old assets.

Fix:

1. Confirm `/` returns `200`.
2. Confirm `/static/app.js` returns `200`.
3. Confirm `MANIFEST.in` includes PM Max static files.
4. Hard-refresh the browser.

### Supabase Auth Fails

Likely causes:

- Wrong Supabase project URL.
- User does not exist.
- Password sign-in disabled in Supabase Auth settings.
- Publishable key belongs to another project.

Fix:

1. Create or reset the test user in Supabase Auth.
2. Confirm Email/Password provider is enabled.
3. Compare project ref in `PM_MAX_SUPABASE_URL` with the Supabase dashboard.

### Render Starts But Health Fails

Likely causes:

- Port binding mismatch.
- Missing environment variable.
- Package entrypoint not installed.

Fix:

1. Confirm Render provides `PORT`.
2. Confirm `PM_MAX_ENV=production`.
3. Confirm start command is `pm-max-web`.
4. Check structured startup logs for `pm_max.config_error`.

### Export Is Blocked

Likely causes:

- Not all included artifacts are approved.
- Artifact blockers remain.
- Dependency warnings remain after revision.
- Run has not reached `export_ready`.

Fix:

1. Review the Pre-Export Review panel.
2. Approve all included artifacts.
3. Resolve stale/downstream warnings by revising and re-approving.
4. Retry export after the run reaches `export_ready`.

## Release And Update Workflow

Release checklist:

```text
docs/superpowers/plans/2026-04-29-pm-max-release-checklist.md
```

Use the PM Max Product Release Checklist before shipping to first real users.

Before releasing:

1. Review changed files with `git status --short`.
2. Run PM Max tests.
3. Run JavaScript syntax check.
4. Run local server in development mode.
5. Run local server in Supabase mode.
6. Verify shell load, login gate, run creation, approval, and export.
7. Run `graphify update .`.
8. Update `checklist.md`.
9. Update `session-summary.md`.
10. Deploy to Render.
11. Verify `/health` on deployed service.
12. Verify browser shell loads on deployed service.
13. Verify a complete authenticated run can reach export.

For updates:

1. Keep Pydantic models as the serialization contract.
2. Add tests before changing behavior.
3. Preserve the locked command-center frontend layout.
4. Keep secrets in environment variables only.
5. Update deployment docs when runtime variables change.
6. Run `graphify update .` after architecture-affecting code changes.
