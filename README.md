# Insurance Architecture Workspace

Architecture-as-code for an insurance claims intelligence system and a fund knowledge RAG platform. The source of truth is the Structurizr DSL; rendered diagrams are views of the model, not the implementation itself.

## Contents

| File | Scope | Primary production concern |
| --- | --- | --- |
| [`workspace.dsl`](workspace.dsl) | Claims Intelligence System | Evidence-grounded claims processing with deterministic eligibility and human decision-making |
| [`workspace2.dsl`](workspace2.dsl) | Fund Knowledge RAG | Version-aware knowledge retrieval with member/staff security-domain isolation |
| [`workspace.json`](workspace.json) | Structurizr export | Generated JSON representation of the architecture |
| [`structurizr.war`](structurizr.war) | Local tooling | Bundled Structurizr CLI/server artifact |

## Architecture at a glance

### Claims intelligence

The claims workflow separates document interpretation from deterministic decision logic:

1. Claim documents are routed to native PDF parsing or OCR.
2. Schema-constrained LLM extraction produces candidate facts with source provenance.
3. Deterministic validation checks schema, completeness, and cross-document conflicts.
4. Canonical facts are evaluated by a versioned eligibility ruleset.
5. Post-eligibility processing uses bounded, claim-scoped retrieval for TPD evidence and own-balance processing.
6. A grounded evidence pack and claim summary are routed to the appropriate assessor.
7. The Trustee remains accountable for the final human claim decision.

The model deliberately treats missing, conflicting, uncertain, and low-confidence evidence as explicit outcomes. The LLM supports interpretation and retrieval; it does not make the final claim decision or replace deterministic eligibility rules.

### Fund knowledge RAG

The knowledge platform separates member/public and staff-only corpora from ingestion through retrieval:

- Only approved and published document versions enter the build pipeline.
- Version identity, effective periods, publication state, and supersession are retained.
- Native parsing is preferred; layout-aware parsing and OCR are bounded fallbacks.
- Parse quality failures are quarantined for administrator review rather than silently indexed.
- Member Q&A has no path to the staff index.
- Staff retrieval requires trusted identity claims and an authorization decision before restricted retrieval.
- Separate repositories, canonical stores, and indexes preserve the security boundary.

## Production-readiness position

The diagrams demonstrate the intended control points and ownership boundaries. They are not evidence that the runtime controls have already been deployed. Before production approval, each control needs an implementation reference, an owner, test evidence, and an operational runbook.

### Auditability and explainability

The claims model includes an Audit & Telemetry collection path and an Audit Trace Store for:

- document, page, region, OCR confidence, and extraction provenance;
- schema validation, completeness, conflict, and eligibility rule outcomes;
- policy and ruleset versions used for each case;
- retrieval queries, candidate evidence, rewrites, search budget, and stopping outcome;
- grounded evidence packs, escalations, assessor decisions, and corrections.

Production acceptance should additionally verify immutable or tamper-evident retention, correlation IDs across every stage, actor and service identity, timestamps from a trusted time source, access logging, retention/deletion policy, legal hold behavior, export for review, and replayability without mutating the original record.

### Observability and operations

The claims workflow emits stage telemetry to monitoring, dashboards, and alerts. Operational readiness should cover:

- traces spanning intake, extraction, validation, eligibility, retrieval, assessment, and human review;
- metrics for throughput, latency, queue age, parse quality, OCR fallback rate, extraction validation failures, evidence coverage, `EVIDENCE_MISSING`, escalation rate, LLM errors, and cost;
- structured logs with redaction and stable event schemas;
- alerts with severity, deduplication, ownership, escalation policy, and a linked runbook;
- SLOs for workflow completion, evidence freshness, retrieval availability, and review-queue processing;
- dashboards for customer impact, control health, capacity, and data-quality drift.

### Security and privacy

The RAG model makes the member/staff boundary explicit and keeps authorization outside vector metadata filtering. Production evidence should include least-privilege service identities, network controls, encryption in transit and at rest, secrets rotation, tenant and claim-scope enforcement, sensitive-data minimization, redaction in logs and traces, malware scanning, dependency and container scanning, penetration testing, and documented access reviews.

