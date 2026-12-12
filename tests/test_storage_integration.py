"""Acceptance tests against a real isolated RustFS S3 endpoint."""

from __future__ import annotations

import asyncio
import hashlib
import os
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit, urlunsplit

import boto3
import pytest
from botocore.client import Config
from botocore.exceptions import ClientError
from mypy_boto3_s3 import S3Client

from claims_foundation.domain.storage import (
    ObjectIdentity,
    ObjectKey,
    PendingObject,
    Sha256Digest,
    StorageIntegrityError,
    StorageInvalidIdentity,
    StorageLocationId,
    StorageNotFound,
)
from claims_foundation.infrastructure.storage.s3 import S3StorageAdapter

_ENDPOINT = os.getenv("CLAIMS_TEST_STORAGE_ENDPOINT")
_ACCESS_KEY = os.getenv("CLAIMS_TEST_STORAGE_ACCESS_KEY")
_SECRET_KEY = os.getenv("CLAIMS_TEST_STORAGE_SECRET_KEY")
if not all((_ENDPOINT, _ACCESS_KEY, _SECRET_KEY)):
    raise RuntimeError(
        "CLAIMS_TEST_STORAGE_ENDPOINT and least-privilege test credentials are required; "
        "real storage tests may not be skipped"
    )


def adapter(endpoint: str | None = None) -> S3StorageAdapter:
    return S3StorageAdapter(
        location_id=StorageLocationId("rustfs-ci-v1"),
        bucket="claims-quarantine",
        internal_endpoint_url=endpoint or str(_ENDPOINT),
        signing_endpoint_url=str(_ENDPOINT),
        region="us-east-1",
        access_key=str(_ACCESS_KEY),
        secret_key=str(_SECRET_KEY),
        connect_timeout_seconds=0.2,
        read_timeout_seconds=1.0,
    )


def s3_client() -> S3Client:
    return boto3.client(
        "s3",
        endpoint_url=_ENDPOINT,
        region_name="us-east-1",
        aws_access_key_id=_ACCESS_KEY,
        aws_secret_access_key=_SECRET_KEY,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )


def put(authorization_url: str, headers: dict[str, str], body: bytes) -> int:
    request = urllib.request.Request(authorization_url, data=body, headers=headers, method="PUT")
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            return int(response.status)
    except urllib.error.HTTPError as error:
        return error.code


def get_status(url: str) -> int:
    try:
        with urllib.request.urlopen(url, timeout=3) as response:
            return int(response.status)
    except urllib.error.HTTPError as error:
        return error.code


async def read_all(store: S3StorageAdapter, identity: ObjectIdentity, limit: int) -> bytes:
    chunks = [chunk async for chunk in store.open_bounded_read(identity, max_bytes=limit)]
    return b"".join(chunks)


def digest(content: bytes) -> Sha256Digest:
    return Sha256Digest(hashlib.sha256(content).hexdigest())


def unique_key(name: str) -> ObjectKey:
    return ObjectKey(f"quarantine/integration/{time.time_ns()}/{name}")


def test_private_scope_signature_checksum_versions_and_replay() -> None:
    async def scenario() -> None:
        store = adapter()
        content = b"synthetic claim evidence v1"
        key = unique_key("evidence.pdf")
        authorization = await store.issue_upload_authorization(
            key=key,
            checksum_sha256=digest(content),
            size_bytes=len(content),
            expires_in_seconds=60,
        )

        assert get_status(f"{_ENDPOINT}/claims-quarantine/{key.value}") in {401, 403}
        assert get_status(authorization.url) in {400, 403, 405}
        missing_checksum_headers = dict(authorization.required_headers)
        missing_checksum_headers.pop("x-amz-checksum-sha256")
        assert put(authorization.url, missing_checksum_headers, content) == 403
        changed_checksum_headers = dict(authorization.required_headers)
        changed_checksum_headers["x-amz-checksum-sha256"] = "AAAA"
        assert put(authorization.url, changed_checksum_headers, content) in {400, 403}
        assert put(authorization.url, dict(authorization.required_headers), content) == 200
        first = await store.inspect_uploaded(
            authorization.pending_object,
            expected_checksum=digest(content),
            expected_size=len(content),
        )

        parts = urlsplit(authorization.url)
        changed_path = urlunsplit(
            (parts.scheme, parts.netloc, parts.path + "-changed", parts.query, parts.fragment)
        )
        assert put(changed_path, dict(authorization.required_headers), content) == 403
        assert put(authorization.url + "x", dict(authorization.required_headers), content) in {
            400,
            403,
        }

        # A replay may create another version, but the accepted exact version remains immutable.
        assert put(authorization.url, dict(authorization.required_headers), content) == 200
        assert await read_all(store, first.identity, len(content)) == content

        replacement = b"synthetic claim evidence v2"
        second_authorization = await store.issue_upload_authorization(
            key=key,
            checksum_sha256=digest(replacement),
            size_bytes=len(replacement),
            expires_in_seconds=60,
        )
        assert (
            put(
                second_authorization.url,
                dict(second_authorization.required_headers),
                replacement,
            )
            == 200
        )
        second = await store.inspect_uploaded(
            second_authorization.pending_object,
            expected_checksum=digest(replacement),
            expected_size=len(replacement),
        )
        assert second.identity.version_id != first.identity.version_id
        assert await read_all(store, first.identity, len(content)) == content
        assert await read_all(store, second.identity, len(replacement)) == replacement

    asyncio.run(scenario())


