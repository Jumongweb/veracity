# DECISIONS

## Decided (with reason)
- **D-001 Scope of this drop.** Built M0, M1, the pure part of M5, and the DIC/verifier parts of M6 that can be tested without GCP. Reason: the rest needs credentials, GCP resources, official-documentation checks or a frontend that were not available; the brief says to record blockers instead of guessing.
- **D-002 Canonical JSON.** Sorted keys, no whitespace, UTF-8, floats rejected; compatible with RFC 8785 for the allowed subset (no floats). Differs from JCS only for key ordering outside the BMP. Use a JCS library if non-BMP keys ever appear.
- **D-003 Requirement condition syntax.** Accepts the brief's example forms (`{"all":[...]}`, `{"predicate": ...}`) and `{"op": ...}`; closed operator set only.
- **D-004 Determination order.** `determination-order-0.1` in `assess.py` (resolution, lock, unavailable, missing, conflict, dependency, condition). The brief calls its pseudocode a guide and asks for the exact order to be specified; this is that specification. **Needs reviewer sign-off.**
- **D-005 Dependency grouping and independence.** Positive independence = a `NO_DEPENDENCY_FOUND` relationship whose `basis` is listed in the requirement's `independence_criteria`. Absent, unknown, possible, or criteria-less relationships are unresolved. Requester-supplied evidence shares one group unless such a relationship exists (brief 15.4).
- **D-006 Additive requirement fields** not in the brief's example: `requires_identifier_lock`, `on_dependency_unknown`, `on_stale_or_rollback`, `adverse_review_triggers`, `ratification`. Needed to express brief sections 6.3, 13.2, 14.
- **D-007 Signature algorithm.** `ecdsa-p256-sha256` default (broadly available in Cloud KMS), `ed25519` for local development. **VERIFY BEFORE BUILD:** confirm KMS algorithm, region and protection level. `GcpKmsSigner` is untested.
- **D-008 Envelope.** DSSE with in-toto Statement v1 shape; predicate type is a placeholder URI on a reserved domain. **VERIFY BEFORE BUILD:** check both public specifications; no conformance claim is made.
- **D-009 Bundle keys.** Bundles carry public keys (`keys.json`) so `signature_valid` can be checked separately from trust. Trust always comes from the caller's trust config.
- **D-010 Verifier output.** No single "accepted" verdict, by design (cryptographic validity is not trust or acceptance). CLI exit code is 1 only when a check is `fail`.
- **D-011 Capture signature key purpose.** Capture records are signed with a distinct `capture_attestation` key purpose.

## Open questions that block later milestones (need the founder)
1. **GCP:** project, region (UK/EU data residency?), Cloud SQL tier, who administers IAM. Blocks M2, M6 KMS, deployment.
2. **Official-source checks (brief 10.2, 33):** none done. Each connector needs docs, terms, auth and quota review. Blocks M4. Companies House API key needed.
3. **HMRC VAT/EORI:** credentials and production approval not available; adapters stay disabled.
4. **C2PA tooling:** choice (c2patool vs library), licence and PDF support to be verified; trust-list handling. Blocks M3.
5. **OCR engine and LLM provider:** engine, data-handling terms, retention and budget. Synthetic documents only until reviewed.
6. **Frontend framework** (React/Next.js default) and hosting split between UI and API.
7. **Legal readiness:** Terms, Privacy Notice, Acceptable Use, retention schedule, qualified reviewer.
8. **Ratifier identity:** who ratifies the first requirement set (the shipped requirements are `draft`).
9. **Tenant model for RLS:** confirm single database with `org_id` RLS (brief default).
