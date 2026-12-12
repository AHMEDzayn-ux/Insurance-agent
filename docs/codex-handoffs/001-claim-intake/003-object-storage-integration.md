# 003 — Object storage integration

- Phase: 001 Claim Intake, first vertical slice
- Status: Implemented; local code gates and hosted RustFS/PostgreSQL acceptance tests passed;
  local Docker runtime and learner verification outstanding
- Owner approval: 2026-12-12, agreed local/free storage and infrastructure agnosticism.
- Dependencies: handoffs 001/002 implemented; ADR 001, 002, 003; AGENTS.md and context. Docker runtime and learner checks outstanding.
- Competencies: C01.03, C01.04, C01.06, C02.06, C08.04, C10.04, C10.05, C10.06, C13.03, C13.05, C14.02, C15.08. Record evidence only.
- Revision: initial.

## Discussion and decisions
Build a portable private object-storage boundary for the existing database and future direct browser uploads. No paid cloud services, accounts or credit card. Prefer a maintained freely usable local S3-compatible server, with verified upstream license, version, signing, versioning, checksums and documented limitations. Do not blindly choose a distribution based on historical availability. Record alternatives, sources and selection. Avoid unnecessary abstractions; do not build a custom object-store server or pretend a filesystem has S3 semantics. If local engine unavailable, use real isolated provider in hosted CI if possible and report remaining local blocker. Do not install system software or alter unrelated existing services without approval.

## Implementation requirements
1. Inspect existing code/schema and architectural docs. Introduce an application-owned typed StoragePort and normalized value objects/errors for issuing scoped upload authorization, inspecting a stored object, opening bounded read stream for an exact immutable object identity, and health check. Cleanup only if clearly scoped to disposable/unverified uploads; no general evidence deletion API. No SDK-specific types above adapter boundary. Define capabilities explicitly; unsupported required capability fails closed.
2. Implement one real local S3-compatible adapter using a pinned compatible SDK, plus injectable test double for unit tests. Register/select adapter by validated configuration at composition root; no provider branching in business logic. Document how to add a second adapter. Prefer ordinary factories/DI, not dynamic untrusted code loading or a plugin framework.
3. Bind each location to stable provider/config identity and exact object key/version; switching default for new uploads must not reinterpret historical keys. Inspect existing document_versions schema; add minimal reviewed Alembic migration only if required for stable location identity; preserve existing data, fail closed on unknown historical binding. No automatic migration or credential persistence. Document config change/restart and future migration path.
4. Support private quarantine bucket/namespace, unique server-generated upload keys scoped to claim/document version or upload attempt; short-lived exact-operation upload authorization, verified size limits and checksum requirements where supported; otherwise document limitation and enforce post-upload checks before release. Use provider-validated checksum or independently streamed SHA-256; never equate ETag with SHA-256. Enforce bounded read, timeout, typed failures, exact immutable version access or verified equivalent. Replayed upload authorization must not alter previously verified evidence. Do not expose signing URLs, credentials or sensitive object identifiers in logs. Do not use public buckets. Clearly distinguish host-reachable signing URL from internal container endpoint; test signature host consistency and narrowly scoped local CORS for later browser integration.
5. Add isolated local Compose service/profile and persistent volume, pinned versions, least-privilege credentials/policy and explicit bootstrap for bucket/versioning/CORS. Local-only ports, safe environment examples, no committed secrets. No paid provisioning. Maintain existing DB behavior and avoid deleting existing volumes. Document startup commands for Windows and Linux.
6. Configure bounded storage readiness for workload requiring storage; preserve liveness independent of DB/storage. Document behavior on temporary outage, no false successful receipt, and recovery. Do not hold database transactions during object network I/O.
7. Add adapter contract tests, unit tests and real-provider integration tests, hosted CI where feasible, deterministic synthetic fixtures. Existing DB tests remain required. Record actual runtime evidence separately from configuration-only checks.
8. Document concise execution flow and implementation tradeoffs. Preserve DSL models and defer changes to relevant approved feature handoffs; do not start frontend/API or OCR in this task.

## Out of scope
Frontend, claim upload HTTP endpoints, auth implementation, storage events/callback/reconciliation orchestration, job queue, malware scanning engine, OCR, LLM, admin UI, cloud provisioning, actual provider migration. Never process untrusted customer files or release quarantine content for ordinary OCR in this task. Next task requires separate approval.

## Acceptance tests
- All existing locked sync, lint/format/type/test and real DB gates pass; migration/schema checks if changed.
- Real provider: private bucket denies anonymous reads; signed upload works only for intended operation/key; altered signature/key, expired authorization rejected; verify metadata, size, checksum, exact immutable version and bounded read of synthetic bytes. Check replay cannot change accepted version, and distinct version uploads preserve old bytes. Test invalid/missing objects, integrity mismatch, unsupported capability, unsafe keys, wrong location binding, storage outage/timeouts, recovery, and secret-safe errors. Check size-limit enforcement actual semantics; never imply a signed PUT automatically limits size.
- DI test demonstrates application contract independent of adapter; test double is not proof of real provider behavior. Configuration selection rejects unknown providers, old location remains resolvable after default change.
- Compose config/build/start, live/ready host probes, non-root API identity and shutdown where Docker engine available; distinguish prior open checks and new checks. If unavailable, report exact unrun commands and hosted service evidence, no false verification.
- No real data, secret leaks or unrelated changes. Commit and push approved scope without force.

