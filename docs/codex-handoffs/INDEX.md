# Codex handoff registry

Every approved engineering task has a separate Markdown file grouped by product phase, e.g. 001-claim-intake/001-upload-api.md. IDs are global and never reused. Examples are illustrative, not approved tasks. Use TEMPLATE.md.

Track lifecycle Draft -> Approved -> Implemented -> Reviewed -> Verified. Implementation and learner verification are separate. Do not execute drafts. Significant changes require a revision or superseding handoff, preserving history. Record dependencies, commits and evidence, and synchronize PROGRESS and COMPETENCY_MAP.

| ID | Phase | Handoff | Approval / implementation status | Learner verification | Evidence / dependencies |
|---|---|---|---|---|---|
| 001 | Claim intake | [Project foundation](001-claim-intake/001-project-foundation.md) | Implemented / local and hosted CI code gates passed; Docker blocked | Not verified | [ADR 001](../decisions/001-claim-intake-and-stack.md); [engineering note](../engineering-notes/001-project-foundation.md); implementation `eb01391`; CI run `48098604311` |

| 002 | Claim intake | [Database foundation](001-claim-intake/002-database-foundation.md) | Implemented / local code gates and hosted PostgreSQL CI passed; local Docker runtime blocked | Not verified | [ADR 002](../decisions/002-database-foundation.md); [engineering note](../engineering-notes/002-database-foundation.md); implementation `4691cdc`, acceptance tests `cdc1bea`; [CI run `48246785595`](https://github.com/AHMEDzayn-ux/Insurance-agent/actions/runs/48246785595); 001/002 learner verification outstanding |

| 003 | Claim intake | [Object storage integration](001-claim-intake/003-object-storage-integration.md) | Implemented / local code gates and hosted RustFS/PostgreSQL CI passed; local Docker runtime blocked | Not verified | [ADR 003](../decisions/003-local-storage-and-vertical-delivery.md); [engineering note](../engineering-notes/003-object-storage-integration.md); implementation `ccf57c6` + acceptance fixes through `c75b755`; [CI run `48958671901`](https://github.com/AHMEDzayn-ux/Insurance-agent/actions/runs/48958671901); 001/002 verification backlog retained |

| 004 | Claim intake | [Professional frontend and authenticated claim submission](001-claim-intake/004-frontend-and-claim-submission.md) | Approved / pending | Not verified | [ADR 004](../decisions/004-frontend-and-access-control.md); 001–003 verification backlog retained |

Next available ID: 005. Only 004 is newly authorized; later tasks require separate approval.
