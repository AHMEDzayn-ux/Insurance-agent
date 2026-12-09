# ADR 002 — Database foundation
Date: 2026-12-09
Status: Accepted direction; detailed reversible implementation choices documented by Codex.

- PostgreSQL, async SQLAlchemy 2.x ORM for routine operations; Core or parameterized SQL for specialized queries. Application/domain own rules; infrastructure implements persistence interfaces. Modules must not bypass each other's business invariants.
- Per-process engine/pool and session factory, independent AsyncSession per request/job or concurrent task. Application use case owns transaction boundary; repositories flush as needed but never independently commit. No external network calls inside long DB transactions.
- UUIDv7 internal entity identifiers, generated using a maintained compatible implementation on pinned Python 3.11; no hand-rolled UUID algorithm. Separate unique human-readable claim reference, generated safely under concurrency; neither ID is authorization.
- Claims -> logical documents -> immutable document versions. Database enforces relationships, uniqueness, valid status values, positive known file sizes, and same-document current version reference. Current version may be null until applicable; pending upload metadata must not be represented as verified content. Preserve version history and provenance.
- Restricted ordinary deletion; no cascading deletion of claim evidence. Retention/deletion/legal hold workflows remain future work. No indefinite retention assumption.
- Version-controlled reviewed Alembic migrations, applied as controlled operation, not by every API instance at startup. No create_all in production startup. Test upgrade and controlled downgrade on disposable DB only.
- Database connectivity belongs in readiness, not liveness. Temporary outage: bounded recovery, 503 readiness; invalid configuration fails fast. No successful claim acceptance while durable storage unavailable.
- Initial modular monolith and independent worker processes remain direction. Direct module interfaces for transactional internal operations; durable events when independent consumers or cross-system boundaries justify them. Provider activation requires representative evaluation, not merely contract tests.
- Exact PostgreSQL/driver/UUID library versions, pool limits, schema naming and reference format are reversible choices to justify in implementation report. Auth/tenant isolation enforcement, upload finalization, job queue, storage and AI are later handoffs. No real data or paid services.
