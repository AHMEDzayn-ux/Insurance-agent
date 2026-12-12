"""Typed persistence ports used by application transactions."""

from types import TracebackType
from typing import Protocol
from uuid import UUID

from claims_foundation.domain.claims import ClaimDraft, InitialDocument, IntakeIdentifiers


class IntakeRepository(Protocol):
    async def create_initial_intake(
        self, claim: ClaimDraft, document: InitialDocument
    ) -> IntakeIdentifiers: ...


class TransactionManager(Protocol):
    async def __aenter__(self) -> IntakeRepository: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...


class VerifiedVersionRepository(Protocol):
    async def mark_verified(
        self,
        *,
        version_id: UUID,
        storage_location_id: str,
        storage_object_version: str,
        checksum_sha256: str,
        size_bytes: int,
    ) -> None: ...
