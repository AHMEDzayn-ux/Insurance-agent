"""Liveness and readiness HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from claims_foundation.api.dependencies import get_readiness
from claims_foundation.application.readiness import ReadinessState
from claims_foundation.domain.health import HealthResponse, HealthStatus

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live", response_model=HealthResponse)
async def liveness() -> HealthResponse:
    """Report that the process can serve HTTP requests."""

    return HealthResponse(status=HealthStatus.OK)


@router.get("/ready", response_model=HealthResponse)
async def readiness(
    response: Response,
    readiness_state: Annotated[ReadinessState, Depends(get_readiness)],
) -> HealthResponse:
    """Report whether startup for implemented dependencies has completed."""

    if not await readiness_state.is_ready():
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return HealthResponse(status=HealthStatus.NOT_READY)
    return HealthResponse(status=HealthStatus.READY)
