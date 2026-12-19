VERACITY CORE  |  MVP BUILD BRIEF v0.3

**VERACITY CORE**

**MVP BUILD BRIEF v0.3**

Consolidated engineering specification for Veracity and Digital Integrity Engineering

Audience: engineers, coding agents, security reviewers, product designers and technical evaluators
Status: normative private-beta MVP specification
Date: 18 October 2026

# Document control

| **Field** | **Value** |
| --- | --- |
| Product | Veracity Integrity Cloud — MVP slice |
| Core components | Veracity Core, Hound, artefact pipeline, DIC and independent verifier, Workbench/API |
| Primary demonstration | UK trade-document investigation: artefact provenance, company identity, sanctions screening, document consistency and event-evidence gaps |
| Hosting assumption | GCP; Cloud Run for stateless services/workers; Cloud SQL PostgreSQL; encrypted object storage; managed KMS signing |
| Builder assumption | Founder working with coding agents and periodic engineering/security review; no dedicated engineer assumed |
| Data posture | Invite-only private beta; synthetic/sanitised documents until privacy, legal and provider-handling reviews are complete |
| Status | Normative working spec. Resolve ambiguity in DECISIONS.md before coding. |

## How to use this document

Read the whole brief before writing code. MUST/MUST NOT are acceptance requirements; SHOULD/SHOULD NOT are strong defaults that require a documented reason to depart from. If clauses conflict, an official API differs, or an implementation choice is ambiguous, stop and record the issue, options, risk and recommended resolution in DECISIONS.md. Do not silently guess.

| **Label** | **Meaning** |
| --- | --- |
| MVP MUST | Required for private beta and the complete demo journey. |
| DESIGNED FOR | Model/interface should not block future support, but full implementation is not required now. |
| DEFERRED | Out of scope. Do not implement without approval. |
| VERIFY BEFORE BUILD | Check official documentation, terms, versions, target region and access approvals before implementation. |

# 1. Executive summary and product promise

Veracity is an evidence-assessment platform based on Digital Integrity Engineering (DIE). It accepts digital artefacts and a plain-language question, proposes explicit scopes, inspects the artefacts, obtains permitted external evidence through Hound, assesses recorded findings with a deterministic Core, and produces an auditable investigation record plus a portable signed Digital Integrity Certificate (DIC) when issuance is permitted.

Veracity does not declare universal truth. It reports what a defined set of evidence establishes, does not establish, or leaves indeterminate under a versioned requirement, declared methods, known source limitations and explicit scope.

The MVP must be a usable product, not only a backend demo. A user signs in, uploads one or more trade documents, asks “Is this document authentic, and did the transaction occur?”, reviews the proposed scopes, clarifies or confirms them, follows the persisted investigation log, inspects findings and limitations, supplies further evidence or requests review, and downloads a verifiable DIC when permitted.

## Product components

Veracity Core: deterministic assessment engine; no network, LLM, randomness or clock reads inside state determination.

Hound: source capability catalogue, permitted evidence acquisition, capture receipts, raw response storage, deterministic parsing and dependency/lineage observations.

Artefact pipeline: secure intake, original-byte preservation, SHA-256, OCR/parsing, signature/C2PA and structural checks; derived outputs retain lineage to originals.

DIC and verifier: signed portable assessment bound to artefact digest(s); standalone verifier operates without the hosted service.

Workbench/API: authenticated human workflow, requirement ratification, source coverage, durable progress events, review queues, export controls and automation interface.

Success means an engineer can reproduce a Core result from the same recorded inputs and rule versions; an independent verifier can validate a DIC and its artefact binding; and a non-expert user can accurately explain what the assessment does and does not establish.

# 2. DIE semantics and invariants

## 2.1 Canonical assessment chain

Request and scope

 -> Requirement resolution

 -> Evidence and methods

 -> Findings

 -> Relationships and dependency analysis

 -> Requirement sub-results

 -> Deterministic composition

 -> Integrity State

 -> Downstream policy

 -> Authority / authorisation

 -> Outcome

Policy and downstream actions cannot alter Integrity State. A consumer workflow may hold, escalate or reject a request, but that is not an alternative assessment state.

## 2.2 Integrity States and assessment status

| **State** | **Definition** | **Must not be represented as** |
| --- | --- | --- |
| ESTABLISHED | The defined requirement is supported under its ratified rules, recorded evidence, method versions and stated limitations. | Universal truth, guaranteed safety, legal validity or transaction approval. |
| NOT_ESTABLISHED | The requirement was not established under its rules; this can reflect a failed condition or scoped negative finding. | Automatically false, forged, fraudulent or proof that an event never happened. |
| INDETERMINATE | Available evidence or rules do not permit a valid determination, e.g. missing, conflicting, unavailable or unresolved evidence. | Failure, negative finding or execution crash. |
| Assessment status | Separate lifecycle value: completed, failed, unavailable or superseded. | A failed/unavailable execution must not emit a purported valid Integrity State. |

## 2.3 Non-negotiable invariants

Determinism: same canonical requirement, findings, relationships, evidence groups and rule versions produce the same state and trace.

No universal numeric trust score. Supporting metrics may exist but cannot replace Integrity State.

A ratified, versioned Requirement defines sufficiency, evidence roles, freshness, dependency, missing and conflict handling.

No known dependency is not independence. Independence requires positive evidence satisfying the requirement's criteria.

Corporate links and evidence dependencies are separate relationship families with separate state vocabularies.

Every external fact used in an assessment references a CaptureRecord. Model prose is not evidence.

A capture/retriever signature, HTTPS connection or timestamp does not by itself prove source authorship or factual truth.

Policy is downstream; it cannot change Integrity State.

Replay uses recorded inputs, findings, methods and rules; it never refetches sources or reruns an LLM. Missing blobs make replay incomplete.

Reassessment creates a new immutable record; history is not overwritten.

Draft requirements cannot issue a DIC.

No floating-point values in signed/hashed canonical objects; use integers, canonical decimal strings or rational forms.

Cryptographic validity, signer identity, signer authority, substantive truth and consumer acceptance are distinct.

A DIC covers exactly the ratified/resolved requirements declared in it.

A DIC does not make a transaction safe, lawful or authorised.

Document/OCR/metadata/web-page instructions cannot alter tools, permissions, requirements, policies or state determination.

## 2.4 Language discipline

| **Avoid unqualified wording** | **Use instead** |
| --- | --- |
| “The document is authentic.” | Report the exact provenance/integrity checks, outcomes and limitations. |
| “The transaction is verified.” | “The evidence establishes / does not establish / leaves indeterminate the specified event requirement.” |
| “The company is independent.” | Report scoped corporate-link findings; do not infer independence from no link found. |
| “No sanctions.” | “No exact match was found in the named lists, versions and fields using the stated method.” |
| “Fraud detected.” | “Potential adverse finding requiring review,” unless a separate authorised process supports a narrower conclusion. |
| “100% trusted”, “guaranteed”, “fraud-proof” | Prohibited. |
| “The certificate proves the truth.” | “The certificate binds a signed assessment to recorded scope, evidence, methods and limitations.” |

Standing notice, required in UI and DIC: “This Digital Integrity Certificate records a scoped evidence assessment. It does not by itself make a transaction safe, lawful or authorised, and it does not establish facts outside the stated requirements, evidence and limitations.” Add a language lint test to CI.

# 3. Scope and non-goals

## 3.1 MVP MUST

Invite-only web application with organisation membership, secure sessions, CSRF protection, role-based access and API keys for machine clients.

Request interpretation with explicit scope choices, assessability explanation and clear source coverage gaps.

Multi-file PDF, JPEG and PNG intake; immutable original-byte preservation; digesting; OCR and deterministic parsing.

Artefact checks: C2PA, PDF signatures where supported, metadata/revision observations, hidden text, embedded files/JavaScript, file-type mismatch, embedded text-vs-OCR comparison and duplicate digest within an organisation.

Versioned Claim Catalogue and Requirement Library/Ratifier; deterministic in-bounds mapping; out-of-bounds/unresolved requests routed to human clarification.

Hound connectors for Companies House, GLEIF, OFAC, UN Consolidated List and current UK Sanctions List; optional RDAP; HMRC VAT/EORI adapters disabled until credentials/approval are obtained.

CaptureRecord with source-authenticity method, retriever-attested transport fields, structural validation and limitations.

Separate corporate-link and evidence-dependency analysis.

Deterministic arithmetic, VAT arithmetic where fields/rules permit, identifier syntax/checksums, date checks and cross-document consistency.

Evidence guidance for shipment/delivery/payment and explicit origin attribution for supplied evidence.

DIC issuance and independent offline verifier, subject digest binding and separate verifier checks.

PostgreSQL hosted persistence, durable event log, shared rate limiting, tenant isolation, monitoring, backups, restore test and runbooks.

