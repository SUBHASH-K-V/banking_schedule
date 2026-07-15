"""Official-source current-affairs planning for banking aspirants."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from baos.recruitment.database import PlannedCalendarEventInput, RecruitmentDatabase

CURRENT_AFFAIRS_SOURCE = "current_affairs_planner"
RBI_URL = "https://www.rbi.org.in/"
PIB_URL = "https://pib.gov.in/"
BUDGET_URL = "https://www.indiabudget.gov.in/"
ECONOMIC_SURVEY_URL = "https://www.indiabudget.gov.in/economicsurvey/"
MYSCHEME_URL = "https://www.myscheme.gov.in/"


@dataclass(frozen=True, slots=True)
class CurrentAffairsPlanSettings:
    """Inputs for daily-to-two-year current-affairs planning."""

    start_date: date
    duration_days: int = 730

    def validate(self) -> None:
        """Constrain plans to the supported BAOS horizon."""
        if not 1 <= self.duration_days <= 730:
            raise ValueError("duration_days must be between 1 and 730")


def generate_current_affairs_plan(
    database: RecruitmentDatabase, settings: CurrentAffairsPlanSettings
) -> int:
    """Persist daily and periodic official-source current-affairs reminders."""
    settings.validate()
    return database.replace_planned_events(CURRENT_AFFAIRS_SOURCE, _build_events(settings))


def _build_events(settings: CurrentAffairsPlanSettings) -> list[PlannedCalendarEventInput]:
    """Create a study cadence without asserting dates that are not published."""
    events: list[PlannedCalendarEventInput] = []
    for offset in range(settings.duration_days):
        day = settings.start_date + timedelta(days=offset)
        events.append(_daily_briefing(day))
        if day.weekday() in {0, 3}:
            events.append(_rbi_update(day))
        if day.weekday() < 5:
            events.append(_pib_update(day))
        if day.weekday() == 6:
            events.append(_scheme_review(day))
        if day.day == 1:
            events.append(_monthly_banking_pdf(day))
            if day.month in {1, 2}:
                events.append(_budget_monitor(day))
                events.append(_economic_survey_monitor(day))
    return events


def _daily_briefing(day: date) -> PlannedCalendarEventInput:
    """Create the daily reading, notes, and revision reminder."""
    return PlannedCalendarEventInput(
        source_key=f"daily-{day.isoformat()}",
        calendar_name="current_affairs",
        summary="Daily banking current-affairs briefing",
        description=(
            "Current-affairs planner\nRead a trusted daily digest, record banking, "
            "economy, regulation, and government-programme updates, then revise "
            "yesterday's notes using active recall."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Current Affairs", "Daily"),
        reminder_days=(0,),
    )


def _rbi_update(day: date) -> PlannedCalendarEventInput:
    """Create a twice-weekly official RBI update check."""
    return PlannedCalendarEventInput(
        source_key=f"rbi-{day.isoformat()}",
        calendar_name="current_affairs",
        summary="Check RBI official updates",
        description=(
            "Official-source monitor\nReview RBI notifications, press releases, "
            "circulars, speeches, and monetary-policy material relevant to exams."
        ),
        url=RBI_URL,
        starts_on=day.isoformat(),
        categories=("BAOS", "Current Affairs", "RBI"),
        reminder_days=(0,),
    )


def _pib_update(day: date) -> PlannedCalendarEventInput:
    """Create a weekday Press Information Bureau update check."""
    return PlannedCalendarEventInput(
        source_key=f"pib-{day.isoformat()}",
        calendar_name="current_affairs",
        summary="Review PIB releases",
        description=(
            "Official-source monitor\nReview relevant Press Information Bureau "
            "releases and extract facts, schemes, ministries, and policy outcomes."
        ),
        url=PIB_URL,
        starts_on=day.isoformat(),
        categories=("BAOS", "Current Affairs", "PIB"),
        reminder_days=(0,),
    )


def _scheme_review(day: date) -> PlannedCalendarEventInput:
    """Create a weekly government-scheme review."""
    return PlannedCalendarEventInput(
        source_key=f"schemes-{day.isoformat()}",
        calendar_name="current_affairs",
        summary="Government schemes weekly review",
        description=(
            "Current-affairs planner\nReview one or more government schemes: "
            "objective, implementing ministry, beneficiaries, funding, and latest "
            "official update."
        ),
        url=MYSCHEME_URL,
        starts_on=day.isoformat(),
        categories=("BAOS", "Current Affairs", "Government Schemes"),
        reminder_days=(1,),
    )


def _monthly_banking_pdf(day: date) -> PlannedCalendarEventInput:
    """Create a monthly banking-current-affairs PDF consolidation reminder."""
    return PlannedCalendarEventInput(
        source_key=f"banking-pdf-{day:%Y-%m}",
        calendar_name="current_affairs",
        summary=f"Monthly banking current-affairs PDF review ({day:%B %Y})",
        description=(
            "Current-affairs planner\nCompile or download the previous month's "
            "banking current-affairs PDF, annotate it, and turn important facts into "
            "revision prompts."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Current Affairs", "Monthly PDF"),
        reminder_days=(3, 1),
    )


def _budget_monitor(day: date) -> PlannedCalendarEventInput:
    """Create a monitor reminder, not an assertion of a Budget publication date."""
    return PlannedCalendarEventInput(
        source_key=f"budget-monitor-{day:%Y-%m}",
        calendar_name="current_affairs",
        summary="Monitor official Union Budget publication",
        description=(
            "Official-source monitor\nCheck the Union Budget portal for the official "
            "publication and announcements. Do not assume or record a publication date "
            "until it appears in an official source."
        ),
        url=BUDGET_URL,
        starts_on=day.isoformat(),
        categories=("BAOS", "Current Affairs", "Budget Monitor"),
        reminder_days=(0,),
    )


def _economic_survey_monitor(day: date) -> PlannedCalendarEventInput:
    """Create an Economic Survey monitor reminder without forecasting release dates."""
    return PlannedCalendarEventInput(
        source_key=f"economic-survey-monitor-{day:%Y-%m}",
        calendar_name="current_affairs",
        summary="Monitor official Economic Survey publication",
        description=(
            "Official-source monitor\nCheck the Economic Survey portal for official "
            "publication material. Capture the exact publication date only from the "
            "official portal."
        ),
        url=ECONOMIC_SURVEY_URL,
        starts_on=day.isoformat(),
        categories=("BAOS", "Current Affairs", "Economic Survey Monitor"),
        reminder_days=(0,),
    )
