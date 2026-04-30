from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]


def test_pm_max_web_console_entrypoint_and_server_module_exist():
    setup_py = (REPO_ROOT / "setup.py").read_text(encoding="utf-8")
    server_py = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "web" / "server.py"

    assert '"pm-max-web=metagpt.ext.pm_max.web.server:main"' in setup_py
    assert server_py.is_file()
    assert "load_runtime_config" in server_py.read_text(encoding="utf-8")
    assert "web.run_app" in server_py.read_text(encoding="utf-8")


def test_render_blueprint_documents_production_start_command_and_env():
    render_yaml = (REPO_ROOT / "render.yaml").read_text(encoding="utf-8")

    assert "type: web" in render_yaml
    assert "pm-max-web" in render_yaml
    assert "PM_MAX_ENV" in render_yaml
    assert "production" in render_yaml
    assert "PM_MAX_AUTH_MODE" in render_yaml
    assert "PM_MAX_STORAGE_BACKEND" in render_yaml


def test_pm_max_env_template_lists_secrets_without_secret_values():
    env_template = (REPO_ROOT / ".env.pm-max.example").read_text(encoding="utf-8")

    assert "PM_MAX_SUPABASE_URL=" in env_template
    assert "PM_MAX_SUPABASE_ANON_KEY=" in env_template
    assert "PM_MAX_SUPABASE_JWT_SECRET=" in env_template
    assert "OPENAI_API_KEY=" in env_template
    assert "sk-" not in env_template
    assert "password" not in env_template.lower()


def test_deploy_and_smoke_workflow_exists():
    workflow = (REPO_ROOT / "docs" / "superpowers" / "plans" / "2026-04-29-pm-max-deploy-and-smoke.md").read_text(
        encoding="utf-8"
    )

    assert "PM Max Deploy And Smoke Workflow" in workflow
    assert "Render" in workflow
    assert "/health" in workflow
    assert "one complete run can reach export" in workflow
    assert "Supabase" in workflow
