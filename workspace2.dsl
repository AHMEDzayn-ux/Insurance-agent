workspace "Fund Knowledge RAG" "Enterprise, version-aware and security-isolated knowledge RAG architecture." {

    !impliedRelationships false

    model {

        // =========================================================
        // PEOPLE / EXTERNAL IDENTITY
        // =========================================================

        member = person "Member / Public User" {
            description "Asks questions using member/public fund knowledge only."
        }

        staff = person "Fund Staff" {
            description "Asks questions using member/public knowledge and authorized staff-only knowledge."
        }

        knowledgeAdmin = person "Knowledge Administrator" {
            description "Manages, reviews and publishes approved fund knowledge documents and versions."
        }

        identityProvider = softwareSystem "Enterprise Identity Provider" {
            description "Authenticates fund staff and provides trusted identity, role and group claims."
            tags "External,Security"
        }


        // =========================================================
        // KNOWLEDGE RAG PLATFORM
        // =========================================================

        knowledgeRag = softwareSystem "Fund Knowledge RAG Platform" {
            description "Provides grounded, version-aware question answering over isolated member/public and staff knowledge domains."


            // =====================================================
            // SOURCE CORPORA - SECURITY ISOLATED
            // =====================================================

            memberKnowledgeRepo = container "Member / Public Knowledge Repository" {
                description "Stores authoritative member-accessible policies, guides, FAQs and forms. This corpus is isolated from staff-only knowledge."
                technology "Managed Document Repository / Object Storage"
                tags "Data,MemberDomain"
            }

            staffKnowledgeRepo = container "Staff Knowledge Repository" {
                description "Stores internal procedures, operational guidance and staff-only policy material in a separate security domain."
                technology "Restricted Document Repository / Object Storage"
                tags "Data,StaffDomain,Restricted"
            }


            // =====================================================
            // DOCUMENT LIFECYCLE / VERSION GOVERNANCE
            // Already-decided architecture; detailed metadata schema
            // will be finalised later with chunking.
            // =====================================================

            contentGovernance = container "Knowledge Content Governance" {
                description "Controls document onboarding, review, publication status and supersession. Only approved/published versions are sent to the production RAG build pipeline."
                technology "Knowledge Governance Service"
                tags "Deterministic,Governance"
            }

            versionRegistry = container "Document Version & Policy Registry" {
                description "Stores authoritative document/version identity, effective periods, publication status and supersession relationships used for historical and current policy resolution."
                technology "Metadata Database"
                tags "Data,Registry"
            }


            // =====================================================
            // DOCUMENT PARSING SERVICE
            // Detailed component drill-down below.
            // =====================================================

            documentParsing = container "Structure-Aware Document Parsing" {
                description "Parses each approved document using the simplest reliable strategy and normalizes every parser output into one internally-owned hierarchical document representation."
                technology "Python Parsing Service + Self-hosted Layout Parser"
                tags "Parsing"

                formatRouter = component "Format Router" {
                    description "Deterministically routes by source format. Preserves source-domain and document-version context throughout parsing."
                    technology "Deterministic Python"
                    tags "Deterministic"
                }

                nativeSourceParser = component "Native Structured Source Parser" {
                    description "Parses structure directly when authoritative source formats are available, e.g. DOCX headings/tables/lists, HTML DOM structure, XML or Markdown. Avoids unnecessary PDF conversion."
                    technology "python-docx / HTML DOM / XML Libraries"
                    tags "Deterministic"
                }

                pdfStrategySelector = component "PDF Parse Strategy Selector" {
                    description "Inspects PDFs for embedded text and layout complexity, then chooses a lightweight native-text path, a layout-aware path, or OCR for scanned/image-only content."
                    technology "Deterministic Heuristics"
                    tags "Deterministic"
                }

                lightweightPdfParser = component "Lightweight Native PDF Parser" {
                    description "Extracts text blocks, pages, coordinates and available layout information from simple machine-readable PDFs without OCR or expensive layout models."
                    technology "PyMuPDF / pdfplumber"
                    tags "Deterministic"
                }

                layoutParserPort = component "Layout-Aware Parser Port" {
                    description "Stable internal contract for complex PDF and OCR/layout parsing so downstream RAG components do not depend directly on a specific parsing vendor or library."
                    technology "Application Port"
                    tags "Port"
                }

                unstructuredAdapter = component "Self-hosted Unstructured Adapter" {
                    description "Implements the layout-aware parsing contract using self-hosted Unstructured. Handles complex layouts, typed elements and table-aware extraction; OCR-capable mode is used only when required."
                    technology "Self-hosted Unstructured"
                    tags "Adapter,InternalSupport"
                }

                structuralNormalizer = component "Structural Normalizer" {
                    description "Maps native-parser, PDF-parser and layout-parser outputs into the platform-owned canonical document model while preserving authoritative source wording and ordering."
                    technology "Deterministic Python"
                    tags "Deterministic"
                }

                parseQualityValidator = component "Parse Quality Validator" {
                    description "Checks extraction completeness and structural plausibility: meaningful text, page coverage, reading order, clause/heading continuity, tables, repeated headers/footers and missing/corrupted regions."
                    technology "Deterministic Validation"
                    tags "Deterministic"
                }

                fallbackController = component "Parser Fallback Controller" {
                    description "Escalates poor lightweight parses to a stronger layout-aware/OCR strategy. Unresolved parsing failures are quarantined rather than silently indexed."
                    technology "Deterministic Control"
                    tags "Deterministic"
                }

                parsingExceptionQueue = component "Parsing Exception Queue" {
                    description "Holds documents whose structure cannot be parsed reliably after bounded fallback, for administrator review or corrected source acquisition."
                    technology "Review Queue"
                    tags "Human"
                }


                // ----- Parsing flow -----

                formatRouter -> nativeSourceParser "DOCX / HTML / XML / Markdown"
                formatRouter -> pdfStrategySelector "PDF"
                formatRouter -> layoutParserPort "Image / scan"

                pdfStrategySelector -> lightweightPdfParser "Simple machine-readable PDF"
                pdfStrategySelector -> layoutParserPort "Complex layout or scan/OCR path"

                layoutParserPort -> unstructuredAdapter "Uses implementation"

                nativeSourceParser -> structuralNormalizer "Structured elements"
                lightweightPdfParser -> structuralNormalizer "Text + page/layout blocks"
                unstructuredAdapter -> structuralNormalizer "Typed/layout-aware elements"

                structuralNormalizer -> parseQualityValidator "Canonical candidate document"

                parseQualityValidator -> fallbackController "Low parse quality"
                fallbackController -> layoutParserPort "Retry with stronger strategy"
                fallbackController -> parsingExceptionQueue "Still unresolved"
            }


            // =====================================================
            // CANONICAL PARSED ARTIFACTS - CORPORA REMAIN ISOLATED
            // Persisting parsed artifacts supports reproducibility,
            // re-chunking, and parser upgrades without re-reading source.
            // =====================================================

            memberCanonicalDocs = container "Member Canonical Document Store" {
                description "Stores accepted hierarchical parsed representations for member/public documents, including structure, tables, ordering and source provenance."
                technology "Structured Artifact Store"
                tags "Data,MemberDomain"
            }

            staffCanonicalDocs = container "Staff Canonical Document Store" {
                description "Stores accepted hierarchical parsed representations for staff-only documents in the restricted staff security domain."
                technology "Restricted Structured Artifact Store"
                tags "Data,StaffDomain,Restricted"
            }


            // =====================================================
            // OFFLINE RAG BUILD PIPELINE
            // These are intentionally high-level for now.
            // We will engineer each stage one-by-one next.
            // =====================================================

            chunking = container "Chunking & Metadata Enrichment" {
                description "PROVISIONAL PIPELINE STAGE. Converts canonical document structure into retrieval units and attaches inherited document/version metadata plus chunk-level structural metadata. Strategy will be engineered next."
                technology "TBD"
                tags "Provisional"
            }

            embeddings = container "Embedding Generation" {
                description "PROVISIONAL PIPELINE STAGE. Generates semantic representations for approved retrieval units. Model and deployment strategy are not yet finalised."
                technology "TBD"
                tags "Provisional"
            }

            memberKnowledgeIndex = container "Member Knowledge Index" {
                description "Dedicated search/vector index containing only approved member/public retrieval units. It is physically/logically isolated from the staff index."
                technology "Dedicated Search + Vector Index"
                tags "Data,Index,MemberDomain"
            }

            staffKnowledgeIndex = container "Staff Knowledge Index" {
                description "Dedicated restricted search/vector index containing only approved staff retrieval units. It is not reachable from the member Q&A path."
                technology "Dedicated Restricted Search + Vector Index"
                tags "Data,Index,StaffDomain,Restricted"
            }


            // =====================================================
            // ONLINE Q&A ENTRY POINTS - SECURITY ISOLATED
            // Detailed query/retrieval internals will be engineered later.
            // =====================================================

            memberQa = container "Member Knowledge Q&A" {
                description "Member/public RAG query pipeline. Can resolve versions and retrieve only from the dedicated member knowledge index. Detailed retrieval/generation design is intentionally deferred."
                technology "RAG Application"
                tags "MemberDomain,Provisional"
            }

            staffQa = container "Staff Knowledge Q&A" {
                description "Authenticated staff RAG query pipeline. Can retrieve from the restricted staff index and, when useful, the member/public index. Detailed retrieval/generation design is intentionally deferred."
                technology "Restricted RAG Application"
                tags "StaffDomain,Restricted,Provisional"
            }

            authorizationService = container "Staff Authorization Service" {
                description "Enforces staff identity/role authorization before the staff-only retrieval path can execute. Security is not implemented as a vector metadata filter."
                technology "RBAC / ABAC Authorization"
                tags "Security,Restricted"
            }
        }


        // =========================================================
        // DOCUMENT LIFECYCLE / PUBLICATION
        // =========================================================

        knowledgeAdmin -> contentGovernance "Reviews and publishes knowledge"

        contentGovernance -> versionRegistry "Registers approved versions and effective periods"
        contentGovernance -> memberKnowledgeRepo "Publishes member/public source versions"
        contentGovernance -> staffKnowledgeRepo "Publishes staff-only source versions"


        // =========================================================
        // PARSING INPUTS
        // Only approved/published versions enter this pipeline.
        // =========================================================

        memberKnowledgeRepo -> documentParsing "Approved member/public document version"
        staffKnowledgeRepo -> documentParsing "Approved staff document version"
        versionRegistry -> documentParsing "Version + publication context"

        parseQualityValidator -> memberCanonicalDocs "Accepted member/public canonical document"
        parseQualityValidator -> staffCanonicalDocs "Accepted staff canonical document"

        knowledgeAdmin -> parsingExceptionQueue "Reviews unresolved parsing exception"


        // =========================================================
        // OFFLINE BUILD PIPELINE
        // Separate stores/indexes preserve corpus isolation.
        // =========================================================

        memberCanonicalDocs -> chunking "Member/public canonical documents"
        staffCanonicalDocs -> chunking "Staff canonical documents"

        chunking -> embeddings "Retrieval units"

        embeddings -> memberKnowledgeIndex "Indexes member/public embeddings and lexical fields"
        embeddings -> staffKnowledgeIndex "Indexes staff-only embeddings and lexical fields"


        // =========================================================
        // ONLINE MEMBER Q&A
        // No relationship exists from memberQa to staffKnowledgeIndex.
        // =========================================================

        member -> memberQa "Asks member/public policy question"
        memberQa -> versionRegistry "Resolves applicable policy/version scope"
        memberQa -> memberKnowledgeIndex "Retrieves member/public knowledge only"


        // =========================================================
        // ONLINE STAFF Q&A
        // =========================================================

        staff -> identityProvider "Authenticates"
        identityProvider -> staffQa "Provides authenticated identity claims"
        staff -> staffQa "Asks staff knowledge question"

        staffQa -> authorizationService "Checks staff authorization"
        authorizationService -> staffKnowledgeIndex "Authorizes restricted retrieval path"

        staffQa -> versionRegistry "Resolves applicable policy/version scope"
        staffQa -> staffKnowledgeIndex "Retrieves authorized staff knowledge"
        staffQa -> memberKnowledgeIndex "May also retrieve member/public knowledge"
    }


    views {

        // =========================================================
        // OVERALL KNOWLEDGE RAG PIPELINE
        // =========================================================

        container knowledgeRag "KnowledgeRAGOverall" {
            include member
            include staff
            include knowledgeAdmin
            include identityProvider

            include memberKnowledgeRepo
            include staffKnowledgeRepo
            include contentGovernance
            include versionRegistry

            include documentParsing
            include memberCanonicalDocs
            include staffCanonicalDocs
            include chunking
            include embeddings
            include memberKnowledgeIndex
            include staffKnowledgeIndex

            include memberQa
            include staffQa
            include authorizationService

            autolayout tb
            title "Fund Knowledge RAG - Overall Architecture"
        }


        // =========================================================
        // DETAILED DOCUMENT PARSING DRILL-DOWN
        // =========================================================

        component documentParsing "DocumentParsingDrilldown" {
            include memberKnowledgeRepo
            include staffKnowledgeRepo
            include versionRegistry

            include formatRouter
            include nativeSourceParser
            include pdfStrategySelector
            include lightweightPdfParser
            include layoutParserPort
            include unstructuredAdapter
            include structuralNormalizer
            include parseQualityValidator
            include fallbackController
            include parsingExceptionQueue

            include memberCanonicalDocs
            include staffCanonicalDocs
            include knowledgeAdmin

            autolayout tb
            title "Knowledge RAG - Structure-Aware Document Parsing"
        }


        // =========================================================
        // CORPUS / SECURITY ISOLATION VIEW
        // =========================================================

        container knowledgeRag "KnowledgeSecurityDomains" {
            include member
            include staff
            include identityProvider
            include authorizationService

            include memberKnowledgeRepo
            include staffKnowledgeRepo
            include memberKnowledgeIndex
            include staffKnowledgeIndex
            include memberQa
            include staffQa

            autolayout tb
            title "Knowledge RAG - Member and Staff Security Domains"
        }


        styles {

            element "Person" {
                shape Person
                background #08427B
                color #FFFFFF
            }

            element "Software System" {
                background #1168BD
                color #FFFFFF
            }

            element "Container" {
                background #438DD5
                color #FFFFFF
            }

            element "Component" {
                background #85BBF0
                color #000000
            }

            element "External" {
                background #777777
                color #FFFFFF
            }

            element "Data" {
                shape Cylinder
            }

            element "MemberDomain" {
                background #4F7F5F
                color #FFFFFF
            }

            element "StaffDomain" {
                background #5B6F9A
                color #FFFFFF
            }

            element "Restricted" {
                stroke #8A3B3B
                strokeWidth 4
            }

            element "Security" {
                background #8A6534
                color #FFFFFF
            }

            element "Parsing" {
                background #41788A
                color #FFFFFF
            }

            element "Port" {
                background #6D597A
                color #FFFFFF
            }

            element "Adapter" {
                background #8A6D8F
                color #FFFFFF
            }

            element "Provisional" {
                opacity 70
            }
        }
    }
}
