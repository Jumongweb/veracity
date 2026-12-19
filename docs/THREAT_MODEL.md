# Threat model (working draft, M0)
Covers brief 23.1. Status of mitigation: **Built** (tested here), **Designed** (specified, not built), **Open**.

| Threat | Mitigation | Status |
|---|---|---|
| Hidden prompt injection in documents | Document text is data; Core is closed-operator and takes no instructions; model output is a proposal only | Core: Built. Extraction path: Designed |
| Altered or replayed bundles | Signature, artefact digest binding, manifest digests, supersession status input | Built (revocation freshness limited offline) |
| Source rollback / schema drift | Rollback check and typed statuses specified | Designed (M4) |
| False adverse match | Human review before issuance or sharing; exact matching only | Designed (M4/M7) |
| Cross-tenant leakage, SSRF, XSS/CSRF, malicious files, key compromise, LLM cost abuse | See brief 23.2 | Open (M2-M3, M7) |
| Ledger rewrite by privileged DB admin | Hash chain detects most edits but does not prevent them; no claim of absolute immutability | Designed (M2) |
