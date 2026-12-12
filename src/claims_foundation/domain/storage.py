"""Provider-neutral contracts for private immutable object storage."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from types import MappingProxyType
from typing import Literal
from uuid import UUID, uuid4

_LOCATION_PATTERN = re.compile(r"^[a-z][a-z0-9-]{2,62}$")
_SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")


class StorageError(Exception):
    """Base error safe for application handling; messages contain no provider secrets."""


class StorageUnavailable(StorageError):
    pass


class StorageNotFound(StorageError):
    pass


class StorageInvalidIdentity(StorageError):
    pass


class StorageIntegrityError(StorageError):
    pass


class StorageCapabilityError(StorageError):
    pass


class StorageBindingError(StorageError):
    pass


@dataclass(frozen=True, slots=True)
class StorageLocationId:
    value: str

    def __post_init__(self) -> None:
        if not _LOCATION_PATTERN.fullmatch(self.value):
            raise ValueError("storage location id must be a stable lowercase identifier")


@dataclass(frozen=True, slots=True)
class ObjectKey:
    value: str

    def __post_init__(self) -> None:
        value = self.value
        if (
            not value.startswith("quarantine/")
            or len(value.encode("utf-8")) > 1024
            or "//" in value
            or any(part in {"", ".", ".."} for part in value.split("/"))
            or any(ord(character) < 32 or ord(character) == 127 for character in value)
        ):
            raise ValueError("object key must be a safe private quarantine path")


def new_quarantine_key(
    *, tenant_id: UUID, claim_id: UUID, document_version_id: UUID, filename_suffix: str
) -> ObjectKey:
    """Generate a non-guessable attempt key scoped to stable intake identities."""

    normalized_suffix = filename_suffix.lower().lstrip(".")
    if not re.fullmatch(r"[a-z0-9]{1,16}", normalized_suffix):
        raise ValueError("filename suffix must be 1-16 ASCII letters or digits")
    return ObjectKey(
        f"quarantine/{tenant_id}/{claim_id}/{document_version_id}/{uuid4()}.{normalized_suffix}"
    )


@dataclass(frozen=True, slots=True)
class Sha256Digest:
    hex_value: str

    def __post_init__(self) -> None:
        if not _SHA256_PATTERN.fullmatch(self.hex_value):
            raise ValueError("SHA-256 must contain 64 lowercase hexadecimal characters")


@dataclass(frozen=True, slots=True)
class PendingObject:
    location_id: StorageLocationId
    key: ObjectKey


@dataclass(frozen=True, slots=True)
class ObjectIdentity:
    location_id: StorageLocationId
    key: ObjectKey
    version_id: str

    def __post_init__(self) -> None:
        if not self.version_id or len(self.version_id) > 1024:
            raise ValueError("object version id is required and bounded")


@dataclass(frozen=True, slots=True)
class StorageCapabilities:
    presigned_put: bool
    immutable_versions: bool
    checksum_sha256: bool
    bounded_range_read: bool

    def require_for_claim_evidence(self) -> None:
        if not all(
            (
                self.presigned_put,
                self.immutable_versions,
                self.checksum_sha256,
                self.bounded_range_read,
            )
        ):
            raise StorageCapabilityError("storage lacks a required claim-evidence capability")


@dataclass(frozen=True, slots=True)
class UploadAuthorization:
    method: Literal["PUT"]
    url: str
    required_headers: Mapping[str, str]
    expires_at: datetime
    pending_object: PendingObject

    def __post_init__(self) -> None:
        object.__setattr__(self, "required_headers", MappingProxyType(dict(self.required_headers)))


@dataclass(frozen=True, slots=True)
class StoredObject:
    identity: ObjectIdentity
    size_bytes: int
    checksum_sha256: Sha256Digest

    def __post_init__(self) -> None:
        if self.size_bytes <= 0:
            raise ValueError("stored object size must be positive")
