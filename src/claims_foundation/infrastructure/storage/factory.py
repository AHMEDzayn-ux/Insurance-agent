"""Validated configuration-to-adapter composition."""

from claims_foundation.application.storage import StoragePort, StorageRegistry
from claims_foundation.domain.storage import StorageLocationId
from claims_foundation.infrastructure.config import Settings
from claims_foundation.infrastructure.storage.s3 import S3StorageAdapter


def build_storage_registry(settings: Settings) -> StorageRegistry:
    adapters: list[StoragePort] = []
    for location in settings.storage_locations:
        if location.provider != "s3":
            raise ValueError("unsupported storage provider")
        adapters.append(
            S3StorageAdapter(
                location_id=StorageLocationId(location.location_id),
                bucket=location.bucket,
                internal_endpoint_url=str(location.internal_endpoint_url).rstrip("/"),
                signing_endpoint_url=str(location.signing_endpoint_url).rstrip("/"),
                region=location.region,
                access_key=location.access_key.get_secret_value(),
                secret_key=location.secret_key.get_secret_value(),
                connect_timeout_seconds=settings.storage_connect_timeout_seconds,
                read_timeout_seconds=settings.storage_read_timeout_seconds,
            )
        )
    return StorageRegistry(adapters, StorageLocationId(settings.storage_default_location_id))
