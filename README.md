# Veracity Core MVP (build in progress)

Implements `docs/BUILD_BRIEF.md` (MVP Build Brief v0.3). **This repository is not the finished MVP.** It contains the
milestones listed as built below, with tests. Everything else is not started and is not simulated.

> Veracity provides a structured, auditable assessment of what defined evidence establishes, within a declared scope,
> under declared methods and limitations.

## Milestone status (brief section 29)

| Milestone | Status | What exists |
|---|---|---|
| M0 Foundations | **Built** | Layout, CI (`make check`), decisions log, threat model, import-boundary tests, schema export. |
| M1 Semantics | **Built** | Pure Core, Appendix A enums, requirement schema and ratification, closed condition-tree operators, typed missing data, separate relationship families, identifier locks, language lint, golden scenario. |
| M2 Platform | **Not started** | PostgreSQL, RLS, auth/sessions/CSRF, blob store, durable events, ledger. |
| M3 Artefacts/captures | **Partial** | CaptureRecord contract only. No intake, sandbox, OCR, C2PA, PDF signatures, XML/CSV locators or timestamps. |
| M4 Sources/requirements | **Not started** | No connectors (Companies House, GLEIF, OFAC, UN, UK list, RDAP, HMRC). Request interpreter not built. |
| M5 Assessment/trace | **Built (pure part)** | `assess`, `rule_branch`, seven-item explain, `explain_change`, replay incl. `incomplete`. Persistence of traces is M2. |
| M6 DIC/verifier | **Partial** | DSSE + in-toto-shaped envelope, local-dev and (untested) KMS signer, eligibility gates, bundle, standalone offline verifier. KMS signing is not exercised. |
| M7 Hardening/beta | **Not started** | Workbench UI, review queue, ratifier UI, monitoring, restore test, legal documents. |

Requirements in `requirements/` ship as `draft`. A named ratifier must ratify them; tests ratify copies under a labelled test identity.

## Run

```bash
pip install -e ".[dev]"
make check        # lint + 53 tests, fixtures only, no network
veracity-verify check bundle.zip --trust trust.json [--artefact original.pdf] [--status status.json]
```

## What this does not show yet

No live evidence has been captured, no document has been parsed, no hosted service exists. The golden scenario feeds
hand-specified synthetic findings into the Core to prove state logic; it does not prove that OCR, C2PA or any connector works.
See `DECISIONS.md` for open questions that block later milestones.
# veracity
