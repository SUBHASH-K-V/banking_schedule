"""FastAPI application factory and operational endpoints."""

from __future__ import annotations

import logging
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from baos import __version__
from baos.config import Settings
from baos.logging_config import configure_logging
from baos.recruitment.database import RecruitmentDatabase
from baos.web.analytics import router as analytics_router
from baos.web.dashboard import router as dashboard_router
from baos.web.planner import router as planner_router

LOGGER = logging.getLogger("baos.application")


@contextmanager
def lifespan(app: FastAPI) -> Generator[None, None, None]:
    """Initialise application services and expose settings for request handlers."""
    settings = Settings.from_environment()
    configure_logging(settings.log_level)
    app.state.settings = settings
    app.state.database = RecruitmentDatabase(settings.database_path)
    app.state.database.initialise()
    LOGGER.info("Starting BAOS in %s environment", settings.environment)
    yield
    LOGGER.info("Stopping BAOS")


def create_app() -> FastAPI:
    """Create the BAOS web application.

    An application factory keeps tests and future deployment entry points
    isolated from module-level state.
    """
    application = FastAPI(
        title="Banking Aspirant OS",
        version=__version__,
        description="Recruitment and study management for Indian banking aspirants.",
        lifespan=lifespan,
    )
    static_directory = Path(__file__).parent / "web" / "static"
    application.mount("/static", StaticFiles(directory=static_directory), name="static")
    application.include_router(dashboard_router)
    application.include_router(analytics_router)
    application.include_router(planner_router)

    @application.get("/health", tags=["operations"])
    def health_check() -> dict[str, str]:
        """Return a minimal liveness response for containers and load balancers."""
        return {"status": "ok", "version": __version__}

    return application


app = create_app()
