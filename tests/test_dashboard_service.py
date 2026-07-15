"""Dashboard aggregation tests without a web-framework dependency."""

from datetime import date
from pathlib import Path

from baos.dashboard.service import build_dashboard_snapshot
from baos.planning.study import StudyPlanSettings, generate_study_plan
from baos.recruitment.database import RecruitmentDatabase


def test_dashboard_snapshot_aggregates_plans_and_certifications(tmp_path: Path) -> None:
    """Dashboard metrics and upcoming events reflect persisted state."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()
    database.seed_bodies(Path(__file__).parents[1] / "data" / "recruitment_bodies.json")
    database.seed_official_cycles(
        Path(__file__).parents[1] / "data" / "official_recruitment_cycles.json"
    )
    database.sync_official_sources()
    database.seed_certifications(Path(__file__).parents[1] / "data" / "certifications.json")
    generate_study_plan(
        database, StudyPlanSettings(start_date=date(2026, 7, 13), duration_days=14)
    )

    snapshot = build_dashboard_snapshot(database, date(2026, 7, 13))

    assert snapshot.recruitment_cycle_count == 5
    assert snapshot.official_source_count == 23
    assert snapshot.planned_event_counts["study"] > 0
    assert len(snapshot.certifications) == 4
    assert snapshot.upcoming_events
