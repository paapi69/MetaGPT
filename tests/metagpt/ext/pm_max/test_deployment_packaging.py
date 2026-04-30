import ast
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[4]
SERVER_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "web" / "server.py"
SETUP_PATH = REPO_ROOT / "setup.py"
RENDER_PATH = REPO_ROOT / "render.yaml"
ENV_TEMPLATE_PATH = REPO_ROOT / ".env.pm-max.example"
DEPLOY_DOC_PATH = REPO_ROOT / "docs" / "superpowers" / "plans" / "2026-04-29-pm-max-deploy-and-smoke.md"
MANIFEST_PATH = REPO_ROOT / "MANIFEST.in"


def test_pm_max_web_console_entry_points_to_production_server():
    setup_tree = ast.parse(SETUP_PATH.read_text(encoding="utf-8"))
    setup_call = next(node for node in ast.walk(setup_tree) if isinstance(node, ast.Call) and _call_name(node) == "setup")
    entry_points = _keyword_value(setup_call, "entry_points")
    console_scripts = _literal_dict_value(entry_points, "console_scripts")

    assert "pm-max-web=metagpt.ext.pm_max.web.server:main" in ast.literal_eval(console_scripts)


def test_production_server_entrypoint_exists_and_exposes_main():
    spec = spec_from_file_location("pm_max_web_server_test", SERVER_PATH)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)

    assert callable(module.main)
    assert module.STARTUP_EVENT == "pm_max.startup"


def test_render_blueprint_defines_pm_max_web_service():
    blueprint = yaml.safe_load(RENDER_PATH.read_text(encoding="utf-8"))
    services = blueprint["services"]
    service = next(item for item in services if item["name"] == "pm-max-web")
    env_keys = {item["key"] for item in service["envVars"]}

    assert service["type"] == "web"
    assert service["runtime"] == "python"
    assert service["startCommand"] == "pm-max-web"
    assert "pip install -e ." in service["buildCommand"]
    assert {
        "PYTHON_VERSION",
        "PM_MAX_ENV",
        "PM_MAX_AUTH_MODE",
        "PM_MAX_STORAGE_BACKEND",
        "PM_MAX_PUBLIC_BASE_URL",
        "PM_MAX_SUPABASE_URL",
        "PM_MAX_SUPABASE_ANON_KEY",
        "PM_MAX_SUPABASE_JWT_SECRET",
        "OPENAI_API_KEY",
    }.issubset(env_keys)
    assert next(item for item in service["envVars"] if item["key"] == "PYTHON_VERSION")["value"].startswith("3.11.")


def test_env_template_documents_required_secrets_without_real_secret_values():
    content = ENV_TEMPLATE_PATH.read_text(encoding="utf-8")

    for key in [
        "PM_MAX_ENV",
        "PM_MAX_PUBLIC_BASE_URL",
        "PM_MAX_AUTH_MODE",
        "PM_MAX_STORAGE_BACKEND",
        "PM_MAX_SUPABASE_URL",
        "PM_MAX_SUPABASE_ANON_KEY",
        "PM_MAX_SUPABASE_JWT_SECRET",
        "OPENAI_API_KEY",
    ]:
        assert f"{key}=" in content

    assert "sk-" not in content
    assert "eyJ" not in content
    assert "password" not in content.lower()


def test_deployment_doc_covers_runtime_install_entrypoint_static_and_smoke():
    content = DEPLOY_DOC_PATH.read_text(encoding="utf-8")

    assert "Render Web Service" in content
    assert "pip install -e ." in content
    assert "pm-max-web" in content
    assert "render.yaml" in content
    assert "PM_MAX_SUPABASE_URL" in content
    assert "curl -fsS \"$PM_MAX_PUBLIC_BASE_URL/health\"" in content
    assert "Complete run smoke" in content
    assert "Actual deploy requires Render account access" in content


def test_static_assets_are_packaged_for_deploy():
    content = MANIFEST_PATH.read_text(encoding="utf-8")

    assert "recursive-include metagpt/ext/pm_max/web/static *.html *.js *.css *.json" in content


def _call_name(node: ast.Call) -> str:
    if isinstance(node.func, ast.Name):
        return node.func.id
    return ""


def _keyword_value(call: ast.Call, name: str):
    return next(keyword.value for keyword in call.keywords if keyword.arg == name)


def _literal_dict_value(node, key: str):
    assert isinstance(node, ast.Dict)
    for raw_key, value in zip(node.keys, node.values):
        if isinstance(raw_key, ast.Constant) and raw_key.value == key:
            return value
    raise AssertionError(f"Missing key {key}")
