# Engineering progress
Baseline: 2026-12-08

## Current state
- Claims architecture: workspace.dsl exists; architecture reviewed, not implementation.
- Knowledge architecture: workspace2.dsl exists; architecture reviewed, not implementation.
- README describes production controls and handoff 001 runtime operation.
- Engineering apprenticeship contract and scope baseline established in documentation.
- All competency IDs initially N (not assessed). No learner mastery or production readiness certified.
- Handoff 001 foundation implemented locally: typed FastAPI app factory, validated settings,
  health contracts, correlation/logging middleware, locked dependencies, tests, CI definition, and
  hardened container definition. Local and hosted CI code gates passed; Docker remains unverified.
- Concrete cloud/OCR providers and deployment details remain unselected.
- Handoff 002 database foundation is implemented: schema, migration, async transactions,
  concurrency controls, DB-aware readiness, Compose/CI integration, and PostgreSQL tests passed.
  Local Docker runtime and independent learner verification remain outstanding.
- Handoff 003 object storage integration is implemented: portable typed storage boundary, RustFS
  adapter/profile, stable location migration, security bootstrap and provider tests. Local code gates
  and hosted real RustFS/PostgreSQL CI passed; local Docker runtime remains blocked.

## Active discussion
Stage 1: Claim Intake. Handoff 003 is implemented; hosted RustFS/PostgreSQL acceptance run
`48958671901` passed. Local Docker runtime remains unverified because the engine is absent; unrelated
services were not modified. Independent learner verification for 001/002/003 remains outstanding.
No competency status advanced. DSL files are unchanged. Handoff 004 approved: professional React frontend, authenticated claim submission and backend-enforced access control. Execute 004 only; next essential screening and durable processing boundary, then PDF/OCR.

## Pending major work
Document intelligence; claims extraction/validation/rules; durable orchestration; evidence investigation; isolated knowledge RAG; assessor workflows; customer chat/voice/telephone; production deployment and operations. All 15 competency domains remain in scope.

## Session log
| Date | Work | Implementation evidence | Learner evidence | Next |
|---|---|---|---|---|
| 2026-12-08 | Reviewed DSL and agreed project-driven learning; established documentation | Documentation only | No competency assessed | Claim intake design discussion |

| 2026-12-08 | Approved initial stack, intake design direction and handoff 001 | ADR and handoff documentation only | Discussion completed; no competency assessed | Codex foundation implementation |

| 2026-12-08 | Implemented approved handoff 001 project foundation | Commit `eb01391`; `uv sync --locked`; Ruff lint/format passed; mypy passed 17 files; pytest 9 passed; local Uvicorn live/ready host probes passed; invalid environment failed closed; Docker unavailable; hosted CI run `48098217628` exposed a moving-runner incompatibility, fixed in `fdc2b8d`; replacement run `48098604311` passed every quality step; pushed to `origin/main` | No learner status advanced. Evidence opportunities: C01.01–C01.06, C02.01, C02.07, C09.07, C10.05, C14.02, C14.04, C15.01. | Owner execution walkthrough and independent readiness 503 exercise; do not start 002 |

| 2026-12-09 | Foundation discussion and database design approved; practical verification carried forward | ADR 002 and handoff 002 documentation only | Discussion evidence; independent verification pending | Execute only handoff 002 |

| 2026-12-09 | Implemented approved handoff 002 database foundation | Commits `4691cdc` and `cdc1bea`; hosted CI run `48246785595` passed locked sync, Ruff, format, mypy, Alembic upgrade/check/downgrade/upgrade and all 19 tests against PostgreSQL 17.7; local 10 unit tests and Compose config passed; local Docker runtime blocked because no engine/Desktop is installed | No learner status advanced. Owner rollback/concurrency/readiness demonstration remains pending. | Review handoff 002 and perform learner exercise; do not start 003 without approval |

| 2026-12-12 | Approved local/free infrastructure abstraction and vertical-slice sequencing | ADR 003 and handoff 003 documentation committed; implementation pending | No new learner verification | Execute 003 only |

| 2026-12-12 | Implemented handoff 003 provider-neutral private object storage | Commits `ccf57c6` plus acceptance fixes through `c75b755`; local locked sync, Ruff, mypy, 19 focused tests, offline migration SQL and Compose config passed; hosted run `48958671901` passed RustFS/IAM bootstrap, all code/migration gates and 32 PostgreSQL/storage tests; local engine absent | No learner status advanced; signed upload/denial/version/default-switch exercise pending; 001/002 backlog retained | Review and independently verify 003; do not start 004 |

| 2026-12-12 | Approved React/Vite/TypeScript, professional UI, role-scoped access and delegated routine choices | ADR 004 and handoff 004 committed; implementation pending | No new learner verification | Execute 004 only |

## Update template
For each session record date, approved handoff, ADRs, changed files/commit, tests actually run and results, implementation status, competency IDs and owner-confirmed evidence, remaining risks, next question/task. Keep unresolved gaps visible. At milestones reconcile all map IDs and production controls; before final completion explicitly review every outstanding item.
