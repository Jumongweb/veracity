"""Downstream consumer policy (brief 22, 28). Never changes Integrity State; no payment execution."""
from veracity_core.models import AssessmentRecord

ACTIONS = {"ALLOW_FURTHER_PROCESSING", "HOLD", "HOLD_FOR_REVIEW", "ESCALATE", "REJECT", "HUMAN_REVIEW_BEFORE_SHARE", "DO_NOT_ISSUE_DIC"}


def evaluate_policy(policy: dict, a: AssessmentRecord, finding_names_true: set[str] | None = None) -> str:
    flagged = finding_names_true or {f.name for f in a.findings if f.value is True}
    for rule in policy["rules"]:
        w = rule["when"]
        if "assessment_status" in w and a.status != w["assessment_status"]:
            continue
        if "integrity_state" in w and a.state != w["integrity_state"]:
            continue
        if "finding" in w and w["finding"] not in flagged:
            continue
        if rule["action"] not in ACTIONS:
            raise ValueError(f"unknown policy action {rule['action']}")
        return rule["action"]
    return "HOLD"  # fail closed
