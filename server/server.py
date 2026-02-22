"""
HTTP server module.
Exposes a /health endpoint for container health-checks and uptime monitors.
"""

import logging
from typing import Tuple

from aiohttp import web

log = logging.getLogger(__name__)


async def health_handler(request: web.Request) -> web.Response:
    """Return a plain-text 'OK' response for health checks."""
    log.debug("GET /health")
    return web.Response(text="OK")


async def create_app(
    host: str, port: int
) -> Tuple[web.Application, web.AppRunner, web.TCPSite]:
    """
    Create, configure, and start the aiohttp application.

    Returns the app, runner, and site so the caller can clean up on shutdown.
    """
    app = web.Application()
    app.router.add_get("/health", health_handler)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host, port)
    await site.start()

    log.info("HTTP server started at http://%s:%s", host, port)
    return app, runner, site
