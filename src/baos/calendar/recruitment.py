"""Translate verified recruitment milestones into calendar events."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import date
from pathlib import Path

from baos.calendar.ics import CalendarEvent, write_calendar
from baos.recruitment.database import (
    OFFICIAL_CONFIRMED,
    RecruitmentDatabase,
)

CALENDAR_FILENAMES = {
    "recruitment": "recruitment.ics",
    "study": "study.ics",
    "current_affairs": "current-affairs.ics",
    "mock_tests": "mock-tests.ics",
    "career": "career.ics",
    "personal": "personal.ics",
    "finance": "finance.ics",
    "health": "health.ics",
    "master": "master.ics",
}
DEFAULT_PLANNER_URL = "https://github.com/baos-community/banking-aspirant-os"


def recruitment_events(
    database: RecruitmentDatabase, body_code: str | None = None
) -> list[CalendarEvent]:
    """Build events from dated, source-verified recruitment milestones."""
    events: list[CalendarEvent] = []
    for row in database.list_milestones():
        if body_code is not None and row["body_code"] != body_code:
            continue
        confidence = row["date_confidence"]
        status = "CONFIRMED" if confidence == OFFICIAL_CONFIRMED else "TENTATIVE"
        description = _event_description(row)
        prefix = "TENTATIVE - " if status == "TENTATIVE" else ""
        events.append(
            CalendarEvent(
                uid_key=f"recruitment/{row['id']}/{row['official_source_url']}",
                summary=f"{prefix}{row['body_code']} - {row['cycle_title']}: {row['label']}",
                description=description,
                url=row["official_source_url"],
                starts_on=date.fromisoformat(row["starts_on"]),
                ends_on=date.fromisoformat(row["ends_on"]) if row["ends_on"] else None,
                status=status,
                categories=("BAOS", "Recruitment", row["body_code"]),
            )
        )
    return events


def generate_calendar_set(database: RecruitmentDatabase, output_dir: Path) -> dict[str, Path]:
    """Generate all BAOS calendar artifacts and a merged master calendar.

    Planner milestones will populate the currently empty non-recruitment
    calendars in later project milestones; their valid empty calendars are
    already usable by calendar clients.
    """
    generated: dict[str, Path] = {}
    recruitment = recruitment_events(database)
    planned_by_calendar: dict[str, list[CalendarEvent]] = defaultdict(list)
    for row in database.list_planned_events():
        planned_by_calendar[row["calendar_name"]].append(_planned_event(row))
    all_planned = [event for events in planned_by_calendar.values() for event in events]
    for name, filename in CALENDAR_FILENAMES.items():
        if name == "recruitment":
            events = recruitment
        elif name == "master":
            events = [*recruitment, *all_planned]
        else:
            events = planned_by_calendar.get(name, [])
        path = output_dir / filename
        write_calendar(path, f"BAOS {name.replace('_', ' ').title()}", events)
        generated[name] = path
    for body in database.list_bodies():
        key = f"recruitment_{body.code.lower()}"
        path = output_dir / f"recruitment-{body.code.lower()}.ics"
        write_calendar(
            path,
            f"BAOS Recruitment - {body.code}",
            recruitment_events(database, body.code),
        )
        generated[key] = path
    return generated


def _planned_event(row: object) -> CalendarEvent:
    """Translate a persisted planner event into a serializable calendar event."""
    values = row
    return CalendarEvent(
        uid_key=f"{values['source']}/{values['source_key']}",
        summary=values["summary"],
        description=values["description"],
        url=values["url"] or DEFAULT_PLANNER_URL,
        starts_on=date.fromisoformat(values["starts_on"]),
        ends_on=date.fromisoformat(values["ends_on"]) if values["ends_on"] else None,
        status=values["status"],
        categories=tuple(json.loads(values["categories_json"])),
        reminder_days=tuple(json.loads(values["reminder_days_json"])),
    )


def _event_description(row: object) -> str:
    """Build the required user-visible official-context fields for an event."""
    values = row  # sqlite.Row supports mapping-style access without a runtime dependency.
    confidence = (
        "Official confirmed date"
        if values["date_confidence"] == OFFICIAL_CONFIRMED
        else "Official tentative date (subject to change by the recruiting body)"
    )
    detail = values["description"] or "No additional milestone detail in the linked official source."
    notification = values["official_notification_url"] or "Not available in the linked official record."
    return "\n".join(
        (
            f"Recruitment body: {values['body_name']}",
            f"Recruitment: {values['cycle_title']} ({values['recruitment_year'] or 'year not stated'})",
            f"Date classification: {confidence}",
            f"Official website: {values['official_website']}",
            f"Official notification: {notification}",
            f"Official source: {values['official_source_url']}",
            f"Selection process: {values['selection_process'] or 'Not stated in the linked official record.'}",
            f"Eligibility: {values['eligibility'] or 'Not stated in the linked official record.'}",
            f"Salary: {values['salary'] or 'Not stated in the linked official record.'}",
            f"Source checked: {values['source_checked_at']}",
            detail,
        )
    )
