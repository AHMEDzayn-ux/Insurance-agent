# Master competency map — scope baseline v1

This is a coverage contract, not a sequential course. All listed competencies start **not assessed**. Existing exposure is not proof of mastery. Never silently remove IDs. Changes require owner approval and recorded rationale; additions are welcome. If a topic is not justified in the product, use an isolated lab or comparative benchmark.

## Status and evidence
For each ID track learner status: N (not assessed), U (understood/explained), D (designed and justified), I (implemented or independently modified), V (verified/debugged with negative tests), O (operated or exercised in realistic controlled conditions). Do not advance without owner-confirmed evidence. Track implementation status separately in PROGRESS. Evidence should link commit, handoff/ADR, tests/metrics, learner demonstration, limitations and next gap. All IDs below are N until evidence is recorded.

## 01 — Software engineering

- [ ] C01.01 — Advanced Python and typing | N
- [ ] C01.02 — AsyncIO, event loop, concurrency, multiprocessing and cancellation | N
- [ ] C01.03 — Design patterns and clean architecture | N
- [ ] C01.04 — Dependency injection and provider adapters | N
- [ ] C01.05 — Packaging, dependency pinning, linting and static checks | N
- [ ] C01.06 — Unit, integration, contract and property-based testing | N

**Practical evidence target:** Build and debug concurrent document workers; explain call flow and test isolated adapters.

## 02 — Backend engineering

- [ ] C02.01 — HTTP, REST and multipart uploads | N
- [ ] C02.02 — WebSockets and SSE | N
- [ ] C02.03 — Authentication and authorization | N
- [ ] C02.04 — Queues, workers and backpressure | N
- [ ] C02.05 — Transactions and idempotency | N
- [ ] C02.06 — Timeouts, retries, circuit breakers and distributed failure handling | N
- [ ] C02.07 — API contracts and rate limiting | N

**Practical evidence target:** Test duplicate uploads, client disconnects, concurrent jobs and worker crashes.

## 03 — Document intelligence

- [ ] C03.01 — PDF internals and native extraction | N
- [ ] C03.02 — Page-level routing for mixed PDFs | N
- [ ] C03.03 — OCR engines and computational image preprocessing | N
- [ ] C03.04 — Layout detection and reading order | N
- [ ] C03.05 — Table extraction and handwriting recognition | N
- [ ] C03.06 — Coordinates, confidence and provenance | N
- [ ] C03.07 — Canonical document normalization and parser fallback/quarantine | N
- [ ] C03.08 — OCR accuracy, CER/WER, field and table evaluation | N

**Practical evidence target:** Benchmark native/OCR/layout pipelines on synthetic labeled documents; inspect errors and provenance.

## 04 — LLM engineering

- [ ] C04.01 — Tokenization, transformer/inference fundamentals and sampling | N
- [ ] C04.02 — Model selection and provider abstraction | N
- [ ] C04.03 — Structured outputs and schema validation | N
- [ ] C04.04 — Function calling and streaming | N
- [ ] C04.05 — Prompt design and versioning | N
- [ ] C04.06 — Model routing, fallback, local and hosted inference | N

**Practical evidence target:** Compare providers on extraction accuracy, cost, latency and invalid output.

## 05 — Agentic AI

- [ ] C05.01 — Deterministic versus agentic workflows | N
- [ ] C05.02 — LangGraph state, nodes, edges and conditional routing | N
- [ ] C05.03 — ReAct and planning/execution patterns | N
- [ ] C05.04 — Supervisor/subagents and parallel multi-agent execution | N
- [ ] C05.05 — Durable checkpoints, interruption and resumption | N
- [ ] C05.06 — Human-in-the-loop and safe action approval | N
- [ ] C05.07 — Deep agents, bounded execution and stopping conditions | N
- [ ] C05.08 — Workflow recovery and replay | N

**Practical evidence target:** Build a bounded evidence investigator; reproduce failure, resume a checkpoint and explain its trajectory.

## 06 — Knowledge engineering

