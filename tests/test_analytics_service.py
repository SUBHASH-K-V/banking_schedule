"""Analytics aggregation tests."""

from datetime import date
from pathlib import Path

from baos.analytics.service import build_analytics_snapshot
from baos.planning.mock import MockPlanSettings, generate_mock_plan
from baos.recruitment.database import RecruitmentDatabase


def test_analytics_snapshot_reports_plans_and_official_date_confidence(tmp_path: Path) -> None:
    """Analytics uses persisted facts and distinguishes date confidence."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()
    database.seed_bodies(Path(__file__).parents[1] / "data" / "recruitment_bodies.json")
    database.seed_official_cycles(
        Path(__file__).parents[1] / "data" / "official_recruitment_cycles.json"
    )
    generate_mock_plan(
        database, MockPlanSettings(start_date=date(2026, 7, 13), duration_days=30)
    )

    snapshot = build_analytics_snapshot(database, date(2026, 7, 13))

    assert snapshot.planned_events_by_calendar["mock_tests"] > 0
    assert snapshot.planned_events_by_horizon["next_7_days"] > 0
    assert snapshot.recruitment_date_confidence["official_confirmed"] > 0
    assert snapshot.recruitment_date_confidence["official_tentative"] == 2
