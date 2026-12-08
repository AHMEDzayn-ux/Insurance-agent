# Engineering progress
Baseline: 2026-12-08

## Current state
- Claims architecture: workspace.dsl exists; architecture reviewed, not implementation.
- Knowledge architecture: workspace2.dsl exists; architecture reviewed, not implementation.
- README describes production controls; runtime implementation not verified.
- Engineering apprenticeship contract and scope baseline established in documentation.
- All competency IDs initially N (not assessed). No learner mastery or production readiness certified.
- No application stack, cloud provider, OCR provider, orchestration runtime or deployment topology finally selected.

## Active discussion
Stage 1: Claim Intake. Discuss HTTP request lifecycle, upload validation and storage, synchronous processing vs durable asynchronous jobs, cancellation/disconnection, concurrency, idempotency and failure recovery. Example: synthetic documents take 45 seconds to OCR and 100 members submit concurrently. This is a discussion scenario, not a measured result.
Next: agree narrow intake requirements and threat model, compare alternatives, create the first numbered handoff in docs/codex-handoffs/ and any required ADR. Codex must not implement before owner approval of that handoff.

## Pending major work
Document intelligence; claims extraction/validation/rules; durable orchestration; evidence investigation; isolated knowledge RAG; assessor workflows; customer chat/voice/telephone; production deployment and operations. All 15 competency domains remain in scope.

## Session log
| Date | Work | Implementation evidence | Learner evidence | Next |
|---|---|---|---|---|
| 2026-12-08 | Reviewed DSL and agreed project-driven learning; established documentation | Documentation only | No competency assessed | Claim intake design discussion |

## Update template
For each session record date, approved handoff, ADRs, changed files/commit, tests actually run and results, implementation status, competency IDs and owner-confirmed evidence, remaining risks, next question/task. Keep unresolved gaps visible. At milestones reconcile all map IDs and production controls; before final completion explicitly review every outstanding item.
