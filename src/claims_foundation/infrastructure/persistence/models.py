"""SQLAlchemy persistence models; domain contracts do not import these types."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class ClaimModel(Base):
    __tablename__ = "claims"
    __table_args__ = (
        CheckConstraint("state IN ('draft', 'intake_pending')", name="ck_claims_state"),
        Index("ix_claims_tenant_customer", "tenant_id", "customer_id"),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    customer_id: Mapped[str] = mapped_column(String(128), nullable=False)
    reference: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    state: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class DocumentModel(Base):
    __tablename__ = "documents"
    __table_args__ = (
        CheckConstraint(
            "document_type IN ('claim_form', 'medical_evidence', 'identity_evidence', 'other')",
            name="ck_documents_type",
        ),
        CheckConstraint("next_version_number > 0", name="ck_documents_next_version_positive"),
        UniqueConstraint("id", "current_version_id", name="uq_documents_id_current_version"),
        ForeignKeyConstraint(
            ["id", "current_version_id"],
            ["document_versions.document_id", "document_versions.id"],
            name="fk_documents_current_version_same_parent",
            ondelete="RESTRICT",
            deferrable=True,
            initially="DEFERRED",
            use_alter=True,
        ),
        Index("ix_documents_claim_id", "claim_id"),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    claim_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("claims.id", ondelete="RESTRICT"), nullable=False
    )
    document_type: Mapped[str] = mapped_column(String(32), nullable=False)
    current_version_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    next_version_number: Mapped[int] = mapped_column(nullable=False, server_default="1")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )
    versions: Mapped[list["DocumentVersionModel"]] = relationship(
        back_populates="document", foreign_keys="DocumentVersionModel.document_id"
    )


class DocumentVersionModel(Base):
    __tablename__ = "document_versions"
    __table_args__ = (
        CheckConstraint("version_number > 0", name="ck_document_versions_number_positive"),
        CheckConstraint("size_bytes IS NULL OR size_bytes > 0", name="ck_document_versions_size"),
        CheckConstraint(
            "storage_location_id ~ '^[a-z][a-z0-9-]{2,62}$'",
            name="ck_document_versions_storage_location",
        ),
        CheckConstraint(
            "upload_status IN ('pending_upload', 'uploaded_unverified', 'verified', 'failed')",
            name="ck_document_versions_status",
        ),
        CheckConstraint(
            "(upload_status = 'verified' AND storage_object_version IS NOT NULL "
            "AND checksum_sha256 IS NOT NULL AND size_bytes IS NOT NULL) OR "
            "(upload_status <> 'verified' AND storage_object_version IS NULL "
            "AND checksum_sha256 IS NULL AND size_bytes IS NULL)",
            name="ck_document_versions_verified_metadata",
        ),
        UniqueConstraint("document_id", "version_number", name="uq_document_versions_number"),
        UniqueConstraint("document_id", "id", name="uq_document_versions_parent_id"),
        Index("ix_document_versions_document_id", "document_id"),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    document_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("documents.id", ondelete="RESTRICT"), nullable=False
    )
    version_number: Mapped[int] = mapped_column(nullable=False)
    upload_status: Mapped[str] = mapped_column(String(32), nullable=False)
    planned_storage_key: Mapped[str] = mapped_column(Text, nullable=False)
    storage_location_id: Mapped[str] = mapped_column(
        String(63),
        nullable=False,
        comment="Stable configuration identity; never an endpoint or credential",
    )
    storage_object_version: Mapped[str | None] = mapped_column(Text, nullable=True)
    checksum_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )
    document: Mapped[DocumentModel] = relationship(
        back_populates="versions", foreign_keys=[document_id]
    )
