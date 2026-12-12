"""Framework-independent claim intake contracts."""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class ClaimState(StrEnum):
    DRAFT = "draft"
    INTAKE_PENDING = "intake_pending"


class DocumentType(StrEnum):
    CLAIM_FORM = "claim_form"
    MEDICAL_EVIDENCE = "medical_evidence"
    IDENTITY_EVIDENCE = "identity_evidence"
    OTHER = "other"


class UploadStatus(StrEnum):
    PENDING_UPLOAD = "pending_upload"
    UPLOADED_UNVERIFIED = "uploaded_unverified"
    VERIFIED = "verified"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class ClaimDraft:
    tenant_id: UUID
    customer_id: str


@dataclass(frozen=True, slots=True)
class InitialDocument:
    document_type: DocumentType
    planned_storage_key: str
    storage_location_id: str


@dataclass(frozen=True, slots=True)
class IntakeIdentifiers:
    claim_id: UUID
    claim_reference: str
    document_id: UUID
    document_version_id: UUID
    version_number: int
