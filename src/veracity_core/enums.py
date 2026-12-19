"""Appendix A enums, verbatim."""
from enum import StrEnum


class IntegrityState(StrEnum):
    ESTABLISHED = "ESTABLISHED"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"
    INDETERMINATE = "INDETERMINATE"


class AssessmentStatus(StrEnum):
    completed = "completed"
    failed = "failed"
    unavailable = "unavailable"
    superseded = "superseded"


class RequirementStatus(StrEnum):
    draft = "draft"
    ratified = "ratified"
    retired = "retired"


class ResolutionStatus(StrEnum):
    resolved_to_ratified_template = "resolved_to_ratified_template"
    needs_human = "needs_human"
    unresolved = "unresolved"
    rejected_out_of_scope = "rejected_out_of_scope"


class IdentifierLockMethod(StrEnum):
    human_confirmed = "human_confirmed"
    caller_asserted = "caller_asserted"
    deterministic_unique_match = "deterministic_unique_match"


class CorporateLinkState(StrEnum):
    LINK_ESTABLISHED = "LINK_ESTABLISHED"
    LINK_POSSIBLE = "LINK_POSSIBLE"
    NO_LINK_FOUND = "NO_LINK_FOUND"
    LINK_UNKNOWN = "LINK_UNKNOWN"


class EvidenceDependencyState(StrEnum):
    DEPENDENCY_ESTABLISHED = "DEPENDENCY_ESTABLISHED"
    DEPENDENCY_POSSIBLE = "DEPENDENCY_POSSIBLE"
    NO_DEPENDENCY_FOUND = "NO_DEPENDENCY_FOUND"
    DEPENDENCY_UNKNOWN = "DEPENDENCY_UNKNOWN"


class MissingDataStatus(StrEnum):
    missing_not_provided = "missing_not_provided"
    not_found = "not_found"
    source_unavailable = "source_unavailable"
    forbidden_or_not_authorised = "forbidden_or_not_authorised"
    stale_or_rollback_suspected = "stale_or_rollback_suspected"
    conflicting_evidence = "conflicting_evidence"
    unresolved_identity_or_scope = "unresolved_identity_or_scope"


class ReviewStatus(StrEnum):
    not_required = "not_required"
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    escalated = "escalated"


class DICCheck(StrEnum):
    passed = "pass"
    fail = "fail"
    not_checked = "not_checked"
    not_applicable = "not_applicable"
    incomplete = "incomplete"


# Section 10.5 capture outcome vocabulary (distinct from missing-data statuses)
CAPTURE_OUTCOMES = ("success", "not_found", "forbidden", "unavailable", "timeout", "rate_limited",
                    "invalid_response", "schema_changed", "stale_or_rollback_suspected", "not_configured")

CORPORATE_STATES = frozenset(s.value for s in CorporateLinkState)
DEPENDENCY_STATES = frozenset(s.value for s in EvidenceDependencyState)