Claims and knowledge content should have a defined classification, retention schedule, deletion process, backup policy, and approved cross-border/data-processing posture. LLM prompts, outputs, tools, and retrieved context require provider controls, data-use restrictions, abuse protection, and privacy review.

### Reliability and failure handling

The architecture uses deterministic validation, bounded agent search, parser fallback, and human escalation. The production design should make the following executable and tested:

- idempotent intake and event handling;
- durable queues, retry budgets, dead-letter handling, and replay tooling;
- timeouts, circuit breakers, rate limits, and backpressure for external services;
- graceful degradation when OCR, LLM, search, policy, or core systems are unavailable;
- quarantine for malformed or unsafe documents;
- point-in-time backups, restore tests, recovery objectives, and regional failure procedures;
- reconciliation between workflow state, canonical facts, indexes, and audit records.

### AI governance and quality

All model-assisted behavior should be versioned and evaluated before release. Required evidence includes prompt/model/configuration provenance, approved model and provider inventory, deterministic schemas, citation correctness, groundedness, retrieval recall, representative and adversarial test sets, bias and accessibility review, prompt-injection defenses, tool allowlists, output validation, cost limits, drift monitoring, rollback, and a human override path.

No automated output should silently convert uncertainty into a positive assertion. Missing evidence must remain visible to the assessor and to downstream monitoring.

### Delivery and change control

A production pipeline should validate every DSL change and application implementation change through pull requests, ownership review, security review, automated tests, dependency checks, and environment promotion. Recommended release controls are:

- reproducible builds and pinned dependencies;
- infrastructure and policy-as-code validation;
- contract, integration, resilience, and migration tests;
- signed artifacts and provenance attestations;
- feature flags or staged rollout for model and retrieval changes;
- backward-compatible event/schema evolution;
- post-deployment smoke checks and rollback criteria.

## Definition of done for production

An architecture item is production-ready when all of the following are linked from the implementation or delivery record:

1. Control owner and threat/risk addressed.
2. Runtime implementation and configuration reference.
3. Automated test and negative-path evidence.
4. Dashboard, alert, and runbook.
5. Data retention, privacy, and access decision.
6. Recovery, rollback, and replay procedure where applicable.
7. Review approval and date for the relevant policy or model version.

## Validate the DSL locally

From the repository root, run the bundled Structurizr artifact:

```powershell
java -jar .\structurizr.war validate .\workspace.dsl
java -jar .\structurizr.war validate .\workspace2.dsl
```

To serve a workspace for local review, use a separate port for each workspace if both are running:

```powershell
java -jar .\structurizr.war serve .\workspace.dsl
```

The diagrams should be reviewed alongside the implementation, threat model, operational runbooks, and test evidence. Keeping those artifacts linked is what turns an architecture model into an auditable production change record.

## Handoff 001: project foundation

The first runtime increment is a deliberately narrow FastAPI service. It provides process health,
validated non-secret configuration, correlation IDs, and structured access logs. It does **not**
implement claim submission, persistence, object storage, document processing, authentication, or
background jobs. The architecture DSL files remain unchanged.

### Folder structure

```text
src/claims_foundation/
  api/              # HTTP routes, dependencies, and middleware
  application/      # process readiness lifecycle
  domain/           # framework-independent health contracts
  infrastructure/   # environment settings and JSON logging
  main.py            # explicit FastAPI application factory and ASGI instance
tests/               # deterministic configuration and HTTP contract tests
```

### Health contracts

| Request | Ready state | Response |
| --- | --- | --- |
| `GET /health/live` | any | `200 {"status":"ok"}` |
| `GET /health/ready` | ready | `200 {"status":"ready"}` |
| `GET /health/ready` | not ready | `503 {"status":"not_ready"}` |

Both endpoints return `X-Request-ID`. A caller-supplied ID is accepted only when it is 1-64 safe
ASCII letters, digits, dots, underscores, or hyphens and begins with a letter or digit. Otherwise,
the service generates a 32-character opaque ID. Health output never includes configuration.

### Run locally

