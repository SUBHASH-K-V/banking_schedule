"""Current-affairs planning tests."""

from datetime import date
from pathlib import Path

from baos.planning.current_affairs import (
    CurrentAffairsPlanSettings,
    generate_current_affairs_plan,
)
from baos.recruitment.database import RecruitmentDatabase


def test_current_affairs_plan_has_required_reminder_types(tmp_path: Path) -> None:
    """The planner includes daily, monthly, and official-source reminders."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()

    count = generate_current_affairs_plan(
        database, CurrentAffairsPlanSettings(start_date=date(2026, 7, 13))
    )
    events = database.list_planned_events()
    summaries = {row["summary"] for row in events}
    urls = {row["url"] for row in events if row["url"]}

    assert count == len(events)
    assert count > 1500
    assert "Daily banking current-affairs briefing" in summaries
    assert any(summary.startswith("Monthly banking") for summary in summaries)
    assert "Check RBI official updates" in summaries
    assert "Review PIB releases" in summaries
    assert "Government schemes weekly review" in summaries
    assert "https://www.rbi.org.in/" in urls
    assert "https://pib.gov.in/" in urls
