# Project context — Production Agentic AI Engineering

Baseline: 2026-12-08. Repository owner is the learner and decision authority.

## Mission
Build an auditable insurance claims intelligence, fund knowledge RAG and future conversational/telephone customer service platform while developing independent production engineering mastery. This is a project-led apprenticeship, not a tutorial sequence. The owner previously built Nexus customer support through prompting but wants to understand execution, implementation, vulnerabilities and operations this time. Product completion and personal competency completion are separate objectives.

## Sources of truth
workspace.dsl defines claims intelligence; workspace2.dsl defines fund knowledge RAG; README.md describes existing controls. These are architecture models, not deployed software. AGENTS.md defines implementation discipline. COMPETENCY_MAP.md is the durable scope baseline; PROGRESS.md tracks evidence and next work. Approved handoffs and ADRs document decisions. Resolve conflicts with the owner rather than silently substituting designs.

## Existing architecture
Claims: intake -> native PDF/OCR -> schema-constrained LLM extraction with provenance -> deterministic schema/completeness/conflict checks -> canonical facts merged with authoritative core data -> versioned deterministic eligibility -> deterministic path routing -> bounded evidence investigation for insured TPD and own-balance condition-of-release criteria -> grounded evidence pack -> insurance assessor where applicable -> trustee's final human decision. Preserve missing, contradictory and uncertain evidence, audit and telemetry. LLMs must not make final eligibility or claim decisions.
Knowledge: approved versioned member/public and restricted staff documents -> structure-aware parsing with bounded fallback/quarantine -> canonical artifacts -> chunking/metadata -> embeddings and isolated indexes -> version-aware member and authenticated staff Q&A. Enforce authorization outside vector metadata filtering, throughout ingestion and retrieval.
Future extension: authenticated web/chat/voice interaction, claim status and missing-document assistance, knowledge Q&A, authorized tools and human escalation; streaming STT/TTS or speech-to-speech, multilingual speech, SIP/RTP/WebRTC, phone gateways and call transfers. No direct unrestricted access to claim internals.

## Working method
Discuss one actual requirement and unfamiliar concept at a time in ChatGPT. Compare approaches, understand execution/data flow, risks, costs and alternatives, then agree a bounded Markdown handoff in docs/codex-handoffs/. Codex implements that approved handoff, tests it and provides a walkthrough and learner exercise. Owner reviews code and independently explains/modifies/debugs it; ChatGPT reviews evidence. Update GitHub records and commit. Never equate generated code with mastery. Owner preference (2026-12-09): keep familiar boilerplate explanations concise; focus depth on consequential design decisions, agentic AI, evaluation, failure modes and meaningful practical exercises. Outstanding verification may be carried into a relevant later handoff with explicit tracking, never silently waived.
Use synthetic records, mock core systems and fictional policies. Never copy confidential employer/client materials or real medical data. No live claims, payments or sensitive telephone disclosure without explicit approval and production controls.

## Proposed development sequence (not a fixed syllabus)
1. Claim intake and document intelligence, including native/scanned/mixed PDF parsing and OCR.
2. Structured extraction, validation, canonical facts, persistence and deterministic eligibility.
3. Durable workflow orchestration, checkpoints, retries, queues and human review.
4. Claim-scoped retrieval and bounded agentic investigation.
5. Version-aware, security-isolated knowledge RAG.
6. Assessor workflow, corrections, audit and integrated application.
7. Conversational customer support, multilingual voice and telephony.
8. Deployment, scaling, resilience, security review and production operations.
Testing, security, observability and evaluation begin in stage 1. Initial stack approved 2026-12-08: see docs/decisions/001-claim-intake-and-stack.md. Modular monolith with separate workers remains the proposed initial topology. System-wide provider agnosticism, typed stable contracts, versioned runtime selection and an eventual authorized admin configuration panel are durable requirements. Concrete cloud and model providers remain unselected. Separate experiments cover competencies inappropriate for the main architecture.

## Delivery sequencing refinement (2026-12-12)
Owner approved vertical-slice delivery and infrastructure agnosticism; see ADR 003. Build local storage, minimal upload UI/API and essential safety/durable processing boundary, then native/scanned/mixed PDF detection, OCR research and benchmark, interchangeable OCR and structured extraction with provenance, and visible results. Progressively complete remaining production controls without removing scope or bypassing security. No paid cloud services without owner approval; prefer local freely usable infrastructure behind typed adapters. Switching a storage default does not migrate historical objects. Keep the complete 108-competency map and original architecture; prior future task numbers were provisional. All later handoffs require approval.

## Frontend and decision delegation (2026-12-12)
Owner approved professional React + Vite + TypeScript frontend with FastAPI as authoritative backend; see ADR 004. Professional UI/accessibility, secure identity, customer/assessor/trustee/admin separation and backend resource authorization are durable requirements. Build genuine functional slices, never fake functionality. Frontend engineering is additional practical scope, not a substitute for the original 108 competencies. Routine reversible standard choices may be made by ChatGPT/Codex with documented rationale rather than granular owner questions; material architecture/security/cost/business/AI evaluation decisions remain explicit. Approved handoff boundaries still apply. No paid provisioning or public deployment; production readiness requires evidence.

## Gates
Each feature requires approved scope, data contracts, positive and negative tests, security analysis, measurable evaluation where applicable, observability, documentation and known limitations. Each competency requires understanding, design, implementation, debugging and operational evidence (or appropriate controlled experiment). Completion requires full scope reconciliation and separate product/learner readiness review. Production release requires authorized data, jurisdiction-specific privacy/insurance review, security review, human oversight, operational owners, SLOs and tested recovery. No claim of actual production readiness merely from a demonstration.
