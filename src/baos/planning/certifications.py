"""Professional-certification tracker and roadmap planning."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from baos.recruitment.database import PlannedCalendarEventInput, RecruitmentDatabase

CERTIFICATION_SOURCE = "certification_planner"
CERTIFICATION_ORDER = ("JAIIB", "CAIIB", "NISM", "NCFM")


@dataclass(frozen=True, slots=True)
class CertificationPlanSettings:
    """Inputs for certification roadmap events."""

    start_date: date
    duration_days: int = 730

    def validate(self) -> None:
        """Limit certification plans to BAOS's supported horizon."""
        if not 1 <= self.duration_days <= 730:
            raise ValueError("duration_days must be between 1 and 730")


def generate_certification_plan(
    database: RecruitmentDatabase, settings: CertificationPlanSettings
) -> int:
    """Create a certification roadmap after its reference data has been seeded."""
    settings.validate()
    tracks = {track.code: track for track in database.list_certification_tracks()}
    missing = set(CERTIFICATION_ORDER) - set(tracks)
    if missing:
        raise ValueError(f"Missing certification reference data: {', '.join(sorted(missing))}")
    return database.replace_planned_events(CERTIFICATION_SOURCE, _build_events(settings, tracks))


def _build_events(settings: CertificationPlanSettings, tracks: dict[object, object]) -> list[PlannedCalendarEventInput]:
    """Create weekly focus blocks and progress/schedule-monitoring checkpoints."""
    events: list[PlannedCalendarEventInput] = []
    end_date = settings.start_date + timedelta(days=settings.duration_days - 1)
    week = 1
    weekly_date = settings.start_date + timedelta(days=5)
    while weekly_date <= end_date:
        code = CERTIFICATION_ORDER[((week - 1) // 13) % len(CERTIFICATION_ORDER)]
        track = tracks[code]
        events.append(
            PlannedCalendarEventInput(
                source_key=f"weekly-focus-{week}",
                calendar_name="career",
                summary=f"{code} certification study block (Week {week})",
                description=(
                    f"Certification roadmap\nProvider: {track.provider}\n"
                    "Complete the scheduled module, practise questions, and record "
                    "completion evidence in the certification tracker."
                ),
                url=track.official_website,
                starts_on=weekly_date.isoformat(),
                categories=("BAOS", "Career", "Certification", code),
                reminder_days=(2, 1),
            )
        )
        weekly_date += timedelta(days=7)
        week += 1

    month_cursor = settings.start_date.replace(day=1)
    while month_cursor <= end_date:
        if settings.start_date <= month_cursor <= end_date:
            for code in CERTIFICATION_ORDER:
                track = tracks[code]
                events.append(_progress_event(month_cursor, track))
                events.append(_schedule_monitor_event(month_cursor, track))
        month_cursor = _first_of_next_month(month_cursor)

    for day in _quarter_starts(settings.start_date, end_date):
        events.append(
            PlannedCalendarEventInput(
                source_key=f"quarterly-{day.isoformat()}",
                calendar_name="career",
                summary=f"Quarterly certification roadmap review ({day:%Y Q}{(day.month - 1) // 3 + 1})",
                description=(
                    "Certification roadmap\nReview completion status, realistic target "
                    "dates, prerequisites, and the next quarter's priority certification."
                ),
                starts_on=day.isoformat(),
                categories=("BAOS", "Career", "Certification", "Quarterly Review"),
                reminder_days=(7, 1),
            )
        )
    if settings.duration_days >= 365:
        events.append(_long_horizon_event(settings.start_date + timedelta(days=364), "One-year certification review"))
    if settings.duration_days == 730:
        events.append(_long_horizon_event(end_date, "Two-year certification roadmap review"))
    return events


def _progress_event(day: date, track: object) -> PlannedCalendarEventInput:
    """Create a monthly user-progress tracking reminder."""
    return PlannedCalendarEventInput(
        source_key=f"progress-{track.code}-{day:%Y-%m}",
        calendar_name="career",
        summary=f"Update {track.code} certification tracker ({day:%B %Y})",
        description=(
            f"Certification tracker\nProvider: {track.provider}\nCurrent progress: "
            f"{track.progress_status}. Update completed modules, target date, and notes."
        ),
        url=track.official_website,
        starts_on=day.isoformat(),
        categories=("BAOS", "Career", "Certification", track.code),
        reminder_days=(3, 1),
    )


def _schedule_monitor_event(day: date, track: object) -> PlannedCalendarEventInput:
    """Create an explicit non-speculative official-schedule monitor reminder."""
    return PlannedCalendarEventInput(
        source_key=f"schedule-monitor-{track.code}-{day:%Y-%m}",
        calendar_name="career",
        summary=f"{track.code} official schedule check (Awaiting Official Notification)",
        description=(
            "Official-schedule monitor\nCheck the provider's official website. Do not "
            "add an examination date until it is published in an official notification."
        ),
        url=track.official_website,
        starts_on=day.isoformat(),
        categories=("BAOS", "Career", "Certification", "Official Schedule Monitor", track.code),
        reminder_days=(1,),
    )


def _quarter_starts(start: date, end: date) -> list[date]:
    """Return quarter-start dates within a plan, excluding its arbitrary start date."""
    result: list[date] = []
    cursor = start.replace(day=1)
    while cursor <= end:
        if cursor.month in {1, 4, 7, 10} and start < cursor <= end:
            result.append(cursor)
        cursor = _first_of_next_month(cursor)
    return result


def _first_of_next_month(value: date) -> date:
    """Return the first day of the following calendar month."""
    if value.month == 12:
        return value.replace(year=value.year + 1, month=1)
    return value.replace(month=value.month + 1)


def _long_horizon_event(day: date, title: str) -> PlannedCalendarEventInput:
    """Create a long-horizon roadmap check-in."""
    return PlannedCalendarEventInput(
        source_key=f"long-horizon-{day.isoformat()}",
        calendar_name="career",
        summary=title,
        description=(
            "Certification roadmap\nReview professional-development goals and decide "
            "which certification has the strongest career value for the next cycle."
        ),
        starts_on=day.isoformat(),
        categories=("BAOS", "Career", "Certification", "Long Horizon"),
        reminder_days=(14, 7, 1),
    )