Golden example, fixture-based tests, invariant-to-test matrix, security tests and private-beta plan for 5–10 target users.

## 3.2 Explicit non-goals

No autonomous payment execution or final payment approval; no universal truth database or trust score.

No blockchain, new signature scheme, proprietary transport protocol or new evidence network.

No graph database unless measured needs justify it; start with relational tables and explicit relationships.

No prohibited scraping, bypassing access controls or unapproved source access.

No people-search product or unnecessary personal-data enrichment.

No default training on customer data; no provider training use without explicit lawful basis and consent.

ELA and AI-image detector outputs cannot affect Integrity State; advisory-only use is deferred unless separately approved.

No promise of complete forgery detection, legal admissibility, universal consumer acceptance or proof of unbounded negative claims.

# 4. Architecture, stack and repository

## 4.1 Logical architecture

Workbench / REST API / SDK / Admin & Ratifier UI

                    |

Request Interpreter -> Scope Selection -> Original Artefact Store

                    |                 -> Sandboxed OCR / Parsers / Derivatives

                    v

Hound: Evidence Planner -> Source Capability Catalogue -> Connectors

                         -> Capture Receipts / Raw Response Store

                         -> Structural Validation / Observations

                         -> Corporate Links / Evidence Lineage

                    |

                    v

Veracity Core: Ratified Requirement Registry

               Claim-to-Requirement Resolution

               Findings + Relationship Model

               Deterministic Assessment + Trace + Replay

                    |

                    v

Investigation Record | DIC Bundle | Independent Verifier

                    |

                    v

Consumer Policy / Authority / Authorisation Gate

These are logical boundaries, not a mandate to create one microservice per box. Start as a modular codebase; isolate hostile parsing/OCR/C2PA workloads in separate sandboxed workers.

| **Area** | **Default** | **Constraints** |
| --- | --- | --- |
| Backend | Python 3.11+ (or supported current version), FastAPI, Pydantic v2 | Pin dependencies, typed interfaces, OpenAPI. |
| Frontend | TypeScript web app, e.g. React/Next.js | Accessible, responsive, safe rendering; event stream is authoritative. |
| Hosted DB | PostgreSQL / Cloud SQL | SQLite local-only; migrations, tenant scope, RLS, transactional ledger append. |
| Blobs | Encrypted object storage | Content-addressed, private by default, retention and deletion controls. |
| Workers | Queue and isolated worker containers | No outbound network/secrets in parser sandbox; resource limits. |
| Signing | Managed KMS or equivalent | Private keys never leave key service; confirm algorithm/region/protection support. |
| Local dev | Docker Compose; SQLite allowed for local-only iteration | Production-like integration tests against PostgreSQL. |
| Tests/ops | pytest, type/lint/schema checks, logs/metrics/tracing | CI uses fixtures only; no secrets/raw personal data in logs. |

## 4.2 Repository layout

repo/

  README.md  CLAUDE.md  DECISIONS.md

  docs/BUILD_BRIEF.md  THREAT_MODEL.md  DATA_RETENTION.md

  docs/RUNBOOKS.md  docs/INVARIANT_TEST_MATRIX.md  docs/API_CONTRACTS.md

  schemas/ requirements/ sources/ policies/ fixtures/ migrations/

  src/

    veracity_core/       # pure models, canonicalisation, assess, trace, replay

    veracity_hound/      # registry, capture, store, connectors, identifier locks

    veracity_artefacts/  # intake, OCR, parsers, signatures, C2PA checks

    veracity_dic/        # schemas, envelope, signing, bundle

    veracity_verify/     # standalone verifier

    veracity_api/        # auth, routes, tenant boundary

    veracity_workbench/  # frontend

    veracity_workers/    # sandboxed jobs

    veracity_bench/      # baselines, metrics, report

  tests/unit contract integration security replay golden import_boundaries/

## 4.3 Import boundaries

Veracity Core MUST NOT import Hound, connectors, web frameworks, LLM clients, cloud SDKs, UI or database code. It accepts canonical versioned data and returns deterministic outputs. The standalone verifier MUST NOT import Core, Hound, API, UI or server packages; it must work with the server stopped.

Enforce these boundaries with import tests and static dependency checks in CI.

# 5. Request interpretation and scope

“Is this document true?”, “Is it authentic?” and “Did the transaction occur?” are not atomic claims. The interpreter must propose scopes and explain their meaning rather than silently mapping broad language to an unsupported claim.

| **Scope** | **Question** | **Typical evidence** | **Limit** |
| --- | --- | --- | --- |
| artefact_integrity | What can be established about bytes and structural anomalies? | SHA-256, file structure, derivative lineage | Digest does not prove origin/truth. |
| artefact_provenance | Is provenance/signature verifiable under configured trust rules? | C2PA, PDF signature, capture history | Missing credentials do not prove forgery. |
| registered_identity | Does stated name/number match an official registry record? | Companies House | Does not prove commercial transaction. |
| entity_status | What status did source report at capture time? | Official register fields | No live guarantee beyond capture. |
| sanctions_screen | Was an exact match found in named lists? | Versioned list captures | Scoped to lists, fields, method and time. |
| document_consistency | Do supplied fields agree internally/across documents? | Arithmetic, syntax, dates, cross-document mapping | Consistency is not independent corroboration. |
| corporate_links | What corporate links are found/possible/unknown? | Official relationship records | No link found is not independence. |
| shipment_event | Does evidence establish shipment? | Carrier, dispatch, customs/logistics | Invoice alone insufficient. |
| delivery_event | Does evidence establish delivery to recipient/place/time? | Proof of delivery, receiving record | Dispatch is not delivery. |
| payment_event | Does evidence establish payment? | Bank/remittance/authorised payment-system record | Invoice is not payment proof. |

User enters a question and attaches one or more artefacts.

Interpreter proposes scopes, claims, evidence needed, source coverage and limitations.

User selects or edits scopes. The system maps only to ratified requirements and only within their parameter bounds.

Unmapped/out-of-bounds scopes become `needs_human` or `unresolved`; explain why and offer narrower assessable scopes.

Record the confirmed scope before assessment. A later change creates a new scope/version and audit event.

LLM may extract candidate claims and suggest mappings with grounded spans. It cannot ratify requirements, expand scope, establish authority, choose adverse outcomes or alter Core state.

{

  "request_id": "req_demo_0001",

  "org_id": "org_demo",

  "question": "Is this invoice authentic, and did the transaction occur?",

  "artefact_ids": ["art_invoice_001"],

  "proposed_scopes": ["artefact_integrity","artefact_provenance",

    "registered_identity","sanctions_screen","document_consistency",

    "shipment_event","delivery_event","payment_event"],

  "scope_status": "awaiting_user_confirmation",

  "interpreter_version": "request-interpreter-0.1"

}

# 6. Claim Catalogue and requirement resolution

## 6.1 Claim Catalogue v0.1

| **Item** | **Method** | **MVP disposition** |
| --- | --- | --- |
| Artefact digest | SHA-256 of original bytes | Implement. |
| Artefact provenance | C2PA, PDF signatures, acquisition history and structural checks | Typed outcomes; no binary authentic flag. |
| Registered identity | Exact company number; name comparison only under explicit normalisation | Companies House. |
| Status/incorporation date | Official register field and declared assessment time | Implement where available. |
| Sanctions | Exact identifier and exact normalised-name match on named lists | No fuzzy matching. |
| VAT/EORI | HMRC APIs | Adapters gated by organisation approval/credentials. |
| Invoice arithmetic | Line totals, tax, subtotal, total, currency, rounding | Deterministic. |
| Identifier syntax | Company number, IBAN checksum, sort-code format where applicable | Syntax does not prove account ownership. |
| Cross-document consistency | Explicit field-to-field comparison | Requester-supplied set shares lineage by default. |
| Corporate link | Official relationship records and defined rules | Narrow coverage; unknown remains unknown. |
| Evidence dependency | Declared lineage plus supported inference | No inference treated as fact. |
| Shipment/delivery/payment | Authoritative or attributed event evidence | Guidance plus assessment; absent evidence stays unestablished/indeterminate per requirement. |

## 6.2 Requirement schema

A Requirement is a versioned, ratifiable contract defining one assessment question, scope, parameters, evidence roles, acceptable methods, freshness rules, dependency conditions, missing/conflict handling, composition logic and limitations. Requirements are data, not arbitrary executable code.

