"""Application-owned object-storage port and adapter registry."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Protocol

from claims_foundation.domain.storage import (
    ObjectIdentity,
    ObjectKey,
    PendingObject,
    Sha256Digest,
    StorageBindingError,
    StorageCapabilities,
    StorageLocationId,
    StoredObject,
    UploadAuthorization,
)


class StoragePort(Protocol):
    @property
    def location_id(self) -> StorageLocationId: ...

    @property
    def capabilities(self) -> StorageCapabilities: ...

    async def issue_upload_authorization(
        self,
        *,
        key: ObjectKey,
        checksum_sha256: Sha256Digest,
        size_bytes: int,
        expires_in_seconds: int,
    ) -> UploadAuthorization: ...

    async def inspect_uploaded(
        self,
        pending: PendingObject,
        *,
        expected_checksum: Sha256Digest,
        expected_size: int,
    ) -> StoredObject: ...

    def open_bounded_read(
        self, identity: ObjectIdentity, *, max_bytes: int
    ) -> AsyncIterator[bytes]: ...

    async def is_ready(self) -> bool: ...


class StorageRegistry:
    """Resolve stable location identities without reinterpreting historical keys."""

    def __init__(self, adapters: list[StoragePort], default_location_id: StorageLocationId) -> None:
        self._adapters = {adapter.location_id: adapter for adapter in adapters}
        if len(self._adapters) != len(adapters):
            raise StorageBindingError("duplicate storage location id")
        if default_location_id not in self._adapters:
            raise StorageBindingError("default storage location is not registered")
        for adapter in adapters:
            adapter.capabilities.require_for_claim_evidence()
        self._default_location_id = default_location_id

    @property
    def default(self) -> StoragePort:
        return self._adapters[self._default_location_id]

    def resolve(self, location_id: StorageLocationId) -> StoragePort:
        try:
            return self._adapters[location_id]
        except KeyError as error:
            raise StorageBindingError("unknown historical storage location") from error

    async def is_ready(self) -> bool:
        return await self.default.is_ready()
