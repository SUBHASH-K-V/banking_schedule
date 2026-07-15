"""FastAPI routes for the BAOS dashboard."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from baos.dashboard.service import build_dashboard_snapshot

router = APIRouter(tags=["dashboard"])
templates = Jinja2Templates(directory=str(Path(__file__).with_name("templates")))


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard(request: Request) -> HTMLResponse:
    """Render the operational BAOS dashboard."""
    snapshot = build_dashboard_snapshot(request.app.state.database)
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {"snapshot": snapshot, "calendar_counts": sorted(snapshot.planned_event_counts.items())},
    )


@router.get("/api/dashboard")
def dashboard_api(request: Request) -> dict[str, object]:
    """Expose the dashboard summary for clients and future integrations."""
    return build_dashboard_snapshot(request.app.state.database).as_dict()