Python 3.11.9 and uv 0.9.28 are the selected toolchain. `uv.lock` records exact direct and
transitive dependency versions. The runtime dependencies are FastAPI (HTTP/ASGI), Uvicorn (ASGI
server), and Pydantic Settings (typed environment configuration). HTTPX2 and pytest support tests;
Ruff and mypy enforce formatting, lint, and type boundaries. No database or cloud SDK is present.

Windows PowerShell:

```powershell
$env:UV_CACHE_DIR = '.uv-cache'
uv sync --locked
uv run uvicorn claims_foundation.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Linux/macOS:

```bash
UV_CACHE_DIR=.uv-cache uv sync --locked
uv run uvicorn claims_foundation.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

In another terminal, call `http://127.0.0.1:8000/health/live` and
`http://127.0.0.1:8000/health/ready`. Configuration uses `CLAIMS_`-prefixed environment variables.
For example, `CLAIMS_LOG_LEVEL=WARNING` overrides the default. An unsupported value such as
`CLAIMS_ENVIRONMENT=demo` fails validation during application import instead of silently starting.

Quality gates:

```powershell
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
uv run pytest
```

### Run in a container

```powershell
docker compose config
docker compose build
docker compose up -d
Invoke-RestMethod http://127.0.0.1:8000/health/live
Invoke-RestMethod http://127.0.0.1:8000/health/ready
docker compose exec api id
docker compose down
```

Linux uses the same Compose commands and `curl` for health requests. The API port binds only to
host loopback. The image has a digest-pinned Python base, a version-pinned uv source, UID/GID 10001,
read-only root filesystem, dropped Linux capabilities, `no-new-privileges`, and a bounded health
check. Container verification evidence is tracked in the handoff report rather than inferred from
the Dockerfile.

### Execution and debugging

Uvicorn imports the ASGI instance created by `create_app`. FastAPI enters its lifespan, marks the
process ready, and begins accepting requests. Correlation middleware validates or creates the
request ID, then routing invokes the health handler. The readiness handler obtains the process-local
state through FastAPI dependency injection and returns 200 or 503. The response travels back through
the middleware, which adds the ID and logs only allowlisted metadata. Shutdown marks readiness false.

Liveness answers “can this process serve HTTP?” Readiness answers “has this instance completed the
startup required by dependencies that actually exist?” No database/storage checks exist yet. Async
handlers let the event loop wait efficiently for I/O, but memory and in-flight tasks disappear on a
crash; async is not a durable job system.

See [`docs/engineering-notes/001-project-foundation.md`](docs/engineering-notes/001-project-foundation.md)
for failure cases, test evidence, limitations, and the learner exercise.

## Handoff 002: database foundation

The runtime now has PostgreSQL persistence for claims, logical documents, and immutable document
versions. An application use case owns the atomic transaction; repositories flush but do not commit.
PostgreSQL enforces references, parent/version uniqueness, same-parent current versions, valid
states, verified metadata completeness, positive sizes, restrictive deletion, and verified-content
immutability. Claim references use a sequence and version allocation uses an atomic per-document
counter, so concurrency never relies on unprotected `MAX + 1`.

Alembic owns schema creation and must run separately before the API. Liveness remains independent;
readiness requires bounded database connectivity and exact schema revision. Compose provides a
digest-pinned PostgreSQL 17.7 service, a dedicated migration step, a least-privileged runtime role,
and loopback-only published ports. No claim HTTP endpoint, object storage, authentication, or
automated decision was added.

See [`docs/engineering-notes/002-database-foundation.md`](docs/engineering-notes/002-database-foundation.md)
for transaction flow, constraints, migration commands, failure recovery, test evidence, remaining
limitations, and the learner exercise.

## Handoff 003: object storage integration

The runtime now has an application-owned storage port, stable historical location bindings and one
S3-compatible RustFS adapter. The local storage profile creates a private, versioned quarantine
bucket and a least-privilege application identity. Upload authorizations bind one PUT/key/checksum;
completion independently verifies size and streamed SHA-256 and retains the exact provider version.
Readiness now requires both the database and configured default storage location. Liveness remains
independent. No upload HTTP endpoint or document processing was added.

See [`docs/engineering-notes/003-object-storage-integration.md`](docs/engineering-notes/003-object-storage-integration.md)
for setup, execution flow, provider/license evidence, failure debugging, tests and limitations.
