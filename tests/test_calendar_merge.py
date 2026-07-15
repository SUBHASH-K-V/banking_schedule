"""Calendar merge tests."""

from datetime import date
from pathlib import Path

from baos.calendar.ics import CalendarEvent, build_calendar, validate_calendar
from baos.calendar.merge import merge_calendars


def test_merge_deduplicates_events_by_uid(tmp_path: Path) -> None:
    """The master merge retains one instance of an event present in two files."""
    event = CalendarEvent(
        uid_key="same-event",
        summary="Shared event",
        description="One event in two source files.",
        url="https://example.gov.in/",
        starts_on=date(2026, 7, 13),
    )
    first = tmp_path / "first.ics"
    second = tmp_path / "second.ics"
    first.write_text(build_calendar("First", [event]), encoding="utf-8", newline="")
    second.write_text(build_calendar("Second", [event]), encoding="utf-8", newline="")

    merged = merge_calendars("Master", [first, second])

    validate_calendar(merged)
    assert merged.count("BEGIN:VEVENT") == 1
