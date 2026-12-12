# 003 — Object storage integration

- Phase: 001 Claim Intake, first vertical slice
- Status: Approved; implementation pending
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
