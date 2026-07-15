"""Explainable adaptive-planning tests."""

from datetime import date
from pathlib import Path

from baos.planning.adaptive import apply_adaptive_week, build_adaptive_recommendation
from baos.recruitment.database import RecruitmentDatabase, StudyProfile


def test_adaptive_planner_prioritises_the_weakest_subject(tmp_path: Path) -> None:
    """Allocation responds deterministically to user-supplied scores."""
    profile = StudyProfile(
        name="test profile",
        exam_focus="Bank PO",
        daily_minutes=180,
        days_until_exam=45,
        subject_scores={"Reasoning": 35, "Quantitative Aptitude": 80},
    )
    recommendation = build_adaptive_recommendation(profile)

    assert recommendation.subject_minutes["Reasoning"] > recommendation.subject_minutes["Quantitative Aptitude"]
    assert recommendation.mock_tests_per_week == 1
    assert sum(recommendation.subject_minutes.values()) + recommendation.revision_minutes_per_week == recommendation.weekly_minutes

    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()
    database.upsert_study_profile(profile)
    assert apply_adaptive_week(database, recommendation, date(2026, 7, 13)) == 7
    assert len(database.list_planned_events()) == 7
