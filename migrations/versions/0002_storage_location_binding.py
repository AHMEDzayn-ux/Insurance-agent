"""Bind every document version to a stable storage location identity."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_storage_location_binding"
down_revision: str | None = "0001_database_foundation"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "document_versions",
        sa.Column(
            "storage_location_id",
            sa.String(length=63),
            nullable=True,
            comment="Stable configuration identity; never an endpoint or credential",
        ),
    )
    # Existing rows cannot be safely assigned to the new default. The sentinel is deliberately
    # absent from runtime configuration, so attempts to resolve historical data fail closed.
    op.execute(
        "UPDATE document_versions SET storage_location_id = 'legacy-unbound' "
        "WHERE storage_location_id IS NULL"
    )
    op.alter_column("document_versions", "storage_location_id", nullable=False)
    op.create_check_constraint(
        "ck_document_versions_storage_location",
        "document_versions",
        "storage_location_id ~ '^[a-z][a-z0-9-]{2,62}$'",
    )
    op.execute(
        """
        CREATE OR REPLACE FUNCTION protect_verified_document_version() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            IF OLD.upload_status = 'verified' AND (
                NEW.upload_status IS DISTINCT FROM OLD.upload_status OR
                NEW.planned_storage_key IS DISTINCT FROM OLD.planned_storage_key OR
                NEW.storage_location_id IS DISTINCT FROM OLD.storage_location_id OR
                NEW.storage_object_version IS DISTINCT FROM OLD.storage_object_version OR
                NEW.checksum_sha256 IS DISTINCT FROM OLD.checksum_sha256 OR
                NEW.size_bytes IS DISTINCT FROM OLD.size_bytes OR
                NEW.document_id IS DISTINCT FROM OLD.document_id OR
                NEW.version_number IS DISTINCT FROM OLD.version_number
            ) THEN RAISE EXCEPTION 'verified document content metadata is immutable';
            END IF;
            IF NEW.upload_status IS DISTINCT FROM OLD.upload_status AND NOT (
                (OLD.upload_status = 'pending_upload'
                    AND NEW.upload_status IN ('uploaded_unverified', 'failed')) OR
                (OLD.upload_status = 'uploaded_unverified'
                    AND NEW.upload_status IN ('verified', 'failed')) OR
                (OLD.upload_status = 'failed' AND NEW.upload_status = 'pending_upload')
            ) THEN RAISE EXCEPTION 'invalid document upload status transition';
            END IF;
            RETURN NEW;
        END $$
        """
    )


def downgrade() -> None:
    op.drop_constraint("ck_document_versions_storage_location", "document_versions", type_="check")
    op.drop_column("document_versions", "storage_location_id")
    op.execute(
        """
        CREATE OR REPLACE FUNCTION protect_verified_document_version() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            IF OLD.upload_status = 'verified' AND (
                NEW.upload_status IS DISTINCT FROM OLD.upload_status OR
                NEW.planned_storage_key IS DISTINCT FROM OLD.planned_storage_key OR
                NEW.storage_object_version IS DISTINCT FROM OLD.storage_object_version OR
                NEW.checksum_sha256 IS DISTINCT FROM OLD.checksum_sha256 OR
                NEW.size_bytes IS DISTINCT FROM OLD.size_bytes OR
                NEW.document_id IS DISTINCT FROM OLD.document_id OR
                NEW.version_number IS DISTINCT FROM OLD.version_number
            ) THEN RAISE EXCEPTION 'verified document content metadata is immutable';
            END IF;
            IF NEW.upload_status IS DISTINCT FROM OLD.upload_status AND NOT (
                (OLD.upload_status = 'pending_upload'
                    AND NEW.upload_status IN ('uploaded_unverified', 'failed')) OR
                (OLD.upload_status = 'uploaded_unverified'
                    AND NEW.upload_status IN ('verified', 'failed')) OR
                (OLD.upload_status = 'failed' AND NEW.upload_status = 'pending_upload')
            ) THEN RAISE EXCEPTION 'invalid document upload status transition';
            END IF;
            RETURN NEW;
        END $$
        """
    )
