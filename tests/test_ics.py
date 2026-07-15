"""RFC 5545 calendar serialization tests."""

from datetime import date

from baos.calendar.ics import CalendarEvent, build_calendar, validate_calendar


def test_all_day_calendar_event_uses_exclusive_end_date() -> None:
    """A same-day all-day event ends on the following calendar date."""
    calendar = build_calendar(
        "Recruitment",
        [
            CalendarEvent(
                uid_key="test/event",
                summary="Exam, Phase I",
                description="Official source; confirmed\nReminder enabled.",
                url="https://example.gov.in/notice",
                starts_on=date(2026, 7, 13),
            )
        ],
    )

    validate_calendar(calendar)
    assert "DTSTART;VALUE=DATE:20260713" in calendar
    assert "DTEND;VALUE=DATE:20260714" in calendar
    assert "SUMMARY:Exam\\, Phase I" in calendar
    assert "TRIGGER:-P7D" in calendar
    assert calendar.endswith("\r\n")


def test_tentative_event_serializes_rfc_tentative_status() -> None:
    """Tentative official dates remain visible in calendar clients."""
    calendar = build_calendar(
        "Recruitment",
        [
            CalendarEvent(
                uid_key="test/tentative",
                summary="TENTATIVE - Official exam date",
                description="Official tentative date.",
                url="https://example.gov.in/notice",
                starts_on=date(2026, 7, 13),
                status="TENTATIVE",
            )
        ],
    )

    assert "STATUS:TENTATIVE" in calendar
    assert "SUMMARY:TENTATIVE - Official exam date" in calendar
