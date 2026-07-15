"""Certification tracking and roadmap tests."""

from datetime import date
from pathlib import Path

from baos.planning.certifications import CertificationPlanSettings, generate_certification_plan
from baos.recruitment.database import RecruitmentDatabase


def test_certification_plan_marks_schedule_checks_as_awaiting_notification(tmp_path: Path) -> None:
    """Certification dates are monitored but never invented."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()
    database.seed_certifications(Path(__file__).parents[1] / "data" / "certifications.json")

    count = generate_certification_plan(
        database, CertificationPlanSettings(start_date=date(2026, 7, 13))
    )
    events = database.list_planned_events()
    summaries = {row["summary"] for row in events}

    assert count == len(events)
    assert count == 306
    assert any("Awaiting Official Notification" in summary for summary in summaries)
    assert any(summary.startswith("JAIIB certification") for summary in summaries)


def test_certification_progress_can_be_updated(tmp_path: Path) -> None:
    """User progress remains distinct from official schedule status."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()
    database.seed_certifications(Path(__file__).parents[1] / "data" / "certifications.json")
    database.update_certification_status("JAIIB", "in_progress", "2026-12-31", "Module 1 started")

    jaiib = next(track for track in database.list_certification_tracks() if track.code == "JAIIB")
    assert jaiib.progress_status == "in_progress"
    assert jaiib.official_schedule_status == "awaiting_official_notification"
