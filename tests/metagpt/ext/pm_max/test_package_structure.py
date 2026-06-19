from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
PACKAGE_ROOT = REPO_ROOT / "metagpt" / "ext" / "pm_max"
TEST_ROOT = REPO_ROOT / "tests" / "metagpt" / "ext" / "pm_max"


def test_pm_max_package_structure_exists():
    expected_directories = [
        PACKAGE_ROOT / "prompts",
        PACKAGE_ROOT / "web",
        PACKAGE_ROOT / "web" / "static",
        TEST_ROOT,
    ]
    expected_files = [
        PACKAGE_ROOT / "prompts" / "clarification_prompt.py",
        PACKAGE_ROOT / "prompts" / "synthesis_prompt.py",
        PACKAGE_ROOT / "web" / "app.py",
        PACKAGE_ROOT / "web" / "routes.py",
        PACKAGE_ROOT / "web" / "view_models.py",
        TEST_ROOT / "__init__.py",
    ]

    for directory in expected_directories:
        assert directory.is_dir()

    for file_path in expected_files:
        assert file_path.is_file()