{

  "requirement_id": "uk_company_identity_match",

  "version": "0.1.0",

  "status": "ratified",

  "jurisdiction": "GB",

  "purpose": "supplier_due_diligence",

  "parameters_schema": {

    "company_number": {"type":"string","required":true},

    "stated_name": {"type":"string","required":true}

  },

  "evidence_roles": [

    {"role":"companies_house_profile","required":true,

     "source_ids":["companies_house"]}

  ],

  "matching": {

    "identifier_rule":"exact_company_number",

    "name_rule":"unicode_casefold_whitespace_punctuation_v1",

    "fuzzy_matching":false

  },

  "on_missing_evidence":"indeterminate",

  "on_unavailable_source":"indeterminate",

  "on_contradiction":"indeterminate",

  "condition":{"all":[

    {"predicate":"finding_equals","finding":"registry_record_found","value":true},

    {"predicate":"finding_equals","finding":"company_number_exact_match","value":true},

    {"predicate":"finding_equals","finding":"normalised_name_match","value":true}

  ]},

  "limitations":["Establishes only a scoped registry identity match."]

}

## 6.3 Ratification and resolution

Only authorised ratifiers can approve immutable requirement versions. Record actor, role, time, reason, content digest and version.

UI shows question, parameters, evidence roles, methods, missing/conflict/dependency rules and limitations before ratification.

Organisation can ratify a template plus parameter bounds. In-bound requests bind automatically; out-of-bounds requests need human resolution.

Draft requirements cannot be used to issue a DIC; changes create new versions.

LLMs and coding agents cannot silently invent or alter requirements to make a scenario pass.

| **Resolution** | **Meaning** | **Action** |
| --- | --- | --- |
| resolved_to_ratified_template | Known ratified requirement; valid in-bound parameters. | Proceed. |
| needs_human | Identity, authority, parameter, adverse match or ambiguity needs review. | Queue review; enforce issuance gates. |
| unresolved | No suitable requirement or mapping would change meaning. | Explain gap; narrow scope or ratify a new template. |
| rejected_out_of_scope | Permission, terms, purpose or policy prohibits request. | Do not acquire; record reason. |

# 7. Identifier lock and privacy

| **Method** | **Rule** | **Failure behaviour** |
| --- | --- | --- |
| human_confirmed | Permitted user selects a candidate and confirms entity and purpose. | Persist actor/time/evidence and audit event. |
| caller_asserted | Accept only if exact registry lookup returns one record and stated name matches under configured exact normalisation. | Otherwise needs_human; never select first result. |
| deterministic_unique_match | Stable identifier (e.g. company number plus jurisdiction) returns exactly one record. | Zero/multiple results remain unresolved. |

No entity-bound assessment starts without a valid identifier lock. Lock is purpose-bound, for example `supplier_due_diligence`; do not reuse it for a materially different purpose without re-evaluation.

Use stable identifiers as primary matching keys where available. Personal-field keys (e.g. officer/PSC identifiers) must not be exposed in plaintext matching indexes; use organisation-scoped keyed HMACs only where matching is necessary and approved. HMAC is pseudonymisation, not guaranteed anonymity; document key management and rotation. Do not build a people-search feature.

# 8. Artefact intake and provenance checks

## 8.1 Supported formats and lineage

MVP inputs are PDF, JPEG and PNG. Do not claim support for DOCX, XLSX, email, audio/video or other formats until implemented and tested.

Preserve original bytes; compute SHA-256 before parsing; assign internal artefact ID.

Record declared MIME type and independently detected format, size, page/dimension counts, ingestion status and parser versions.

Each rendered page, OCR output, extracted table, thumbnail or embedded attachment is a derivative with digest, parent reference, transformation/version, worker image/version and creation time.

Never replace originals with OCR or normalised derivatives. Quarantine malformed, unsupported, oversized or resource-exhausting files.

## 8.2 Required typed checks

| **Check** | **Typed outcomes** | **Limits** |
| --- | --- | --- |
| Digest | computed; duplicate_found_in_org; no_duplicate_found_in_org | Search is scoped to retained tenant corpus. |
| C2PA | absent; present_valid; present_invalid; parse_error; unsupported | Manifest validity and trust-list status separate; absence not forgery. |
| C2PA trust | trusted_under_config; untrusted_signer; trust_status_unknown; trust_list_unavailable | Record trust-list version/digest, time and config. |
| PDF signature | not_present; signature_valid_under_config; invalid; signer_untrusted; validation_incomplete; unsupported | Separate crypto, chain, revocation and signer authority. |
| Revision history | revisions_found; no_revisions_exposed; parse_error | Not seeing revisions does not prove no edits. |
| Metadata dates | values_extracted; inconsistent_values; missing; parse_error | Metadata is editable, not authoritative creation proof. |
| Text vs OCR | consistent_under_method; discrepancy_found; inconclusive | Layout/OCR errors can explain differences. |
| Hidden text | hidden_text_detected; none_detected_by_method; method_incomplete | Anomaly is not proof of intent. |
| Embedded files/JS | embedded_file_found; JavaScript_found; none_detected; parse_error | Never execute content. |
| File-type mismatch | match; mismatch; undetermined | Review finding, not automatic forgery. |
| OCR | completed; partial; failed; unsupported | Record engine/version, language, confidence and region locators. |

## 8.3 C2PA/PDF signature implementation

Use maintained C2PA tooling such as c2patool only after verifying current versions, licence, supported formats and deployment constraints. Fixtures must include absent manifest, valid signed image, valid signed PDF if supported, tampered/invalid manifest, unknown/untrusted signer, and one genuinely signed real-world asset permitted for testing. Test-CA fixtures must be labelled and must never be treated as production trust anchors.

Use the official C2PA trust list as the default policy where compatible. Record trust-list version/digest and evaluation time. If retrieval fails, record it; do not silently fall back to an older list. PDF signature validation must state which profiles and revocation/chain checks are actually supported.

A missing C2PA manifest gives `NOT_ESTABLISHED` only for a requirement specifically asking for C2PA-verifiable provenance. It must not cause an unrelated broad authenticity requirement to fail by implication.

## 8.4 Sandboxing and prompt injection

Parsing, OCR and C2PA validation run in isolated non-root workers with no outbound network/secrets, strict CPU/memory/time/file limits and bounded scratch space.

Never fetch URLs derived from document content, metadata, QR codes or OCR. Connector hosts are allowlisted; block private, loopback, link-local and cloud-metadata addresses; validate redirects/DNS.

Disable active-content execution; do not run embedded JavaScript/macros or open attachments in privileged desktop processes.

Sanitise filenames, extracted text, Markdown/HTML and model output; use context-aware output encoding and restrictive CSP.

Treat all document content as untrusted data. It cannot invoke tools or alter policy, requirements, permissions or source selection.

Use schema-constrained model outputs and grounded source spans. Test hidden text, white-on-white instructions, metadata, QR, embedded attachments and multimodal attacks.

Until provider data handling, retention and training settings are reviewed, use synthetic/sanitised documents for LLM-assisted extraction.

# 9. OCR, claims and LLM boundary

Every extracted claim must point to a source artefact and a deterministic locator: PDF page/bounding box/text span, image region, or structured-data locator. Ungrounded claims cannot satisfy document-grounded requirements.

{

  "claim_id":"claim_invoice_total_001",

  "artefact_id":"art_invoice_001",

  "claim_type":"invoice_total",

  "raw_text":"Total due: GBP 52,400.00",

  "normalised_value":{"currency":"GBP","minor_units":5240000},

  "locator":{"kind":"pdf_page_region","page":1,"bbox":[0.62,0.81,0.92,0.86]},

  "extraction_method":"ocr_plus_layout",

  "method_version":"ocr-pipeline-0.1",

  "confidence":"0.94",

  "grounding_status":"grounded"

}

Use integer minor units or exact decimal strings for money; never binary floating-point values in canonical objects.

Initial proposal model may be Claude API behind a provider interface. Model is optional: deterministic parsers and template-only mapping continue if unavailable. Organisation settings include provider use, budget caps and data-handling controls. Log provider/model/version, prompt template version, cost metrics and failure status, not full sensitive documents/prompts by default.

Model may propose extraction, claim type, requirement mapping, evidence plan and plain-language summary.

Output is schema-validated and tagged as a proposal until accepted by deterministic or human step.

Model cannot create source captures, invent citations, claim live checks that did not occur, ratify requirements, establish authority, determine state, issue DIC or trigger payment.

Model never sees signing keys or unrestricted connector credentials; prompt injection cannot directly alter Core state.

# 10. Hound source registry and capture

## 10.1 Source registry

Hound may call only sources registered and enabled for the organisation, purpose and environment. Each source entry declares ID, provider, jurisdiction, source type, authority basis, supported data types, access method, official docs/terms, licensing/retention limits, update metadata, declared lineage, limitations, auth mode, rate limit, enabled status and health.

{

  "source_id":"companies_house",

  "name":"Companies House Public Data API",

  "jurisdiction":"GB",

  "authority_basis":"statutory_register",

  "source_type":"official_registry",

  "access_method":"api",

  "supports":["company_profile","officers","psc","filing_history"],

  "official_docs":"https://developer.company-information.service.gov.uk/",

  "declared_lineage":[],

  "live_enabled":true,

  "credentials_mode":"platform_secret",

  "known_limitations":["Record reflects captured source fields/time, not unrelated transaction truth."]

}

