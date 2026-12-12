"""Validated application configuration loaded from environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic import AnyHttpUrl, BaseModel, Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class StorageLocationSettings(BaseModel):
    """One stable provider binding; credentials are never persisted with object identity."""

    location_id: str = Field(pattern=r"^[a-z][a-z0-9-]{2,62}$")
    provider: Literal["s3"] = "s3"
    bucket: str = Field(min_length=3, max_length=63)
    internal_endpoint_url: AnyHttpUrl
    signing_endpoint_url: AnyHttpUrl
    region: str = Field(default="us-east-1", min_length=1, max_length=64)
    access_key: SecretStr = Field(repr=False)
    secret_key: SecretStr = Field(repr=False)


def _default_storage_locations() -> list[StorageLocationSettings]:
    return [
        StorageLocationSettings(
            location_id="rustfs-local-v1",
            bucket="claims-quarantine",
            internal_endpoint_url="http://127.0.0.1:9000",
            signing_endpoint_url="http://127.0.0.1:9000",
            access_key=SecretStr("local-claims-app"),
            secret_key=SecretStr("local-claims-app-secret-change-me"),
        )
    ]


class Settings(BaseSettings):
    """Non-secret runtime settings.

    Environment variables use the ``CLAIMS_`` prefix. Unknown prefixed values
    are ignored so deployment platforms can provide unrelated environment data.
    """

    model_config = SettingsConfigDict(
        env_prefix="CLAIMS_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    service_name: str = Field(default="claims-foundation", min_length=1, max_length=64)
    environment: Literal["local", "test", "staging", "production"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    database_url: SecretStr = SecretStr(
        "postgresql+asyncpg://claims_runtime:local-runtime-only@127.0.0.1:5432/claims"
    )
    database_connect_timeout_seconds: float = Field(default=2.0, gt=0, le=30)
    database_query_timeout_seconds: float = Field(default=3.0, gt=0, le=60)
    database_pool_size: int = Field(default=5, ge=1, le=50)
    database_max_overflow: int = Field(default=5, ge=0, le=50)
    database_pool_timeout_seconds: float = Field(default=2.0, gt=0, le=30)
    storage_default_location_id: str = Field(
        default="rustfs-local-v1", pattern=r"^[a-z][a-z0-9-]{2,62}$"
    )
    storage_locations: list[StorageLocationSettings] = Field(
        default_factory=_default_storage_locations, min_length=1, max_length=16
    )
    storage_connect_timeout_seconds: float = Field(default=2.0, gt=0, le=30)
    storage_read_timeout_seconds: float = Field(default=5.0, gt=0, le=60)

    @field_validator("storage_locations")
    @classmethod
    def storage_location_ids_are_unique(
        cls, locations: list[StorageLocationSettings]
    ) -> list[StorageLocationSettings]:
        ids = [location.location_id for location in locations]
        if len(ids) != len(set(ids)):
            raise ValueError("storage location ids must be unique")
        return locations


@lru_cache
def get_settings() -> Settings:
    """Build settings once per process; tests can clear the cache explicitly."""

    return Settings()
