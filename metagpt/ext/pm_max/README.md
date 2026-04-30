# PM Max

PM Max is MetaGPT extension focused on clarification-first product planning.

## Usage

Use this package for PM Max run state, orchestration, research policy, artifact storage, and web workspace modules.

Implementation starts with scaffold package in `metagpt/ext/pm_max/`, then grows through checklist tickets for schemas, orchestration, and UI.

## Operator And Developer Guide

See `docs/superpowers/plans/2026-04-29-pm-max-operator-developer-guide.md` for local development, production deployment, troubleshooting, and release/update workflow.

## Runtime Configuration

PM Max reads runtime settings from environment variables:

- `PM_MAX_ENV`: `development` or `production`; defaults to `development`
- `PM_MAX_HOST`: explicit bind host; defaults to `127.0.0.1` locally and `0.0.0.0` in production
- `PM_MAX_PORT`: explicit app port; overrides `PORT`
- `PORT`: Render-compatible runtime port
- `PM_MAX_PUBLIC_BASE_URL`: public service URL used by clients and operators
- `PM_MAX_AUTH_MODE`: `disabled` for local development, `supabase` for SaaS access control
- `PM_MAX_STORAGE_BACKEND`: `local` for MVP filesystem storage, `supabase` for SaaS persistence
- `PM_MAX_STATIC_CACHE_SECONDS`: static asset cache seconds; defaults to `0`
- `PM_MAX_SUPABASE_URL`: Supabase project URL for production auth and persistence
- `PM_MAX_SUPABASE_ANON_KEY`: Supabase publishable key used with Supabase Auth user verification
- `PM_MAX_SUPABASE_SECRET_KEY`: Supabase secret key for backend-only persistence/admin operations; never expose to browsers
- `PM_MAX_SUPABASE_JWT_SECRET`: optional legacy Supabase JWT secret for local HS256 token verification
