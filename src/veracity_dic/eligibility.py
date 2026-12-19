"""DIC issuance gates (brief 16.3, 28). Versioned rule with reason codes. Eligibility is not an Integrity State and
cannot turn INDETERMINATE into ESTABLISHED."""
from dataclasses import dataclass, field

RULE_VERSION = "dic-eligibility-0.1"


@dataclass
class Eligibility:
    eligible: bool
    reasons: list[str] = field(default_factory=list)
    rule_version: str = RULE_VERSION


def dic_eligible(assessments: list[dict], *, request_artefact_digests: set[str], declared_subject_digests: set[str],
                 purpose_authorised: bool, policy_blocks_issuance: bool, pending_adverse_review: bool,
                 export_permitted: bool = True, profile_permits_indeterminate: bool = False,
                 tenant_permitted: bool = True) -> Eligibility:
    reasons: list[str] = []
    for a in assessments:
        rid = a["requirement_ref"]["requirement_id"]
        if a.get("requirement_status") != "ratified":
            reasons.append(f"requirement_not_ratified:{rid}")
        if a["status"] != "completed":
            reasons.append(f"assessment_not_completed:{rid}:{a['status']}")
        if not a.get("trace_complete", False):
            reasons.append(f"trace_incomplete:{rid}")
        if not a.get("limitations"):
            reasons.append(f"required_limitations_missing:{rid}")
        if a["status"] == "completed" and a.get("state") == "INDETERMINATE" and not profile_permits_indeterminate:
            reasons.append(f"indeterminate_not_permitted_by_profile:{rid}")
    if request_artefact_digests != declared_subject_digests:
        reasons.append("subject_digests_do_not_match_request_scope")
    if not purpose_authorised:
        reasons.append("purpose_not_authorised")
    if not tenant_permitted:
        reasons.append("tenant_permission_failed")
    if policy_blocks_issuance:
        reasons.append("policy_blocks_issuance")
    if not export_permitted:
        reasons.append("policy_forbids_export")
    if pending_adverse_review:
        reasons.append("adverse_review_pending")
    return Eligibility(not reasons, sorted(set(reasons)))