- [ ] C06.01 — Document parsing and governance | N
- [ ] C06.02 — Structural chunking and metadata | N
- [ ] C06.03 — Embeddings and similarity | N
- [ ] C06.04 — Lexical and semantic hybrid retrieval | N
- [ ] C06.05 — Reranking and query rewriting | N
- [ ] C06.06 — Agentic RAG and comparative GraphRAG lab | N
- [ ] C06.07 — Version-aware retrieval and policy effective dates | N
- [ ] C06.08 — Claim and member/staff scope enforcement | N

**Practical evidence target:** Measure retrieval recall and citation correctness across versions and isolated domains.

## 07 — Context engineering

- [ ] C07.01 — Context budgeting and compression | N
- [ ] C07.02 — Short-term and long-term memory | N
- [ ] C07.03 — Semantic, episodic and procedural memory | N
- [ ] C07.04 — Session persistence | N
- [ ] C07.05 — Context isolation and memory retrieval relevance | N

**Practical evidence target:** Measure context size/quality; test cross-session leakage and recovery.

## 08 — Tools and interoperability

- [ ] C08.01 — Typed custom tools and tool discovery | N
- [ ] C08.02 — MCP server and client implementation | N
- [ ] C08.03 — A2A interoperability | N
- [ ] C08.04 — External API contracts and adapters | N
- [ ] C08.05 — Agent skills and sandboxed execution | N
- [ ] C08.06 — Tool permissions, allowlists and safe side effects | N

**Practical evidence target:** Build a restricted MCP integration and test denied and duplicate operations.

## 09 — AI evaluation

- [ ] C09.01 — Golden datasets and representative/adversarial fixtures | N
- [ ] C09.02 — OCR and extraction accuracy | N
- [ ] C09.03 — Retrieval recall/precision and groundedness | N
- [ ] C09.04 — Agent task completion and trajectory evaluation | N
- [ ] C09.05 — Tool selection and argument accuracy | N
- [ ] C09.06 — LLM-as-judge calibration and human labels | N
- [ ] C09.07 — Regression tests and CI quality gates | N
- [ ] C09.08 — Online/offline evaluation, drift and model comparison | N
- [ ] C09.09 — Voice evaluation including WER, dictated number accuracy and turn latency | N

**Practical evidence target:** Version an evaluation set, report metrics and uncertainty, detect a regression and block a release.

## 10 — Security and governance

- [ ] C10.01 — Threat modelling and document malware defenses | N
- [ ] C10.02 — Prompt injection and indirect injection | N
- [ ] C10.03 — Data exfiltration prevention and PII protection | N
- [ ] C10.04 — RBAC/ABAC and tenant/claim isolation | N
- [ ] C10.05 — Secrets, encryption and least privilege | N
- [ ] C10.06 — Auditability, retention and deletion | N
- [ ] C10.07 — Human oversight, policy/model provenance and regulatory review | N
- [ ] C10.08 — Dependency/container scanning and adversarial security tests | N

**Practical evidence target:** Demonstrate denied cross-tenant requests, injection defenses, audit trace and incident response.

## 11 — Voice AI

- [ ] C11.01 — STT/ASR and TTS | N
- [ ] C11.02 — Speech-to-speech architectures | N
- [ ] C11.03 — VAD and turn detection | N
- [ ] C11.04 — Barge-in and cancellation | N
- [ ] C11.05 — Streaming audio, codecs, sampling and resampling | N
- [ ] C11.06 — Sinhala/Tamil/English and dictated numeric accuracy | N
- [ ] C11.07 — Latency budgets, naturalness and provider comparison | N
- [ ] C11.08 — Voice session recovery and evaluation | N

**Practical evidence target:** Run multilingual controlled audio tests including noise, interruption and number dictation.

## 12 — Telephony engineering

- [ ] C12.01 — SIP signaling and call lifecycle | N
- [ ] C12.02 — RTP media transport | N
- [ ] C12.03 — WebRTC and ICE/STUN/TURN fundamentals | N
- [ ] C12.04 — LiveKit and telephone gateways | N
- [ ] C12.05 — Call transfers and human handover | N
- [ ] C12.06 — Caller authentication and consent | N
- [ ] C12.07 — Call recording policy, failure handling and concurrency | N

**Practical evidence target:** Use authorized test endpoints to exercise call setup, interruption, transfer and authentication failure.

