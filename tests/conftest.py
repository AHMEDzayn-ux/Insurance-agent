"""Shared pytest fixtures."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from claims_foundation.infrastructure.config import Settings
from claims_foundation.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    app = create_app(Settings(environment="test"))

    async def ready_database() -> bool:
        return True

    async def ready_storage() -> bool:
        return True

    app.state.readiness.set_database_probe(ready_database)
    app.state.readiness.set_storage_probe(ready_storage)
    with TestClient(app) as test_client:
        yield test_client