## 10.2 Initial sources

| **Source** | **Use** | **Caution** |
| --- | --- | --- |
| Companies House | Company profile/status/incorporation/officers/PSC when necessary and permitted. | Capture time/field locators required. |
| GLEIF | LEI record, parent relationships and reporting exceptions. | Not universal beneficial ownership; no parent record ≠ independence. |
| OFAC SDN | OFAC list screening where relevant. | List/jurisdiction scope explicit. |
| UN Consolidated List | UN list screening. | Record exact version/date and method. |
| UK Sanctions List | Current official FCDO list, XML/CSV. | Do not treat legacy OFSI list as current authoritative list. |
| RDAP | Optional domain registration facts. | Not proof of legitimacy. |
| HMRC VAT | VAT validation. | Disabled until org credentials and production approval. |
| HMRC EORI | EORI validation. | Disabled until access/approval; API status/terms recorded. |
| carrier_sim / port_sim / supplier_sim | Synthetic event data for demo/test. | Every output and bundle must say synthetic. |

Verify endpoint shapes, authentication, quotas, terms, schema and access approvals against official docs immediately before coding. Record URL, date checked and constraints in DECISIONS.md.

## 10.3 CaptureRecord

A CaptureRecord attests to what Veracity requested and recorded; it does not automatically mean the external source signed or endorsed the response. It must include `source_authenticity_method`, limitations, retriever-attested transport details and structural validation.

{

  "capture_id":"cap_001",

  "schema_version":"capture-record-0.3",

  "org_id":"org_demo",

  "source_id":"uk_sanctions_list",

  "purpose_id":"supplier_due_diligence",

  "request":{"method":"GET","url":"https://official-host.example/path",

             "query":{},"sanitised_headers":{}},

  "transport":{"scheme":"https","tls_validation":"passed",

               "peer_hostname":"official-host.example","redirect_chain":[],

               "retriever_attested":true},

  "response":{"http_status":200,"content_type":"application/xml",

              "body_digest":"sha256:...","body_ref":"blob:sha256:...",

              "byte_length":123456},

  "source_metadata":{"publication_date":"2026-10-01",

                     "publisher_version":null,

                     "retrieved_at":"2026-10-18T08:00:00Z",

                     "rollback_check":"passed"},

  "validation":{"structural_status":"valid",

                "validator":"uk-sanctions-xml-parser",

                "validator_version":"0.3.0"},

  "source_authenticity_method":{

    "method":"official_https_endpoint",

    "source_signed":false,

    "method_assurance":"transport_and_endpoint_identity_only",

    "limitations":["Retriever signature does not prove publisher signed response.",

                   "HTTPS does not establish factual truth of list contents."]

  },

  "retriever":{"key_id":"kms-key-ref","software_version":"hound-0.3.0"},

  "timestamp":{"status":"ok","token_ref":"blob:sha256:...",

               "tsa_identity":"configured-tsa-id"},

  "signature":{"algorithm":"versioned-algorithm","key_id":"retriever-key-01",

               "value":"base64..."}

}

Sanitise credentials, cookies, personal data and secret-bearing headers before persistence. Capture attempts may be recorded even when failed, if relevant to explain why a requirement could not be assessed.

## 10.4 Freshness, rollback and structured locators

For sanctions lists, publication date, capture time and copy integrity are separate. Do not use a universal maximum publication age as the only freshness rule. Record publisher date/version, capture time, digest integrity, rollback comparison and availability. The Requirement decides acceptable freshness and effect.

| **Format** | **Minimum locator** |
| --- | --- |
| JSON | JSON Pointer plus response digest. |
| XML | XPath/stable record key, element/attribute path, namespaces, source line where available. |
| CSV | File digest, row number, stable key columns, header/column name and parsed value. |
| PDF | Page, bounding box/text span, parser/render version. |
| JPEG/PNG | Image digest, region bounding box, OCR engine/version and text span. |
| Text/binary | Byte offset and length where meaningful, plus digest. |

XML and CSV locators are mandatory in M3. Detect rollback by comparing publisher versions/dates/digests against previously captured states; flag unexplained regression. A list not changed recently is not automatically stale.

## 10.5 Capture sequence and source resilience

Check registry, organisation permissions, purpose, enabled status and budgets.

Validate request against connector schema; never accept host/URL from document content.

Request with TLS validation, timeouts, redirect limits, shared rate limiter and safe retry rules.

Persist sanitised request, response status/body/digest, source metadata and capture time.

Validate structure; malformed responses become typed findings, not silent parse errors.

Store raw response content-addressed; build and sign CaptureRecord; request optional RFC 3161 timestamp.

Timestamp failure is recorded as unavailable; the requirement decides whether it matters.

Parse deterministic observations with locators; persist events and health metrics.

Shared credentials require a shared rate limiter across all tenants. Include per-source/per-tenant budgets, backoff, circuit breakers, idempotent retries where safe, cache policy, schema-drift alerts and a Source & Coverage page. Distinguish success, not_found, forbidden, unavailable, timeout, rate_limited, invalid_response, schema_changed, stale_or_rollback_suspected and not_configured. A timeout is never a no-match.

# 11. Corporate links and evidence dependency

| **Family** | **States** | **Question** |
| --- | --- | --- |
| Corporate link | LINK_ESTABLISHED; LINK_POSSIBLE; NO_LINK_FOUND; LINK_UNKNOWN | What corporate/ownership/role link is supported in this scope? |
| Evidence dependency | DEPENDENCY_ESTABLISHED; DEPENDENCY_POSSIBLE; NO_DEPENDENCY_FOUND; DEPENDENCY_UNKNOWN | Do observations share an upstream source or derivation? |

Never describe a corporate result as “independent”. Corporate relationships and evidence lineage are different questions.

{

  "relationship_id":"rel_001",

  "subject_id":"evidence_group_a",

  "object_id":"evidence_group_b",

  "family":"evidence_dependency",

  "predicate":"derived_from",

  "state":"DEPENDENCY_ESTABLISHED",

  "basis":"source_registry_declared_lineage",

  "evidence_refs":["cap_001"],

  "method_version":"dependency-rules-0.1",

  "limitations":["Lineage declared by provider; not independently measured."]

}

Group evidence deterministically using union-find or equivalent over `DEPENDENCY_ESTABLISHED`, including declared `derived_from` lineage. `DEPENDENCY_POSSIBLE` does not merge groups by default but is reported and may force INDETERMINATE when the requirement says so. `DEPENDENCY_UNKNOWN` never counts as independence. Matching values, separate URLs or provider names do not prove independent upstream origin.

A requirement needing multiple independent groups must define positive independence criteria. No detected corporate link or evidence dependency is not positive proof of independence.

# 12. Typed missing data and source failure

| **Status** | **Meaning** | **Rule** |
| --- | --- | --- |
| missing_not_provided | Required evidence not supplied; no valid source capture fills the role. | Requirement-defined, usually INDETERMINATE. |
| not_found | Source queried successfully; no match under stated method. | Scoped negative finding only. |
| source_unavailable | Source cannot be reached or usable response absent. | Usually INDETERMINATE; never no-match. |
| forbidden_or_not_authorised | Terms, permissions or credentials prohibit access. | No alternate unapproved route. |
| stale_or_rollback_suspected | Evidence fails temporal/version rules or appears rolled back. | Requirement-defined; never silently current. |
| conflicting_evidence | Relevant findings disagree under defined conflict rule. | Requirement-defined, often INDETERMINATE. |
| unresolved_identity_or_scope | Subject/requirement/parameter is ambiguous or out of bounds. | No valid assessment until resolved. |

These seven statuses are the minimum. Preserve the distinction between `not_found` and `source_unavailable`; do not collapse all nulls into one state.

# 13. Deterministic Core and explanation trace

## 13.1 Pure assessment function

def assess(requirement, findings, relationships, assessment_context):

    # Pure function: no I/O, network, database, model, clock or randomness.

    # Return state, status, rule_branch, trace and limitations.

## 13.2 State logic

def determine_state(req, findings, relationships, groups):

    if not req.is_ratified:

        raise RequirementNotRatified()

    if req.requires_identifier_lock and not req.subject.identifier_lock:

        return INDETERMINATE, "identifier_unlocked"

    if required_inputs_unavailable(req, findings):

        return req.on_unavailable_source, "required_source_unavailable"

    if missing_evidence_affects_determinability(req, findings):

        return req.on_missing_evidence, "required_evidence_missing"

    if unresolved_conflict_affects_determinability(req, findings):

        return req.on_contradiction, "unresolved_conflict"

    if dependency_condition_unresolved(req, relationships, groups):

        return req.on_dependency_unknown, "dependency_unresolved"

    if not evaluate_condition_tree(req.condition, findings, relationships, groups):

        return NOT_ESTABLISHED, "sufficiency_condition_not_satisfied"

    return ESTABLISHED, "sufficiency_condition_satisfied"

