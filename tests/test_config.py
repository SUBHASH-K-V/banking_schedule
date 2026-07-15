"""Configuration tests."""

from pathlib import Path

from baos.config import Settings


def test_settings_read_baos_environment_variables(monkeypatch: object) -> None:
    """Environment settings override defaults."""
    monkeypatch.setenv("BAOS_ENVIRONMENT", "test")  # type: ignore[attr-defined]
    monkeypatch.setenv("BAOS_LOG_LEVEL", "debug")  # type: ignore[attr-defined]

    settings = Settings.from_environment()

    assert settings.environment == "test"
    assert settings.log_level == "DEBUG"


def test_calendar_directory_is_loaded_from_environment(monkeypatch: object) -> None:
    """Calendar artifacts can be redirected for durable deployments."""
    monkeypatch.setenv("BAOS_CALENDAR_DIRECTORY", "runtime/calendars")  # type: ignore[attr-defined]

    settings = Settings.from_environment()

    assert settings.calendar_directory == Path("runtime/calendars")
