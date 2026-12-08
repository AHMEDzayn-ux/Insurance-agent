"""Health contract tests."""

from typing import cast

from fastapi import FastAPI
from fastapi.testclient import TestClient

from claims_foundation.application.readiness import ReadinessState


def test_liveness_returns_minimal_200(client: TestClient) -> None:
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_returns_200_after_startup(client: TestClient) -> None:
    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_readiness_returns_503_when_application_is_not_ready(client: TestClient) -> None:
    app = cast(FastAPI, client.app)
    state: ReadinessState = app.state.readiness
    state.mark_not_ready()

    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "not_ready"}


def test_health_responses_do_not_expose_settings(client: TestClient) -> None:
    response_text = client.get("/health/ready").text

    assert "environment" not in response_text
    assert "log_level" not in response_text
    assert "secret" not in response_text.lower()
