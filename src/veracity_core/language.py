"""User-facing wording and the language lint (brief 2.4). All fixed user-facing strings live here so one CI test covers them."""
import re

NOTICE = ("This Digital Integrity Certificate records a scoped evidence assessment. It does not by itself make a "
          "transaction safe, lawful or authorised, and it does not establish facts outside the stated requirements, "
          "evidence and limitations.")

PRODUCT_PROMISE = ("Veracity provides a structured, auditable assessment of what defined evidence establishes, within a "
                   "declared scope, under declared methods and limitations.")

STATE_MEANING = {
    "ESTABLISHED": "The defined requirement is supported under its ratified rules, recorded evidence, method versions and stated limitations.",
    "NOT_ESTABLISHED": "The requirement was not established under its rules. This is a scoped result, not a finding that anything is false or forged.",
    "INDETERMINATE": "The available evidence or rules do not permit a valid determination. This is not a failure.",
}

# Section 5 scope table: question and limit, verbatim in meaning.
SCOPES = {
    "artefact_integrity": ("What can be established about bytes and structural anomalies?", "A digest does not prove origin or truth."),
    "artefact_provenance": ("Is provenance or a signature verifiable under configured trust rules?", "Missing credentials do not prove forgery."),
    "registered_identity": ("Does the stated name and number match an official registry record?", "This does not prove a commercial transaction."),
    "entity_status": ("What status did the source report at capture time?", "There is no live guarantee beyond the capture."),
    "sanctions_screen": ("Was an exact match found in the named lists?", "The result is scoped to the lists, fields, method and time."),
    "document_consistency": ("Do supplied fields agree internally and across documents?", "Consistency is not independent corroboration."),
    "corporate_links": ("What corporate links are found, possible or unknown?", "No link found is not independence."),
    "shipment_event": ("Does the evidence establish shipment?", "An invoice alone is insufficient."),
    "delivery_event": ("Does the evidence establish delivery to the recipient, place and time?", "Dispatch is not delivery."),
    "payment_event": ("Does the evidence establish payment?", "An invoice is not proof of payment."),
}

EVIDENCE_GUIDE = {
    "shipment_event": "Carrier tracking, dispatch record, customs entry or logistics platform evidence. Mark whether it was retrieved from the carrier or customs, or supplied by the requester or counterparty.",
    "delivery_event": "Proof of delivery, receiving record, carrier status or counterparty confirmation. Dispatch is not delivery.",
    "payment_event": "Bank remittance confirmation, an authorised payment-system record or a counterparty receipt. An invoice, purchase order or internal spreadsheet alone does not prove payment.",
}

USER_TEMPLATE = ("We checked the supplied file's digest, available provenance indicators, extracted invoice fields and the "
                 "configured company and sanctions sources. The file contains no C2PA manifest and no supported PDF digital "
                 "signature was detected; this does not by itself indicate forgery. Invoice arithmetic and company identifiers "
                 "are reported separately. The supplied invoice does not establish shipment, delivery or payment. Provide "
                 "relevant carrier or customs, receiving, or bank or remittance evidence to assess those events. The "
                 "investigation trace lists the checks and source versions used.")

# Brief 2.4: unqualified wording that must not appear in user-facing strings or generated text.
BANNED_PATTERNS = [
    r"\b(document|invoice|file|artefact|artifact) is authentic\b",
    r"\btransaction (is|was) verified\b",
    r"\b(company|supplier|entity) is independent\b",
    r"\bno sanctions\b",
    r"\bfraud detected\b",
    r"\b100% trusted\b",
    r"\bguaranteed\b",
    r"\bfraud-proof\b",
    r"\b(certificate|dic) proves\b",
    r"\bproves? the truth\b",
]
_RX = [re.compile(p, re.I) for p in BANNED_PATTERNS]


def lint_text(text: str) -> list[str]:
    return [m.group(0) for rx in _RX for m in rx.finditer(text)]


def user_facing_strings() -> list[str]:
    out = [NOTICE, PRODUCT_PROMISE, USER_TEMPLATE, *STATE_MEANING.values(), *EVIDENCE_GUIDE.values()]
    for q, limit in SCOPES.values():
        out += [q, limit]
    return out
