"""Create claims and immutable document-version foundation."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_database_foundation"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE SEQUENCE claim_reference_seq AS BIGINT START WITH 1")
    op.create_table(
        "claims",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("customer_id", sa.String(128), nullable=False),
        sa.Column("reference", sa.String(32), nullable=False),
        sa.Column("state", sa.String(32), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("state IN ('draft', 'intake_pending')", name="ck_claims_state"),
        sa.UniqueConstraint("reference", name="uq_claims_reference"),
    )
    op.create_index("ix_claims_tenant_customer", "claims", ["tenant_id", "customer_id"])
    op.create_table(
        "documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("claim_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("document_type", sa.String(32), nullable=False),
        sa.Column("current_version_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("next_version_number", sa.Integer(), server_default="1", nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "document_type IN ('claim_form', 'medical_evidence', 'identity_evidence', 'other')",
            name="ck_documents_type",
        ),
        sa.CheckConstraint("next_version_number > 0", name="ck_documents_next_version_positive"),
        sa.ForeignKeyConstraint(["claim_id"], ["claims.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("id", "current_version_id", name="uq_documents_id_current_version"),
    )
    op.create_index("ix_documents_claim_id", "documents", ["claim_id"])
    op.create_table(
        "document_versions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("upload_status", sa.String(32), nullable=False),
        sa.Column("planned_storage_key", sa.Text(), nullable=False),
        sa.Column("storage_object_version", sa.Text(), nullable=True),
        sa.Column("checksum_sha256", sa.String(64), nullable=True),
        sa.Column("size_bytes", sa.BigInteger(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("version_number > 0", name="ck_document_versions_number_positive"),
        sa.CheckConstraint(
            "size_bytes IS NULL OR size_bytes > 0", name="ck_document_versions_size"
        ),
        sa.CheckConstraint(
            "upload_status IN ('pending_upload', 'uploaded_unverified', 'verified', 'failed')",
            name="ck_document_versions_status",
        ),
        sa.CheckConstraint(
            "(upload_status = 'verified' AND storage_object_version IS NOT NULL "
            "AND checksum_sha256 IS NOT NULL AND size_bytes IS NOT NULL) OR "
            "(upload_status <> 'verified' AND storage_object_version IS NULL "
            "AND checksum_sha256 IS NULL AND size_bytes IS NULL)",
            name="ck_document_versions_verified_metadata",
        ),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("document_id", "version_number", name="uq_document_versions_number"),
        sa.UniqueConstraint("document_id", "id", name="uq_document_versions_parent_id"),
    )
    op.create_index("ix_document_versions_document_id", "document_versions", ["document_id"])
    op.create_foreign_key(
        "fk_documents_current_version_same_parent",
        "documents",
        "document_versions",
        ["id", "current_version_id"],
        ["document_id", "id"],
        ondelete="RESTRICT",
        deferrable=True,
        initially="DEFERRED",
    )
    op.execute(
        """
        CREATE FUNCTION protect_verified_document_version() RETURNS trigger LANGUAGE plpgsql AS $$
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
    op.execute(
        """
        CREATE TRIGGER trg_protect_verified_document_version
        BEFORE UPDATE ON document_versions FOR EACH ROW
        EXECUTE FUNCTION protect_verified_document_version()
        """
    )
    op.execute(
        """DO $$ BEGIN IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'claims_runtime') THEN
        GRANT USAGE ON SCHEMA public TO claims_runtime;
        GRANT SELECT, INSERT, UPDATE ON claims, documents, document_versions TO claims_runtime;
        GRANT USAGE, SELECT ON SEQUENCE claim_reference_seq TO claims_runtime;
        END IF; END $$"""
    )


def downgrade() -> None:
    op.execute(
        """DO $$ BEGIN IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'claims_runtime') THEN
        REVOKE ALL ON SEQUENCE claim_reference_seq FROM claims_runtime;
        REVOKE ALL ON claims, documents, document_versions FROM claims_runtime;
        END IF; END $$"""
    )
    op.drop_constraint("fk_documents_current_version_same_parent", "documents", type_="foreignkey")
    op.execute("DROP TRIGGER trg_protect_verified_document_version ON document_versions")
    op.execute("DROP FUNCTION protect_verified_document_version()")
    op.drop_table("document_versions")
    op.drop_table("documents")
    op.drop_table("claims")
    op.execute("DROP SEQUENCE claim_reference_seq")
