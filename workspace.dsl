workspace "Claims Intelligence System" "Disability claims processing architecture" {

    !impliedRelationships false

    model {

        // =========================================================
        // PEOPLE
        // =========================================================

        member = person "Member" {
            description "Submits disability claim documents and provides requested information."
        }

        claimsAssessor = person "Trustee" {
            description "Reviews the grounded claim summary and makes the final human claim decision."
        }

        insuranceAssessor = person "Insurance Assessor" {
            description "Reviews the grounded TPD evidence and determines the insurance assessment result."
        }


        // =========================================================
        // CLAIMS INTELLIGENCE SYSTEM
        // =========================================================

        claimsSystem = softwareSystem "Claims Intelligence System" {
            description "Processes claim evidence, builds canonical facts, evaluates eligibility, and supports post-eligibility claim processing."


            // =====================================================
            // DOCUMENT PROCESSING
            //
            // A single top-level stage in the overview. Its existing
            // intake, extraction, semantic, validation, and fact-store
            // details are intentionally kept in drill-down views.
            // =====================================================

            documentProcessing = container "Document Processing" {
                description "Receives claim evidence, extracts text, uses LLM schema extraction for unstructured forms, validates candidate facts, and stores canonical facts with provenance."
                technology "Claims Document Processing"

                intake = component "Claim Intake" {
                    description "Receives claim documents and additional requested evidence."
                    technology "Web / API"
                }

                group "Document Extraction" {

                    documentTypeDetector = component "Document Type Detector" {
                        description "Determines whether a document is machine-readable or scanned/handwritten."
                        technology "Deterministic"
                    }

                    nativePdfParser = component "Native PDF Parser" {
                        description "Directly extracts text from machine-readable PDFs without OCR."
                        technology "Standard PDF Libraries"
                    }

                    ocrService = component "OCR / Document Intelligence" {
                        description "Processes scanned and handwritten documents."
                        technology "Amazon Textract / Approved OCR"
                        tags "Internal Support"
                    }
                }

                group "LLM Schema Extraction" {

                    schemaExtraction = component "LLM Schema Extraction" {
                        description "Interprets unstructured native-PDF and OCR evidence and returns schema-constrained canonical JSON with source provenance."
                        technology "Enterprise LLM Platform"
                        tags "LLM"
                    }
                }

                group "Deterministic Validation" {

                    schemaTypeValidator = component "Schema & Type Validator" {
                        description "Checks schema structure, permitted fields, types, dates, formats, and ranges."
                        technology "Deterministic"
                    }

                    completenessChecker = component "Completeness Check" {
                        description "Checks that all required eligibility fields are available."
                        technology "Deterministic"
                    }

                    conflictChecker = component "Cross-Document Conflict Check" {
                        description "Detects contradictory, low-confidence, or unreliable evidence across sources."
                        technology "Deterministic"
                    }
                }

                canonicalFacts = component "Canonical Facts Store" {
                    description "Stores validated document-derived and system-owned claim facts with provenance."
                    technology "Database"
                    tags "Database"
                }

                intake -> documentTypeDetector "Sends uploaded claim documents"

                documentTypeDetector -> nativePdfParser "Machine-readable PDF"
                nativePdfParser -> schemaExtraction "Extracted native text and evidence"

                documentTypeDetector -> ocrService "Scanned or handwritten document"
                ocrService -> schemaExtraction "OCR text and extracted evidence"

                schemaExtraction -> schemaTypeValidator "Schema-constrained canonical JSON"

                schemaTypeValidator -> completenessChecker "Validated schema and field values"

                // IMPORTANT: completeness is checked before conflicts.
                completenessChecker -> conflictChecker "Required fields available"
                conflictChecker -> canonicalFacts "Stores validated canonical facts"
            }


            // =====================================================
            // ELIGIBILITY
            // =====================================================

            eligibilityEngine = container "Eligibility Engine" {
                description "Applies deterministic eligibility rules using canonical facts."
                technology "Rules Engine"

                rulesetLoader = component "Ruleset Loader" {
                    description "Provides the approved, versioned deterministic eligibility ruleset applicable to the claim."
                    technology "Versioned Rules Configuration"
                    tags "Deterministic"
                }

                ruleEvaluator = component "Rule Evaluator" {
                    description "Executes deterministic eligibility rules and records individual rule outcomes."
                    technology "Backend Component"
                    tags "Deterministic"
                }

                rulesetLoader -> ruleEvaluator "Provides applicable versioned ruleset"
            }

            claimsWorkflowOrchestrator = container "Claims Workflow" {
                description "Coordinates the end-to-end claim workflow across Document Processing, Eligibility, Post-Eligibility Processing, and the final human decision."
                technology "Workflow Orchestration"
            }


            // =====================================================
            // POST-ELIGIBILITY PROCESSING
            //
            // THIS IS THE MAIN DRILL-DOWN.
            // =====================================================

            postEligibility = container "Post-Eligibility Processing" {
                description "Coordinates insured TPD assessment support and non-insured own-balance processing after eligibility passes."
                technology "Claims Orchestration"


                // -------------------------------------------------
                // ROUTING
                // -------------------------------------------------

                claimPathDeterminer = component "Claim Path Determiner" {
                    description "Determines whether insured TPD assessment support, non-insured own-balance processing, or both apply to the claim."
                    technology "Deterministic"
                }

                groundedClaimSummary = component "Grounded Claim Summary" {
                    description "Combines eligibility, route, grounded evidence, insurance result where applicable, own-balance result, evidence gaps, and provenance for the Trustee's final decision."
                    technology "Decision Support"
                }

                groundedEvidencePack = component "Grounded Evidence Pack" {
                    description "Presents criterion-level supporting, contradicting, missing, and uncertain evidence with citations and provenance. It is evidence, not an automatic decision."
                    technology "Structured Evidence Output"
                }


                // =================================================
                // TPD INSURANCE ASSESSMENT SUPPORT
                // AGENTIC RAG
                // =================================================

                    criteriaLoader = component "TPD Policy & Criteria Loader" {
                        description "Loads the applicable versioned TPD insurance policy wording and assessment criteria."
                        technology "Rules / Policy Retrieval"
                    }

                    sharedEvidenceInvestigation = component "Shared Evidence Investigation Agent" {
                        description "Plans what evidence to find\nCalls retrieval\nEvaluates coverage\nRewrites queries when required"
                        technology "Agentic Evidence Investigation"
                        tags "Agentic,RAG,LLM,SharedEvidenceAgent"
                    }

                    hybridRetriever = component "Hybrid Evidence Retriever" {
                        description "Retrieves claim-scoped evidence using lexical, semantic, and reranking retrieval."
                        technology "Hybrid RAG"
                        tags "RAG"
                    }

                    evidenceEvaluator = component "Evidence Relevance & Coverage Evaluator" {
                        description "Evaluates criterion-level supporting, contradicting, missing, and uncertain evidence."
                        technology "Grounded Evaluation Tool"
                        tags "RAG,LLM"
                    }

                    queryRewriter = component "Adaptive Query Rewriter" {
                        description "Varies a claim-scoped retrieval query when evidence coverage is insufficient."
                        technology "LLM-assisted Tool"
                        tags "RAG,LLM"
                    }

                    searchController = component "Bounded Search Controller" {
                        description "Allows retries only while a useful bounded search remains; otherwise stops with sufficient evidence or EVIDENCE_MISSING."
                        technology "Deterministic Agent Control"
                        tags "Agentic"
                    }

                    groundingAndCitations = component "Grounding + Citations" {
                        description "Enforces source grounding, keeps missing and uncertain evidence explicit, and attaches document, page, region, and policy citations."
                        technology "Deterministic Guardrail and Citation Builder"
                        tags "Guardrail"
                    }

                    sharedEvidenceInvestigation -> hybridRetriever "Calls claim-scoped retrieval"
                    hybridRetriever -> sharedEvidenceInvestigation "Returns reranked evidence candidates"
                    sharedEvidenceInvestigation -> evidenceEvaluator "Evaluates criterion evidence coverage"
                    evidenceEvaluator -> sharedEvidenceInvestigation "Returns supporting, contradicting, missing, and uncertain evidence"
                    sharedEvidenceInvestigation -> queryRewriter "Rewrites query when required"
                    queryRewriter -> sharedEvidenceInvestigation "Returns revised retrieval query"
                    sharedEvidenceInvestigation -> searchController "Submits bounded-search state"
                    searchController -> sharedEvidenceInvestigation "Allows a useful retry when available"
                    searchController -> groundingAndCitations "Stops with grounded evidence or EVIDENCE_MISSING"
                    groundingAndCitations -> groundedEvidencePack "Builds cited grounded evidence pack"

                    criteriaLoader -> sharedEvidenceInvestigation "Provides TPD policy criteria and evidence need"

                    // ---------------------------------------------
                    // TPD AGENTIC FLOW
                    // ---------------------------------------------



                    // ---------------------------------------------
                    // AGENT LOOP
                    //
                    // If evidence remains insufficient:
                    //
                    // rewrite query
                    //      ↓
                    // retrieve
                    //      ↓
                    // evaluate
                    //      ↓
                    // search controller
                    //      ↓
                    // rewrite again if necessary
                    // ---------------------------------------------



                    // ---------------------------------------------
                    // STOP PATH
                    //
                    // Stop when:
                    // - evidence coverage is sufficient
                    // - queries are exhausted
                    // - no meaningful new evidence is found
                    // - search/time budget is reached
                    // ---------------------------------------------

                // =================================================
                // NON-INSURED OWN-BALANCE PROCESSING
                // =================================================

                    conditionReleaseCriteria = component "Condition-of-Release Criteria" {
                        description "Provides the applicable condition-of-release criteria for the member's own-balance assessment."
                        technology "Rules Configuration"
                    }

                    conditionReleaseCriteria -> sharedEvidenceInvestigation "Provides condition-of-release criteria and evidence need"

                // =================================================
                // ROUTE CONNECTIONS
                // =================================================

                claimPathDeterminer -> criteriaLoader "Insured TPD assessment-support path applies"

                claimPathDeterminer -> conditionReleaseCriteria "Non-insured own-balance path applies"
            }

            // =====================================================
            // INTERNAL SUPPORT / DATA SYSTEMS
            //
            // These are INSIDE Claims Intelligence System.
            // =====================================================

            group "Internal Platform & Data Services" {

                fundCoreSystems = container "Fund Core Systems" {
                    description "Authoritative source for member, account, contribution, balance, and insurance information."
                    technology "Fund Systems"
                    tags "Internal Support"
                }


                enterpriseLlm = container "Enterprise LLM Platform" {
                    description "Governance-approved LLM deployment used only where semantic interpretation is required."
                    technology "AWS Bedrock / Fund-Controlled Model"
                    tags "Internal Support"
                }


                tpdPolicyRepository = container "TPD Insurance Policy & Criteria Repository" {
                    description "Stores approved, versioned TPD insurance policy wording and assessment criteria."
                    technology "Versioned Policy & Criteria Repository"
                    tags "Internal Support,Rules"
                }

                claimEvidenceIndex = container "Claim Evidence Index" {
                    description "Claim-scoped index of normalized evidence, retaining document, page, source-region, text, and extraction provenance for retrieval."
                    technology "Hybrid Search Index"
                    tags "Internal Support,Database"
                }

                evidenceReasoningPort = container "Evidence Reasoning Port" {
                    description "Stable provider-neutral interface for approved LLM-assisted evidence reasoning tasks."
                    technology "Internal API"
                    tags "Internal Support"
                }
            }


            // =====================================================
            // AUDIT / EVIDENCE
            // =====================================================

            auditTelemetry = container "Audit & Telemetry" {
                description "Collects workflow audit events, trace metadata, and operational telemetry from every processing stage."
                technology "Event and Telemetry Collection"
                tags "Internal Support"
            }

            auditStore = container "Audit Trace Store" {
                description "Stores evidence, provenance, validation results, retrieval traces, escalations, and assessment outputs."
                technology "Database / Object Storage"
                tags "Database"
            }

            observability = container "Monitoring Platform" {
                description "Monitors workflow health, trace completeness, operational events, and failures using the audit and trace data."
                technology "Monitoring, Alerting, and Dashboards"
                tags "Internal Support"
            }

            dashboardsAndAlerts = container "Dashboards + Alerts" {
                description "Presents operational dashboards and generates alerts from workflow telemetry, traces, and monitoring signals."
                technology "Operational Dashboards and Alerting"
                tags "Internal Support"
            }


            // =====================================================
            // PROVENANCE / AUDIT
            // =====================================================

            nativePdfParser -> auditStore "Stores source page and region provenance"

            ocrService -> auditStore "Stores OCR source region and confidence"

            schemaExtraction -> auditStore "Stores schema extraction provenance and canonical JSON"
            schemaExtraction -> claimEvidenceIndex "Indexes normalized claim evidence with provenance"


            // =====================================================
            // VALIDATION, ELIGIBILITY, AND THE HIGH-LEVEL FLOW
            // =====================================================

            conflictChecker -> claimsAssessor "Escalates missing, conflicting, or low-confidence evidence"
            conflictChecker -> auditStore "Stores validation outcomes"


            // =====================================================
            // SYSTEM-OWNED FACTS
            //
            // Do not re-extract these from documents.
            // =====================================================

            fundCoreSystems -> canonicalFacts "Provides authoritative system-owned facts"


            // =====================================================
            // ELIGIBILITY
            // =====================================================

            canonicalFacts -> ruleEvaluator "Provides merged canonical facts"

            documentProcessing -> eligibilityEngine "Provides validated canonical facts"

            claimsWorkflowOrchestrator -> documentProcessing "Coordinates document processing"

            claimsWorkflowOrchestrator -> eligibilityEngine "Coordinates eligibility"

            ruleEvaluator -> postEligibility "Eligibility passes"

            eligibilityEngine -> postEligibility "Eligibility passes"

            claimsWorkflowOrchestrator -> postEligibility "Coordinates post-eligibility processing"

            ruleEvaluator -> claimsAssessor "Escalates exceptional eligibility case"

            eligibilityEngine -> claimsAssessor "Escalates exceptional eligibility case"


            // =====================================================
            // POST-ELIGIBILITY SUPPORT
            // =====================================================

            postEligibility -> fundCoreSystems "Uses insurance and account information"

            postEligibility -> tpdPolicyRepository "Uses versioned TPD insurance policy and assessment criteria"

            postEligibility -> enterpriseLlm "Uses approved LLM for agentic semantic tasks"

            postEligibility -> auditStore "Stores post-eligibility processing output"

            documentProcessing -> auditStore "Records document-processing trace"

            documentProcessing -> auditTelemetry "Emits document-processing telemetry"

            eligibilityEngine -> auditStore "Records eligibility trace"

            eligibilityEngine -> auditTelemetry "Emits eligibility telemetry"


            // =====================================================
            // TPD AGENTIC RAG - DATA SOURCES
            // =====================================================

            criteriaLoader -> tpdPolicyRepository "Loads applicable TPD insurance policy and criteria"

            sharedEvidenceInvestigation -> canonicalFacts "Uses validated document and authoritative system facts"


            // RAG searches across:
            // - structured canonical facts
            // - source claim evidence
            // - authoritative fund information

            hybridRetriever -> claimEvidenceIndex "Retrieves claim-scoped normalized evidence"


            // =====================================================
            // LLM USE WITHIN AGENTIC RAG
            // =====================================================

            sharedEvidenceInvestigation -> evidenceReasoningPort "Uses approved semantic reasoning capabilities"

            evidenceReasoningPort -> enterpriseLlm "Invokes the approved enterprise LLM"


            // =====================================================
            // TPD AGENT STOP / ESCALATION
            // =====================================================

            groundedEvidencePack -> insuranceAssessor "Provides grounded TPD evidence for insurance assessment"

            groundedEvidencePack -> groundedClaimSummary "Provides evidence, citations, and explicit gaps"

            insuranceAssessor -> groundedClaimSummary "Provides insurance assessment result"

            sharedEvidenceInvestigation -> groundedEvidencePack "Produces grounded evidence after the bounded investigation"

            sharedEvidenceInvestigation -> auditStore "Records criteria, queries, retrieval trace, and stopping outcome"
            groundedEvidencePack -> auditStore "Stores the grounded evidence pack"
            searchController -> auditStore "Records search-budget and stopping outcome"


            // =====================================================
            // OWN BALANCE ROUTE
            // =====================================================

            claimPathDeterminer -> fundCoreSystems "Checks insurance and account route applicability"

            // =====================================================
            // HUMAN REVIEW
            // =====================================================

            claimsAssessor -> canonicalFacts "Approves or corrects claim facts"

            claimsAssessor -> documentProcessing "Returns approved or corrected claim facts"

            groundedClaimSummary -> claimsAssessor "Provides concise decision-support summary"

            claimsWorkflowOrchestrator -> claimsAssessor "Routes workflow for final human decision"

            claimsAssessor -> auditStore "Records review outcome"

            postEligibility -> auditTelemetry "Emits post-eligibility telemetry"

            auditTelemetry -> auditStore "Stores audit trace"

            auditTelemetry -> observability "Provides telemetry and workflow events"

            auditStore -> dashboardsAndAlerts "Provides audit and trace data"

            observability -> dashboardsAndAlerts "Provides monitoring signals"
        }


        // =========================================================
        // CONTEXT RELATIONSHIPS
        // =========================================================

        member -> claimsSystem "Submits disability claim"

        claimsSystem -> member "Requests missing information"

        claimsAssessor -> claimsSystem "Reviews uncertain or conflicting evidence"

        claimsSystem -> claimsAssessor "Routes cases for human review and escalation"

        claimsSystem -> insuranceAssessor "Provides grounded TPD evidence for insurance assessment"

        insuranceAssessor -> claimsSystem "Provides insurance assessment result"


        // Used by detailed/dynamic views.
        member -> intake "Uploads claim documents"
    }



    // =============================================================
    // VIEWS
    // =============================================================

    views {


        // =========================================================
        // 01 - SYSTEM CONTEXT
        //
        // Only people + Claims Intelligence System.
        // Fund Core / OCR / LLM are NOT external systems.
        // =========================================================

        systemContext claimsSystem "01-SystemContext" {

            include member
            include claimsAssessor
            include insuranceAssessor
            include claimsSystem

            autoLayout lr 300 220

            title "Claims Intelligence System - System Context"

            default
        }



        // =========================================================
        // 02 - DRILL-DOWN OVERVIEW
        //
        // This deliberately shows only the main claim journey.
        // Open Document Processing or Post-Eligibility Processing
        // for their implementation detail.
        // =========================================================

        container claimsSystem "02-OverallArchitecture" {

            include documentProcessing
            include eligibilityEngine
            include claimsWorkflowOrchestrator
            include postEligibility
            include claimsAssessor

            autoLayout lr 220 140

            title "Claims Intelligence System - Drill-Down Overview"
        }



        // =========================================================
        // 03 - DOCUMENT PROCESSING DRILL-DOWN
        // =========================================================

        component documentProcessing "03-DocumentProcessing" {

            include intake
            include documentTypeDetector
            include nativePdfParser
            include ocrService
            include schemaExtraction
            include schemaTypeValidator
            include completenessChecker
            include conflictChecker
            include canonicalFacts

            autoLayout lr 220 140

            title "Document Processing - Detailed Architecture"
        }



        // =========================================================
        // 04 - ELIGIBILITY ENGINE DRILL-DOWN
        // =========================================================

        component eligibilityEngine "04-EligibilityEngine" {

            include canonicalFacts
            include rulesetLoader
            include ruleEvaluator
            include postEligibility

            autoLayout lr 220 140

            title "Eligibility Engine - Detailed Architecture"
        }



        // =========================================================
        // 05 - POST-ELIGIBILITY DRILL-DOWN
        //
        // This is deliberately the sole post-eligibility view. The TPD
        // support agent's tools remain implementation detail in the model,
        // so the human decision journey stays readable.
        // =========================================================

        dynamic postEligibility "05-PostEligibilityProcessing" {

            claimPathDeterminer -> criteriaLoader "1a. Insured TPD assessment-support path applies"

            claimPathDeterminer -> conditionReleaseCriteria "1b. Non-insured own-balance path applies"

            criteriaLoader -> sharedEvidenceInvestigation "2a. Provide insurance policy criteria"

            conditionReleaseCriteria -> sharedEvidenceInvestigation "2b. Provide condition-of-release criteria"

            sharedEvidenceInvestigation -> groundedEvidencePack "3. Produce grounded evidence after bounded investigation"

            groundedEvidencePack -> insuranceAssessor "4a. Provide TPD evidence for insurance assessment"

            insuranceAssessor -> groundedClaimSummary "5. Provide insurance assessment result"

            groundedEvidencePack -> groundedClaimSummary "6. Provide grounded evidence and gaps"

            groundedClaimSummary -> claimsAssessor "7. Provide summary for Trustee final decision"

            autoLayout tb 220 140

            title "Post-Eligibility Processing - Assessment and Decision Flow"
        }


        // =========================================================
        // 06 - SHARED EVIDENCE INVESTIGATION DETAIL
        //
        // Dedicated technical view for the shared evidence investigation
        // used by both post-eligibility paths.
        // =========================================================

        dynamic postEligibility "06-SharedEvidenceInvestigationDetail" {

            sharedEvidenceInvestigation -> searchController "1. Submit bounded-search state"

            searchController -> groundingAndCitations "2. Stop with grounded evidence or EVIDENCE_MISSING"

            groundingAndCitations -> groundedEvidencePack "3. Build grounded evidence pack with citations"

            autoLayout tb 220 140

            title "Shared Evidence Investigation Agent - Bounded Evidence Flow"
        }


        // =========================================================
        // 07 - WORKFLOW TRACE AND OBSERVABILITY
        //
        // Independent operational view: workflow stages feed Audit &
        // Telemetry, then trace storage and monitoring, then operations.
        // =========================================================

        dynamic claimsSystem "07-WorkflowTraceAndObservability" {

            claimsWorkflowOrchestrator -> documentProcessing "1. Coordinate document processing"

            claimsWorkflowOrchestrator -> eligibilityEngine "2. Coordinate eligibility"

            claimsWorkflowOrchestrator -> postEligibility "3. Coordinate post-eligibility"

            documentProcessing -> auditTelemetry "4. Emit document-processing telemetry"

            eligibilityEngine -> auditTelemetry "5. Emit eligibility telemetry"

            postEligibility -> auditTelemetry "6. Emit post-eligibility telemetry"

            auditTelemetry -> auditStore "7a. Store audit trace"

            auditTelemetry -> observability "7b. Provide telemetry and workflow events"

            auditStore -> dashboardsAndAlerts "8a. Provide audit and trace data"

            observability -> dashboardsAndAlerts "8b. Provide monitoring signals"

            autoLayout tb 220 140

            title "Claims Workflow - Audit, Telemetry, and Observability"
        }
        // =========================================================
        // STYLES
        // =========================================================

        styles {

            element "Person" {
                shape Person
                background #2f4f85
                color #ffffff
            }


            element "Software System" {
                background #4267b2
                color #ffffff
            }


            // Keep the overall architecture cleaner.
            element "Container" {
                background #5277c3
                color #ffffff
                description false
            }


            element "Component" {
                background #7c9bd8
                color #000000
                description false
            }


            // Internal services stay GREY, but remain
            // inside the Claims Intelligence System boundary.
            element "Internal Support" {
                background #8c8c8c
                color #ffffff
            }


            element "Database" {
                shape Cylinder
            }


            // Highlight the agentic part.
            element "Agentic" {
                background #6554a8
                color #ffffff
            }

            element "SharedEvidenceAgent" {
                description true
            }


            element "LLM" {
                stroke #b49cff
                strokeWidth 3
            }


            element "RAG" {
                stroke #b49cff
                strokeWidth 3
            }


            element "Guardrail" {
                background #7b6040
                color #ffffff
            }


            relationship "Relationship" {
                style solid
                color #aaaaaa
                fontSize 18
            }
        }


        properties {
            "structurizr.sort" "key"
            "structurizr.groups" "true"
        }
    }
}