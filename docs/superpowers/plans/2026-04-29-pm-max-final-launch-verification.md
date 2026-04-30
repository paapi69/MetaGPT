# PM Max Final Launch Verification

Date: 2026-04-29

This document records the final local launch verification evidence for PM Max and the remaining external launch blockers.

## Full Test Suite

Baseline full PM Max suite before this verification note:

```text
143 passed
```

Fresh full PM Max suite after adding this verification note:

```text
145 passed
```

Command:

```powershell
uv run --python C:\Users\Sahil\AppData\Local\Programs\Python\Python312\python.exe --with pytest --with pytest-asyncio --with pyyaml --with aiohttp --with pydantic pytest --noconftest -o addopts="" tests/metagpt/ext/pm_max -q
```

## JavaScript Syntax

Frontend syntax check target:

```powershell
node --check metagpt/ext/pm_max/web/static/app.js
```

Status: passed.

Fresh result:

```text
exit code 0
```

## Local Supabase Mode HTTP Smoke

Local Supabase-mode preview was smoke tested against the login-gated shell and protected API behavior.

Evidence:

```text
shell=200
auth_gate=1
health=ok mode=supabase
api=401
```

Interpretation:

- The root shell loads for unauthenticated users so the PM login screen can render.
- API routes remain private and reject unauthenticated calls.
- Public runtime config is exposed for login bootstrapping without backend secrets.

## Browser Automation Status

Status: blocked.

Reason:

- The local browser automation path could not be completed in this environment because the required Node/runtime and Playwright bridge setup were unavailable.
- HTTP smoke coverage confirmed the key local Supabase gate behavior, but visual/browser interaction validation still needs a working browser automation path or manual confirmation.

Required before first real users:

- Validate the PM login screen in a browser.
- Sign in with a Supabase Auth test user.
- Create a run as the signed-in user.
- Confirm the browser console has no uncaught errors across create, review, approve, and export flow.

## Render Deployment Status

Status: blocked on deployed service response.

Deployment URL:

```text
https://pm-max.onrender.com
```

Latest deployed smoke attempt on 2026-04-30:

```text
/health timed out after 120 seconds
/ timed out after 120 seconds
curl -I /health timed out after 30 seconds with 0 bytes received
```

Follow-up fix prepared:

- Render blueprint now pins `PYTHON_VERSION=3.11.11` because the repo declares `python_requires=">=3.9, <3.12"`.
- Redeploy the service from the latest `codex/pm-max-saas-mvp` branch before retrying `/health`.

Remaining external checks:

- Redeploy PM Max to Render with backend-only secrets configured in the service environment.
- Verify deployed `/health`.
- Verify deployed shell load.
- Verify Supabase Auth login against the deployed URL.
- Verify one authenticated deployed run can reach export.
- Verify Render can reach Supabase Auth, database, and storage services.

## Launch Decision

PM Max is not yet cleared for first real users.

Current blockers:

- Deployed Render smoke test is pending.
- End-to-end browser validation is pending.
- Production Supabase Row Level Security and Storage policies still need verification against the deployed environment.
- Session storage auth hardening remains an accepted MVP risk or must be replaced before broader access.

Do not mark the product live until these blockers are resolved and recorded in this file or a follow-up launch verification note.