This pseudocode is a guide; specify the exact ordering in versioned rules and tests. A requirement may configure missing/conflict handling as NOT_ESTABLISHED only when semantically valid; never do so merely to avoid uncertainty.

Condition trees use a closed set of operators (`all`, `any`, `not`, `finding_equals`, `finding_in`, `count_independent_groups`, `date_within_range`, `exact_identifier_match`). No `eval`, arbitrary code or LLM-generated executable rule.

## 13.3 rule_branch and explain APIs

Every completed assessment records a stable `rule_branch` describing the exact path through the condition tree.

`GET /v1/assessments/{id}/explain` returns seven items: requirement/version; scope; evidence references; methods/versions; findings; deterministic rule branch; limitations/exclusions.

`explain_change(assessment_a, assessment_b)` compares scope, evidence, source versions, methods, findings, relationships, rules, state and limitations.

Trace is generated from recorded execution, not reconstructed by a language model. Mark incomplete trace and missing blobs explicitly.

## 13.4 Composition and status

Composite state is permitted only where a ratified profile defines it. The demo profile may define: any required sub-result NOT_ESTABLISHED -> composite NOT_ESTABLISHED; otherwise any required INDETERMINATE -> composite INDETERMINATE; otherwise all required ESTABLISHED -> composite ESTABLISHED. This is profile-specific, not universal. Never average states.

Execution failure produces status failed/unavailable, not an invented Integrity State. A completed INDETERMINATE assessment is valid and distinct from a crashed job.

# 14. Sanctions screening

Use exact stable-identifier matching and exact normalised-name matching only; document normalisation/version and state that fuzzy matching was not performed.

Use the current official FCDO UK Sanctions List; do not treat the legacy OFSI Consolidated List as the current authoritative list.

Support official XML/CSV, structural validation, publication metadata, digest integrity and rollback checks.

Record list/source versions, fields searched, capture times, method and limitations in each assessment.

Potential sanctions match or configured adverse finding goes to human review before DIC issuance or sharing. Use “Potential match requiring review”.

Reviewer decisions are append-only events; they do not overwrite original findings. Reassessment creates a new record.

No match does not mean the subject is clear against every regime, alias or list.

# 15. UK trade-document demo profile

## 15.1 Request example

{

  "request_id":"req_trade_0001",

  "question":"Is this invoice authentic, and did the transaction occur?",

  "artefacts":[{"artefact_id":"art_invoice_001","sha256":"sha256:..."}],

  "scopes":["artefact_integrity","artefact_provenance","registered_identity",

    "sanctions_screen","document_consistency","shipment_event",

    "delivery_event","payment_event"],

  "subject":{

    "stated_supplier_name":"Acme Supplies Ltd",

    "stated_company_number":"01234567",

    "invoice_number":"INV-77",

    "currency":"GBP",

    "stated_total_minor_units":5240000,

    "stated_delivery_date":"2026-09-14"

  }

}

## 15.2 Expected honest behaviour

| **Requirement** | **Expected behaviour without further evidence** |
| --- | --- |
| Digest | Compute and bind digest to original bytes; no claim about origin. |
| C2PA | For C2PA-verifiable provenance, NOT_ESTABLISHED if manifest absent; state absence does not imply forgery. |
| PDF signature | Report not_present if absent; no broader conclusion. |
| OCR/text comparison | Report fixture-specific consistency/discrepancy and method limits. |
| Company identity/status/date | Assess against recorded Companies House response if available and identity locked; otherwise typed unavailable/indeterminate. |
| Sanctions | Exact match against named list versions only; possible match requires review. |
| VAT/EORI | Report not configured until credentials/approval exist; never imply check occurred. |
| Shipment/delivery/payment | Invoice alone does not establish event; state according to ratified requirement and show missing evidence. |
| Composite | Only if ratified profile defines composition; otherwise per-requirement results only. |

## 15.3 Event evidence guide

| **Event** | **Evidence to request** | **Origin note** |
| --- | --- | --- |
| Shipment | Carrier tracking, dispatch record, customs entry, logistics platform evidence. | Mark retrieved from carrier/customs vs requester/counterparty supplied. |
| Delivery | Proof of delivery, receiving record, carrier status, counterparty confirmation. | Dispatch is not delivery. |
| Payment | Bank remittance confirmation, authorised payment-system record, counterparty receipt. | Invoice/PO/internal spreadsheet alone does not prove payment. |

Generate this guidance deterministically from unresolved evidence roles; the LLM may phrase it but cannot invent required evidence or alter state.

## 15.4 Corroboration illusion

Invoice, purchase order and delivery note uploaded together may have one origin. Treat requester-supplied documents as one lineage group unless there is positive evidence of separate origins. Agreement is cross-document consistency, not independent corroboration.

## 15.5 DIC subject

The in-toto Statement subject MUST include SHA-256 digest(s) of original artefact(s) in scope. The verifier recomputes supplied artefact digests and checks `subject_matches_supplied_artefact`. Digest binding proves certificate/file correspondence, not authenticity or event occurrence.

# 16. DIC format, bundle and issuance

A DIC is a portable signed record of a scoped assessment, not a central truth record, insurance policy, payment authorisation or blanket authenticity guarantee. Use established envelope/signature standards; proposed implementation is DSSE with an in-toto Statement-shaped payload if selected libraries and verifier correctly support it. Pin exact schemas and versions; do not claim conformance without tests.

## 16.1 Required payload

Schema version, DIC ID, assessment/request IDs, issue time, issuer identity/key ID.

Subject artefact digest(s), media type if known, exact scope and requirement IDs/versions.

Per-requirement Integrity State and assessment status; composite only if ratified.

Evidence manifest: capture IDs/digests, sources, versions/publication dates, capture times and locators.

Method/parser/OCR/rule versions and relevant C2PA trust-list version.

Corporate-link/evidence-dependency findings, missing-data statuses, conflicts, freshness, unresolved items, exclusions and limitations.

Trace sufficient to explain result, signing metadata, verifier instructions and supersession/reassessment reference.

Standing notice about not making a transaction safe, lawful or authorised.

Bundle contains signed envelope, schemas/version metadata, digest manifest, a human-readable summary derived from structured payload, verifier instructions and only permitted evidence blobs. Do not automatically include raw register responses or personal data.

## 16.2 Export privacy

Default export is minimum necessary metadata/digests, not raw responses.

Raw-response export requires permission and warning; honour source licence, privacy and retention limits.

Record actor, purpose, time, contents and policy decision for each export.

Redact/omit personal data unless necessary and permitted; record intentionally omitted blobs and reasons.

## 16.3 Issuance gates

Block issuance when requirement is draft, assessment status failed/unavailable, subject digests do not match declared scope, required trace is incomplete, purpose/tenant permissions fail, policy forbids export or required adverse review is pending. An INDETERMINATE assessment may be certified as indeterminate only if the profile permits it; the DIC must not imply successful verification.

# 17. Independent verifier

Standalone CLI/package imports no Core, Hound, API, database or server package. It accepts a DIC bundle, optional supplied artefacts and caller-provided trust config; it works offline.

| **Check** | **Meaning** |
| --- | --- |
| envelope_schema_valid | Envelope/payload conform to supported schemas. |
| signature_valid | Cryptographic signature verifies under identified key. |
| signer_trusted_under_config | Caller config recognises signer for this purpose. |
| subject_matches_supplied_artefact | Recomputed digest matches DIC subject for each supplied artefact. |
| observations_match_captures | Included capture blobs/locators match manifest digests where applicable. |
| capture_attester_recognised | Capture signer is recognised under caller trust config. |
| capture_signatures_valid | Capture-record signatures validate cryptographically. |
| bundle_consistent | IDs, digests, subject, scope and manifest agree. |
| revocation_or_supersession_status | Checked only when supplied/available; report freshness/limits. |
| assessment_logic_reproduced | MVP value `not_checked`; verifier does not claim to rerun Core. |

Report each check separately as pass, fail, not_checked, not_applicable or incomplete. Cryptographic validity is not the same as trusted signer, authority, truth or consumer acceptance. Offline verifier cannot guarantee latest revocation/supersession state unless status evidence is supplied and sufficiently fresh.

{

  "trust_config_version":"0.1",

  "trusted_issuers":[{"key_id":"dic-signing-key-01",

    "public_key":"base64-or-standard-key-reference",

    "purposes":["dic_issuance"],"valid_from":"2026-01-01T00:00:00Z"}],

  "trusted_capture_attesters":[{"key_id":"hound-key-01",

    "purposes":["capture_attestation"]}],

  "policy_note":"Trust is caller-configured; crypto validity alone does not establish authority or truth."

}

# 18. Cryptographic design

Use versioned signing abstraction and algorithm identifier; confirm algorithm, target region, KMS protection level and envelope compatibility before build.

Private keys remain inside KMS/managed key service; never in source control, DB, environment variables or images.

