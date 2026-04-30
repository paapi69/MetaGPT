import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]


def test_pm_max_example_runner_exists():
    example_path = REPO_ROOT / "examples" / "pm_max.py"

    assert example_path.is_file()
    assert "metagpt.ext.pm_max" in example_path.read_text(encoding="utf-8")


def test_pm_max_console_entry_point_is_registered():
    setup_py = (REPO_ROOT / "setup.py").read_text(encoding="utf-8")

    assert '"pm-max=metagpt.ext.pm_max:main"' in setup_py


def test_pm_max_static_assets_in_manifest():
    manifest = (REPO_ROOT / "MANIFEST.in").read_text(encoding="utf-8")

    assert "recursive-include metagpt/ext/pm_max/web/static" in manifest


def test_pm_max_example_runner_executes():
    example_path = REPO_ROOT / "examples" / "pm_max.py"

    result = subprocess.run(
        [sys.executable, str(example_path)],
        capture_output=True,
        cwd=REPO_ROOT,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "PM Max scaffold ready" in result.stdout
