"""Operational endpoint tests."""

from fastapi.testclient import TestClient

from baos.main import create_app


def test_health_check_returns_status_and_version() -> None:
    """The service exposes a stable liveness endpoint."""
    with TestClient(create_app()) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0.0"}
