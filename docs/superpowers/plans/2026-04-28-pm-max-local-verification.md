# PM Max Local Verification Workflow

Use this workflow before calling the local MVP ready for handoff.

## 1. Run PM Max Tests

```powershell
uv run --with pytest --with pytest-asyncio --with aiohttp --with pydantic pytest --noconftest -o addopts='' tests/metagpt/ext/pm_max -q
```

Expected result: all PM Max tests pass with no failures.

## 2. Run Local Server

Start a preview server from the repository root:

```powershell
uv run --with aiohttp --with pydantic python -c "from importlib.util import module_from_spec, spec_from_file_location; from pathlib import Path; from aiohttp import web; path = Path('metagpt/ext/pm_max/web/app.py').resolve(); spec = spec_from_file_location('pm_max_web_app_preview', path); module = module_from_spec(spec); spec.loader.exec_module(module); web.run_app(module.create_app(), host='127.0.0.1', port=8084)"
```

Open:

```text
http://127.0.0.1:8084/
```

## 3. Validate Shell Load

Check that the local shell shows:

- Current Run status strip
- PM Max Command Center canvas
- Readiness rail
- Artifact Board
- Pre-Export Review
- Risk Matrix

## 4. Validate End-To-End Flow

Validate the end-to-end run creation and export path:

1. Start a run from prompt intake
2. Submit clarification payload through API or UI
3. Generate artifacts
4. Approve all included artifacts
5. Export the handoff pack
6. Confirm the run reaches `exported`

## 5. Refresh Architecture Graph

```powershell
graphify update .
```

Expected result: `graphify-out/graph.json` and `graphify-out/GRAPH_REPORT.md` refresh.
