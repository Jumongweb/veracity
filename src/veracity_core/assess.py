"""Pure assessment function (brief 13.1-13.2). No I/O, network, database, model, clock or randomness.

Exact ordering of determination (versioned rule `determination-order-0.1`, see DECISIONS.md D-004):
  0 requirement must be ratified (else RequirementNotRatified)
  1 scope/identity resolution          -> INDETERMINATE  unresolved_identity_or_scope
  2 identifier lock (when required)    -> INDETERMINATE  identifier_unlocked | identifier_lock_purpose_mismatch
  3 required source unavailable        -> on_unavailable_source
  4 required evidence missing          -> on_missing_evidence
  5 unresolved conflict                -> on_contradiction
  6 dependency unresolved              -> on_dependency_unknown
  7 condition tree                     -> NOT_ESTABLISHED | ESTABLISHED
"""
from .canonical import digest_obj
from .conditions import Env, evaluate, independent_count, referenced_findings, walk
from .errors import ExternalFactWithoutCapture, InvalidInput
from .grouping import build_groups
from .models import AssessmentRecord, Context, Finding, MissingData, Relationship, TraceNode
from .requirement import require_ratified, requirement_ref, validate_requirement

RULE_VERSION = "determination-order-0.1"
UNAVAILABLE = {"source_unavailable", "forbidden_or_not_authorised", "stale_or_rollback_suspected"}
MAP = {"indeterminate": "INDETERMINATE", "not_established": "NOT_ESTABLISHED"}
EXPLANATIONS = {
    "missing_not_provided": "No evidence was supplied or retrieved for this role.",
    "not_found": "The source was queried successfully and no record was found under the stated method.",
    "source_unavailable": "The source could not be reached or returned no usable response. This is never treated as a no-match.",
    "forbidden_or_not_authorised": "Terms, permissions or credentials prohibit access; no alternative route was used.",
    "stale_or_rollback_suspected": "The evidence fails temporal or version rules or appears rolled back.",
    "conflicting_evidence": "Relevant findings disagree under the conflict rule.",
    "unresolved_identity_or_scope": "The subject, requirement or a parameter is ambiguous or out of bounds.",
}


def _inputs_digest(req, findings, rels, ctx) -> str:
    return digest_obj({"requirement": req, "findings": [f.model_dump(mode="json") for f in findings],
                       "relationships": [r.model_dump(mode="json") for r in rels], "context": ctx.model_dump(mode="json")})


def check_captures(findings: list[Finding]) -> None:
    for f in findings:
        if f.origin == "external_capture" and not f.capture_ids:
            raise ExternalFactWithoutCapture(f"finding {f.finding_id} ({f.name}) is an external fact without a capture reference")


def _conflicts(req: dict, findings: list[Finding]) -> list[str]:
    names = referenced_findings(req["condition"])
    out = []
    for n in sorted(names):
        vals = {repr(f.value) for f in findings if f.name == n}
        if len(vals) > 1:
            out.append(n)
    return out


