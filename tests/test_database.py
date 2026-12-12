"""PostgreSQL integration tests for transactions, constraints, and concurrency."""

import asyncio
import os
import re
from collections.abc import Coroutine
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select, text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from uuid6 import uuid7

from claims_foundation.application.intake import CreateInitialIntake
from claims_foundation.domain.claims import ClaimDraft, DocumentType, InitialDocument
from claims_foundation.infrastructure.config import Settings
from claims_foundation.infrastructure.persistence.database import Database
from claims_foundation.infrastructure.persistence.models import (
    ClaimModel,
    DocumentModel,
    DocumentVersionModel,
)
from claims_foundation.infrastructure.persistence.repository import PostgresTransaction
from claims_foundation.main import create_app

_DATABASE_URL = os.getenv("CLAIMS_TEST_DATABASE_URL")
if not _DATABASE_URL:
    raise RuntimeError(
        "CLAIMS_TEST_DATABASE_URL is required; PostgreSQL integration tests may not be skipped"
    )
DATABASE_URL: str = _DATABASE_URL


@pytest.fixture(autouse=True)
def clean_database() -> None:
    async def clean() -> None:
        engine = create_async_engine(DATABASE_URL)
        async with engine.begin() as connection:
            await connection.execute(
                text("TRUNCATE document_versions, documents, claims RESTART IDENTITY CASCADE")
            )
            await connection.execute(text("ALTER SEQUENCE claim_reference_seq RESTART WITH 1"))
        await engine.dispose()

    asyncio.run(clean())


def run(coro: Coroutine[Any, Any, object]) -> object:
    return asyncio.run(coro)


def session_factory() -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    engine = create_async_engine(DATABASE_URL, pool_size=5, max_overflow=5)
    return engine, async_sessionmaker(engine, expire_on_commit=False, autoflush=False)


def test_uuid7_and_atomic_initial_intake() -> None:
    async def scenario() -> None:
        engine, factory = session_factory()
        use_case = CreateInitialIntake(lambda: PostgresTransaction(factory))
        result = await use_case.execute(
            ClaimDraft(tenant_id=uuid4(), customer_id="synthetic-customer-1"),
            InitialDocument(DocumentType.CLAIM_FORM, "planned/claim/form.pdf", "rustfs-local-v1"),
        )
        assert result.claim_id.version == 7
        assert result.document_id.version == 7
        assert result.document_version_id.version == 7
        assert re.fullmatch(r"CLM-\d{4}-\d{8}", result.claim_reference)
        async with factory() as session:
            assert await session.scalar(select(func.count()).select_from(ClaimModel)) == 1
            assert await session.scalar(select(func.count()).select_from(DocumentModel)) == 1
            assert await session.scalar(select(func.count()).select_from(DocumentVersionModel)) == 1
        await engine.dispose()

    run(scenario())


def test_final_insert_failure_rolls_back_all_rows() -> None:
    async def scenario() -> None:
        engine, factory = session_factory()
        use_case = CreateInitialIntake(lambda: PostgresTransaction(factory))
        with pytest.raises(IntegrityError):
            await use_case.execute(
                ClaimDraft(tenant_id=uuid4(), customer_id="synthetic-rollback"),
                InitialDocument(DocumentType.CLAIM_FORM, None, "rustfs-local-v1"),  # type: ignore[arg-type]
            )
        async with factory() as session:
            assert await session.scalar(select(func.count()).select_from(ClaimModel)) == 0
            assert await session.scalar(select(func.count()).select_from(DocumentModel)) == 0
            assert await session.scalar(select(func.count()).select_from(DocumentVersionModel)) == 0
        await engine.dispose()

    run(scenario())


async def expect_integrity(statement: str, parameters: dict[str, object]) -> None:
    engine = create_async_engine(DATABASE_URL)
    try:
        async with engine.begin() as connection:
            await connection.execute(text(statement), parameters)
    except (IntegrityError, DBAPIError):
        return
    finally:
        await engine.dispose()
    pytest.fail("database accepted invalid data")


