"""S3-compatible adapter with exact version reads and independent SHA-256 verification."""

from __future__ import annotations

import asyncio
import base64
import hashlib
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from typing import Any

import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError

from claims_foundation.application.storage import StoragePort
from claims_foundation.domain.storage import (
    ObjectIdentity,
    ObjectKey,
    PendingObject,
    Sha256Digest,
    StorageCapabilities,
    StorageIntegrityError,
    StorageInvalidIdentity,
    StorageLocationId,
    StorageNotFound,
    StorageUnavailable,
    StoredObject,
    UploadAuthorization,
)

_CHUNK_SIZE = 64 * 1024


class S3StorageAdapter(StoragePort):
    """Translate one stable location binding to an S3-compatible implementation."""

    def __init__(
        self,
        *,
        location_id: StorageLocationId,
        bucket: str,
        internal_endpoint_url: str,
        signing_endpoint_url: str,
        region: str,
        access_key: str,
        secret_key: str,
        connect_timeout_seconds: float,
        read_timeout_seconds: float,
    ) -> None:
        self._location_id = location_id
        self._bucket = bucket
        common: dict[str, Any] = {
            "service_name": "s3",
            "region_name": region,
            "aws_access_key_id": access_key,
            "aws_secret_access_key": secret_key,
            "config": Config(
                signature_version="s3v4",
                connect_timeout=connect_timeout_seconds,
                read_timeout=read_timeout_seconds,
                retries={"max_attempts": 1, "mode": "standard"},
                s3={"addressing_style": "path"},
            ),
        }
        self._client = boto3.client(endpoint_url=internal_endpoint_url, **common)
        self._signer = boto3.client(endpoint_url=signing_endpoint_url, **common)
        self._capabilities = StorageCapabilities(True, True, True, True)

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
        if size_bytes <= 0:
            raise ValueError("upload size must be positive")
        if not 1 <= expires_in_seconds <= 900:
            raise ValueError("upload authorization lifetime must be between 1 and 900 seconds")
        checksum_base64 = base64.b64encode(bytes.fromhex(checksum_sha256.hex_value)).decode("ascii")
        params = {
            "Bucket": self._bucket,
            "Key": key.value,
            "ChecksumSHA256": checksum_base64,
            "Metadata": {
                "expected-sha256": checksum_sha256.hex_value,
                "expected-size": str(size_bytes),
            },
        }
        try:
            url = await asyncio.to_thread(
                self._signer.generate_presigned_url,
                "put_object",
                Params=params,
                ExpiresIn=expires_in_seconds,
                HttpMethod="PUT",
            )
        except (BotoCoreError, ClientError) as error:
            raise StorageUnavailable("could not issue upload authorization") from error
        return UploadAuthorization(
            method="PUT",
            url=url,
            required_headers={
                "x-amz-checksum-sha256": checksum_base64,
                "x-amz-meta-expected-sha256": checksum_sha256.hex_value,
                "x-amz-meta-expected-size": str(size_bytes),
            },
            expires_at=datetime.now(UTC) + timedelta(seconds=expires_in_seconds),
            pending_object=PendingObject(self.location_id, key),
        )

    async def inspect_uploaded(
        self,
        pending: PendingObject,
        *,
        expected_checksum: Sha256Digest,
        expected_size: int,
    ) -> StoredObject:
        self._ensure_binding(pending.location_id)
        try:
            head = await asyncio.to_thread(
                self._client.head_object, Bucket=self._bucket, Key=pending.key.value
            )
        except ClientError as error:
            self._raise_client_error(error, "inspect")
        except BotoCoreError as error:
            raise StorageUnavailable("storage inspect failed") from error
        version_id = head.get("VersionId")
        size = head.get("ContentLength")
        if not isinstance(version_id, str) or not version_id:
            raise StorageIntegrityError("provider did not return an immutable object version")
        if not isinstance(size, int) or size != expected_size:
            raise StorageIntegrityError("stored object size does not match expectation")
        metadata = head.get("Metadata")
        if (
            not isinstance(metadata, dict)
            or metadata.get("expected-sha256") != expected_checksum.hex_value
            or metadata.get("expected-size") != str(expected_size)
        ):
            raise StorageIntegrityError(
                "stored object metadata does not match upload authorization"
            )
        identity = ObjectIdentity(self.location_id, pending.key, version_id)
        calculated = hashlib.sha256()
        read_size = 0
        async for chunk in self.open_bounded_read(identity, max_bytes=expected_size):
            calculated.update(chunk)
            read_size += len(chunk)
        if read_size != expected_size or calculated.hexdigest() != expected_checksum.hex_value:
            raise StorageIntegrityError("stored object content failed SHA-256 verification")
        return StoredObject(identity, size, expected_checksum)

    async def open_bounded_read(
        self, identity: ObjectIdentity, *, max_bytes: int
    ) -> AsyncIterator[bytes]:
        self._ensure_binding(identity.location_id)
        if max_bytes <= 0:
            raise ValueError("read bound must be positive")
        try:
            response = await asyncio.to_thread(
                self._client.get_object,
                Bucket=self._bucket,
                Key=identity.key.value,
                VersionId=identity.version_id,
                Range=f"bytes=0-{max_bytes}",
            )
        except ClientError as error:
            self._raise_client_error(error, "read")
        except BotoCoreError as error:
            raise StorageUnavailable("storage read failed") from error
        body = response["Body"]
        total = 0
        try:
            while True:
                chunk = await asyncio.to_thread(body.read, min(_CHUNK_SIZE, max_bytes + 1 - total))
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise StorageIntegrityError("stored object exceeds bounded read limit")
                yield chunk
        finally:
            await asyncio.to_thread(body.close)

    async def is_ready(self) -> bool:
        try:
            await asyncio.to_thread(self._client.head_bucket, Bucket=self._bucket)
            versioning = await asyncio.to_thread(
                self._client.get_bucket_versioning, Bucket=self._bucket
            )
            return bool(versioning.get("Status") == "Enabled")
        except (BotoCoreError, ClientError):
            return False

    def _ensure_binding(self, location_id: StorageLocationId) -> None:
        if location_id != self.location_id:
            raise StorageIntegrityError("object belongs to a different storage location")

    @staticmethod
    def _raise_client_error(error: ClientError, operation: str) -> None:
        status = error.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
        code = error.response.get("Error", {}).get("Code")
        if status == 404 or code in {"NoSuchKey", "NoSuchVersion", "NotFound"}:
            raise StorageNotFound(f"storage {operation} target was not found") from error
        if code == "InvalidArgument":
            raise StorageInvalidIdentity(f"storage {operation} identity was invalid") from error
        raise StorageUnavailable(f"storage {operation} failed") from error
