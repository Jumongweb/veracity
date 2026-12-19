"""CaptureRecord contract (brief 10.3). A capture attests to what Veracity requested and recorded; it does not mean
the source signed or endorsed the response. Connectors arrive in M4; this is the contract they must satisfy."""
import base64
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from veracity_core.canonical import canonical_bytes

SCHEMA = "capture-record-0.3"
OUTCOMES = Literal["success", "not_found", "forbidden", "unavailable", "timeout", "rate_limited", "invalid_response",
                   "schema_changed", "stale_or_rollback_suspected", "not_configured"]


class AuthenticityMethod(BaseModel):
    model_config = ConfigDict(extra="forbid")
    method: str
    source_signed: bool
    method_assurance: str
    limitations: list[str]


class CaptureRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    capture_id: str
    schema_version: str = SCHEMA
    org_id: str
    source_id: str
    purpose_id: str
    outcome: OUTCOMES = "success"
    request: dict[str, Any]
    transport: dict[str, Any]
    response: dict[str, Any]
    source_metadata: dict[str, Any]
    validation: dict[str, Any]
    source_authenticity_method: AuthenticityMethod
    retriever: dict[str, Any]
    timestamp: dict[str, Any]
    synthetic: bool = False
    signature: dict[str, Any] | None = None

    def signing_bytes(self) -> bytes:
        return canonical_bytes(self.model_dump(mode="json", exclude={"signature"}))

    def sign(self, signer) -> "CaptureRecord":
        sig = signer.sign(self.signing_bytes())
        return self.model_copy(update={"signature": {"algorithm": signer.algorithm, "key_id": signer.key_id,
                                                     "value": base64.b64encode(sig).decode()}})

    @classmethod
    def build_unsigned(cls, **kw) -> "CaptureRecord":
        am = kw["source_authenticity_method"]
        if not am.limitations:
            raise ValueError("a capture states the limitations of its source-authenticity method")
        return cls(**kw)
