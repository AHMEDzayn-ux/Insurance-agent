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
- Handoff 002 database foundation implementation is in progress: schema, migration, async
  transactions, concurrency controls, DB-aware readiness, Compose/CI integration, and tests are
  implemented locally; hosted PostgreSQL CI and final commit evidence are pending.

## Active discussion
Stage 1: Claim Intake. Handoff 002 is the only active implementation. Database code gates pass
locally; PostgreSQL integration evidence is pending hosted CI because the local Docker engine is
absent and the unrelated local PostgreSQL service was not modified. Independent learner verification
for 001/002 remains outstanding. No competency status advanced. DSL files are unchanged as required.

## Pending major work
Document intelligence; claims extraction/validation/rules; durable orchestration; evidence investigation; isolated knowledge RAG; assessor workflows; customer chat/voice/telephone; production deployment and operations. All 15 competency domains remain in scope.

## Session log
| Date | Work | Implementation evidence | Learner evidence | Next |
|---|---|---|---|---|
| 2026-12-08 | Reviewed DSL and agreed project-driven learning; established documentation | Documentation only | No competency assessed | Claim intake design discussion |

| 2026-12-08 | Approved initial stack, intake design direction and handoff 001 | ADR and handoff documentation only | Discussion completed; no competency assessed | Codex foundation implementation |

| 2026-12-08 | Implemented approved handoff 001 project foundation | Commit `eb01391`; `uv sync --locked`; Ruff lint/format passed; mypy passed 17 files; pytest 9 passed; local Uvicorn live/ready host probes passed; invalid environment failed closed; Docker unavailable; hosted CI run `48098217628` exposed a moving-runner incompatibility, fixed in `fdc2b8d`; replacement run `48098604311` passed every quality step; pushed to `origin/main` | No learner status advanced. Evidence opportunities: C01.01–C01.06, C02.01, C02.07, C09.07, C10.05, C14.02, C14.04, C15.01. | Owner execution walkthrough and independent readiness 503 exercise; do not start 002 |

| 2026-12-09 | Foundation discussion and database design approved; practical verification carried forward | ADR 002 and handoff 002 documentation only | Discussion evidence; independent verification pending | Execute only handoff 002 |

| 2026-12-09 | Implemented approved handoff 002 database foundation; hosted evidence pending | Async SQLAlchemy/PostgreSQL models and transaction adapter; Alembic revision; concurrency/integrity tests; DB-aware readiness; Compose and CI PostgreSQL setup; local locked sync, Ruff, formatting, mypy, unit tests and Compose config passed; local Docker runtime blocked because no engine/Desktop is installed | No learner status advanced. Owner rollback/concurrency/readiness demonstration remains pending. | Push implementation, obtain hosted PostgreSQL CI evidence, update final commit/result; do not start 003 |

## Update template
For each session record date, approved handoff, ADRs, changed files/commit, tests actually run and results, implementation status, competency IDs and owner-confirmed evidence, remaining risks, next question/task. Keep unresolved gaps visible. At milestones reconcile all map IDs and production controls; before final completion explicitly review every outstanding item.
