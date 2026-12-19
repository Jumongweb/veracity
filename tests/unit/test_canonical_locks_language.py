import pytest

from veracity_core.canonical import canonical_bytes, digest_obj
from veracity_core.language import BANNED_PATTERNS, lint_text, user_facing_strings
from veracity_hound.locks import (
    caller_asserted,
    deterministic_unique_match,
    human_confirmed,
    normalise_name_v1,
)

AT = "2026-10-18T08:00:00Z"


def test_canonical_stable_and_rejects_floats():
    assert canonical_bytes({"b": 1, "a": ["é", None, True]}) == b'{"a":["\xc3\xa9",null,true],"b":1}'
    assert digest_obj({"a": 1}) == digest_obj({"a": 1})
    for bad in ({"x": 1.5}, {"x": [0.1]}, {"x": {1: 2}}):
        with pytest.raises(TypeError):
            canonical_bytes(bad)
    assert canonical_bytes({"total": "52400.00", "minor_units": 5240000})  # decimal strings and integers are fine


def test_language_lint_rejects_banned_claims_and_passes_all_shipped_strings():
    samples = ["The invoice is authentic.", "The transaction is verified.", "The company is independent.", "No sanctions.",
               "Fraud detected.", "This is 100% trusted.", "guaranteed", "fraud-proof", "The certificate proves the truth."]
    assert all(lint_text(s) for s in samples), "every banned pattern must fire"
    assert len(BANNED_PATTERNS) >= len(samples) - 1
    assert lint_text("No exact match was found in the named lists, versions and fields using the stated method.") == []
    assert [s for s in user_facing_strings() if lint_text(s)] == []


def test_standing_notice_text_is_verbatim():
    from veracity_core.language import NOTICE
    assert NOTICE == ("This Digital Integrity Certificate records a scoped evidence assessment. It does not by itself make a "
                      "transaction safe, lawful or authorised, and it does not establish facts outside the stated requirements, "
                      "evidence and limitations.")


def test_name_normalisation_is_exact_not_fuzzy():
    assert normalise_name_v1("  ACME   Supplies, Ltd. ") == normalise_name_v1("acme supplies ltd")
    assert normalise_name_v1("Acme Supply Ltd") != normalise_name_v1("Acme Supplies Ltd")


REC = {"entity_id": "gb:01234567", "name": "Acme Supplies Ltd"}


def test_caller_asserted_needs_one_record_and_matching_name():
    ok = caller_asserted("gb:01234567", "ACME SUPPLIES LTD.", "GB", "supplier_due_diligence", AT, [REC], ["cap1"])
    assert ok.status == "locked" and ok.lock.method == "caller_asserted"
    assert caller_asserted("gb:01234567", "Other Ltd", "GB", "p", AT, [REC], []).status == "needs_human"
    many = caller_asserted("gb:01234567", "Acme Supplies Ltd", "GB", "p", AT, [REC, {**REC, "entity_id": "gb:99"}], [])
    assert many.status == "needs_human" and many.lock is None      # never selects the first result
    assert caller_asserted("gb:01234567", "Acme", "GB", "p", AT, [], []).status == "unresolved"


def test_unique_match_and_human_confirmation():
    assert deterministic_unique_match("gb:01234567", "GB", "p", AT, [REC], []).status == "locked"
    assert deterministic_unique_match("gb:01234567", "GB", "p", AT, [REC, REC], []).status == "unresolved"
    assert human_confirmed({"entity_id": "gb:1", "jurisdiction": "GB"}, "p", "user_1", AT, []).lock.actor == "user_1"
    assert human_confirmed({"entity_id": "gb:1", "jurisdiction": "GB"}, "p", "", AT, []).status == "unresolved"
