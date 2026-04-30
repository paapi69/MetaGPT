"""Production server entrypoint for PM Max."""

import logging
import os
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from aiohttp import web


STARTUP_EVENT = "pm_max.startup"
CONFIG_ERROR_EVENT = "pm_max.config_error"
LOG = logging.getLogger("pm_max")


def _load_local_module(module_name: str, path: Path):
    spec = spec_from_file_location(module_name, path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


if __package__:
    from ..config import PMMaxConfigError, load_runtime_config
    from ..observability import log_event
    from .app import create_app
else:
    package_dir = Path(__file__).resolve().parents[1]
    web_dir = Path(__file__).resolve().parent
    config_module = _load_local_module("pm_max_config", package_dir / "config.py")
    observability_module = _load_local_module("pm_max_observability", package_dir / "observability.py")
    app_module = _load_local_module("pm_max_web_app", web_dir / "app.py")
    PMMaxConfigError = config_module.PMMaxConfigError
    load_runtime_config = config_module.load_runtime_config
    log_event = observability_module.log_event
    create_app = app_module.create_app


def main() -> None:
    """Start PM Max as a deployable aiohttp web service."""
    logging.basicConfig(level=os.environ.get("PM_MAX_LOG_LEVEL", "INFO"), format="%(message)s")
    try:
        config = load_runtime_config()
    except PMMaxConfigError as error:
        log_event(LOG, CONFIG_ERROR_EVENT, level="error", error=str(error))
        raise SystemExit(str(error)) from error

    log_event(
        LOG,
        STARTUP_EVENT,
        level="info",
        environment=config.environment,
        host=config.host,
        port=config.port,
        public_base_url=config.public_base_url,
        auth_mode=config.auth_mode,
        storage_backend=config.storage_backend,
        supabase_url=config.supabase_url,
    )
    web.run_app(create_app(config), host=config.host, port=config.port)


if __name__ == "__main__":
    main()
