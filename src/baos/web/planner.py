"""API routes for BAOS's explainable adaptive study planner."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from baos.calendar.recruitment import generate_calendar_set
from baos.planning.adaptive import apply_adaptive_week, build_adaptive_recommendation
from baos.recruitment.database import StudyProfile

router = APIRouter(tags=["adaptive planner"])


class AdaptivePlanRequest(BaseModel):
    """Validated client input for an explainable plan recommendation."""

    name: str = Field(min_length=1, max_length=100)
    exam_focus: str = Field(min_length=1, max_length=200)
    daily_minutes: int = Field(ge=30, le=960)
    days_until_exam: int = Field(ge=1, le=1460)
    subject_scores: dict[str, int]
    apply_to_calendar: bool = False
    start_date: date | None = None


@router.post("/api/planner/recommendation")
def adaptive_recommendation(
    request: Request, payload: AdaptivePlanRequest
) -> dict[str, object]:
    """Store a profile and return an auditable adaptive recommendation."""
    profile = StudyProfile(
        name=payload.name,
        exam_focus=payload.exam_focus,
        daily_minutes=payload.daily_minutes,
        days_until_exam=payload.days_until_exam,
        subject_scores=payload.subject_scores,
    )
    try:
        request.app.state.database.upsert_study_profile(profile)
        recommendation = build_adaptive_recommendation(profile)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    applied_events = 0
    if payload.apply_to_calendar:
        applied_events = apply_adaptive_week(
            request.app.state.database, recommendation, payload.start_date or date.today()
        )
        generate_calendar_set(
            request.app.state.database,
            request.app.state.settings.calendar_directory,
        )
    return {"recommendation": recommendation.as_dict(), "applied_events": applied_events}
