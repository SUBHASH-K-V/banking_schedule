"""Long-horizon study planning tests."""

from datetime import date
from pathlib import Path

from baos.planning.study import StudyPlanSettings, generate_study_plan
from baos.recruitment.database import RecruitmentDatabase


def test_two_year_study_plan_includes_all_planning_horizons(tmp_path: Path) -> None:
    """Daily, weekly, monthly, quarterly, annual, and two-year events persist."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()

    event_count = generate_study_plan(
        database, StudyPlanSettings(start_date=date(2026, 7, 13))
    )
    events = database.list_planned_events()
    summaries = {row["summary"] for row in events}

    assert event_count == len(events)
    assert event_count > 800
    assert any(summary.startswith("Study:") for summary in summaries)
    assert any(summary.startswith("Weekly review") for summary in summaries)
    assert any(summary.startswith("Monthly study") for summary in summaries)
    assert any(summary.startswith("Quarterly study") for summary in summaries)
    assert "One-year study review" in summaries
    assert "Two-year study-plan completion review" in summaries