def assess(requirement: dict, findings: list[Finding], relationships: list[Relationship], context: Context) -> AssessmentRecord:
    validate_requirement(requirement)
    require_ratified(requirement)
    check_captures(findings)
    idig = _inputs_digest(requirement, findings, relationships, context)
    ref = requirement_ref(requirement)
    groups = build_groups(findings, relationships)
    methods = {f.method_id: f.method_version for f in findings}
    methods["determination_order"] = RULE_VERSION
    status_by_role = {s.role: s for s in context.evidence_status}
    missing: list[MissingData] = []
    trace: list[TraceNode] = []

    def done(state: str, reason: str, branch: str | None = None) -> AssessmentRecord:
        lims = set(requirement["limitations"])
        if context.synthetic or any(f.synthetic for f in findings):
            lims.add("Synthetic data: inputs were invented for demonstration or testing.")
        if any(f.origin == "requester_supplied" for f in findings):
            lims.add("Requester-supplied documents share one lineage group by default; agreement between them is consistency, not independent corroboration.")
        return AssessmentRecord(
            assessment_id="assess_" + digest_obj({"in": idig, "v": RULE_VERSION})[7:23], status="completed", requirement_ref=ref,
            subject_id=context.subject.subject_id, scope=context.scope, state=state, reason=reason, rule_branch=branch or reason,
            trace=trace, trace_complete=not context.missing_blobs, findings=sorted(findings, key=lambda f: f.finding_id),
            relationships=sorted(relationships, key=lambda r: r.relationship_id), evidence_groups=groups, missing_data=missing,
            limitations=sorted(lims), methods=dict(sorted(methods.items())), assessed_at=context.assessed_at, inputs_digest=idig,
            synthetic=context.synthetic or any(f.synthetic for f in findings))

    # 1 resolution
    if context.resolution_status != "resolved_to_ratified_template":
        missing.append(MissingData(status="unresolved_identity_or_scope", evidence_role="*",
                                   explanation=EXPLANATIONS["unresolved_identity_or_scope"]))
        return done("INDETERMINATE", "unresolved_identity_or_scope")
    # 2 identifier lock
    if requirement.get("requires_identifier_lock", False):
        lock = context.subject.identifier_lock
        if lock is None:
            missing.append(MissingData(status="unresolved_identity_or_scope", evidence_role="identifier_lock",
                                       explanation="No identifier lock exists for this subject and purpose."))
            return done("INDETERMINATE", "identifier_unlocked")
        if lock.purpose_id != context.purpose_id:
            missing.append(MissingData(status="unresolved_identity_or_scope", evidence_role="identifier_lock",
                                       explanation="The identifier lock was made for a different purpose and is not reused."))
            return done("INDETERMINATE", "identifier_lock_purpose_mismatch")
    roles = [r for r in requirement["evidence_roles"] if r.get("required", True)]
    have = {r["role"]: any(f.role == r["role"] for f in findings) for r in roles}
    # 3 unavailable
    unavailable_roles = [r["role"] for r in roles if not have[r["role"]] and status_by_role.get(r["role"]) and status_by_role[r["role"]].status in UNAVAILABLE]
    if unavailable_roles:
        for role in unavailable_roles:
            st = status_by_role[role].status
            missing.append(MissingData(status=st, evidence_role=role, explanation=EXPLANATIONS[st]))
        stale = all(status_by_role[r].status == "stale_or_rollback_suspected" for r in unavailable_roles)
        key = requirement.get("on_stale_or_rollback", requirement.get("on_unavailable_source", "indeterminate")) if stale \
            else requirement.get("on_unavailable_source", "indeterminate")
        return done(MAP[key], "stale_or_rollback_suspected" if stale else "required_source_unavailable")
    # 4 missing
    missing_roles = [r["role"] for r in roles if not have[r["role"]]]
    if missing_roles:
        for role in missing_roles:
            st = status_by_role[role].status if role in status_by_role and status_by_role[role].status in ("not_found",) else "missing_not_provided"
            missing.append(MissingData(status=st, evidence_role=role, explanation=EXPLANATIONS[st]))
        return done(MAP[requirement.get("on_missing_evidence", "indeterminate")], "required_evidence_missing")
    # 5 conflict
    conflicts = _conflicts(requirement, findings)
    if conflicts:
        for n in conflicts:
            missing.append(MissingData(status="conflicting_evidence", evidence_role=n, explanation=EXPLANATIONS["conflicting_evidence"]))
        return done(MAP[requirement.get("on_contradiction", "indeterminate")], "unresolved_conflict")
    # 6 dependency
    env = Env(findings, relationships, groups, context.assessed_at)
    for node in walk(requirement["condition"]):
        if (node.get("op") or node.get("predicate")) == "count_independent_groups":
            n, unresolved = independent_count(env, node["role"], set(node["independence_criteria"]))
            if n < node["min"] and unresolved:
                missing.append(MissingData(status="missing_not_provided",
                                           evidence_role=node["role"],
                                           explanation="Positive evidence of independent origin is missing for at least one pair of evidence groups; "
                                                       "no known dependency is not independence."))
                return done(MAP[requirement.get("on_dependency_unknown", "indeterminate")], "dependency_unresolved")
    # 7 condition
    ok, trace = evaluate(requirement["condition"], env)
    if ok:
        return done("ESTABLISHED", "sufficiency_condition_satisfied")
    failed = [t.path for t in trace if not t.result and t.op not in ("all", "any", "not")]
    return done("NOT_ESTABLISHED", "sufficiency_condition_not_satisfied",
                "sufficiency_condition_not_satisfied:" + ",".join(failed or ["condition"]))


def assess_or_fail(requirement: dict, findings: list[Finding], relationships: list[Relationship], context: Context) -> AssessmentRecord:
    """Execution problems yield status failed/unavailable with no Integrity State (brief 13.4)."""
    try:
        return assess(requirement, findings, relationships, context)
    except (InvalidInput, ValueError, ExternalFactWithoutCapture) as e:
        return _failed(requirement, findings, relationships, context, "failed", f"{type(e).__name__}: {e}")
    except Exception as e:  # noqa: BLE001  (includes RequirementNotRatified: no purported state)
        return _failed(requirement, findings, relationships, context, "failed", f"{type(e).__name__}: {e}")


def _failed(req, findings, rels, ctx, status, why) -> AssessmentRecord:
    idig = digest_obj({"failed": why, "at": ctx.assessed_at, "subject": ctx.subject.subject_id})
    return AssessmentRecord(
        assessment_id="assess_" + idig[7:23], status=status, requirement_ref={"requirement_id": str(req.get("requirement_id")),
        "version": str(req.get("version")), "digest": "sha256:" + "0" * 64}, subject_id=ctx.subject.subject_id, scope=ctx.scope,
        assessed_at=ctx.assessed_at, inputs_digest=idig, failure_reason=why, synthetic=ctx.synthetic)
