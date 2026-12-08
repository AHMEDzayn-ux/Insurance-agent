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
  hardened container definition. Local code gates passed; Docker and hosted CI remain unverified.
- Concrete cloud/OCR providers and deployment details remain unselected.

## Active discussion
Stage 1: Claim Intake. Design discussion consolidated in ADR 001. Handoff 001 — Project Foundation
is implemented with local code/test evidence; container verification is blocked because Docker is
unavailable. Next: owner reviews execution and completes the learner exercise before any competency
status changes. Handoff 002 is not authorized. DSL refinements remain deferred to relevant approved
handoffs. All competency statuses remain N pending independent verification.

## Pending major work
Document intelligence; claims extraction/validation/rules; durable orchestration; evidence investigation; isolated knowledge RAG; assessor workflows; customer chat/voice/telephone; production deployment and operations. All 15 competency domains remain in scope.

## Session log
| Date | Work | Implementation evidence | Learner evidence | Next |
|---|---|---|---|---|
| 2026-12-08 | Reviewed DSL and agreed project-driven learning; established documentation | Documentation only | No competency assessed | Claim intake design discussion |

| 2026-12-08 | Approved initial stack, intake design direction and handoff 001 | ADR and handoff documentation only | Discussion completed; no competency assessed | Codex foundation implementation |

| 2026-12-08 | Implemented approved handoff 001 project foundation | Commit `eb01391`; `uv sync --locked`; Ruff lint/format passed; mypy passed 17 files; pytest 9 passed; local Uvicorn live/ready host probes passed; invalid environment failed closed; Docker unavailable; hosted CI run `48098217628` failed because moving `ubuntu-latest` selected Ubuntu 26.04 without Python 3.11.9, prompting an Ubuntu 24.04 runner pin | No learner status advanced. Evidence opportunities: C01.01–C01.06, C02.01, C02.07, C09.07, C10.05, C14.02, C14.04, C15.01. | Verify replacement hosted CI; owner execution walkthrough and independent readiness 503 exercise; do not start 002 |

## Update template
For each session record date, approved handoff, ADRs, changed files/commit, tests actually run and results, implementation status, competency IDs and owner-confirmed evidence, remaining risks, next question/task. Keep unresolved gaps visible. At milestones reconcile all map IDs and production controls; before final completion explicitly review every outstanding item.
