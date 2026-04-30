# PM Max Deploy And Smoke Workflow

## Target

PM Max MVP target deploy environment is Render Web Service running the unified Python `aiohttp` app from `render.yaml`.

Actual deploy requires Render account access plus production Supabase project values. This repo defines the deploy package and smoke path; live deployment cannot be completed from local source alone.

## Build And Start

Install/runtime command:

```bash
pip install -e .
```

Production entrypoint:

```bash
pm-max-web
```

Render uses:

```bash
buildCommand: pip install -e .
startCommand: pm-max-web
```

Static assets are packaged through `MANIFEST.in`:

```text
recursive-include metagpt/ext/pm_max/web/static *.html *.js *.css *.json
```

## Environment

Required app configuration:

- `PYTHON_VERSION=3.11.11`
- `PM_MAX_ENV=production`
- `PM_MAX_PUBLIC_BASE_URL=https://<render-service>.onrender.com`
- `PM_MAX_AUTH_MODE=supabase`
- `PM_MAX_STORAGE_BACKEND=supabase`
- `PM_MAX_STATIC_CACHE_SECONDS=86400`

Required Supabase configuration:

- `PM_MAX_SUPABASE_URL`
- `PM_MAX_SUPABASE_ANON_KEY`
- `PM_MAX_SUPABASE_SECRET_KEY`
- `PM_MAX_SUPABASE_JWT_SECRET` only for legacy local HS256 verification; prefer Supabase Auth server verification

Required model/provider configuration:

- `OPENAI_API_KEY`

Inject values as Render environment variables. Keep secret values out of source, docs, command history, screenshots, and logs.

## Smoke

Health smoke:

```bash
curl -fsS "$PM_MAX_PUBLIC_BASE_URL/health"
```

Browser shell smoke:

```bash
curl -fsS "$PM_MAX_PUBLIC_BASE_URL/" | head
```

Authenticated API smoke:

```bash
curl -fsS "$PM_MAX_PUBLIC_BASE_URL/api/runs/current" \
  -H "Authorization: Bearer $PM_MAX_SMOKE_ACCESS_TOKEN"
```

Complete run smoke:

Goal: prove one complete run can reach export in deployed environment.

1. Sign in through Supabase and capture a short-lived access token.
2. `POST /api/runs` with a product prompt.
3. `POST /api/runs/{run_id}/answers` until synthesis opens.
4. `POST /api/runs/{run_id}/generate`.
5. Approve all included artifacts.
6. `POST /api/runs/{run_id}/export`.
7. Verify response includes `bundle.files["handoff-pack.md"]`.

## Failure Logs

Structured PM Max logs use JSON lines. Key events:

- `pm_max.startup`
- `pm_max.config_error`
- `pm_max.supabase_auth_config_error`
- `pm_max.research_failed`
- `pm_max.generation_failed`
- `pm_max.export_blocked`
