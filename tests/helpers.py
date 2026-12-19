import json
from pathlib import Path

from veracity_core.models import Context, EvidenceStatus, Finding, IdentifierLock, Relationship, Subject
from veracity_core.requirement import ratify

ROOT = Path(__file__).resolve().parents[1]
AT = "2026-10-18T08:00:00Z"


def load_req(rid: str) -> dict:
    return json.loads((ROOT / "requirements" / f"{rid}.json").read_text())


def ratified(rid: str) -> dict:
    return ratify(load_req(rid), "Test Ratifier", "requirement_ratifier", AT, "test fixture ratification")


def lock(purpose="supplier_due_diligence") -> IdentifierLock:
    return IdentifierLock(method="human_confirmed", purpose_id=purpose, entity_id="gb:01234567", jurisdiction="GB",
                          locked_at=AT, actor="user_1", evidence_refs=["cap_ch_01234567"])


def finding(name, value, role, origin="deterministic_artefact", evidence_id="art_invoice_001", captures=None, fid=None, synthetic=True):
    return Finding(finding_id=fid or f"f_{name}_{evidence_id}", name=name, value=value, role=role, origin=origin,
                   evidence_id=evidence_id, capture_ids=captures or [], method_id=f"m_{name}", method_version="0.1.0", synthetic=synthetic)


def ctx(scope="registered_identity", locked=True, status=None, **kw) -> Context:
    return Context(assessed_at=AT, purpose_id="supplier_due_diligence", scope=scope,
                   subject=Subject(subject_id="sub_acme", identifier_lock=lock() if locked else None),
                   evidence_status=status or [], synthetic=True, **kw)


def rel(a, b, state, basis="declared_complete_lineage", family="evidence_dependency", pred="shares_upstream", rid=None):
    return Relationship(relationship_id=rid or f"rel_{a}_{b}", subject_id=a, object_id=b, family=family, predicate=pred,
                        state=state, basis=basis, method_version="dependency-rules-0.1")


def ev_status(role, status):
    return EvidenceStatus(role=role, status=status)
