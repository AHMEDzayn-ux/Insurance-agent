"""Process-local startup state combined with a live database probe."""

from collections.abc import Awaitable, Callable


class ReadinessState:
    """Tracks whether application startup has completed.

    Liveness is independent. Readiness re-checks the implemented database dependency
    so a temporary outage can recover without restarting the process.
    """

    def __init__(self) -> None:
        self._startup_complete = False
        self._database_probe: Callable[[], Awaitable[bool]] | None = None

    @property
    def startup_complete(self) -> bool:
        return self._startup_complete

    def set_database_probe(self, probe: Callable[[], Awaitable[bool]]) -> None:
        self._database_probe = probe

    async def is_ready(self) -> bool:
        if not self._startup_complete or self._database_probe is None:
            return False
        return await self._database_probe()

    def mark_ready(self) -> None:
        self._startup_complete = True

    def mark_not_ready(self) -> None:
        self._startup_complete = False
