"""FastAPI dependency adapters."""

from fastapi import Request

from claims_foundation.application.readiness import ReadinessState


def get_readiness(request: Request) -> ReadinessState:
    """Resolve application readiness from the current app instance."""

    readiness: ReadinessState = request.app.state.readiness
    return readiness
