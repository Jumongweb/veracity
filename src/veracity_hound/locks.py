"""Identifier lock rules (brief 7). Pure decision logic; registry access is injected by the caller (M4)."""
from dataclasses import dataclass, field

from veracity_core.models import IdentifierLock


@dataclass
class LockDecision:
    status: str                       # locked | needs_human | unresolved
    lock: IdentifierLock | None = None
    reason: str = ""
    candidates: list = field(default_factory=list)


def human_confirmed(candidate: dict, purpose_id: str, actor: str, at: str, evidence_refs: list[str]) -> LockDecision:
    if not actor:
        return LockDecision("unresolved", reason="a permitted user must confirm the entity and purpose")
    return LockDecision("locked", IdentifierLock(method="human_confirmed", purpose_id=purpose_id, entity_id=candidate["entity_id"],
                                                 jurisdiction=candidate["jurisdiction"], locked_at=at, actor=actor,
                                                 evidence_refs=evidence_refs))


def normalise_name_v1(s: str) -> str:
    """unicode_casefold_whitespace_punctuation_v1: casefold, drop punctuation, collapse whitespace. No fuzzy matching."""
    import re
    import unicodedata
    t = unicodedata.normalize("NFKC", s).casefold()
    t = "".join(" " if unicodedata.category(c).startswith(("P", "S")) else c for c in t)
    return re.sub(r"\s+", " ", t).strip()


def caller_asserted(stated_id: str, stated_name: str, jurisdiction: str, purpose_id: str, at: str, lookup_results: list[dict],
                    evidence_refs: list[str]) -> LockDecision:
    """Accept only if an exact registry lookup returns one record and the stated name matches under exact normalisation.
    Never selects the first result."""
    if len(lookup_results) != 1:
        return LockDecision("needs_human" if lookup_results else "unresolved", reason=f"{len(lookup_results)} registry records returned",
                            candidates=lookup_results)
    rec = lookup_results[0]
    if rec["entity_id"] != stated_id or normalise_name_v1(rec["name"]) != normalise_name_v1(stated_name):
        return LockDecision("needs_human", reason="stated name or identifier does not match the single registry record", candidates=lookup_results)
    return LockDecision("locked", IdentifierLock(method="caller_asserted", purpose_id=purpose_id, entity_id=stated_id, jurisdiction=jurisdiction,
                                                 locked_at=at, evidence_refs=evidence_refs))


def deterministic_unique_match(stable_id: str, jurisdiction: str, purpose_id: str, at: str, lookup_results: list[dict],
                               evidence_refs: list[str]) -> LockDecision:
    if len(lookup_results) != 1 or lookup_results[0]["entity_id"] != stable_id:
        return LockDecision("unresolved", reason=f"{len(lookup_results)} records; zero or multiple results remain unresolved", candidates=lookup_results)
    return LockDecision("locked", IdentifierLock(method="deterministic_unique_match", purpose_id=purpose_id, entity_id=stable_id,
                                                 jurisdiction=jurisdiction, locked_at=at, evidence_refs=evidence_refs))
