"""HTTP app bootstrap for PM Max."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from aiohttp import web


def _load_local_config():
    config_path = Path(__file__).resolve().parents[1] / "config.py"
    spec = spec_from_file_location("pm_max_config", config_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _load_local_auth():
    auth_path = Path(__file__).resolve().parents[1] / "auth.py"
    spec = spec_from_file_location("pm_max_auth", auth_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _load_local_routes():
    routes_path = Path(__file__).with_name("routes.py")
    spec = spec_from_file_location("pm_max_web_routes", routes_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


if __package__:
    from ..auth import build_auth_middleware
    from ..config import PMMaxRuntimeConfig, load_runtime_config
    from .routes import ARTIFACTS_KEY, PUBLIC_RUNTIME_CONFIG_KEY, RUNS_KEY, STATIC_DIR_KEY, build_routes
else:
    auth_module = _load_local_auth()
    config_module = _load_local_config()
    routes_module = _load_local_routes()
    build_auth_middleware = auth_module.build_auth_middleware
    PMMaxRuntimeConfig = config_module.PMMaxRuntimeConfig
    load_runtime_config = config_module.load_runtime_config
    ARTIFACTS_KEY = routes_module.ARTIFACTS_KEY
    PUBLIC_RUNTIME_CONFIG_KEY = routes_module.PUBLIC_RUNTIME_CONFIG_KEY
    RUNS_KEY = routes_module.RUNS_KEY
    STATIC_DIR_KEY = routes_module.STATIC_DIR_KEY
    build_routes = routes_module.build_routes

RUNTIME_CONFIG_KEY = web.AppKey("pm_max_runtime_config", PMMaxRuntimeConfig)


@web.middleware
async def static_cache_middleware(request: web.Request, handler):
    """Apply runtime-configured static asset cache headers."""
    response = await handler(request)
    config = request.app[RUNTIME_CONFIG_KEY]
    if request.path.startswith("/static/") and config.static_cache_seconds > 0:
        response.headers["Cache-Control"] = f"public, max-age={config.static_cache_seconds}"
    return response


def create_app(config: PMMaxRuntimeConfig | None = None) -> web.Application:
    """Create aiohttp app for PM Max."""
    runtime_config = config or load_runtime_config()
    app = web.Application(middlewares=[build_auth_middleware(runtime_config), static_cache_middleware])
    static_dir = Path(__file__).resolve().parent / "static"
    app[RUNTIME_CONFIG_KEY] = runtime_config
    app[STATIC_DIR_KEY] = static_dir
    app[PUBLIC_RUNTIME_CONFIG_KEY] = runtime_config
    app[RUNS_KEY] = {}
    app[ARTIFACTS_KEY] = {}
    app.add_routes(build_routes(static_dir))
    app.router.add_static("/static/", path=static_dir, name="pm-max-static")
    return app
