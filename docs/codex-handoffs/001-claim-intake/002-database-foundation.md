# 002 — Database foundation

- Phase: 001 Claim Intake
- Status: Implemented; local code gates and hosted PostgreSQL CI passed, local Docker runtime and
  learner verification outstanding
- Owner approval: 2026-12-09, agreed hybrid ORM, UUIDv7 plus claim reference, database constraints, restricted deletion, migrations and application-owned transactions in ChatGPT.
- Dependencies: handoff 001 implemented; local/CI tests passed, Docker and learner verification outstanding. ADR 001 and ADR 002; AGENTS.md and project context.
- Competencies: C01.03, C01.04, C01.05, C01.06, C02.05, C02.06, C09.07, C10.04, C10.05, C10.06, C13.01, C13.05, C14.02, C14.04, C15.08. Evidence only; do not claim full mastery or authorization implementation.
- Revision: initial

## Discussion context
Establish persistence for claims and versioned document metadata before storage or upload API integration. Use a modular monolith with clear boundaries, provider agnosticism and durable evidence. Owner prefers concise explanations of boilerplate, deeper discussion of meaningful engineering decisions and practical verification. Foundation 001 learner exercise and Docker checks remain open and should be addressed naturally here; no false completion.

## Concepts and decisions
Read ADR 002. SQLAlchemy async ORM for routine operations and parameterized Core/SQL where justified; one engine/pool per process, session per operation, application-owned transaction, repositories never commit. Explain connection checkout, flush versus commit, rollback, database constraints versus domain rules, indexes, migration lifecycle and concurrent version/reference allocation. Use UUIDv7 with maintained Python 3.11-compatible package; separate human-readable claim reference with concurrency-safe uniqueness. Do not treat IDs as credentials.

## Implementation requirements
1. Inspect existing foundation and preserve public health contracts and architecture DSLs. Extend existing package and layer boundaries; avoid generic repository frameworks or speculative business logic. Define minimal typed persistence ports and implementations for actual operations, separate ORM persistence models from domain contracts where helpful. Keep SQLAlchemy out of core domain.
2. Add pinned compatible PostgreSQL driver, SQLAlchemy, Alembic, UUIDv7 implementation; update uv lock and quality gates. Select supported PostgreSQL image/version, pin appropriately, justify versions and avoid unreviewed upgrades. Extend validated settings with database DSN, bounded connect/query/pool timeouts and pool size/overflow. Redact secrets in logs/errors; use development-only credentials via ignored environment configuration, no production secrets.
3. Extend Compose with PostgreSQL, persistent named volume and DB health check, no unrestricted published database port; use separate migration role and least-privileged runtime role where practical, document grants/bootstrap and remaining gaps. Do not run migrations in every API process. Document explicit migration and startup sequence; do not delete existing volumes or install system software without owner consent.
4. Implement schema for claims (UUID PK, mandatory customer identity, tenant scope as needed, unique human-readable reference, explicit minimal intake state and UTC timestamps), documents (UUID PK, claim FK, document type, nullable current version pointer, timestamps), document_versions (UUID PK, parent FK, positive version number, unique parent/version, upload status, planned storage key, actual storage object version/checksum/size when verified, timestamps). Choose exact status vocabulary consistent with ADR 001; distinguish draft/pending uploads from verified content. Document physical schema, constraints and indexes. Enforce same-parent current version with a composite FK or equivalent DB-enforced invariant; handle cyclic FK migration safely. Positive size when known; required verified metadata conditional on state. No fabricated checksums or object version values. No actual storage integration.
5. Preserve immutable content metadata once verified; allow controlled lifecycle transitions. Document enforcement mechanism and test that ordinary repository operations cannot overwrite verified historical content. Restrict ordinary deletion with FK restrictive behavior and no destructive CRUD/cascade; distinguish repository policy from actual database privilege enforcement. Use safe atomic or constraint-backed concurrency strategy for version allocation and unique claim references. Do not use unprotected MAX+1.
6. Use async engine and sessionmaker with lifespan resource disposal, independent sessions for each operation/concurrent task, explicit transaction boundaries and rollback. Implement minimal use case or test harness for creation of claim + document + initial version atomically; no HTTP claim endpoints. Do not hold a DB transaction across external calls. Parameterize inputs; scope repository reads/writes by owner/tenant where applicable, no claim of end-to-end auth.
7. Alembic initial revision with reviewed upgrade/downgrade for disposable test DB; no runtime create_all. Test migration from empty DB and check model/schema agreement. Document that destructive downgrades are not production recovery.
8. DB-aware readiness: preserve liveness independent of DB; ready only after startup and bounded successful DB connectivity and required schema compatibility check (document mechanism). Temporary failures return 503 without leaking details, recover on restored dependency without infinite startup blocking; invalid settings fail fast. Close engine on shutdown. Keep health checks bounded and avoid pool exhaustion amplification. Preserve existing request ID/structured logs and health JSON.
9. Add real PostgreSQL integration tests and CI service/container setup; distinguish unit tests from integration tests and ensure CI cannot silently skip required DB gate. No SQLite substitute for PostgreSQL-specific semantics. Synthetic fixtures only, isolated test database; document safe cleanup.
10. Verify existing foundation container requirements if Docker available: compose config/build/up, host health probes, non-root UID, shutdown; preserve unverified status if not available. Hosted CI PostgreSQL service may provide DB evidence but does not itself establish local Compose runtime verification.

