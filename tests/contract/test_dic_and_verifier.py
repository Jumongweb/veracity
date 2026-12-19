import base64
import copy
import json
import zipfile

import pytest

from veracity_core.canonical import canonical_bytes, sha256_hex
from veracity_dic.bundle import build_bundle, keys_entry
from veracity_dic.eligibility import dic_eligible
from veracity_dic.envelope import build_statement, decode, sign_statement
from veracity_dic.signing import LocalDevSigner
from veracity_hound.capture_record import AuthenticityMethod, CaptureRecord
from veracity_verify.check import check_bundle

AT = "2026-10-18T08:00:00Z"
INVOICE = b"%PDF-1.4 synthetic invoice fixture"
BODY = b'{"company_number":"01234567"}'
EXPORT = {"actor": "user_1", "purpose": "supplier_due_diligence", "time": AT, "policy_decision": "default_minimum_export"}


def make_capture(att, body=BODY):
    c = CaptureRecord.build_unsigned(
        capture_id="cap_ch_01234567", org_id="org_demo", source_id="companies_house", purpose_id="supplier_due_diligence",
        request={"method": "GET", "url": "https://fixture.invalid/company/01234567", "query": {}, "sanitised_headers": {}},
        transport={"scheme": "https", "tls_validation": "passed", "retriever_attested": True},
        response={"http_status": 200, "content_type": "application/json", "body_digest": "sha256:" + sha256_hex(body), "byte_length": len(body)},
        source_metadata={"retrieved_at": AT}, validation={"structural_status": "valid"},
        source_authenticity_method=AuthenticityMethod(method="official_https_endpoint", source_signed=False,
                                                      method_assurance="transport_and_endpoint_identity_only",
                                                      limitations=["Retriever signature does not prove the source signed the response."]),
        retriever={"key_id": att.key_id}, timestamp={"status": "unavailable"}, synthetic=True)
    return c.sign(att)


def assessment_dict(state="ESTABLISHED"):
    return {"assessment_id": "assess_1", "status": "completed", "state": state, "rule_branch": "sufficiency_condition_satisfied",
            "requirement_ref": {"requirement_id": "uk_company_identity_match", "version": "0.1.0", "digest": "sha256:" + "a" * 64},
            "missing_data": [], "limitations": ["Establishes only a scoped registry identity match."], "methods": {"m": "1"},
            "relationships": [], "evidence_groups": [["cap_ch_01234567"]]}


@pytest.fixture()
def world():
    issuer, att = LocalDevSigner("dic_issuance"), LocalDevSigner("capture_attestation")
    cap = make_capture(att)
    stmt = build_statement(dic_id="dic_1", request_id="req_1", issued_at=AT, signer=issuer,
                           artefacts=[{"artefact_id": "art_invoice_001", "sha256": "sha256:" + sha256_hex(INVOICE), "media_type": "application/pdf"}],
                           scope=["registered_identity"], assessments=[assessment_dict()], composite=None,
                           evidence_manifest=[{"capture_id": cap.capture_id, "source_id": "companies_house",
                                               "body_digest": cap.response["body_digest"], "retrieved_at": AT}],
                           trust_list=None, supersedes=None, synthetic=True, trace_summary=[])
    env = sign_statement(stmt, issuer)
    keys = {**keys_entry(issuer), **keys_entry(att)}
    data, rec = build_bundle(env, [cap.model_dump(mode="json")], keys, export=EXPORT)
    trust = {"trust_config_version": "0.1",
             "trusted_issuers": [{"key_id": issuer.key_id, "public_key": keys[issuer.key_id]["public_key_spki_b64"],
                                  "purposes": ["dic_issuance"], "valid_from": "2026-01-01T00:00:00Z"}],
             "trusted_capture_attesters": [{"key_id": att.key_id, "purposes": ["capture_attestation"]}]}
    return dict(issuer=issuer, att=att, cap=cap, env=env, keys=keys, data=data, rec=rec, trust=trust, stmt=stmt)


def write(tmp_path, data, name="b.zip"):
    p = tmp_path / name
    p.write_bytes(data)
    return str(p)


def rewrite(data, edit):
    import io
    zin = zipfile.ZipFile(io.BytesIO(data))
    items = {n: zin.read(n) for n in zin.namelist()}
    edit(items)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for n, v in items.items():
            z.writestr(n, v)
    return buf.getvalue()


