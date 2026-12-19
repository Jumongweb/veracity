"""Seven-item explanation and change comparison, generated from the recorded execution (brief 13.3)."""
from .models import AssessmentRecord


def explain(rec: AssessmentRecord) -> dict:
    return {
        "1_requirement": rec.requirement_ref,
        "2_scope": {"scope": rec.scope, "subject_id": rec.subject_id},
        "3_evidence_references": sorted({c for f in rec.findings for c in f.capture_ids} | {f.evidence_id for f in rec.findings}),
        "4_methods": rec.methods,
        "5_findings": [{"finding_id": f.finding_id, "name": f.name, "value": f.value, "role": f.role, "origin": f.origin,
                        "evidence_id": f.evidence_id, "capture_ids": f.capture_ids, "locator": f.locator} for f in rec.findings],
        "6_rule_branch": {"state": rec.state, "reason": rec.reason, "rule_branch": rec.rule_branch,
                          "trace": [t.model_dump() for t in rec.trace]},
        "7_limitations_and_exclusions": {"limitations": rec.limitations, "missing_data": [m.model_dump() for m in rec.missing_data]},
        "trace_complete": rec.trace_complete,
        "synthetic": rec.synthetic,
    }


def _ids(items, key):
    return {key(i) for i in items}


def explain_change(a: AssessmentRecord, b: AssessmentRecord) -> dict:
    fa = {f.finding_id: f for f in a.findings}
    fb = {f.finding_id: f for f in b.findings}
    ra = _ids(a.relationships, lambda r: r.relationship_id)
    rb = _ids(b.relationships, lambda r: r.relationship_id)
    ev = lambda r: {c for f in r.findings for c in f.capture_ids}  # noqa: E731
    return {
        "scope": {"from": a.scope, "to": b.scope, "changed": a.scope != b.scope},
        "evidence": {"added": sorted(ev(b) - ev(a)), "removed": sorted(ev(a) - ev(b))},
        "methods": {"from": a.methods, "to": b.methods, "changed": a.methods != b.methods},
        "findings": {"added": sorted(set(fb) - set(fa)), "removed": sorted(set(fa) - set(fb)),
                     "changed": sorted(k for k in set(fa) & set(fb) if fa[k] != fb[k])},
        "relationships": {"added": sorted(rb - ra), "removed": sorted(ra - rb)},
        "rules": {"requirement_from": a.requirement_ref, "requirement_to": b.requirement_ref,
                  "rule_branch_from": a.rule_branch, "rule_branch_to": b.rule_branch},
        "state": {"from": a.state, "to": b.state, "changed": a.state != b.state},
        "limitations": {"added": sorted(set(b.limitations) - set(a.limitations)), "removed": sorted(set(a.limitations) - set(b.limitations))},
    }
