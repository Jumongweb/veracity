"""Pure data models for Veracity Core. No I/O, no Hound/web/DB imports (brief 4.3)."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, StrictBool, StrictInt, StrictStr, model_validator

from .enums import CORPORATE_STATES, DEPENDENCY_STATES

SCHEMA_VERSION = "assessment-0.1"
Scalar = StrictStr | StrictInt | StrictBool | None
Origin = Literal["external_capture", "deterministic_artefact", "requester_supplied", "derived"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class IdentifierLock(Strict):
    method: Literal["human_confirmed", "caller_asserted", "deterministic_unique_match"]
    purpose_id: str
    entity_id: str
    jurisdiction: str
    locked_at: str
    actor: str | None = None
    evidence_refs: list[str] = []


class Finding(Strict):
    finding_id: str
    name: str
    value: Scalar
    role: str
    origin: Origin
    evidence_id: str                     # the evidence item (capture, artefact, document) the finding comes from
    capture_ids: list[str] = []
    locator: dict[str, Any] | None = None
    method_id: str
    method_version: str
    limitations: list[str] = []
    synthetic: bool = False


class EvidenceStatus(Strict):
    role: str
    status: Literal["present", "missing_not_provided", "not_found", "source_unavailable", "forbidden_or_not_authorised",
                    "stale_or_rollback_suspected"]
    detail: str = ""


class Relationship(Strict):
    relationship_id: str
    subject_id: str
    object_id: str
    family: Literal["corporate_link", "evidence_dependency"]
    predicate: str
    state: str
    basis: str
    evidence_refs: list[str] = []
    method_version: str
    limitations: list[str] = []

    @model_validator(mode="after")
    def families_are_separate(self):
        allowed = CORPORATE_STATES if self.family == "corporate_link" else DEPENDENCY_STATES
        if self.state not in allowed:
            raise ValueError(f"state {self.state} is not a {self.family} state; the two families never share states")
        return self


class Subject(Strict):
    subject_id: str
    identifier_lock: IdentifierLock | None = None
    parameters: dict[str, Scalar] = {}


class Context(Strict):
    assessed_at: str                     # recorded input; the Core never reads a clock
    purpose_id: str
    scope: str
    subject: Subject
    resolution_status: Literal["resolved_to_ratified_template", "needs_human", "unresolved", "rejected_out_of_scope"] = \
        "resolved_to_ratified_template"
    evidence_status: list[EvidenceStatus] = []
    missing_blobs: list[str] = []        # recorded blob references no longer available (replay becomes incomplete)
    synthetic: bool = False


class TraceNode(Strict):
    path: str
    op: str
    result: bool
    detail: str = ""


class MissingData(Strict):
    status: str
    evidence_role: str
    explanation: str


class AssessmentRecord(Strict):
    schema_version: str = SCHEMA_VERSION
    assessment_id: str
    status: Literal["completed", "failed", "unavailable", "superseded"]
    requirement_ref: dict[str, str]
    subject_id: str
    scope: str
    state: Literal["ESTABLISHED", "NOT_ESTABLISHED", "INDETERMINATE"] | None = None
    reason: str | None = None
    rule_branch: str | None = None
    trace: list[TraceNode] = []
    trace_complete: bool = True
    findings: list[Finding] = []
    relationships: list[Relationship] = []
    evidence_groups: list[list[str]] = []
    missing_data: list[MissingData] = []
    limitations: list[str] = []
    methods: dict[str, str] = {}
    assessed_at: str
    inputs_digest: str
    supersedes: str | None = None
    failure_reason: str | None = None
    synthetic: bool = False

    @model_validator(mode="after")
    def no_state_without_completion(self):
        if self.status != "completed" and self.state is not None and self.status != "superseded":
            raise ValueError("a failed or unavailable assessment must not carry an Integrity State")
        return self


class RecordedAssessment(Strict):
    """Everything needed for replay: recorded inputs plus the recorded result."""
    requirement: dict[str, Any]
    findings: list[Finding]
    relationships: list[Relationship]
    context: Context
    record: AssessmentRecord