def results(path, trust, **kw):
    return {k: v["result"] for k, v in check_bundle(path, trust, **kw)["checks"].items()}


def test_valid_bundle_checks_pass_separately_and_logic_is_not_checked(tmp_path, world):
    art = tmp_path / "invoice.pdf"
    art.write_bytes(INVOICE)
    r = results(write(tmp_path, world["data"]), world["trust"], artefact_paths=[str(art)])
    assert r["envelope_schema_valid"] == r["signature_valid"] == r["signer_trusted_under_config"] == "pass"
    assert r["subject_matches_supplied_artefact"] == r["capture_attester_recognised"] == r["capture_signatures_valid"] == "pass"
    assert r["bundle_consistent"] == "pass"
    assert r["observations_match_captures"] == "not_applicable"       # raw responses are not exported by default
    assert r["revocation_or_supersession_status"] == "not_checked"
    assert r["assessment_logic_reproduced"] == "not_checked"


def test_altered_artefact_fails_subject_binding(tmp_path, world):
    art = tmp_path / "invoice.pdf"
    art.write_bytes(INVOICE + b" edited")
    r = results(write(tmp_path, world["data"]), world["trust"], artefact_paths=[str(art)])
    assert r["subject_matches_supplied_artefact"] == "fail" and r["signature_valid"] == "pass"


def test_unknown_key_is_valid_but_untrusted(tmp_path, world):
    r = results(write(tmp_path, world["data"]), {**world["trust"], "trusted_issuers": []})
    assert r["signature_valid"] == "pass" and r["signer_trusted_under_config"] == "fail"


def test_wrong_purpose_is_untrusted(tmp_path, world):
    t = copy.deepcopy(world["trust"])
    t["trusted_issuers"][0]["purposes"] = ["capture_attestation"]
    assert results(write(tmp_path, world["data"]), t)["signer_trusted_under_config"] == "fail"


def test_altered_payload_fails_signature(tmp_path, world):
    def edit(items):
        env = json.loads(items["dic.dsse.json"])
        st = json.loads(base64.b64decode(env["payload"]))
        st["predicate"]["requirements"][0]["integrity_state"] = "NOT_ESTABLISHED"
        env["payload"] = base64.b64encode(canonical_bytes(st)).decode()
        items["dic.dsse.json"] = json.dumps(env).encode()
    r = results(write(tmp_path, rewrite(world["data"], edit)), world["trust"])
    assert r["signature_valid"] == "fail" and r["envelope_schema_valid"] == "pass"


def test_malformed_envelope_and_missing_files(tmp_path, world):
    bad = rewrite(world["data"], lambda i: i.__setitem__("dic.dsse.json", b"{not json"))
    r = results(write(tmp_path, bad), world["trust"])
    assert r["envelope_schema_valid"] == "fail" and r["signature_valid"] == "not_checked"
    r = results(write(tmp_path, rewrite(world["data"], lambda i: i.pop("manifest.json")), "m.zip"), world["trust"])
    assert r["envelope_schema_valid"] == "fail"


def test_unrecognised_capture_attester_and_tampered_capture_signature(tmp_path, world):
    t = {**world["trust"], "trusted_capture_attesters": []}
    r = results(write(tmp_path, world["data"]), t)
    assert r["capture_attester_recognised"] == "fail" and r["capture_signatures_valid"] == "pass"

    def edit(items):
        n = "captures/cap_ch_01234567.json"
        c = json.loads(items[n])
        c["source_id"] = "somewhere_else"
        items[n] = canonical_bytes(c)
    r = results(write(tmp_path, rewrite(world["data"], edit), "c.zip"), world["trust"])
    assert r["capture_signatures_valid"] == "fail"
    assert r["bundle_consistent"] == "fail"          # manifest digest also no longer matches


def test_permitted_blobs_are_checked_and_tampering_detected(tmp_path, world):
    dig = world["cap"].response["body_digest"]
    data, rec = build_bundle(world["env"], [world["cap"].model_dump(mode="json")], world["keys"], permitted_blobs={dig: BODY}, export=EXPORT)
    assert results(write(tmp_path, data), world["trust"])["observations_match_captures"] == "pass"
    assert "blobs/" + dig.split(":")[1] in rec["contents"]
    bad = rewrite(data, lambda i: i.__setitem__("blobs/" + dig.split(":")[1], BODY + b"x"))
    assert results(write(tmp_path, bad, "t.zip"), world["trust"])["observations_match_captures"] == "fail"