def test_expiry_host_binding_size_semantics_and_integrity_failures() -> None:
    async def scenario() -> None:
        store = adapter()
        content = b"two bytes are larger than declared"
        key = unique_key("size.bin")
        authorization = await store.issue_upload_authorization(
            key=key,
            checksum_sha256=digest(content),
            size_bytes=1,
            expires_in_seconds=60,
        )
        # Signed PUT authenticates checksum/metadata but does not itself enforce declared byte size.
        assert put(authorization.url, dict(authorization.required_headers), content) == 200
        with pytest.raises(StorageIntegrityError, match="size"):
            await store.inspect_uploaded(
                authorization.pending_object,
                expected_checksum=digest(content),
                expected_size=1,
            )

        short = b"expires"
        expiring = await store.issue_upload_authorization(
            key=unique_key("expired.bin"),
            checksum_sha256=digest(short),
            size_bytes=len(short),
            expires_in_seconds=1,
        )
        await asyncio.sleep(2)
        assert put(expiring.url, dict(expiring.required_headers), short) == 403

        host_bound = await store.issue_upload_authorization(
            key=unique_key("host.bin"),
            checksum_sha256=digest(short),
            size_bytes=len(short),
            expires_in_seconds=60,
        )
        host_parts = urlsplit(host_bound.url)
        alternate_host = "localhost" if host_parts.hostname == "127.0.0.1" else "127.0.0.1"
        netloc = f"{alternate_host}:{host_parts.port}"
        host_changed = urlunsplit(
            (host_parts.scheme, netloc, host_parts.path, host_parts.query, host_parts.fragment)
        )
        assert put(host_changed, dict(host_bound.required_headers), short) == 403

        with pytest.raises(StorageNotFound):
            await store.inspect_uploaded(
                PendingObject(store.location_id, unique_key("missing.bin")),
                expected_checksum=digest(b"missing"),
                expected_size=7,
            )
        with pytest.raises(StorageInvalidIdentity):
            await read_all(
                store,
                ObjectIdentity(store.location_id, key, "nonexistent-version"),
                len(content),
            )
        with pytest.raises(StorageIntegrityError, match="different storage location"):
            await store.inspect_uploaded(
                PendingObject(StorageLocationId("wrong-local-v1"), key),
                expected_checksum=digest(content),
                expected_size=len(content),
            )
        wrong_digest = digest(b"x" * len(content))
        tampered_key = unique_key("tampered.bin")
        s3_client().put_object(
            Bucket="claims-quarantine",
            Key=tampered_key.value,
            Body=content,
            Metadata={
                "expected-sha256": wrong_digest.hex_value,
                "expected-size": str(len(content)),
            },
        )
        with pytest.raises(StorageIntegrityError, match="SHA-256"):
            await store.inspect_uploaded(
                PendingObject(store.location_id, tampered_key),
                expected_checksum=wrong_digest,
                expected_size=len(content),
            )
        bounded_authorization = await store.issue_upload_authorization(
            key=unique_key("bounded.bin"),
            checksum_sha256=digest(content),
            size_bytes=len(content),
            expires_in_seconds=60,
        )
        assert (
            put(
                bounded_authorization.url,
                dict(bounded_authorization.required_headers),
                content,
            )
            == 200
        )
        accepted = await store.inspect_uploaded(
            bounded_authorization.pending_object,
            expected_checksum=digest(content),
            expected_size=len(content),
        )
        with pytest.raises(StorageIntegrityError, match="bounded read"):
            await read_all(store, accepted.identity, 2)

    asyncio.run(scenario())


def test_cors_is_narrow_and_application_identity_cannot_delete_or_administer() -> None:
    request = urllib.request.Request(
        f"{_ENDPOINT}/claims-quarantine/quarantine/browser-test",
        method="OPTIONS",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "PUT",
            "Access-Control-Request-Headers": "x-amz-checksum-sha256",
        },
    )
    with urllib.request.urlopen(request, timeout=3) as response:
        assert response.headers["Access-Control-Allow-Origin"] == "http://127.0.0.1:5173"
        assert "PUT" in response.headers["Access-Control-Allow-Methods"]

    client = s3_client()
    with pytest.raises(ClientError) as delete_error:
        client.delete_object(Bucket="claims-quarantine", Key="quarantine/denied")
    assert delete_error.value.response["ResponseMetadata"]["HTTPStatusCode"] == 403
    with pytest.raises(ClientError) as admin_error:
        client.create_bucket(Bucket="claims-unauthorized-bucket")
    assert admin_error.value.response["ResponseMetadata"]["HTTPStatusCode"] == 403


def test_real_readiness_outage_and_recovery_target() -> None:
    async def scenario() -> None:
        store = adapter()
        assert await store.is_ready() is True
        unavailable = adapter("http://127.0.0.1:1")
        assert await unavailable.is_ready() is False
        assert await store.is_ready() is True

    asyncio.run(scenario())
