"""Framework-independent aggregation for the BAOS dashboard."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date

from baos.recruitment.database import RecruitmentDatabase


@dataclass(frozen=True, slots=True)
class DashboardSnapshot:
    """Dashboard-ready summary composed only from persisted BAOS data."""

    as_of: str
    recruitment_cycle_count: int
    official_source_count: int
    successfully_checked_source_count: int
    planned_event_counts: dict[str, int]
    recruitment_cycles: tuple[dict[str, str | None], ...]
    certifications: tuple[dict[str, str | None], ...]
    upcoming_events: tuple[dict[str, str], ...]

    @property
    def total_planned_events(self) -> int:
        """Return the aggregate number of persisted non-recruitment events."""
        return sum(self.planned_event_counts.values())

    def as_dict(self) -> dict[str, object]:
        """Return a JSON-compatible representation for the API endpoint."""
        return {
            "as_of": self.as_of,
            "recruitment_cycle_count": self.recruitment_cycle_count,
            "official_source_count": self.official_source_count,
            "successfully_checked_source_count": self.successfully_checked_source_count,
            "planned_event_counts": self.planned_event_counts,
            "total_planned_events": self.total_planned_events,
            "recruitment_cycles": list(self.recruitment_cycles),
            "certifications": list(self.certifications),
            "upcoming_events": list(self.upcoming_events),
        }


def build_dashboard_snapshot(
    database: RecruitmentDatabase, as_of: date | None = None
) -> DashboardSnapshot:
    """Aggregate live database state into a presentation-neutral snapshot."""
    today = as_of or date.today()
    cycles = database.list_cycles()
    sources = database.list_official_sources()
    planned_events = database.list_planned_events()
    certifications = database.list_certification_tracks()
    milestones = database.list_milestones()

    planned_counts = dict(Counter(row["calendar_name"] for row in planned_events))
    upcoming: list[dict[str, str]] = []
    for row in planned_events:
        if row["starts_on"] >= today.isoformat():
            upcoming.append(
                {
                    "date": row["starts_on"],
                    "calendar": row["calendar_name"],
                    "summary": row["summary"],
                    "status": row["status"],
                }
            )
    for row in milestones:
        if row["starts_on"] >= today.isoformat():
            status = "CONFIRMED" if row["date_confidence"] == "official_confirmed" else "TENTATIVE"
            upcoming.append(
                {
                    "date": row["starts_on"],
                    "calendar": "recruitment",
                    "summary": f"{row['body_code']} - {row['cycle_title']}: {row['label']}",
                    "status": status,
                }
            )
    upcoming.sort(key=lambda event: (event["date"], event["calendar"], event["summary"]))

    return DashboardSnapshot(
        as_of=today.isoformat(),
        recruitment_cycle_count=len(cycles),
        official_source_count=len(sources),
        successfully_checked_source_count=sum(
            source["last_successful_at"] is not None for source in sources
        ),
        planned_event_counts=planned_counts,
        recruitment_cycles=tuple(
            {
                "body_code": row["body_code"],
                "title": row["title"],
                "recruitment_year": row["recruitment_year"],
                "notification_status": row["notification_status"],
                "official_notification_url": row["official_notification_url"],
            }
            for row in cycles
        ),
        certifications=tuple(
            {
                "code": track.code,
                "name": track.name,
                "progress_status": track.progress_status,
                "official_schedule_status": track.official_schedule_status,
                "target_date": track.target_date,
            }
            for track in certifications
        ),
        upcoming_events=tuple(upcoming[:12]),
    )