def test_default_export_omits_raw_responses_and_records_the_export(world):
    assert not [n for n in world["rec"]["contents"] if n.startswith("blobs/")]
    assert world["rec"]["actor"] == "user_1" and world["rec"]["purpose"] == "supplier_due_diligence"


def test_key_rotation_old_signer_untrusted_after_validity_window(tmp_path, world):
    t = copy.deepcopy(world["trust"])
    t["trusted_issuers"][0]["valid_from"] = "2026-11-01T00:00:00Z"          # rotated: this key now starts after issuance
    assert results(write(tmp_path, world["data"]), t)["signer_trusted_under_config"] == "fail"
    t["trusted_issuers"][0]["valid_from"], t["trusted_issuers"][0]["valid_until"] = "2026-01-01T00:00:00Z", "2026-10-01T00:00:00Z"
    assert results(write(tmp_path, world["data"], "r.zip"), t)["signer_trusted_under_config"] == "fail"


def test_supplied_status_reports_supersession_and_revocation(tmp_path, world):
    p = write(tmp_path, world["data"])
    assert results(p, world["trust"], status={"revoked_key_ids": [], "superseded_dic_ids": {}, "as_of": "2026-10-18"})["revocation_or_supersession_status"] == "pass"
    assert results(p, world["trust"], status={"superseded_dic_ids": {"dic_1": "dic_2"}})["revocation_or_supersession_status"] == "fail"
    assert results(p, world["trust"], status={"revoked_key_ids": [world["issuer"].key_id]})["revocation_or_supersession_status"] == "fail"


def test_capture_attester_is_not_the_source_signer(world):
    am = world["cap"].source_authenticity_method
    assert am.source_signed is False and "does not prove" in am.limitations[0]


def test_summary_and_notice_in_bundle(world):
    z = zipfile.ZipFile(__import__("io").BytesIO(world["data"]))
    from veracity_core.language import NOTICE, lint_text
    summary = z.read("summary.txt").decode()
    assert NOTICE in summary and "SYNTHETIC" in summary and lint_text(summary) == []
    assert decode(world["env"])["predicate"]["notice"] == NOTICE


def test_statement_requires_artefact_digest_subject(world):
    with pytest.raises(ValueError):
        build_statement(dic_id="d", request_id="r", issued_at=AT, signer=world["issuer"], artefacts=[], scope=[], assessments=[], composite=None,
                        evidence_manifest=[], trust_list=None, supersedes=None, synthetic=True, trace_summary=[])


def elig(**kw):
    base = dict(request_artefact_digests={"a"}, declared_subject_digests={"a"}, purpose_authorised=True, policy_blocks_issuance=False,
                pending_adverse_review=False)
    a = {**assessment_dict(), "requirement_status": "ratified", "trace_complete": True}
    return dic_eligible(kw.pop("assessments", [a]), **{**base, **kw})


def test_issuance_gates():
    assert elig().eligible
    d = {**assessment_dict(), "requirement_status": "draft", "trace_complete": True}
    assert "requirement_not_ratified:uk_company_identity_match" in elig(assessments=[d]).reasons
    f = {**assessment_dict(), "requirement_status": "ratified", "status": "failed", "trace_complete": True}
    assert any(r.startswith("assessment_not_completed") for r in elig(assessments=[f]).reasons)
    inc = {**assessment_dict("INDETERMINATE"), "requirement_status": "ratified", "trace_complete": True}
    assert not elig(assessments=[inc]).eligible
    assert elig(assessments=[inc], profile_permits_indeterminate=True).eligible       # eligibility never changes the state
    assert "subject_digests_do_not_match_request_scope" in elig(declared_subject_digests={"b"}).reasons
    assert "adverse_review_pending" in elig(pending_adverse_review=True).reasons
    assert "purpose_not_authorised" in elig(purpose_authorised=False).reasons
    assert "policy_blocks_issuance" in elig(policy_blocks_issuance=True).reasons
    nt = {**assessment_dict(), "requirement_status": "ratified", "trace_complete": False}
    assert "trace_incomplete:uk_company_identity_match" in elig(assessments=[nt]).reasons
