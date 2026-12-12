"""Concrete PostgreSQL repositories and application-owned transaction adapter."""

from datetime import UTC, datetime
from types import TracebackType
from uuid import UUID

from sqlalchemy import select, text, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from uuid6 import uuid7

from claims_foundation.domain.claims import (
    ClaimDraft,
    ClaimState,
    InitialDocument,
    IntakeIdentifiers,
    UploadStatus,
)
from claims_foundation.infrastructure.persistence.models import (
    ClaimModel,
    DocumentModel,
    DocumentVersionModel,
)


class PostgresIntakeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_initial_intake(
        self, claim: ClaimDraft, document: InitialDocument
    ) -> IntakeIdentifiers:
        sequence_value = await self._session.scalar(text("SELECT nextval('claim_reference_seq')"))
        if not isinstance(sequence_value, int):
            raise RuntimeError("claim reference sequence returned an invalid value")
        reference = f"CLM-{datetime.now(UTC).year}-{sequence_value:08d}"
        claim_id = uuid7()
        document_id = uuid7()
        version_id = uuid7()
        claim_row = ClaimModel(
            id=claim_id,
            tenant_id=claim.tenant_id,
            customer_id=claim.customer_id,
            reference=reference,
            state=ClaimState.DRAFT.value,
        )
        document_row = DocumentModel(
            id=document_id,
            claim_id=claim_id,
            document_type=document.document_type.value,
            next_version_number=2,
        )
        version_row = DocumentVersionModel(
            id=version_id,
            document_id=document_id,
            version_number=1,
            upload_status=UploadStatus.PENDING_UPLOAD.value,
            planned_storage_key=document.planned_storage_key,
            storage_location_id=document.storage_location_id,
        )
        self._session.add_all([claim_row, document_row, version_row])
        await self._session.flush()
        document_row.current_version_id = version_id
        await self._session.flush()
        return IntakeIdentifiers(
            claim_id=claim_id,
            claim_reference=reference,
            document_id=document_id,
            document_version_id=version_id,
            version_number=1,
        )

    async def allocate_version(
        self, document_id: UUID, planned_storage_key: str, storage_location_id: str
    ) -> UUID:
        """Atomically reserve the next number; row update serializes competing allocators."""

        result = await self._session.execute(
            update(DocumentModel)
            .where(DocumentModel.id == document_id)
            .values(next_version_number=DocumentModel.next_version_number + 1)
            .returning(DocumentModel.next_version_number - 1)
        )
        version_number = result.scalar_one()
        version_id = uuid7()
        self._session.add(
            DocumentVersionModel(
                id=version_id,
                document_id=document_id,
                version_number=version_number,
                upload_status=UploadStatus.PENDING_UPLOAD.value,
                planned_storage_key=planned_storage_key,
                storage_location_id=storage_location_id,
            )
        )
        await self._session.flush()
        return version_id

    async def mark_verified(
        self,
        *,
        version_id: UUID,
        storage_location_id: str,
        storage_object_version: str,
        checksum_sha256: str,
        size_bytes: int,
    ) -> None:
        row = await self._session.scalar(
            select(DocumentVersionModel)
            .where(DocumentVersionModel.id == version_id)
            .with_for_update()
        )
        if row is None:
            raise LookupError("document version not found")
        if row.upload_status != UploadStatus.UPLOADED_UNVERIFIED.value:
            raise ValueError("only uploaded_unverified content can be verified")
        if row.storage_location_id != storage_location_id:
            raise ValueError("stored object location does not match reserved location")
        row.upload_status = UploadStatus.VERIFIED.value
        row.storage_object_version = storage_object_version
        row.checksum_sha256 = checksum_sha256
        row.size_bytes = size_bytes
        await self._session.flush()


class PostgresTransaction:
    """Commit once on success and roll back every exception."""

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory
        self._session: AsyncSession | None = None

    async def __aenter__(self) -> PostgresIntakeRepository:
        self._session = self._session_factory()
        await self._session.begin()
        return PostgresIntakeRepository(self._session)

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if self._session is None:
            return
        try:
            if exc_type is None:
                await self._session.commit()
            else:
                await self._session.rollback()
        finally:
            await self._session.close()
