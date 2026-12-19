"""Export JSON Schemas for Core and Hound contracts to schemas/."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from veracity_core import models as M  # noqa: E402
from veracity_hound.capture_record import CaptureRecord  # noqa: E402

out = root / "schemas"
out.mkdir(exist_ok=True)
for name, model in {"Finding": M.Finding, "Relationship": M.Relationship, "Context": M.Context, "AssessmentRecord": M.AssessmentRecord,
                    "RecordedAssessment": M.RecordedAssessment, "IdentifierLock": M.IdentifierLock, "CaptureRecord": CaptureRecord}.items():
    (out / f"{name}.schema.json").write_text(json.dumps(model.model_json_schema(), indent=2, sort_keys=True) + "\n")
    print("wrote", name)
