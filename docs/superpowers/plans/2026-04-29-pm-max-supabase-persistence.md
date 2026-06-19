# PM Max Supabase Persistence Strategy

Goal: move PM Max beyond local-only JSON storage while preserving the current canonical run, artifact, job, and export shapes.

## Auth And Ownership

MVP access policy:

- Supabase Auth verifies user identity before workspace and API access.
- Every run stores `owner_id`.
- Every artifact, job, and export belongs to a run and inherits that run owner.
- Row Level Security must require `auth.uid() = owner_id` for run-scoped data.

## Postgres Tables

`pm_max_runs`

- `run_id text primary key`
- `owner_id uuid not null`
- `stage text not null`
- `metadata jsonb not null`
- `clarification jsonb not null`
- `research jsonb not null`
- `activity jsonb not null`
- `created_at timestamptz not null`
- `updated_at timestamptz not null`
- `exported_at timestamptz`

`pm_max_artifacts`

- `artifact_id text primary key`
- `run_id text not null references pm_max_runs(run_id)`
- `owner_id uuid not null`
- `kind text not null`
- `status text not null`
- `version int not null`
- `document jsonb not null`
- `include_in_export boolean not null`
- `last_updated_at timestamptz not null`

`pm_max_jobs`

- `job_id text primary key`
- `run_id text not null references pm_max_runs(run_id)`
- `owner_id uuid not null`
- `kind text not null`
- `status text not null`
- `message text not null default ''`
- `error text not null default ''`
- `created_at timestamptz not null`
- `updated_at timestamptz not null`

## Storage Bucket

`pm-max-exports`

- Store generated Markdown artifacts and `handoff-pack.md`.
- Object path shape:
  `owner_id/run_id/bundle_id/<file>`
- Storage policy should require authenticated users to access only paths prefixed by their own `owner_id`.

## Local-Vs-Production Storage Behavior

This section documents local-vs-production storage behavior.

Local development:

- `PM_MAX_STORAGE_BACKEND=local`
- Uses current filesystem-backed `PMMaxStore`
- Auth may remain `disabled`

Production:

- `PM_MAX_STORAGE_BACKEND=supabase`
- Uses Supabase Postgres for run, artifact, and job metadata
- Uses Supabase Storage for export bundles
- Uses Supabase Auth with server-side token validation

## Migration Notes

- Keep Pydantic models as the canonical serialization contract.
- Store full JSON documents first; normalize further only if query needs require it.
- Do not expose Supabase service-role keys to browser code.
- Enforce Row Level Security before enabling first real users.