def test_database_rejects_invalid_relationships_and_metadata() -> None:
    async def scenario() -> None:
        missing = uuid7()
        await expect_integrity(
            "INSERT INTO documents (id, claim_id, document_type, next_version_number) "
            "VALUES (:id, :claim, 'claim_form', 1)",
            {"id": uuid7(), "claim": missing},
        )
        engine, factory = session_factory()
        use_case = CreateInitialIntake(lambda: PostgresTransaction(factory))
        result = await use_case.execute(
            ClaimDraft(uuid4(), "synthetic-constraints"),
            InitialDocument(DocumentType.OTHER, "planned/other", "rustfs-local-v1"),
        )
        await expect_integrity(
            "INSERT INTO claims (id, tenant_id, customer_id, reference, state) "
            "VALUES (:id, :tenant, 'duplicate-reference', :reference, 'draft')",
            {
                "id": uuid7(),
                "tenant": uuid4(),
                "reference": result.claim_reference,
            },
        )
        await expect_integrity(
            "INSERT INTO document_versions "
            "(id, document_id, version_number, upload_status, planned_storage_key) "
            "VALUES (:id, :doc, 1, 'pending_upload', 'duplicate')",
            {"id": uuid7(), "doc": result.document_id},
        )
        await expect_integrity(
            "UPDATE document_versions SET upload_status='verified', "
            "storage_object_version='v', checksum_sha256=:checksum, size_bytes=1 WHERE id=:id",
            {"checksum": "c" * 64, "id": result.document_version_id},
        )
        await expect_integrity(
            "INSERT INTO document_versions "
            "(id, document_id, version_number, upload_status, planned_storage_key, size_bytes) "
            "VALUES (:id, :doc, 2, 'verified', 'bad', 0)",
            {"id": uuid7(), "doc": result.document_id},
        )
        await expect_integrity(
            "INSERT INTO document_versions "
            "(id, document_id, version_number, upload_status, planned_storage_key) "
            "VALUES (:id, :doc, 2, 'invented', 'bad')",
            {"id": uuid7(), "doc": result.document_id},
        )
        await expect_integrity(
            "INSERT INTO document_versions "
            "(id, document_id, version_number, upload_status, planned_storage_key) "
            "VALUES (:id, :doc, 2, 'verified', 'missing-metadata')",
            {"id": uuid7(), "doc": result.document_id},
        )
        other = await use_case.execute(
            ClaimDraft(uuid4(), "synthetic-other"),
            InitialDocument(DocumentType.OTHER, "planned/other-2", "rustfs-local-v1"),
        )
        await expect_integrity(
            "UPDATE documents SET current_version_id=:version WHERE id=:doc",
            {"version": other.document_version_id, "doc": result.document_id},
        )
        await engine.dispose()

    run(scenario())


def test_independent_sessions_do_not_share_uncommitted_state() -> None:
    async def scenario() -> None:
        engine, factory = session_factory()
        async with PostgresTransaction(factory) as repository:
            await repository.create_initial_intake(
                ClaimDraft(uuid4(), "synthetic-isolation"),
                InitialDocument(DocumentType.OTHER, "planned/isolation", "rustfs-local-v1"),
            )
            async with factory() as other_session:
                visible_before_commit = await other_session.scalar(
                    select(func.count()).select_from(ClaimModel)
                )
                assert visible_before_commit == 0
        async with factory() as other_session:
            visible_after_commit = await other_session.scalar(
                select(func.count()).select_from(ClaimModel)
            )
            assert visible_after_commit == 1
        await engine.dispose()

    run(scenario())


def test_verified_metadata_is_immutable_and_deletion_is_restricted() -> None:
    async def scenario() -> None:
        engine, factory = session_factory()
        use_case = CreateInitialIntake(lambda: PostgresTransaction(factory))
        result = await use_case.execute(
            ClaimDraft(uuid4(), "synthetic-immutable"),
            InitialDocument(DocumentType.MEDICAL_EVIDENCE, "planned/evidence", "rustfs-local-v1"),
        )
        async with factory.begin() as session:
            await session.execute(
                text(
                    "UPDATE document_versions SET upload_status='uploaded_unverified' WHERE id=:id"
                ),
                {"id": result.document_version_id},
            )
        async with PostgresTransaction(factory) as repository:
            await repository.mark_verified(
                version_id=result.document_version_id,
                storage_location_id="rustfs-local-v1",
                storage_object_version="synthetic-v1",
                checksum_sha256="a" * 64,
                size_bytes=123,
            )
        await expect_integrity(
            "UPDATE document_versions SET checksum_sha256=:checksum WHERE id=:id",
            {"checksum": "b" * 64, "id": result.document_version_id},
        )
        await expect_integrity("DELETE FROM claims WHERE id=:id", {"id": result.claim_id})
        await engine.dispose()

    run(scenario())


