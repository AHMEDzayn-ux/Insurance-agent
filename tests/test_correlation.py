"""Correlation ID validation tests."""

import json
import logging

from fastapi.testclient import TestClient

from claims_foundation.infrastructure.logging import JsonFormatter


def test_valid_request_id_is_returned(client: TestClient) -> None:
    response = client.get("/health/live", headers={"X-Request-ID": "claim-test_123"})

    assert response.headers["X-Request-ID"] == "claim-test_123"


def test_unsafe_request_id_is_replaced(client: TestClient) -> None:
    response = client.get("/health/live", headers={"X-Request-ID": "unsafe id\nforge"})
    generated = response.headers["X-Request-ID"]

    assert generated != "unsafe id\nforge"
    assert len(generated) == 32
    assert generated.isalnum()


def test_structured_log_formatter_allowlists_request_metadata() -> None:
    record = logging.LogRecord(
        name="claims_foundation.http",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="http_request_completed",
        args=(),
        exc_info=None,
    )
    record.correlation_id = "safe-id"
    record.path = "/health/live"
    record.authorization = "Bearer must-not-appear"
    record.request_body = "must-not-appear"

    payload = json.loads(JsonFormatter().format(record))

    assert payload["correlation_id"] == "safe-id"
    assert "authorization" not in payload
    assert "request_body" not in payload
