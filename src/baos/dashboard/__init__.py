"""Read-only dashboard service for BAOS."""

from baos.dashboard.service import DashboardSnapshot, build_dashboard_snapshot

__all__ = ["DashboardSnapshot", "build_dashboard_snapshot"]
