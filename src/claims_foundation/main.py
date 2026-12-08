"""ASGI application factory and default application instance."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from claims_foundation.api.health import router as health_router
from claims_foundation.api.middleware import CorrelationMiddleware
from claims_foundation.application.readiness import ReadinessState
from claims_foundation.infrastructure.config import Settings, get_settings
from claims_foundation.infrastructure.logging import configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create an independently configured FastAPI application."""

    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings.log_level)
    readiness = ReadinessState()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        readiness.mark_ready()
        yield
        readiness.mark_not_ready()

    app = FastAPI(
        title=resolved_settings.service_name,
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.state.readiness = readiness
    app.add_middleware(CorrelationMiddleware)
    app.include_router(health_router)
    return app


app = create_app()