Least privilege; separate keys/purposes for DIC issuance and capture attestation; document rotation and compromise response.

Record key ID/version, algorithm, payload digest, signing time and policy.

Use RFC 8785 JCS if compatible; otherwise document and test exact canonicalisation. No informal JSON assumptions.

Use integers/canonical decimal strings rather than floats in signed data.

Test altered payload/file, unknown key, wrong purpose, malformed envelope, canonicalisation edge cases and key rotation.

RFC 3161 timestamp is configurable; failures are explicit and requirement determines whether it blocks a result.

# 19. PostgreSQL, ledger and event-sourced work log

## 19.1 Persistence and schema

Hosted state MUST use PostgreSQL/Cloud SQL. SQLite is local development only. Cloud Run instances are ephemeral: no ledger, job state or progress history may live only in instance-local storage or process memory.

| **Tables/entities** | **Purpose** |
| --- | --- |
| organisations; users; memberships; invitations; sessions | Tenant identity, auth and roles. |
| requests; claims; artefacts; derivatives | Request/scope, grounded claims, original/derived blobs. |
| requirements; versions; ratifications | Immutable requirement and approval history. |
| source_registry; source_versions; source_health | Capabilities, terms, lineage and health. |
| jobs; job_attempts; investigation_events | Durable processing and progress stream. |
| captures; observations; relationships; evidence_groups | Captured evidence, locators, links and dependencies. |
| assessments; findings; traces | Immutable results and explanations. |
| dic_records; exports; review_tasks; review_decisions | Certificates, export control and human review. |
| audit_events; ledger_entries | Security events and hash-chained record. |

## 19.2 Tenant isolation

Every tenant-owned row has `org_id`, except documented global reference data. Enforce tenant scope in application queries and PostgreSQL RLS where feasible. Runtime DB role must not bypass RLS. Test cross-tenant reads/writes/search/events/blob access/export.

## 19.3 Ledger and event stream

Ledger entries are append-only at the application interface and hash chained. Append is serialised transactionally using a lock or equivalent concurrency-safe method. Each entry includes sequence/partition, previous digest, canonical event digest, type, tenant/purpose, actor/service identity and time. Failed transactions cannot leave a broken sequence.

A hash chain detects many modifications but does not prevent a sufficiently privileged database administrator from rewriting it. Do not claim absolute immutability. External checkpoints can be considered later.

{

  "event_id":"evt_00042","request_id":"req_trade_0001",

  "org_id":"org_demo","sequence":42,

  "event_type":"capture.completed",

  "occurred_at":"2026-10-18T08:02:11Z",

  "payload":{"source_id":"companies_house","capture_id":"cap_001","status":"success"},

  "visibility":"org_members","schema_version":"investigation-event-0.1"

}

Progress UI is driven by persisted `investigation_events`, streamed via SSE or WebSockets. Reconnection resumes from a durable cursor. Use monotonic per-request sequence and idempotency keys. Do not put secrets, raw sensitive data or full prompts in event payloads.

# 20. Web application and authentication

## 20.1 Auth

Invite-only beta with verified email or approved identity mechanism.

Server-managed sessions; HttpOnly/Secure/SameSite cookies; rotation after login/privilege change; idle and absolute expiry.

CSRF protection for state-changing cookie requests; strict CORS and secure invitation/reset flows.

API keys for machine clients only; hash at rest, scope, revoke, expire and show once.

Roles: organisation owner/admin, requirement ratifier, investigator, reviewer, read-only auditor and API client.

Separate administration, requirement ratification, investigation and adverse-match review where practical.

Audit login, invitation, role/key changes, exports, ratification and review actions.

## 20.2 Required screens

| **Screen** | **Minimum requirements** |
| --- | --- |
| Investigation home | Create investigation, upload docs, enter question, recent requests/status. |
| Request & scope review | Proposed scopes, claims, evidence needed, coverage gaps, confirm/edit/clarify. |
| Artefact viewer | Original page, OCR highlights, digest, extraction confidence, provenance checks. |
| Live investigation timeline | Persisted events for retrieval, captures, parsing, findings, dependencies, assessment and DIC gate. |
| Findings & trace | Per-requirement state, evidence, contradictions, rule_branch, methods, missing statuses and limits. |
| Source & Coverage | Source capability, jurisdiction, enabled status, health, latency, terms/credentials, gaps and lineage. |
| Requirement Library & Ratifier | Draft/ratified versions, parameter bounds, conditions, roles, limits and history. |
| Review queue | Potential sanctions matches, unresolved identities, out-of-bounds requests and conflicts. |
| DIC & verifier | Issue/download when permitted; verify signature and artefact binding; separate check results. |
| Organisation settings | Members, roles, LLM budgets/provider, credentials, retention, exports, budgets and privacy. |

The interface can feel conversational, but progress comes from durable events and structured outputs, not a generated story. Ground follow-up Q&A in recorded results; it cannot alter the assessment. Show live work, completed work, unavailable sources and suggested next steps distinctly. Explain technical terms; do not use colour alone to convey state.

# 21. API contract

| **Endpoint (illustrative)** | **Purpose** |
| --- | --- |
| POST /v1/requests | Create request and attach artefacts. |
| GET /v1/requests/{id} | Read request, scope and status. |
| GET /v1/requests/{id}/events?after={cursor} | Read durable progress events. |
| POST /v1/requests/{id}/scope-confirmation | Confirm/change scope with audit. |
| POST /v1/requests/{id}/start | Start after requirement resolution. |
| GET /v1/requests/{id}/claims | Grounded claims and mapping status. |
| GET /v1/assessments/{id} | Immutable assessment. |
| GET /v1/assessments/{id}/explain | Seven-item trace. |
| GET /v1/assessments/{id}/explain-change?from={a}&to={b} | Compare assessments. |
| POST /v1/assessments/{id}/issue-dic | Request DIC; server enforces gates. |
| GET /v1/sources | Tenant-visible source coverage. |
| GET /v1/requirements | Visible requirements. |
| POST /v1/requirements/{id}/ratify | Ratify if authorised. |
| GET /v1/reviews; POST /v1/reviews/{id}/decision | Review tasks and append-only decisions. |

Publish OpenAPI and schema versions. Use typed errors, idempotency keys, pagination, rate limits and correlation IDs. Do not return credentials or raw source responses by default.

{

 "assessment_id":"assess_001","status":"completed",

 "integrity_state":"INDETERMINATE",

 "requirement_id":"delivery_event","requirement_version":"0.1.0",

 "rule_branch":"required_delivery_evidence_missing",

 "findings":[],

 "missing_data":[{"status":"missing_not_provided",

   "evidence_role":"proof_of_delivery",

   "explanation":"No delivery evidence was supplied or retrieved."}],

 "limitations":["Invoice alone does not establish delivery.",

   "No live carrier or recipient record was checked."]

}

# 22. Policy, authority and action gate

| **Concept** | **Definition** |
| --- | --- |
| Integrity State | Deterministic assessment outcome for a requirement. |
| Policy outcome | Consumer action: allow further processing, hold, escalate or reject. |
| Authority basis | Why source/issuer/actor is relevant: statute, registry role, licence, contract, delegated role or self-assertion. |
| Verifiability | How authority/statement can be checked: cryptographic, registry query, manual, unavailable. |
| Authorisation | Whether actor is permitted to perform a particular action. |

Do not use universal A0–A5 trust levels or assume crypto verifiability equals authority. Record authority basis and verifiability separately relative to a trust framework. A policy gate may return ALLOW_FURTHER_PROCESSING, HOLD, ESCALATE or REJECT but cannot change state. No payment execution in this MVP.

# 23. Security, privacy and governance

## 23.1 Threats

Malicious files/parser exploits/resource exhaustion; hidden prompt injection; SSRF; XSS/CSRF; cross-tenant leakage; credential/key compromise; source rollback/schema drift; false adverse matches; replayed/altered bundles; insider misuse; LLM retention and cost abuse.

## 23.2 Controls

RLS and tenant isolation for database, object storage, search, events and exports; automated cross-tenant tests.

KMS keys/secrets, rotation, least privilege and no secret logging.

Network egress allowlists, no document-derived URLs, upload limits and parser sandbox.

Output encoding/CSP, secure cookies, CSRF, strict CORS and dependency scanning.

Data minimisation, retention, access audit, deletion and export review.

LLM provider/data handling review, organisation controls, budget caps and synthetic data until approved.

Human review before configured adverse outcomes are issued/shared.

Incident response, key compromise, credential revocation and customer-notification assessment.

## 23.3 Retention

Set and document retention for originals, derivatives, raw captures, events, assessments, DICs and audit records before beta. Purging a referenced blob leaves an audit event and makes replay `incomplete`; never imply full replay after inputs are gone. Purge temporary worker files, OCR intermediates, caches and export staging. Preserve auditable tombstones while meeting applicable deletion duties.

