"""DSSE envelope with an in-toto Statement v1-shaped payload (brief 16). Non-normative until conformance tests exist.

Shapes confirmed against the public DSSE and in-toto specifications is a VERIFY BEFORE BUILD item (DECISIONS.md D-008)."""
import base64
import json

from veracity_core.canonical import canonical_bytes
from veracity_core.language import NOTICE

from .signing import Signer

PAYLOAD_TYPE = "application/vnd.in-toto+json"
STATEMENT_TYPE = "https://in-toto.io/Statement/v1"
PREDICATE_TYPE = "https://example.invalid/veracity/dic/v0.3"  # placeholder on a reserved domain; no real domain is claimed
SCHEMA_VERSION = "dic-0.3"


def pae(payload_type: str, body: bytes) -> bytes:
    t = payload_type.encode()
    return b"DSSEv1 " + str(len(t)).encode() + b" " + t + b" " + str(len(body)).encode() + b" " + body


def build_statement(*, dic_id: str, request_id: str, issued_at: str, signer: Signer, artefacts: list[dict], scope: list[str],
                    assessments: list[dict], composite: dict | None, evidence_manifest: list[dict], trust_list: dict | None,
                    supersedes: str | None, synthetic: bool, trace_summary: list[dict]) -> dict:
    if not artefacts:
        raise ValueError("a DIC subject must include the SHA-256 digest of at least one original artefact")
    return {
        "_type": STATEMENT_TYPE,
        "subject": [{"name": f"artefact:{a['artefact_id']}", "digest": {"sha256": a["sha256"].split(":")[-1]}} for a in artefacts],
        "predicateType": PREDICATE_TYPE,
        "predicate": {
            "schema_version": SCHEMA_VERSION, "dic_id": dic_id, "request_id": request_id,
            "assessment_ids": [a["assessment_id"] for a in assessments], "issued_at": issued_at,
            "issuer": {"key_id": signer.key_id, "algorithm": signer.algorithm, "purpose": signer.purpose},
            "artefacts": [{"artefact_id": a["artefact_id"], "sha256": a["sha256"], "media_type": a.get("media_type")} for a in artefacts],
            "scope": sorted(scope),
            "requirements": [{"requirement_id": a["requirement_ref"]["requirement_id"], "version": a["requirement_ref"]["version"],
                              "digest": a["requirement_ref"]["digest"], "assessment_id": a["assessment_id"], "status": a["status"],
                              "integrity_state": a.get("state"), "rule_branch": a.get("rule_branch"),
                              "missing_data": a.get("missing_data", []), "limitations": a.get("limitations", []),
                              "methods": a.get("methods", {}), "relationships": a.get("relationships", []),
                              "evidence_groups": a.get("evidence_groups", [])} for a in assessments],
            "composite": composite,
            "evidence_manifest": evidence_manifest,
            "c2pa_trust_list": trust_list,
            "trace": trace_summary,
            "supersedes": supersedes,
            "synthetic": synthetic,
            "notice": NOTICE,
            "verification": "Run `veracity-verify check <bundle> --trust <trust-config>`. Checks are reported separately; "
                            "signature validity is not signer trust, authority, truth or consumer acceptance.",
        },
    }


def sign_statement(statement: dict, signer: Signer) -> dict:
    body = canonical_bytes(statement)
    sig = signer.sign(pae(PAYLOAD_TYPE, body))
    return {"payloadType": PAYLOAD_TYPE, "payload": base64.b64encode(body).decode(),
            "signatures": [{"keyid": signer.key_id, "sig": base64.b64encode(sig).decode()}]}


def decode(env: dict) -> dict:
    return json.loads(base64.b64decode(env["payload"]))