def test_concurrent_sessions_allocate_unique_references_and_versions() -> None:
    async def scenario() -> None:
        engine, factory = session_factory()
        use_case = CreateInitialIntake(lambda: PostgresTransaction(factory))
        created = await asyncio.gather(
            *[
                use_case.execute(
                    ClaimDraft(uuid4(), f"synthetic-{number}"),
                    InitialDocument(DocumentType.OTHER, f"planned/{number}", "rustfs-local-v1"),
                )
                for number in range(8)
            ]
        )
        assert len({item.claim_reference for item in created}) == 8
        document_id = created[0].document_id

        async def allocate(number: int) -> UUID:
            async with PostgresTransaction(factory) as repository:
                return await repository.allocate_version(
                    document_id, f"planned/new-{number}", "rustfs-local-v1"
                )

        version_ids = await asyncio.gather(*[allocate(number) for number in range(8)])
        assert len(set(version_ids)) == 8
        async with factory() as session:
            numbers = (
                await session.scalars(
                    select(DocumentVersionModel.version_number)
                    .where(DocumentVersionModel.document_id == document_id)
                    .order_by(DocumentVersionModel.version_number)
                )
            ).all()
            assert numbers == list(range(1, 10))
        await engine.dispose()

    run(scenario())


def test_real_database_readiness_and_schema_revision() -> None:
    async def scenario() -> None:
        settings = Settings(database_url=DATABASE_URL)
        database = Database(settings)
        assert await database.is_ready() is True

        engine = create_async_engine(DATABASE_URL)
        async with engine.begin() as connection:
            await connection.execute(
                text("UPDATE alembic_version SET version_num='unexpected_revision'")
            )
        assert await database.is_ready() is False
        async with engine.begin() as connection:
            await connection.execute(
                text("UPDATE alembic_version SET version_num='0002_storage_location_binding'")
            )
        assert await database.is_ready() is True
        await engine.dispose()
        await database.dispose()

        unavailable = Database(
            Settings(
                database_url="postgresql+asyncpg://invalid:invalid@127.0.0.1:1/missing",
                database_connect_timeout_seconds=0.2,
                database_pool_timeout_seconds=0.2,
                database_query_timeout_seconds=0.5,
            )
        )
        assert await unavailable.is_ready() is False
        await unavailable.dispose()

    run(scenario())


def test_schema_catalog_contains_reviewed_constraints_and_indexes() -> None:
    async def scenario() -> None:
        engine = create_async_engine(DATABASE_URL)
        async with engine.connect() as connection:
            constraint_names = set(
                await connection.scalars(
                    text(
                        "SELECT conname FROM pg_constraint "
                        "WHERE conrelid IN ('claims'::regclass, 'documents'::regclass, "
                        "'document_versions'::regclass)"
                    )
                )
            )
            index_names = set(
                await connection.scalars(
                    text(
                        "SELECT indexname FROM pg_indexes "
                        "WHERE tablename IN ('claims', 'documents', 'document_versions')"
                    )
                )
            )
        assert {
            "uq_claims_reference",
            "uq_document_versions_number",
            "fk_documents_current_version_same_parent",
            "ck_document_versions_verified_metadata",
            "ck_document_versions_storage_location",
        } <= constraint_names
        assert {
            "ix_claims_tenant_customer",
            "ix_documents_claim_id",
            "ix_document_versions_document_id",
        } <= index_names
        await engine.dispose()

    run(scenario())


def test_http_health_fails_closed_without_database_and_does_not_leak_dsn() -> None:
    settings = Settings(
        environment="test",
        database_url="postgresql+asyncpg://sensitive-user:sensitive-pass@127.0.0.1:1/missing",
        database_connect_timeout_seconds=0.2,
        database_pool_timeout_seconds=0.2,
        database_query_timeout_seconds=0.5,
    )
    with TestClient(create_app(settings)) as client:
        live = client.get("/health/live")
        ready = client.get("/health/ready")

    assert live.status_code == 200
    assert live.json() == {"status": "ok"}
    assert ready.status_code == 503
    assert ready.json() == {"status": "not_ready"}
    assert "sensitive" not in ready.text
