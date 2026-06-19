#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Local runner for PM Max scaffold."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PM_MAX_MODULE_NAME = "metagpt.ext.pm_max"
PM_MAX_MODULE_PATH = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "__init__.py"

spec = spec_from_file_location(PM_MAX_MODULE_NAME, PM_MAX_MODULE_PATH)
module = module_from_spec(spec)
assert spec is not None and spec.loader is not None
spec.loader.exec_module(module)
main = module.main


if __name__ == "__main__":
    raise SystemExit(main())