## Learner verification
Briefly explain direct upload and provider abstraction, demonstrate one successful signed upload and one denied request, show historical object remains readable after replacement attempt, and explain how provider switching differs from moving stored data. Carry forward 001/002 readiness and rollback exercises where practical; never infer mastery.

## Implementation report (fill after execution)
Record source links and reason for chosen local provider, licenses/versions, actual capabilities, files changed, schema changes, commands and test results, CI links, local blockers, risks and commit/push status. Update INDEX, PROGRESS, competency implementation evidence (no learner advancement absent demonstration). Stop after 003.

### Implementation report — 2026-12-12

- Selected RustFS 1.0.7 (Apache-2.0) after checking its current signed release, official image,
  license, IAM documentation and tested S3 compatibility matrix. Its server image is pinned to
  index digest `69bd3c...cc68c`; RustFS CLI 0.1.38 (MIT/Apache-2.0) is pinned to `3c080a...c88a`.
  MinIO was rejected because its current community edition is source-only and historical binaries
  are unmaintained. SeaweedFS remains a viable but broader Apache-2.0 alternative.
- Added provider-neutral typed contracts/registry, unique quarantine key generation, normalized
  errors, one boto3 S3 adapter, separate internal/signing endpoints, bounded timeouts/range reads,
  exact version access, independent streamed SHA-256 and storage-aware readiness. No SDK type crosses
  the adapter boundary and no database transaction wraps object I/O.
- Added migration `0002_storage_location_binding`. New rows persist stable configuration identity;
  existing rows become `legacy-unbound` and fail closed rather than being silently assigned to the
  new default. Verified location/content fields are immutable. No credential or endpoint is stored.
- Added digest-pinned local RustFS/CLI Compose services, persistent volume, private versioned bucket,
  public-access block, narrow PUT CORS, root-only bootstrap and bucket/prefix-scoped app policy. Added
  real-provider CI service/tests and retained the existing PostgreSQL gate.
- Dependencies: boto3 1.44.23 for standard SigV4/S3 behavior; matching type stubs only for strict
  development checks. Exact transitives are locked. Architecture DSLs are unchanged as required.
- Local actual results: `uv sync --locked` passed; Ruff lint and format passed; strict mypy passed 33
  source files; 19 focused unit/config/HTTP tests passed in 0.21s; offline Alembic upgrade SQL,
  storage-profile `docker compose config --quiet`, and `git diff --check` passed.
- Local blocker: Docker CLI 29.10.1 and Compose 5.8.1 exist, but no Docker engine/Desktop is installed.
  Build/start, real provider behavior, API non-root identity, host probes, controlled stop/recovery and
  shutdown were not run locally. The persistent database and unrelated Windows PostgreSQL service
  were not changed.
- Hosted result: implementation commits `ccf57c6`, `7ebb615`, `bc1af78`, `03b471f` and `c75b755`
  are pushed to `origin/main`. GitHub Actions
  [run `48958671901`](https://github.com/AHMEDzayn-ux/Insurance-agent/actions/runs/48958671901)
  passed locked sync, RustFS private/versioned bucket bootstrap, least-privilege IAM bootstrap, Ruff,
  format, strict mypy (33 source files), Alembic upgrade/check/downgrade/upgrade, all existing real
  PostgreSQL tests and all real RustFS tests: 32 tests passed in 3.80 seconds.
- Actual provider evidence: anonymous GET and app delete/bucket-create were denied; exact signed PUT
  succeeded while method/key/host/header/signature/expiry alterations were rejected; narrow CORS was
  returned only for the configured origin; signed PUT accepted a body larger than declared, proving
  post-upload size enforcement is required; metadata, independent streamed SHA-256, bounded reads,
  immutable versions, replay/replacement history, missing/invalid identity, wrong location, outage
  timeout and recovery all behaved as asserted. RustFS returns either 400 or 403 for malformed signed
  queries and `InvalidArgument` for a malformed version ID; both are now normalized/tested.
- Diagnostic runs were retained rather than hidden: `48954517921` found ORM/migration comment drift;
  `48955871355` established actual 400/`InvalidArgument` semantics; `48957315199` showed metadata
  validation precedes streamed hash validation; `48957643142` exposed fixture reuse between the
  wrong-size and bounded-read cases. Each issue was corrected before the passing run.
- Push status: implementation and acceptance fixes are on `origin/main`; this evidence update is the
  final handoff 003 documentation change.
- Remaining limitations and learner exercise are in
  `docs/engineering-notes/003-object-storage-integration.md`. This is not production readiness and
  learner status remains N. Stop after 003; handoff 004 was not started.
