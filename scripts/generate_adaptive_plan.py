"""Create an explainable, user-profile-driven one-week adaptive study plan."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baos.calendar.recruitment import generate_calendar_set  # noqa: E402
from baos.planning.adaptive import apply_adaptive_week, build_adaptive_recommendation  # noqa: E402
from baos.recruitment.database import RecruitmentDatabase, StudyProfile  # noqa: E402


def main() -> None:
    """Store a profile, print its recommendation, and optionally apply it to calendars."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database-path", type=Path, default=PROJECT_ROOT / "data" / "baos.db")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "calendars")
    parser.add_argument("--name", required=True)
    parser.add_argument("--exam-focus", required=True)
    parser.add_argument("--daily-minutes", type=int, required=True)
    parser.add_argument("--days-until-exam", type=int, required=True)
    parser.add_argument(
        "--score",
        action="append",
        default=[],
        metavar="SUBJECT=SCORE",
        help="Repeat for each self-assessed score, for example --score 'Reasoning=42'.",
    )
    parser.add_argument("--apply", action="store_true", help="Write the next seven adaptive events.")
    parser.add_argument("--start-date", type=date.fromisoformat, default=date.today())
    arguments = parser.parse_args()
    scores = _parse_scores(arguments.score)
    database = RecruitmentDatabase(arguments.database_path)
    database.initialise()
    profile = StudyProfile(
        name=arguments.name,
        exam_focus=arguments.exam_focus,
        daily_minutes=arguments.daily_minutes,
        days_until_exam=arguments.days_until_exam,
        subject_scores=scores,
    )
    database.upsert_study_profile(profile)
    recommendation = build_adaptive_recommendation(profile)
    result: dict[str, object] = {"recommendation": recommendation.as_dict()}
    if arguments.apply:
        result["applied_events"] = apply_adaptive_week(
            database, recommendation, arguments.start_date
        )
        generate_calendar_set(database, arguments.output_dir)
    print(json.dumps(result, indent=2))


def _parse_scores(values: list[str]) -> dict[str, int]:
    """Parse repeatable SUBJECT=SCORE CLI values into a validated mapping."""
    scores: dict[str, int] = {}
    for value in values:
        subject, separator, score_text = value.partition("=")
        if not separator or not subject.strip():
            raise ValueError("Scores must use SUBJECT=SCORE format")
        try:
            scores[subject.strip()] = int(score_text)
        except ValueError as error:
            raise ValueError("Scores must be integers") from error
    if not scores:
        raise ValueError("At least one --score is required")
    return scores


if __name__ == "__main__":
    main()
