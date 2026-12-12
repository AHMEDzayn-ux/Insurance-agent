"""Provider-neutral storage contract and registry tests."""

from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from pydantic import ValidationError

from claims_foundation.application.storage import StorageRegistry
from claims_foundation.domain.storage import (
    ObjectIdentity,
    ObjectKey,
    PendingObject,
    Sha256Digest,
    StorageBindingError,
    StorageCapabilities,
    StorageCapabilityError,
    StorageLocationId,
    StoredObject,
    UploadAuthorization,
    new_quarantine_key,
)
from claims_foundation.infrastructure.config import Settings


class FakeStorage:
    """Deterministic injectable double; it is not evidence of S3 behavior."""

    def __init__(self, location: str, *, capabilities: StorageCapabilities | None = None) -> None:
        self._location_id = StorageLocationId(location)
        self._capabilities = capabilities or StorageCapabilities(True, True, True, True)
        self.ready = True

    @property
    def location_id(self) -> StorageLocationId:
        return self._location_id

    @property
    def capabilities(self) -> StorageCapabilities:
        return self._capabilities

    async def issue_upload_authorization(
        self,
        *,
        key: ObjectKey,
        checksum_sha256: Sha256Digest,
        size_bytes: int,
        expires_in_seconds: int,
    ) -> UploadAuthorization:
        return UploadAuthorization(
            "PUT",
            "http://storage.invalid/signed",
            {"x-checksum": checksum_sha256.hex_value},
            datetime.now(UTC) + timedelta(seconds=expires_in_seconds),
            PendingObject(self.location_id, key),
        )

    async def inspect_uploaded(
        self,
        pending: PendingObject,
        *,
        expected_checksum: Sha256Digest,
        expected_size: int,
    ) -> StoredObject:
        return StoredObject(
            ObjectIdentity(pending.location_id, pending.key, "fake-version"),
            expected_size,
            expected_checksum,
        )

    async def open_bounded_read(
        self, identity: ObjectIdentity, *, max_bytes: int
    ) -> AsyncIterator[bytes]:
        yield b"synthetic"[:max_bytes]

    async def is_ready(self) -> bool:
        return self.ready


def test_registry_keeps_historical_binding_when_default_changes() -> None:
    old = FakeStorage("old-local-v1")
    new = FakeStorage("new-local-v1")
    first = StorageRegistry([old, new], old.location_id)
    switched = StorageRegistry([old, new], new.location_id)

    assert first.default is old
    assert switched.default is new
    assert switched.resolve(old.location_id) is old
    with pytest.raises(StorageBindingError, match="unknown historical"):
        switched.resolve(StorageLocationId("legacy-unbound"))


def test_required_capability_fails_closed() -> None:
    incomplete = FakeStorage(
        "incomplete-v1", capabilities=StorageCapabilities(True, False, True, True)
    )

    with pytest.raises(StorageCapabilityError, match="required"):
        StorageRegistry([incomplete], incomplete.location_id)


@pytest.mark.parametrize(
    "unsafe",
    ["public/file.pdf", "quarantine/../secret", "/quarantine/file", "quarantine/a//b"],
)
def test_unsafe_object_keys_are_rejected(unsafe: str) -> None:
    with pytest.raises(ValueError, match="safe private quarantine"):
        ObjectKey(unsafe)


def test_generated_upload_attempt_keys_are_scoped_and_unique() -> None:
    tenant_id, claim_id, version_id = uuid4(), uuid4(), uuid4()
    first = new_quarantine_key(
        tenant_id=tenant_id,
        claim_id=claim_id,
        document_version_id=version_id,
        filename_suffix="PDF",
    )
    second = new_quarantine_key(
        tenant_id=tenant_id,
        claim_id=claim_id,
        document_version_id=version_id,
        filename_suffix="pdf",
    )

    assert first != second
    assert first.value.startswith(f"quarantine/{tenant_id}/{claim_id}/{version_id}/")


def test_configuration_rejects_unknown_provider_and_redacts_storage_secrets() -> None:
    with pytest.raises(ValidationError, match="provider"):
        Settings(
            storage_locations=[
                {
                    "location_id": "unknown-v1",
                    "provider": "filesystem",
                    "bucket": "claims-quarantine",
                    "internal_endpoint_url": "http://storage:9000",
                    "signing_endpoint_url": "http://127.0.0.1:9000",
                    "access_key": "visible-access",
                    "secret_key": "visible-secret",
                }
            ]
        )

    settings = Settings()
    assert "local-claims-app-secret" not in repr(settings)


def test_readiness_can_fail_and_recover_without_replacing_registry() -> None:
    async def scenario() -> None:
        fake = FakeStorage("recoverable-v1")
        registry = StorageRegistry([fake], fake.location_id)
        fake.ready = False
        assert await registry.is_ready() is False
        fake.ready = True
        assert await registry.is_ready() is True

    import asyncio

    asyncio.run(scenario())
