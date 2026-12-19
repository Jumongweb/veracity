import json

from helpers import AT, ROOT, ctx, ev_status, finding, lock, ratified  # noqa: F401
from veracity_core.assess import assess
from veracity_core.language import USER_TEMPLATE, lint_text

EXPECTED = json.loads((ROOT / "fixtures" / "golden" / "expected_assessment.json").read_text())
ART, CH, SAN = "art_invoice_001", "cap_ch_01234567", "cap_uk_sanctions_fixture"


def inputs(rid):
    ext = lambda n, v, role, cap, ev: finding(n, v, role, "external_capture", ev, [cap])  # noqa: E731
    table = {
        "artefact_integrity": ([finding("digest_computed", True, "artefact_digest")], []),
        "artefact_c2pa_provenance": ([finding("c2pa_outcome", "absent", "c2pa_check"),
                                      finding("c2pa_trust", "trust_status_unknown", "c2pa_check")], []),
        "invoice_arithmetic_consistent": ([finding("arithmetic_consistent", True, "invoice_fields", "derived")], []),
        "uk_company_identity_match": ([ext("registry_record_found", True, "companies_house_profile", CH, CH),
                                       ext("company_number_exact_match", True, "companies_house_profile", CH, CH),
                                       ext("normalised_name_match", True, "companies_house_profile", CH, CH)], []),
        "uk_sanctions_exact_screen": ([ext("list_structurally_valid", True, "sanctions_capture", SAN, SAN),
                                       ext("rollback_check", "passed", "sanctions_capture", SAN, SAN),
                                       ext("potential_sanctions_match", False, "sanctions_capture", SAN, SAN)], []),
    }
    if rid in table:
        return table[rid]
    role = {"shipment_event": "shipment_evidence", "delivery_event": "proof_of_delivery", "payment_event": "payment_evidence"}[rid]
    return [], [ev_status(role, "missing_not_provided")]


def test_golden_per_requirement_exact():
    for rid, exp in EXPECTED["per_requirement"].items():
        f, st = inputs(rid)
        a = assess(ratified(rid), f, [], ctx(locked=True, status=st))
        assert (a.status, a.state, a.rule_branch) == (exp["status"], exp["state"], exp["rule_branch"]), rid
        for m in exp.get("missing", []):
            assert any(x.status == m["status"] and x.evidence_role == m["evidence_role"] for x in a.missing_data), rid
        assert a.synthetic is True and a.trace_complete
        assert a.requirement_ref["requirement_id"] == rid


def test_golden_no_composite_without_profile():
    assert EXPECTED["composite"] is None


def test_golden_user_template_is_lint_clean_and_not_a_claim_of_occurrence():
    assert lint_text(USER_TEMPLATE) == []
    assert "does not establish shipment, delivery or payment" in USER_TEMPLATE


def test_event_gaps_name_the_missing_evidence_role():
    a = assess(ratified("delivery_event"), [], [], ctx(status=[ev_status("proof_of_delivery", "missing_not_provided")]))
    assert a.state == "INDETERMINATE" and a.missing_data[0].explanation.startswith("No evidence was supplied")