## Out of scope
No object storage SDK/presigned URLs, claim HTTP API, upload completion, idempotency tables, job queues, notification outbox, OCR, LLM, admin UI, actual authentication, cloud provisioning or handoff 003. No real medical/customer records. Do not rewrite existing DSLs; update relevant architectural view only if explicitly needed/approved and validate it; report deferrals.

## Security, privacy, reliability and observability
Fail closed on invalid config and unavailable database. No raw DSNs, query parameters or medical payloads in operational logs. Use synthetic IDs, local-only infrastructure, bounded pool and timeouts, restrictive data integrity, no auto-delete historical evidence. Document permissions/retention limitations, failure behavior, migration role and operational recovery.

## Acceptance tests
- Locked sync, Ruff lint/format, mypy, all existing tests plus new tests pass; report actual commands/counts. CI must exercise PostgreSQL integration tests.
- Apply Alembic head to fresh disposable PostgreSQL, inspect constraints/indexes and revision, verify downgrade/upgrade on disposable DB, verify no unexpected schema drift.
- Create claim/document/version atomically; deliberately fail final insert and demonstrate all changes roll back. Show separate concurrent sessions do not share transaction state.
- Reject duplicate claim reference, invalid FK, duplicate version number, nonpositive known size, mismatched current-version parent, invalid status and missing verified metadata. Test verified metadata cannot be overwritten through normal write interface, and restricted deletion preserves referenced history.
- Concurrent allocations produce unique references/versions or explicit safe conflict/retry; no silent overwrite or partial commits.
- Verify UUIDv7 version/uniqueness and readable reference format; no authorization claims.
- Real DB ready 200, unavailable 503, live 200 while DB unavailable, ready recovers on restoration; invalid settings fail fast, no secret leakage, bounded timeout. Test schema readiness negative case.
- Docker verification as above; report exact blockers and unrun commands. No production-readiness claim. Review diff for secrets/unrelated scope, commit and push to authorized main branch without force.

## Learner verification
Keep walkthrough concise: trace one atomic create and failed rollback, explain session/pool and DB constraint enforcement. Ask owner to independently predict and demonstrate rollback/duplicate-version failure and inspect actual rows; also demonstrate 200 live versus 503 ready during controlled DB outage if environment supports it. Do not delete real data. Incorporate outstanding 001 readiness exercise here; record actual owner demonstration separately. Do not advance competency status based solely on generated code or discussion.

## Codex report (fill after execution)
Record changed files, version choices, schema diagram/constraints, transaction paths, actual commands/results, CI link, Docker evidence/blockers, remaining limitations, commit/push status, and concise learner exercise. Update INDEX, PROGRESS and implementation evidence in COMPETENCY_MAP without changing learner status absent owner demonstration. Stop after 002.

### Implementation report — 2026-12-09

- Code: domain claim contracts; typed application ports/use case; async engine/session lifecycle;
  PostgreSQL ORM adapter; reviewed Alembic revision; DB-aware readiness; Compose roles/migration/API
  sequence; PostgreSQL CI service; unit and integration tests. Architecture DSL files are unchanged.
- Versions: PostgreSQL 17.7 bookworm pinned by digest; SQLAlchemy 2.0.45; asyncpg 0.31.0;
  Alembic 1.17.2; psycopg 3.3.2; uuid6 2025.0.1. Exact transitives are in `uv.lock`.
- Transactions: `CreateInitialIntake` owns one session transaction across claim, document, and first
  version. Repositories flush and never commit. Exceptions roll back all rows. Concurrent tasks use
  independent sessions. Reference sequence and atomic document counter tolerate gaps but not
  duplicates; no external call occurs in the transaction.
- Integrity: restrictive foreign keys, constrained states/types, positive sizes/numbers, conditional
  verified metadata, unique reference and parent/version, composite same-parent current-version FK,
  and trigger-enforced verified metadata immutability. Runtime role has no delete or DDL privilege.
- Local results: locked sync passed; Ruff lint passed; format check passed (40 files); strict mypy
  passed (25 files); 10 foundation/config HTTP unit tests passed in 0.08 seconds; offline Alembic SQL
  generation and Compose config passed.
- Hosted result: commits `4691cdc` (implementation) and `cdc1bea` (explicit acceptance coverage) are
  pushed to `origin/main`. GitHub Actions [run `48246785595`](https://github.com/AHMEDzayn-ux/Insurance-agent/actions/runs/48246785595)
  passed dependency sync, Ruff, format,
  mypy, PostgreSQL 17.7 service startup, Alembic upgrade/check/downgrade/upgrade, and all 19 tests.
  PostgreSQL tests cover atomic success/rollback, transaction isolation, constraints/index catalog,
  UUIDv7/reference uniqueness, concurrent allocation, immutable verified history, restrictive
  deletion, revision mismatch/recovery, unavailable dependency and fail-closed HTTP readiness.
- Local runtime blocker: Docker CLI 29.10.1/Compose 5.8.1 are installed, but no Docker engine or
  Docker Desktop installation exists. Build/up/non-root/outage checks were not run. An unrelated
  credential-protected PostgreSQL 18 Windows service was left untouched.
- Recovery/limitations: readiness fails closed on connectivity or revision mismatch and can recover
  on a later probe. Disposable migration downgrade is not production recovery. Backup/restore,
  retention/legal hold, RLS/authentication, TLS/cloud IAM, secret rotation, object storage and claim
  APIs remain outside this handoff. This is not production readiness.
- Learner exercise: predict and inspect failed-transaction rows/sequence gap; race version allocation;
  demonstrate live 200 versus ready 503 and recovery against disposable PostgreSQL. Learner status
  remains unverified until owner evidence is recorded.
