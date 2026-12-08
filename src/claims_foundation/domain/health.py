"""Health response contracts."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class HealthStatus(StrEnum):
    """Public status values for health endpoints."""

    OK = "ok"
    READY = "ready"
    NOT_READY = "not_ready"


class HealthResponse(BaseModel):
    """Non-sensitive health response exposed by the API."""

    model_config = ConfigDict(extra="forbid")

    status: HealthStatus
