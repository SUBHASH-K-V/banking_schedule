"""Runtime configuration for BAOS.

Configuration is deliberately dependency-free at this stage so commands and the
web service have one predictable settings source before database integrations
are introduced.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_APP_NAME = "Banking Aspirant OS"
DEFAULT_ENVIRONMENT = "development"
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_DATABASE_URL = "sqlite:///data/baos.db"
DEFAULT_CALENDAR_DIRECTORY = "calendars"


@dataclass(frozen=True, slots=True)
class Settings:
    """Application settings sourced from environment variables."""

    app_name: str = DEFAULT_APP_NAME
    environment: str = DEFAULT_ENVIRONMENT
    log_level: str = DEFAULT_LOG_LEVEL
    database_url: str = DEFAULT_DATABASE_URL
    calendar_directory: Path = Path(DEFAULT_CALENDAR_DIRECTORY)

    @classmethod
    def from_environment(cls) -> Settings:
        """Build settings from optional BAOS_* environment variables."""
        return cls(
            app_name=os.getenv("BAOS_APP_NAME", DEFAULT_APP_NAME),
            environment=os.getenv("BAOS_ENVIRONMENT", DEFAULT_ENVIRONMENT),
            log_level=os.getenv("BAOS_LOG_LEVEL", DEFAULT_LOG_LEVEL).upper(),
            database_url=os.getenv("BAOS_DATABASE_URL", DEFAULT_DATABASE_URL),
            calendar_directory=Path(
                os.getenv("BAOS_CALENDAR_DIRECTORY", DEFAULT_CALENDAR_DIRECTORY)
            ),
        )

    @property
    def database_path(self) -> Path:
        """Return the SQLite path represented by the supported database URL."""
        prefix = "sqlite:///"
        if not self.database_url.startswith(prefix):
            raise ValueError("BAOS currently supports sqlite:/// database URLs only")
        return Path(self.database_url.removeprefix(prefix))
