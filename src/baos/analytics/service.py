"""Framework-independent analytics derived from persisted BAOS data."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta

from baos.recruitment.database import RecruitmentDatabase


@dataclass(frozen=True, slots=True)
class AnalyticsSnapshot:
    """JSON-safe operational analytics for the study-management ecosystem."""

    as_of: str
    planned_events_by_calendar: dict[str, int]
    planned_events_by_horizon: dict[str, int]
    recruitment_date_confidence: dict[str, int]
    certification_progress: dict[str, int]
    official_source_health: dict[str, int]

    def as_dict(self) -> dict[str, object]:
        """Return the analytics payload for an HTTP JSON response."""
        return {
            "as_of": self.as_of,
            "planned_events_by_calendar": self.planned_events_by_calendar,
            "planned_events_by_horizon": self.planned_events_by_horizon,
            "recruitment_date_confidence": self.recruitment_date_confidence,
            "certification_progress": self.certification_progress,
            "official_source_health": self.official_source_health,
        }


def build_analytics_snapshot(
    database: RecruitmentDatabase, as_of: date | None = None
) -> AnalyticsSnapshot:
    """Compute transparent metrics without making predictive claims."""
    today = as_of or date.today()
    planned = database.list_planned_events()
    sources = database.list_official_sources()
    certifications = database.list_certification_tracks()
    milestones = database.list_milestones()
    calendar_counts = Counter(row["calendar_name"] for row in planned)
    confidence_counts = Counter(row["date_confidence"] for row in milestones)
    certification_counts = Counter(track.progress_status for track in certifications)
    horizon_counts = {
        "next_7_days": _events_in_window(planned, today, 7),
        "next_30_days": _events_in_window(planned, today, 30),
        "next_90_days": _events_in_window(planned, today, 90),
    }
    source_health = {
        "registered": len(sources),
        "checked_successfully": sum(source["last_successful_at"] is not None for source in sources),
        "unavailable_last_check": sum(source["last_error"] is not None for source in sources),
        "not_yet_checked": sum(source["last_checked_at"] is None for source in sources),
    }
    return AnalyticsSnapshot(
        as_of=today.isoformat(),
        planned_events_by_calendar=dict(sorted(calendar_counts.items())),
        planned_events_by_horizon=horizon_counts,
        recruitment_date_confidence=dict(sorted(confidence_counts.items())),
        certification_progress=dict(sorted(certification_counts.items())),
        official_source_health=source_health,
    )


def _events_in_window(events: list[object], start: date, days: int) -> int:
    """Count planned events inclusively from ``start`` through ``days`` ahead."""
    end = start + timedelta(days=days)
    return sum(start.isoformat() <= event["starts_on"] <= end.isoformat() for event in events)
