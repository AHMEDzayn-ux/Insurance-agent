"""Configuration loading and validation tests."""

import pytest
from pydantic import ValidationError

from claims_foundation.infrastructure.config import Settings


def test_environment_variables_override_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAIMS_ENVIRONMENT", "staging")
    monkeypatch.setenv("CLAIMS_LOG_LEVEL", "WARNING")

    settings = Settings()

    assert settings.environment == "staging"
    assert settings.log_level == "WARNING"


def test_invalid_environment_fails_validation(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAIMS_ENVIRONMENT", "somewhere-unsafe")

    with pytest.raises(ValidationError, match="environment"):
        Settings()


def test_database_secret_is_redacted_and_bounds_fail_closed() -> None:
    settings = Settings(database_url="postgresql+asyncpg://user:secret@db/claims")

    assert "secret" not in repr(settings)
    with pytest.raises(ValidationError, match="database_pool_size"):
        Settings(database_pool_size=0)
