# Handoff 002 engineering note — database foundation

## Architecture and versions

PostgreSQL `17.7-bookworm` is pinned by multi-platform image digest. Runtime packages are pinned in
`pyproject.toml` and `uv.lock`: SQLAlchemy 2.0.45, asyncpg 0.31.0, Alembic 1.17.2, psycopg 3.3.2
(migration CLI), and uuid6 2025.0.1 (Python 3.11-compatible UUIDv7). These dependencies provide the
approved async ORM, PostgreSQL protocol, reviewed schema evolution, and maintained UUID algorithm;
no storage or claim HTTP dependency was added.

The domain contracts in `domain/claims.py` do not import SQLAlchemy. `CreateInitialIntake` owns the
transaction boundary through a small port. `PostgresTransaction` opens one independent
`AsyncSession`, commits once after the use case succeeds, rolls back any exception, and always
closes the session. Repositories flush to obtain database failures and identifiers but never commit.
The process owns one bounded engine/pool and disposes it during application shutdown.

## Physical schema and integrity

```text
claims 1 ──< documents 1 ──< document_versions
                     └──── current_version_id ────┘
```

- `claims`: UUIDv7 primary key, tenant UUID, mandatory synthetic/external customer identifier,
  unique `CLM-YYYY-NNNNNNNN` reference, constrained state, UTC timestamps.
- `documents`: UUIDv7 key, restrictive claim foreign key, constrained type, positive atomic
  `next_version_number`, nullable current-version pointer, UTC timestamps.
- `document_versions`: UUIDv7 key, restrictive parent key, positive unique parent/version number,
  constrained upload state, planned key, and actual object version/checksum/positive size only when
  verified.
- A deferrable composite foreign key `(document.id, current_version_id)` to
  `(document_version.document_id, document_version.id)` proves the current version has the same
  parent while allowing the cyclic initial insert to flush safely.
- A PostgreSQL trigger rejects changes to content identity/metadata after verification. Restrictive
  foreign keys and the runtime role's lack of `DELETE` prevent ordinary destructive CRUD. Formal
  retention, legal hold, and privileged deletion remain future controls.

Claim references use a PostgreSQL sequence. Concurrent document versions update and return a
per-document counter in one row-level atomic statement. Both strategies may leave harmless gaps
after rollback but cannot allocate duplicates; there is no unprotected `MAX + 1`.

## Execution and recovery

For an initial intake, the use case checks out one pooled connection through its session, begins a
transaction, consumes a reference sequence value, stages the claim/document/version, flushes, sets
the same-parent current pointer, flushes again, and commits once. A failed final flush rolls back all
three rows; the reference sequence gap remains by PostgreSQL design. External storage calls are not
implemented and no transaction crosses an external boundary.

Readiness performs a bounded fresh connectivity query and requires exact Alembic revision
`0001_database_foundation`. Liveness never checks PostgreSQL. A database outage or wrong schema
returns minimal 503 readiness while liveness remains 200; later probes recover without a process
restart. The engine uses pre-ping, bounded checkout/connect/query timing, pool size 5 and overflow 5
by default. Failures do not expose a DSN.

Migrations are a separate Compose/operational step, not API startup behavior. The local bootstrap
creates a migration owner and a non-superuser runtime role. The runtime receives only schema,
sequence, and `SELECT/INSERT/UPDATE` grants. Compose binds PostgreSQL only to host loopback and uses
a named volume. Never use `alembic downgrade` as production recovery; the tested downgrade is only
for a disposable database. Restore/reconciliation, credential rotation, TLS/network policy, backup
objectives, row-level authorization, and production role provisioning remain outstanding.

## Commands and debugging

```powershell
$env:UV_CACHE_DIR = '.uv-cache'
uv sync --locked
docker compose config
docker compose up -d --build
$env:CLAIMS_TEST_DATABASE_URL = 'postgresql+asyncpg://postgres:...@127.0.0.1:5432/claims'
$env:CLAIMS_MIGRATION_DATABASE_URL = 'postgresql+psycopg://claims_migration:...@127.0.0.1:5432/claims'
uv run alembic current
uv run alembic check
uv run pytest
```

Use `docker compose logs db migrate api`, `docker compose ps`, and `uv run alembic current` to
separate database startup, migration, schema compatibility, and API failures. Do not print the DSN.

## Evidence and limitations

Local results on 2026-12-09:

- `uv sync --locked`: passed after approved package-index access.
- `uv run ruff check .`: passed.
- `uv run ruff format --check .`: passed, 40 files formatted.
- `uv run mypy src tests`: passed, 25 source files checked.
- Foundation/config HTTP unit tests: 10 passed locally in 0.08 seconds.
- `docker compose config`: passed.
- Local Docker build/up/non-root/outage tests: blocked because no Docker engine/Desktop is installed;
  CLI configuration alone is not runtime evidence.
- A local PostgreSQL 18 Windows service was discovered, but its credentials are not available and it
  was not modified.
- Hosted [CI run 48246785595](https://github.com/AHMEDzayn-ux/Insurance-agent/actions/runs/48246785595)
  passed: locked sync, Ruff, formatting, mypy, PostgreSQL service health,
  Alembic upgrade/schema-drift check/disposable downgrade/re-upgrade, and all 19 tests. The tests
  exercise UUIDv7/reference format, atomic create and rollback, independent-session visibility,
  concurrent reference/version allocation, named catalog constraints/indexes, integrity failures,
  verified immutability, restricted deletion, schema revision mismatch/recovery, unavailable DB,
  and live-200/ready-503 behavior without DSN leakage.

This is a local foundation, not production readiness or end-to-end authorization. There is no claim
API, storage verification, idempotency, outbox, retention workflow, backup/restore exercise, RLS,
TLS, cloud IAM, or automated claim decision.

## Learner exercise

Predict the row and sequence state after the third insert fails, then cause the synthetic rollback
test and inspect all three table counts. Next, race two version allocations and explain why the
numbers are unique. Finally, observe live 200 and ready 503 during a controlled disposable database
outage, restore the database, and show ready returning 200. Record owner evidence separately; this
implementation does not advance learner status.
