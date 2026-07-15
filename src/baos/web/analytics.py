"""FastAPI routes for BAOS analytics."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from baos.analytics.service import build_analytics_snapshot

router = APIRouter(tags=["analytics"])
templates = Jinja2Templates(directory=str(Path(__file__).with_name("templates")))


@router.get("/analytics", response_class=HTMLResponse, include_in_schema=False)
def analytics(request: Request) -> HTMLResponse:
    """Render planning and official-data analytics."""
    snapshot = build_analytics_snapshot(request.app.state.database)
    calendar_max = max(snapshot.planned_events_by_calendar.values(), default=1)
    return templates.TemplateResponse(
        request,
        "analytics.html",
        {
            "snapshot": snapshot,
            "calendar_max": calendar_max,
            "calendar_metrics": sorted(snapshot.planned_events_by_calendar.items()),
            "horizon_metrics": snapshot.planned_events_by_horizon.items(),
            "confidence_metrics": snapshot.recruitment_date_confidence.items(),
            "certification_metrics": snapshot.certification_progress.items(),
            "source_metrics": snapshot.official_source_health.items(),
        },
    )


@router.get("/api/analytics")
def analytics_api(request: Request) -> dict[str, object]:
    """Return analytics in a format suitable for charts or external clients."""
    return build_analytics_snapshot(request.app.state.database).as_dict()
