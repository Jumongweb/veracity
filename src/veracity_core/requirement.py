"""Requirement schema (brief 6.2) and ratification (6.3). Requirements are data, never executable code."""
from typing import Any

from .canonical import digest_obj
from .errors import InvalidRequirement, RequirementNotRatified

OPERATORS = {"all", "any", "not", "finding_equals", "finding_in", "count_independent_groups", "date_within_range",
             "exact_identifier_match"}
LEAF = {"finding_equals", "finding_in", "count_independent_groups", "date_within_range", "exact_identifier_match"}
STATES = {"ESTABLISHED", "NOT_ESTABLISHED", "INDETERMINATE"}
ON_KEYS = ("on_missing_evidence", "on_unavailable_source", "on_contradiction")


def _node_ops(node: Any, path: str = "condition"):
    if not isinstance(node, dict):
        raise InvalidRequirement(f"{path}: condition node must be an object")
    op = node.get("op") or node.get("predicate")
    # brief 6.2 example uses {"all":[...]} and {"predicate": ...}; both forms are accepted
    if "all" in node or "any" in node:
        key = "all" if "all" in node else "any"
        if not isinstance(node[key], list) or not node[key]:
            raise InvalidRequirement(f"{path}: '{key}' needs a non-empty list")
        for i, c in enumerate(node[key]):
            yield from _node_ops(c, f"{path}.{key}[{i}]")
        yield key, node, path
        return
    if "not" in node:
        yield from _node_ops(node["not"], f"{path}.not")
        yield "not", node, path
        return
    if op not in LEAF:
        raise InvalidRequirement(f"{path}: unknown operator '{op}' (closed set; no eval or executable rules)")
    yield op, node, path


def validate_requirement(req: dict) -> dict:
    for k in ("requirement_id", "version", "status", "condition", "limitations", "evidence_roles"):
        if k not in req:
            raise InvalidRequirement(f"requirement missing '{k}'")
    if req["status"] not in ("draft", "ratified", "retired"):
        raise InvalidRequirement("status must be draft, ratified or retired")
    if req["status"] == "ratified" and not req.get("ratification"):
        raise InvalidRequirement("a ratified requirement carries its ratification record")
    for k in ON_KEYS:
        if req.get(k, "indeterminate") not in ("indeterminate", "not_established"):
            raise InvalidRequirement(f"{k} must be indeterminate or not_established")
    if not req["limitations"]:
        raise InvalidRequirement("a requirement states its limitations")
    for op, node, path in _node_ops(req["condition"]):
        if op == "count_independent_groups":
            if not node.get("independence_criteria"):
                raise InvalidRequirement(f"{path}: count_independent_groups must define positive independence criteria "
                                         "(no known dependency is not independence)")
            if not isinstance(node.get("min"), int) or node["min"] < 1:
                raise InvalidRequirement(f"{path}: min must be a positive integer")
    return req


def content_digest(req: dict) -> str:
    """Digest of the requirement content, excluding the ratification record."""
    return digest_obj({k: v for k, v in req.items() if k not in ("ratification", "status")})


def ratify(req: dict, actor: str, role: str, at: str, reason: str) -> dict:
    """Return a new ratified version. Only authorised ratifiers may call this (enforced in the API layer, M2)."""
    if role != "requirement_ratifier":
        raise RequirementNotRatified("only the requirement_ratifier role may ratify")
    if not (actor and reason and at):
        raise InvalidRequirement("ratification records actor, time and reason")
    out = dict(req)
    out["status"] = "ratified"
    out["ratification"] = {"actor": actor, "role": role, "at": at, "reason": reason, "content_digest": content_digest(req),
                           "version": req["version"]}
    return validate_requirement(out)


def requirement_ref(req: dict) -> dict[str, str]:
    return {"requirement_id": req["requirement_id"], "version": str(req["version"]), "digest": content_digest(req)}


def require_ratified(req: dict) -> None:
    if req.get("status") != "ratified":
        raise RequirementNotRatified(f"{req.get('requirement_id')}@{req.get('version')} is {req.get('status')}")
    if req["ratification"]["content_digest"] != content_digest(req):
        raise RequirementNotRatified("requirement content changed after ratification; ratify a new version")
