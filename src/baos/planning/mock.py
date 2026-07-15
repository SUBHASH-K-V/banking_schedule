"""Mock-test planning for sustained banking-exam preparation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from baos.recruitment.database import PlannedCalendarEventInput, RecruitmentDatabase

MOCK_SOURCE = "mock_test_planner"


@dataclass(frozen=True, slots=True)
class MockPlanSettings:
    """Inputs for mock-test scheduling."""

    start_date: date
    duration_days: int = 730

    def validate(self) -> None:
        """Keep the planner aligned with BAOS's one- and two-year horizons."""
        if not 1 <= self.duration_days <= 730:
            raise ValueError("duration_days must be between 1 and 730")


def generate_mock_plan(database: RecruitmentDatabase, settings: MockPlanSettings) -> int:
    """Persist weekly, monthly, full-length, and PYQ mock-test events."""
    settings.validate()
    return database.replace_planned_events(MOCK_SOURCE, _build_events(settings))


def _build_events(settings: MockPlanSettings) -> list[PlannedCalendarEventInput]:
    """Create a balanced assessment cadence across the requested horizon."""
    end_date = settings.start_date + timedelta(days=settings.duration_days - 1)
    events: list[PlannedCalendarEventInput] = []
    week = 1
    weekly_date = settings.start_date + timedelta(days=6)
    while weekly_date <= end_date:
        events.append(_weekly_mock(weekly_date, week))
        if week % 2 == 0:
            events.append(_previous_year_paper(weekly_date, week))
        if week % 4 == 0:
            events.append(_full_length_mock(weekly_date, week))
        weekly_date += timedelta(days=7)
        week += 1

    month_cursor = settings.start_date.replace(day=1)
    while month_cursor <= end_date:
        next_month = _first_of_next_month(month_cursor)
        month_end = next_month - timedelta(days=1)
        if settings.start_date <= month_end <= end_date:
            events.append(_monthly_analysis(month_end))
        month_cursor = next_month
    return events


def _weekly_mock(day: date, week: int) -> PlannedCalendarEventInput:
    """Create a focused weekly diagnostic mock."""
    return PlannedCalendarEventInput(
        source_key=f"weekly-{week}",
        calendar_name="mock_tests",
        summary=f"Weekly sectional mock test (Week {week})",
        description=(
            "Mock-test planner\nTake a timed sectional mock, record accuracy and "
            "time per question, then classify every error before the next study session."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Mock Tests", "Weekly"),
        reminder_days=(1, 0),
    )


def _previous_year_paper(day: date, week: int) -> PlannedCalendarEventInput:
    """Create a fortnightly previous-year-paper practice event."""
    return PlannedCalendarEventInput(
        source_key=f"previous-year-{week}",
        calendar_name="mock_tests",
        summary=f"Previous-year paper practice (Week {week})",
        description=(
            "Mock-test planner\nAttempt one previous-year paper under examination "
            "conditions. Compare your approach with the official pattern and update "
            "your error log."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Mock Tests", "Previous Year Papers"),
        reminder_days=(2, 1),
    )


def _full_length_mock(day: date, week: int) -> PlannedCalendarEventInput:
    """Create a full-length mock test every four weeks."""
    return PlannedCalendarEventInput(
        source_key=f"full-length-{week}",
        calendar_name="mock_tests",
        summary=f"Full-length mock test (Week {week})",
        description=(
            "Mock-test planner\nSimulate exam conditions for a full-length mock. "
            "Reserve uninterrupted time, use the intended section order, and conduct "
            "a detailed post-test analysis."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Mock Tests", "Full Length"),
        reminder_days=(3, 1),
    )


def _monthly_analysis(day: date) -> PlannedCalendarEventInput:
    """Create a monthly assessment and strategy review."""
    return PlannedCalendarEventInput(
        source_key=f"monthly-analysis-{day:%Y-%m}",
        calendar_name="mock_tests",
        summary=f"Monthly mock-test analysis ({day:%B %Y})",
        description=(
            "Mock-test planner\nReview accuracy, speed, percentile, weak topics, "
            "and consistency. Convert the findings into next month's practice plan."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Mock Tests", "Monthly Analysis"),
        reminder_days=(3, 1),
    )


def _first_of_next_month(value: date) -> date:
    """Return the first day of the calendar month following ``value``."""
    if value.month == 12:
        return value.replace(year=value.year + 1, month=1)
    return value.replace(month=value.month + 1)