## 23.4 Beta legal readiness

Before beta, prepare Terms of Service, Privacy Notice, Acceptable Use Policy, provider/data-processing disclosures, retention schedule, incident contact and source-licensing review. Obtain qualified review for applicable UK data-protection and sanctions obligations. Explain that Veracity is not legal advice and does not provide universal guarantees.

# 24. Operations, SLOs and recovery

Set beta targets before launch and measure them. Suggested starting targets, not existing performance claims:

| **Metric** | **Initial target** |
| --- | --- |
| API availability | 99.5% monthly during beta, under a defined maintenance policy. |
| Request creation | p95 <2 seconds for metadata-only creation. |
| Core assessment | p95 <500 ms for small deterministic fixture assessment, excluding OCR/connectors. |
| Event durability | No accepted event lost after database commit; reconnect by cursor. |
| Recovery point | Target ≤24 hours for beta; verify actual backup settings. |
| Recovery time | Target ≤8 hours for beta; demonstrate with restore exercise. |

## Monitoring

API/worker errors, latency, queue depth, job age/retries.

DB saturation, transaction/ledger errors, chain verification.

Object-store failures, digest mismatch, purge failure, storage growth.

Connector availability/latency/rate limits/schema drift/rollback suspicion.

OCR/parser crashes/timeouts/quarantines.

LLM cost by tenant, provider failures, budget exhaustion and correction rate.

Auth anomalies, cross-tenant denials, export volume, signing failures.

DIC issuance/verification failures and review queue age.

Runbooks must cover database/source outage, schema change, queue backlog, compromised key, suspected tenant leakage, malicious upload, corrupt blob, failed restore, excess LLM spend, sanctions rollback and incorrect assessment after issuance. Backup/restore test must restore PostgreSQL and object references, verify ledger, retrieve sample blobs, run golden assessments and verify DIC bundles.

# 25. Feedback and correction loop

Capture corrections to claims, identity mappings and scope as labelled events with consent and purpose. Never overwrite original extraction or past assessment; corrections create new events/versions and may trigger reassessment.

Record original proposal, corrected value, locator, actor, time and reason.

Classify correction: extraction, identity, scope, source correction or reviewer judgement.

Do not use data for model training without explicit opt-in and provider/legal permission.

Use correction data to measure quality and improve deterministic rules before fine-tuning models.

# 26. Testing and acceptance discipline

| **Test layer** | **Coverage** |
| --- | --- |
| Unit | Canonicalisation, matching, state algorithm, condition tree, grouping, digests and signatures. |
| Contract | Connector/source schemas, CaptureRecord, DIC, trust config, API/OpenAPI. |
| Integration | PostgreSQL transactions/RLS, blob store, durable events, queue/retries and KMS. |
| Golden | Exact expected findings, rule_branch, state, limitations, DIC and verifier results. |
| Replay | Same recorded inputs reproduce same result; missing blob makes replay incomplete; no network/model. |
| Security | Prompt injection, malicious file, SSRF, XSS, CSRF, tenant isolation, export abuse, key misuse. |
| Operations | Outage/restart/reconnect/restore/schema drift. |
| Benchmark | Core with oracle findings, end-to-end, LLM-only, simple rules, always-INDETERMINATE and always-ESTABLISHED baselines. |

## Metrics

False-establishment rate and useful-establishment rate.

Correct abstention/indeterminate rate.

False no-match rate on sanctions fixtures; exact-match performance within narrow scope.

Dependency classification accuracy, replay reproducibility and verifier accuracy.

Claim locator correctness and extraction correction rate.

User comprehension of scope/limits; time to first result; scope-resolution share; cost per investigation.

Do not optimise merely for more ESTABLISHED results. Correct abstention is better than invented support. Disclose dataset composition, synthetic cases and benchmark limits.

## Invariant-to-test matrix

| **Invariant** | **Minimum test** |
| --- | --- |
| Determinism | Same canonical inputs always same state/trace. |
| Policy downstream | Change policy; state remains identical. |
| Unknown dependency ≠ independence | Unknown lineage cannot satisfy positive independence condition. |
| External capture required | Core rejects external fact without capture reference. |
| Replay no refetch | Network blocked; no connector/LLM call or import. |
| Ratified requirement | Draft requirement cannot issue DIC. |
| Artefact binding | Altered file fails subject digest. |
| Verifier independence | Import-boundary and server-off CLI tests. |
| Capture attester ≠ source signer | Retriever signature does not mark source as source-signed. |
| Unavailable ≠ no match | Timeout cannot produce sanctions no-match. |
| Relationship families separate | Type and integration tests prohibit cross-family state use. |
| Tenant isolation | Cross-tenant CRUD/events/search/export denied. |
| Prompt injection boundary | Malicious content cannot change scope/tools/state. |
| Purge affects replay | Purged blob yields incomplete replay and audit event. |
| Language discipline | Lint rejects banned unqualified claims. |

CI `make check` runs lint/format, type checks, unit/schema/import-boundary tests and security tests suitable for CI. CI uses fixtures only; live API tests are controlled, rate-limited and separate. Every schema change includes migration, compatibility note and golden fixture updates.

# 27. Golden worked example

Commit deterministic fixture artefacts and exact expected output. The scenario: a user uploads an invoice claiming Acme Supplies Ltd, UK company number 01234567, invoice INV-77, total GBP 52,400, delivery on 14 September 2026. No carrier, recipient or bank evidence is supplied.

| **Finding** | **Expected result** |
| --- | --- |
| Digest | Computed and bound to original bytes. |
| C2PA | Absent in unsigned/no-manifest fixture. |
| PDF signature | Not present in unsigned fixture. |
| OCR/text comparison | Exact fixture-specific expected result, including locator. |
| Arithmetic | Exact deterministic result based on committed line items, VAT and rounding. |
| Company identity | Result against recorded fixture; not a guess. |
| Sanctions | Exact match only against recorded named list fixtures; no fuzzy match. |
| Delivery/payment | Required event evidence missing; do not claim occurrence. |
| Composite | Only if ratified profile defines it; otherwise per-requirement states. |

Expected user-facing template: “We checked the supplied file’s digest, available provenance indicators, extracted invoice fields and the configured company/sanctions sources. The file contains no C2PA manifest and no supported PDF digital signature was detected; this does not by itself indicate forgery. Invoice arithmetic and company identifiers are reported separately. The supplied invoice does not establish shipment, delivery or payment. Provide relevant carrier/customs, receiving or bank/remittance evidence to assess those events. The investigation trace lists the checks and source versions used.” Runtime must reflect actual checks; never say a source was checked without a capture record.

`fixtures/golden/trade_invoice_unsigned.pdf` — synthetic, labelled.

`fixtures/golden/trade_invoice_c2pa_valid.*` — signed fixture.

`fixtures/golden/trade_invoice_tampered_c2pa.*` — invalid/tampered fixture.

`fixtures/api/companies_house_company_01234567.json` — sanitised recorded response and locators.

`fixtures/api/uk_sanctions_list.xml` and `.csv` — approved/synthetic test subset, never claimed to be current live list.

Versioned OFAC, UN and GLEIF fixtures.

`fixtures/golden/expected_assessment.json` — exact findings, states, rule_branch, limits and DIC eligibility.

Every synthetic fixture and derivative must carry `synthetic: true` throughout UI, API, logs and bundle.

# 28. Example downstream policy and DIC predicate

{

  "policy_id":"supplier_review_policy",

  "version":"0.1.0",

  "applies_after_assessment":true,

  "rules":[

    {"when":{"integrity_state":"INDETERMINATE"},"action":"HOLD_FOR_REVIEW"},

    {"when":{"finding":"potential_sanctions_match"},"action":"HUMAN_REVIEW_BEFORE_SHARE"},

    {"when":{"assessment_status":"failed"},"action":"DO_NOT_ISSUE_DIC"},

    {"when":{"integrity_state":"ESTABLISHED"},"action":"ALLOW_FURTHER_PROCESSING"}

  ],

  "notice":"Policy outcomes do not change Integrity State or authorise payment."

}

def dic_eligible(assessment, request, policy, review_status):

    return all([

        assessment.status == "completed",

        assessment.requirement_versions_are_ratified,

        assessment.subject_digests_match_request_scope,

        assessment.trace_is_complete_enough_for_profile,

        request.purpose_is_authorised,

        not policy.blocks_issuance(assessment),

        not review_status.has_pending_required_adverse_review,

        assessment.has_required_limitations,

    ])

Predicate is illustrative; implement as a versioned tested rule with reason codes. DIC eligibility is not an Integrity State and cannot turn INDETERMINATE into ESTABLISHED.

# 29. Milestones and readiness gates

