"""Mock-test planning tests."""

from datetime import date
from pathlib import Path

from baos.planning.mock import MockPlanSettings, generate_mock_plan
from baos.recruitment.database import RecruitmentDatabase


def test_two_year_mock_plan_has_every_required_assessment_type(tmp_path: Path) -> None:
    """Weekly, monthly, full-length, and PYQ plans are all emitted."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()

    count = generate_mock_plan(database, MockPlanSettings(start_date=date(2026, 7, 13)))
    summaries = {row["summary"] for row in database.list_planned_events()}

    assert count == len(summaries)
    assert any(summary.startswith("Weekly sectional") for summary in summaries)
    assert any(summary.startswith("Previous-year") for summary in summaries)
    assert any(summary.startswith("Full-length") for summary in summaries)
    assert any(summary.startswith("Monthly mock-test") for summary in summaries)
