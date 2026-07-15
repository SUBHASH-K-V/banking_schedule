"""Configurable long-horizon study-plan generation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from baos.recruitment.database import PlannedCalendarEventInput, RecruitmentDatabase

STUDY_SOURCE = "study_planner"
SUBJECTS = (
    "Quantitative Aptitude",
    "Reasoning",
    "English Language",
    "Banking Awareness",
    "Current Affairs",
    "Computer Awareness",
    "Revision and Practice",
)


@dataclass(frozen=True, slots=True)
class StudyPlanSettings:
    """Inputs for a sustainable daily study plan."""

    start_date: date
    duration_days: int = 730
    weekday_hours: int = 3
    weekend_hours: int = 5

    def validate(self) -> None:
        """Reject unsupported planning horizons and effort values."""
        if not 1 <= self.duration_days <= 730:
            raise ValueError("duration_days must be between 1 and 730")
        if self.weekday_hours < 1 or self.weekend_hours < 1:
            raise ValueError("Study hours must be at least one per day")


def generate_study_plan(
    database: RecruitmentDatabase, settings: StudyPlanSettings
) -> int:
    """Generate daily through two-year study-plan events and persist them."""
    settings.validate()
    events = _build_events(settings)
    return database.replace_planned_events(STUDY_SOURCE, events)


def _build_events(settings: StudyPlanSettings) -> list[PlannedCalendarEventInput]:
    """Create daily, weekly, monthly, quarterly, and long-horizon checkpoints."""
    events: list[PlannedCalendarEventInput] = []
    for offset in range(settings.duration_days):
        day = settings.start_date + timedelta(days=offset)
        week = offset // 7 + 1
        subject = SUBJECTS[offset % len(SUBJECTS)]
        hours = settings.weekend_hours if day.weekday() >= 5 else settings.weekday_hours
        phase = _phase_for_week(week)
        events.append(
            PlannedCalendarEventInput(
                source_key=f"daily-{day.isoformat()}",
                calendar_name="study",
                summary=f"Study: {subject} (Week {week})",
                description=(
                    f"Daily study planner\nPhase: {phase}\n"
                    f"Recommended effort: {hours} hours\n"
                    f"Focus subject: {subject}\n"
                    "Close the session by recording errors, doubts, and the next action."
                ),
                starts_on=day.isoformat(),
                categories=("BAOS", "Study", subject),
                reminder_days=(0,),
            )
        )
        if (offset + 1) % 7 == 0:
            events.append(_weekly_event(day, week))
        if day.day == 1 and offset > 0:
            events.append(_monthly_event(day, week))
            if day.month in {1, 4, 7, 10}:
                events.append(_quarterly_event(day, week))

    final_day = settings.start_date + timedelta(days=settings.duration_days - 1)
    if settings.duration_days >= 365:
        one_year_day = settings.start_date + timedelta(days=364)
        events.append(_long_horizon_event(one_year_day, "One-year study review"))
    if settings.duration_days == 730:
        events.append(_long_horizon_event(final_day, "Two-year study-plan completion review"))
    return events


def _phase_for_week(week: int) -> str:
    """Map the planning horizon to a study phase."""
    if week <= 13:
        return "Foundation"
    if week <= 26:
        return "Core syllabus build"
    if week <= 39:
        return "Advanced practice"
    if week <= 52:
        return "Exam readiness"
    return "Mastery and maintenance"


def _weekly_event(day: date, week: int) -> PlannedCalendarEventInput:
    """Create the weekly review and upcoming-week planning checkpoint."""
    return PlannedCalendarEventInput(
        source_key=f"weekly-{week}",
        calendar_name="study",
        summary=f"Weekly review and plan (Week {week})",
        description=(
            "Weekly planner\nReview completed sessions, analyse mistakes, "
            "schedule backlog recovery, and set the next week's priorities."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Study", "Weekly Review"),
        reminder_days=(1,),
    )


def _monthly_event(day: date, week: int) -> PlannedCalendarEventInput:
    """Create a monthly consolidation checkpoint."""
    return PlannedCalendarEventInput(
        source_key=f"monthly-{day.year}-{day.month:02d}",
        calendar_name="study",
        summary=f"Monthly study consolidation ({day:%B %Y})",
        description=(
            "Monthly planner\nConsolidate notes, revisit weak topics, compare "
            f"progress against the Week {week} plan, and adjust targets."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Study", "Monthly Review"),
        reminder_days=(3, 1),
    )


def _quarterly_event(day: date, week: int) -> PlannedCalendarEventInput:
    """Create a quarterly curriculum checkpoint."""
    quarter = (day.month - 1) // 3 + 1
    return PlannedCalendarEventInput(
        source_key=f"quarterly-{day.year}-q{quarter}",
        calendar_name="study",
        summary=f"Quarterly study roadmap review ({day.year} Q{quarter})",
        description=(
            "Quarterly planner\nAssess syllabus coverage, mock-test trends, "
            f"and readiness at Week {week}; revise the next quarter's roadmap."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Study", "Quarterly Review"),
        reminder_days=(7, 1),
    )


def _long_horizon_event(day: date, title: str) -> PlannedCalendarEventInput:
    """Create one-year or two-year roadmap milestones."""
    return PlannedCalendarEventInput(
        source_key=f"long-horizon-{day.isoformat()}",
        calendar_name="study",
        summary=title,
        description=(
            "Long-horizon study planner\nReview outcomes, career direction, "
            "certification readiness, and the next preparation cycle."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Study", "Long Horizon"),
        reminder_days=(14, 7, 1),
    )