| **Milestone** | **Scope** | **Exit criteria** |
| --- | --- | --- |
| M0 — Foundations | Repo, architecture decisions, local setup, threat model, schema/version rules and CI. | Clean setup from README; `make check` works; decisions and boundaries documented. |
| M1 — Semantics | Core models, states, missing statuses, relation families, requirements, Claim Catalogue, locks, lint and golden schema. | Invariant tests pass; no connector imports in Core; draft cannot issue DIC. |
| M2 — Platform | PostgreSQL, RLS/tenant isolation, auth/sessions/CSRF, blob abstraction, job/event persistence and ledger. | Cross-tenant tests pass; event reconnect works; concurrent append and backup plan verified. |
| M3 — Artefacts/captures | PDF/JPEG/PNG intake, sandbox, OCR, structural checks, C2PA/PDF signatures, XML/CSV, capture signing/timestamp status. | Golden and malicious-file tests pass; source-authenticity limits explicit. |
| M4 — Sources/requirements | Companies House, GLEIF, OFAC, UN, UK list; optional RDAP; gated HMRC adapters; request interpretation and dependencies. | Fixtures pass; coverage honest; freshness/rollback tests pass; timeout never no-match. |
| M5 — Assessment/trace | Condition tree, deterministic assessment, rule_branch, explain/change, missing/conflict rules. | Golden outputs exact; replay does not fetch; trace has seven items. |
| M6 — DIC/verifier | Signed envelope, artefact subject digest, KMS signing, export policy and offline verifier. | Altered file fails; unknown key untrusted; checks separate; assessment_logic_reproduced=not_checked. |
| M7 — Product hardening/beta | Required screens, review queue, source/ratifier views, alerts, restore test, retention, terms/privacy and feedback. | MVP criteria pass; 5–10 beta users; measures captured; limitations published. |

Milestones are readiness gates, not calendar promises. Each produces code, tests, demo, docs, known limitations and a sign-off checklist. A later milestone cannot hide a failed earlier invariant.

# 30. Private beta and measures

Invite 5–10 users in supplier onboarding, procurement, trade documents, compliance or finance. Do not position the MVP as production-grade autonomous transaction approval.

Time to first meaningful result and completed assessment.

Grounded claim share, locator correctness and extraction correction rate.

Share of requested scopes resolved vs needs_human/unresolved.

Coverage by source: live, unavailable, not configured, unsupported jurisdiction.

Correct abstention on missing/conflicting event evidence and false-establishment rate.

User comprehension of scope/limits; task completion and abandonment.

DIC verification success and understanding of signer trust vs factual truth.

LLM cost per investigation, connector latency/cost and support burden.

Do not broaden scope or relax state semantics simply to improve completion metrics.

# 31. Required documentation and coding-agent rules

## Required docs

README.md; DECISIONS.md; THREAT_MODEL.md; DATA_RETENTION.md; RUNBOOKS.md; INVARIANT_TEST_MATRIX.md; API_CONTRACTS.md; SOURCE_COVERAGE.md.

## Coding-agent rules

Read the full brief and related docs before editing.

Do not implement adjacent future features without approval.

Do not replace deterministic rules with LLM judgement.

Do not change schemas/invariants without tests and a decision record.

Do not add a connector without official docs/terms review, fixture, schema contract and typed failure handling.

Never call live APIs in unit tests or CI.

After each task report files changed, tests run/results, unresolved issues and acceptance status.

If blocked or uncertain, ask rather than guess. Do not claim done until built, tested and demonstrated.

Definition of done: implementation, schema, error paths, security boundary, tests, UI/API behaviour, observability and documentation are complete for agreed scope. A happy-path demo alone is not done.

# 32. Limitations and non-promises

Veracity cannot guarantee detection of every forgery, manipulation, malicious file or compromised source.

Valid signature/C2PA does not establish every assertion as true.

A genuine invoice does not prove shipment, delivery or payment occurred.

Missing C2PA/PDF signature does not establish forgery.

No match on a named sanctions list does not establish absence from every regime or alias.

Separate records may share lineage; no detected dependency does not prove independence.

No corporate link found does not prove corporate independence.

Coverage varies by jurisdiction; Nigeria and Gulf coverage are explicit gaps unless implemented and verified.

Offline verification may not know latest revocation or supersession status.

OCR/models can err; uncertainty and locators must remain visible.

MVP does not establish legal admissibility or replace qualified legal/compliance review.

A DIC does not make a transaction safe, lawful or authorised.

Approved product promise: “Veracity provides a structured, auditable assessment of what defined evidence establishes, within a declared scope, under declared methods and limitations.”

# 33. Official references to verify before build

Starting points only. Verify current endpoints, schemas, terms, access and versions immediately before implementation; record date and decision.

Companies House API: https://developer.company-information.service.gov.uk/

Companies House API specification: https://developer-specs.company-information.service.gov.uk/companies-house-public-data-api/reference

GLEIF API: https://www.gleif.org/en/lei-data/gleif-api/

GLEIF data: https://www.gleif.org/en/lei-data/

OFAC Sanctions List Service: https://ofac.treasury.gov/sanctions-list-service

UN Security Council Consolidated List: https://main.un.org/securitycouncil/en/content/un-sc-consolidated-list

UK Sanctions List guidance: https://www.gov.uk/government/publications/the-uk-sanctions-list

HMRC VAT API: https://developer.service.hmrc.gov.uk/api-documentation/docs/api/service/vat-registered-companies-api/2.0

HMRC EORI API: https://developer.service.hmrc.gov.uk/api-documentation/docs/api/service/check-eori-number/1.0

IANA RDAP bootstrap: https://www.iana.org/assignments/rdap-dns

C2PA specifications: https://c2pa.org/specifications/

c2patool: https://github.com/contentauth/c2patool

C2PA Trust List: https://contentcredentials.org/trust-list

Google Cloud KMS signatures: https://cloud.google.com/kms/docs/create-validate-signatures

RFC 3161: https://www.rfc-editor.org/rfc/rfc3161

RFC 8785 JCS: https://www.rfc-editor.org/rfc/rfc8785

DSSE: https://github.com/secure-systems-lab/dsse

in-toto: https://in-toto.io/

# Appendix A — Initial enums

IntegrityState = ESTABLISHED | NOT_ESTABLISHED | INDETERMINATE

AssessmentStatus = completed | failed | unavailable | superseded

RequirementStatus = draft | ratified | retired

ResolutionStatus = resolved_to_ratified_template | needs_human | unresolved | rejected_out_of_scope

IdentifierLockMethod = human_confirmed | caller_asserted | deterministic_unique_match

CorporateLinkState = LINK_ESTABLISHED | LINK_POSSIBLE | NO_LINK_FOUND | LINK_UNKNOWN

EvidenceDependencyState = DEPENDENCY_ESTABLISHED | DEPENDENCY_POSSIBLE | NO_DEPENDENCY_FOUND | DEPENDENCY_UNKNOWN

MissingDataStatus = missing_not_provided | not_found | source_unavailable |

  forbidden_or_not_authorised | stale_or_rollback_suspected |

  conflicting_evidence | unresolved_identity_or_scope

ReviewStatus = not_required | pending | approved | rejected | escalated

DICCheck = pass | fail | not_checked | not_applicable | incomplete

# Appendix B — Release checklist

☐ Core invariants and deterministic state semantics tested.

☐ Corporate links and evidence dependencies have separate schemas/states.

☐ Every external observation references a CaptureRecord with source-authenticity method and limitations.

☐ Hosted state uses PostgreSQL; durable events survive restarts and reconnect by cursor.

☐ Tenant isolation and cross-tenant tests pass.

☐ PDF/JPEG/PNG intake is sandboxed; originals preserved.

☐ C2PA/PDF outcomes are typed; absence is not treated as forgery.

☐ Current UK Sanctions List used; legacy OFSI list not treated as current authority.

☐ Sanctions publication date, capture time, digest and rollback checks are separate.

☐ HMRC VAT/EORI disabled until access/credentials approved.

☐ Request interpreter exposes explicit scopes and unsupported claims.

☐ No timeout/unavailable source becomes no-match.

☐ Requester-supplied documents are not presumed independent.

☐ Shipment/delivery/payment gaps produce useful evidence requests.

☐ DIC subject binds to original artefact digest(s).

☐ Verifier checks artefact binding, capture attester/signatures and bundle consistency separately.

☐ assessment_logic_reproduced is not_checked in MVP verifier.

☐ Potential adverse matches require review before issuance/sharing.

☐ Language lint and standing DIC notice enforced.

☐ Golden worked example passes with exact expected output.

☐ Import-boundary tests pass; Core/verifier independent of connectors/server.

☐ Backup restore and replay-incomplete-on-purge tests pass.

☐ Terms, privacy notice, acceptable use and retention policy ready for beta.

☐ Source & Coverage and Requirement Library/Ratifier screens usable.

☐ Private-beta plan and baseline metrics approved.

CONFIDENTIAL WORKING SPECIFICATION  •  Version 0.3  •  18 October 2026