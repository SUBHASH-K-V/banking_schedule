"""Explainable adaptive study-plan recommendations."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from baos.recruitment.database import PlannedCalendarEventInput, RecruitmentDatabase, StudyProfile

ADAPTIVE_SOURCE = "adaptive_study_planner"
DEFAULT_SUBJECTS = (
    "Quantitative Aptitude",
    "Reasoning",
    "English Language",
    "Banking Awareness",
    "Current Affairs",
)
SUBJECT_IMPORTANCE = {
    "Quantitative Aptitude": 1.1,
    "Reasoning": 1.1,
    "English Language": 0.9,
    "Banking Awareness": 1.0,
    "Current Affairs": 0.9,
}


@dataclass(frozen=True, slots=True)
class AdaptiveRecommendation:
    """A constrained, explainable recommendation derived from a study profile."""

    profile_name: str
    exam_focus: str
    weekly_minutes: int
    subject_minutes: dict[str, int]
    mock_tests_per_week: int
    revision_minutes_per_week: int
    rationale: tuple[str, ...]
    daily_focus: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        """Return JSON-safe recommendation content for the API and CLI."""
        return {
            "profile_name": self.profile_name,
            "exam_focus": self.exam_focus,
            "weekly_minutes": self.weekly_minutes,
            "subject_minutes": self.subject_minutes,
            "mock_tests_per_week": self.mock_tests_per_week,
            "revision_minutes_per_week": self.revision_minutes_per_week,
            "rationale": list(self.rationale),
            "daily_focus": list(self.daily_focus),
        }


def build_adaptive_recommendation(profile: StudyProfile) -> AdaptiveRecommendation:
    """Prioritise weaker subjects while reserving time for revision and mocks."""
    scores = _normalise_scores(profile.subject_scores)
    weekly_minutes = profile.daily_minutes * 7
    urgency = _urgency(profile.days_until_exam)
    mock_tests = 2 if profile.days_until_exam <= 30 else 1 if profile.days_until_exam <= 120 else 0
    revision_share = 0.30 if profile.days_until_exam <= 60 else 0.22
    revision_minutes = _round_to_five(weekly_minutes * revision_share)
    allocatable = weekly_minutes - revision_minutes
    weights = {
        subject: ((100 - score) + 15 * SUBJECT_IMPORTANCE.get(subject, 1.0))
        for subject, score in scores.items()
    }
    total_weight = sum(weights.values())
    allocation = {
        subject: _round_to_five(allocatable * weight / total_weight)
        for subject, weight in weights.items()
    }
    _correct_total(allocation, allocatable)
    weakest = min(scores, key=scores.get)
    strongest = max(scores, key=scores.get)
    daily_focus = _build_daily_focus(allocation)
    rationale = (
        f"{weakest} receives the highest allocation because its self-assessed score is {scores[weakest]}/100.",
        f"{strongest} is maintained with a lower allocation because its self-assessed score is {scores[strongest]}/100.",
        f"{revision_minutes} weekly minutes are reserved for revision; exam urgency is {urgency}.",
        f"{mock_tests} full or sectional mock test(s) are recommended each week for the stated {profile.days_until_exam}-day horizon.",
    )
    return AdaptiveRecommendation(
        profile_name=profile.name,
        exam_focus=profile.exam_focus,
        weekly_minutes=weekly_minutes,
        subject_minutes=dict(sorted(allocation.items())),
        mock_tests_per_week=mock_tests,
        revision_minutes_per_week=revision_minutes,
        rationale=rationale,
        daily_focus=daily_focus,
    )


def apply_adaptive_week(
    database: RecruitmentDatabase, recommendation: AdaptiveRecommendation, start_date: date
) -> int:
    """Persist the recommendation as seven calendar events for the next week."""
    events = []
    daily_minutes = _round_to_five(recommendation.weekly_minutes / 7)
    for offset, subject in enumerate(recommendation.daily_focus):
        day = start_date + timedelta(days=offset)
        allocated = recommendation.subject_minutes[subject]
        events.append(
            PlannedCalendarEventInput(
                source_key=f"{recommendation.profile_name}-{day.isoformat()}",
                calendar_name="study",
                summary=f"Adaptive plan: {subject}",
                description=(
                    f"Explainable adaptive plan for {recommendation.exam_focus}\n"
                    f"Suggested session: {daily_minutes} minutes\n"
                    f"Weekly allocation for {subject}: {allocated} minutes\n"
                    "Use the final 10 minutes to review errors and update the self-assessment."
                ),
                starts_on=day.isoformat(),
                categories=("BAOS", "Study", "Adaptive Plan", subject),
                reminder_days=(0,),
            )
        )
    return database.replace_planned_events(
        f"{ADAPTIVE_SOURCE}:{recommendation.profile_name}", events
    )


def _normalise_scores(scores: dict[str, int]) -> dict[str, int]:
    """Supply neutral scores for omitted core subjects while validating supplied ones."""
    normalised = {subject: 50 for subject in DEFAULT_SUBJECTS}
    for subject, score in scores.items():
        if not 0 <= score <= 100:
            raise ValueError("Subject scores must be between 0 and 100")
        normalised[subject] = score
    return normalised


def _urgency(days_until_exam: int) -> str:
    """Describe the planning urgency from a user-supplied horizon."""
    if days_until_exam <= 30:
        return "high"
    if days_until_exam <= 90:
        return "medium"
    return "steady"


def _round_to_five(value: float) -> int:
    """Round time recommendations to practical five-minute increments."""
    return int(round(value / 5) * 5)


def _correct_total(allocation: dict[str, int], target: int) -> None:
    """Adjust the largest allocation so rounded values conserve the weekly total."""
    difference = target - sum(allocation.values())
    if difference:
        allocation[max(allocation, key=allocation.get)] += difference


def _build_daily_focus(allocation: dict[str, int]) -> tuple[str, ...]:
    """Distribute high-priority subjects across a seven-day plan."""
    ranked = sorted(allocation, key=allocation.get, reverse=True)
    return tuple(ranked[index % len(ranked)] for index in range(7))
