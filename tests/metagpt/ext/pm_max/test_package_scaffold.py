from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
PACKAGE_ROOT = REPO_ROOT / "metagpt" / "ext" / "pm_max"


def test_pm_max_package_scaffold_exists():
    assert PACKAGE_ROOT.is_dir()
    assert (PACKAGE_ROOT / "__init__.py").is_file()
    assert (PACKAGE_ROOT / "README.md").is_file()


def test_pm_max_readme_includes_usage_notes():
    readme = (PACKAGE_ROOT / "README.md").read_text(encoding="utf-8")

    assert "PM Max" in readme
    assert "Usage" in readme
