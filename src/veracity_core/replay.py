"""Replay uses recorded inputs only: never refetches, never reruns a model (brief 2.3). Missing blobs make it incomplete."""
from .assess import assess
from .canonical import canonical_bytes
from .models import RecordedAssessment


def replay(rec: RecordedAssessment) -> dict:
    if rec.context.missing_blobs:
        return {"replay": "incomplete", "missing_blobs": sorted(rec.context.missing_blobs),
                "note": "Referenced blobs are no longer available; the result is not fully reproducible from retained inputs."}
    again = assess(rec.requirement, rec.findings, rec.relationships, rec.context)
    same = canonical_bytes(again.model_dump(mode="json")) == canonical_bytes(rec.record.model_dump(mode="json"))
    return {"replay": "match" if same else "mismatch", "missing_blobs": []}
