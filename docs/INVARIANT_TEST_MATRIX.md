# Invariant-to-test matrix (brief 26)

| Invariant | Test | Status |
|---|---|---|
| Determinism | `tests/unit/test_core_invariants.py::test_determinism_same_inputs_same_bytes` | Built |
| Policy downstream | `...::test_policy_is_downstream_and_never_changes_state` | Built |
| Unknown dependency is not independence | `...::test_unknown_or_absent_dependency_is_not_independence` | Built |
| External capture required | `...::test_external_fact_requires_capture_reference` | Built |
| Replay no refetch | `...::test_replay_matches_without_network_and_goes_incomplete_when_blob_purged` (sockets blocked in `conftest.py`) | Built |
| Ratified requirement | `...::test_draft_requirement_cannot_assess_and_failure_has_no_state`; `tests/contract/...::test_issuance_gates` | Built |
| Artefact binding | `tests/contract/test_dic_and_verifier.py::test_altered_artefact_fails_subject_binding` | Built |
| Verifier independence | `tests/import_boundaries/test_import_boundaries.py::test_verifier_is_independent` | Built (server-off CLI test pending packaging) |
| Capture attester is not source signer | `...::test_capture_attester_is_not_the_source_signer` | Built |
| Unavailable is not no-match | `...::test_timeout_is_never_a_no_match` | Built (connector-level test pending M4) |
| Relationship families separate | `...::test_relationship_families_never_share_states` | Built (integration test pending M2) |
| Language discipline | `tests/unit/test_canonical_locks_language.py` | Built |
| Tenant isolation | - | **Pending M2** |
| Prompt injection boundary | `...::test_prompt_injection_text_is_inert_data` (Core only) | Partial; extraction-path tests pending M3 |
| Purge affects replay | Replay `incomplete` tested; audit-event half | Partial; pending M2 |
