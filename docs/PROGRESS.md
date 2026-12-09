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

## Active discussion
Stage 1: Claim Intake. Handoff 001 implemented; foundation discussion completed, detailed boilerplate walkthrough deferred by owner preference. Docker and independent learner verification remain outstanding and are carried into handoff 002. Database direction approved in ADR 002; handoff 002 approved for Codex. No competency status advanced. DSL refinements remain deferred to relevant handoffs.

## Pending major work
Document intelligence; claims extraction/validation/rules; durable orchestration; evidence investigation; isolated knowledge RAG; assessor workflows; customer chat/voice/telephone; production deployment and operations. All 15 competency domains remain in scope.

## Session log
| Date | Work | Implementation evidence | Learner evidence | Next |
|---|---|---|---|---|
| 2026-12-08 | Reviewed DSL and agreed project-driven learning; established documentation | Documentation only | No competency assessed | Claim intake design discussion |

| 2026-12-08 | Approved initial stack, intake design direction and handoff 001 | ADR and handoff documentation only | Discussion completed; no competency assessed | Codex foundation implementation |

| 2026-12-08 | Implemented approved handoff 001 project foundation | Commit `eb01391`; `uv sync --locked`; Ruff lint/format passed; mypy passed 17 files; pytest 9 passed; local Uvicorn live/ready host probes passed; invalid environment failed closed; Docker unavailable; hosted CI run `48098217628` exposed a moving-runner incompatibility, fixed in `fdc2b8d`; replacement run `48098604311` passed every quality step; pushed to `origin/main` | No learner status advanced. Evidence opportunities: C01.01–C01.06, C02.01, C02.07, C09.07, C10.05, C14.02, C14.04, C15.01. | Owner execution walkthrough and independent readiness 503 exercise; do not start 002 |

| 2026-12-09 | Foundation discussion and database design approved; practical verification carried forward | ADR 002 and handoff 002 documentation only | Discussion evidence; independent verification pending | Execute only handoff 002 |

## Update template
For each session record date, approved handoff, ADRs, changed files/commit, tests actually run and results, implementation status, competency IDs and owner-confirmed evidence, remaining risks, next question/task. Keep unresolved gaps visible. At milestones reconcile all map IDs and production controls; before final completion explicitly review every outstanding item.