## 13 — Data engineering

- [ ] C13.01 — PostgreSQL schemas, indexes and transactions | N
- [ ] C13.02 — Redis caching and TTL | N
- [ ] C13.03 — Object storage and content hashing | N
- [ ] C13.04 — Vector databases and index lifecycle | N
- [ ] C13.05 — Data versioning and migrations | N
- [ ] C13.06 — Backup, restore and reconciliation | N

**Practical evidence target:** Restore test data, verify migrations and demonstrate consistent claim/evidence state.

Implementation evidence (learner status remains N): handoff 002 implements bounded PostgreSQL
engine/session lifecycle, application-owned transactions, concurrency-safe allocation, constraints,
Alembic migration and PostgreSQL integration tests. See ADR 002, the handoff 002 report, and
`docs/engineering-notes/002-database-foundation.md`. Owner explanation/debugging and restore
operation evidence remain unverified; no competency status is advanced by generated implementation.

## 14 — DevOps and cloud

- [ ] C14.01 — Linux, processes, networking and DNS | N
- [ ] C14.02 — Docker, Compose, image builds and networking | N
- [ ] C14.03 — Kubernetes, probes, scaling and resource limits | N
- [ ] C14.04 — CI/CD and automated quality/security gates | N
- [ ] C14.05 — Terraform and infrastructure as code | N
- [ ] C14.06 — Cloud IAM, networking, storage and managed services | N
- [ ] C14.07 — GitOps, environment promotion and rollback | N
- [ ] C14.08 — Canary/blue-green and comparative multi-cloud lab | N

**Practical evidence target:** Deploy a staging release, exercise rollback and explain infrastructure; avoid needless cloud spend.

## 15 — Production reliability

- [ ] C15.01 — Structured logging and redaction | N
- [ ] C15.02 — Distributed tracing and OpenTelemetry | N
- [ ] C15.03 — Prometheus metrics and Grafana dashboards | N
- [ ] C15.04 — Load testing, capacity and performance engineering | N
- [ ] C15.05 — Token/cost accounting, caching and model routing | N
- [ ] C15.06 — SLOs, alerts and operational runbooks | N
- [ ] C15.07 — Disaster recovery, incident management and replay | N
- [ ] C15.08 — Chaos/failure injection and graceful degradation | N

**Practical evidence target:** Measure latency/error/cost under load, simulate failure, restore service and document incident.

## Implementation evidence log

Implementation evidence does not change learner status. Owner-confirmed explanation, modification,
debugging, or operation evidence is required before any N status advances.

| Date | Handoff | Competency IDs | Implementation evidence | Learner status |
| --- | --- | --- | --- | --- |
| 2026-12-08 | 001 project foundation | C01.01–C01.06, C02.01, C02.07, C09.07, C10.05, C14.02, C14.04, C15.01 | Typed FastAPI boundaries and DI; async health routes; locked packaging; Ruff/mypy/pytest gates; health HTTP contracts; validated configuration; immutable-action CI definition; non-root hardened container definition; structured allowlisted request logs. Local gates and hosted CI run `48098604311` passed; Docker unverified. See `docs/engineering-notes/001-project-foundation.md`. | All remain N; owner exercise pending |

| 2026-12-12 | 003 object storage integration | C01.03, C01.04, C01.06, C02.06, C08.04, C10.04, C10.05, C10.06, C13.03, C13.05, C14.02, C15.08 | Provider-neutral typed port/registry, configuration-selected adapter, stable historical location migration, scoped SigV4 PUT, exact versions, independent SHA-256, bounded reads/timeouts, private bucket/IAM/CORS bootstrap, failure/security/real-provider tests. Local gates and hosted RustFS/PostgreSQL CI run `48958671901` (32 tests) passed. See handoff 003 and `docs/engineering-notes/003-object-storage-integration.md`. | All remain N; owner demonstration pending |

## Completion audit
Review all 108 IDs across 15 domains. Record evidence and remaining gaps individually. No blanket completion. For every unresolved item choose product implementation, controlled lab, or owner-approved documented scope amendment. A production deployment alone does not prove learning mastery.
