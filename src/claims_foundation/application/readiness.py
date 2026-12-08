"""Process-local readiness state for dependencies implemented in this handoff."""


class ReadinessState:
    """Tracks whether application startup has completed.

    This intentionally does not pretend that future database, storage, or worker
    dependencies exist.
    """

    def __init__(self) -> None:
        self._ready = False

    @property
    def is_ready(self) -> bool:
        return self._ready

    def mark_ready(self) -> None:
        self._ready = True

    def mark_not_ready(self) -> None:
        self._ready = False
