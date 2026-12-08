"""Shared pytest fixtures."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from claims_foundation.infrastructure.config import Settings
from claims_foundation.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    app = create_app(Settings(environment="test"))
    with TestClient(app) as test_client:
        yield test_client
