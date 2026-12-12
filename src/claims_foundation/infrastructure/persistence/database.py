"""Async engine lifecycle and bounded readiness checks."""

import asyncio
from collections.abc import AsyncIterator
from time import monotonic

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from claims_foundation.infrastructure.config import Settings

EXPECTED_ALEMBIC_REVISION = "0002_storage_location_binding"


class Database:
    """Own one engine/pool per process and manufacture independent sessions."""

    def __init__(self, settings: Settings) -> None:
        url = settings.database_url.get_secret_value()
        self.query_timeout_seconds = settings.database_query_timeout_seconds
        self.engine: AsyncEngine = create_async_engine(
            url,
            pool_size=settings.database_pool_size,
            max_overflow=settings.database_max_overflow,
            pool_timeout=settings.database_pool_timeout_seconds,
            pool_pre_ping=True,
            connect_args={"timeout": settings.database_connect_timeout_seconds},
        )
        self.session_factory = async_sessionmaker(
            self.engine, expire_on_commit=False, autoflush=False
        )
        self._readiness_lock = asyncio.Lock()
        self._last_readiness_check = 0.0
        self._last_readiness_result = False

    async def dispose(self) -> None:
        await self.engine.dispose()

    async def is_ready(self) -> bool:
        """Check connectivity and exact schema revision without leaking failure details."""

        request_started = monotonic()
        async with self._readiness_lock:
            if self._last_readiness_check >= request_started:
                return self._last_readiness_result
            try:
                async with asyncio.timeout(self.query_timeout_seconds):
                    async with self.engine.connect() as connection:
                        revision = await connection.scalar(
                            text("SELECT version_num FROM alembic_version")
                        )
                result = isinstance(revision, str) and revision == EXPECTED_ALEMBIC_REVISION
            except (TimeoutError, OSError, SQLAlchemyError):
                result = False
            self._last_readiness_result = result
            self._last_readiness_check = monotonic()
            return result

    async def session(self) -> AsyncIterator[AsyncSession]:
        async with self.session_factory() as session:
            yield session
