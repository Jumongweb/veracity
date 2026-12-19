"""Closed-set condition tree evaluator. No eval, no arbitrary code, no LLM-generated rules (brief 13.2)."""
import re
from dataclasses import dataclass

from .grouping import positive_pairs
from .models import Finding, Relationship, TraceNode

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass
class Env:
    findings: list[Finding]
    relationships: list[Relationship]
    groups: list[list[str]]
    assessed_at: str

    def values(self, name: str) -> list:
        return [f.value for f in self.findings if f.name == name]

    def group_of(self, evidence_id: str) -> int | None:
        for i, g in enumerate(self.groups):
            if evidence_id in g:
                return i
        return None


def _op(node: dict) -> str:
    for k in ("all", "any", "not"):
        if k in node:
            return k
    return node.get("op") or node["predicate"]


def _ref(v, env: Env):
    return env.assessed_at[:10] if v == "$assessed_at" else v


def role_groups(env: Env, role: str) -> list[int]:
    ids = {f.evidence_id for f in env.findings if f.role == role}
    return sorted({g for e in ids if (g := env.group_of(e)) is not None})


def independent_count(env: Env, role: str, criteria: set[str]) -> tuple[int, list[tuple[int, int]]]:
    """Greedy count of mutually, positively independent groups; also returns unresolved group pairs."""
    gs = role_groups(env, role)
    pos = positive_pairs(env.relationships, criteria)

    def independent(a: int, b: int) -> bool:
        return any(frozenset((x, y)) in pos for x in env.groups[a] for y in env.groups[b])
    chosen: list[int] = []
    for g in gs:
        if all(independent(g, c) for c in chosen):
            chosen.append(g)
    unresolved = [(a, b) for i, a in enumerate(gs) for b in gs[i + 1:] if not independent(a, b)]
    return len(chosen), unresolved


def evaluate(node: dict, env: Env, path: str = "condition") -> tuple[bool, list[TraceNode]]:
    op = _op(node)
    if op in ("all", "any"):
        results, trace = [], []
        for i, c in enumerate(node[op]):
            r, t = evaluate(c, env, f"{path}.{op}[{i}]")
            results.append(r)
            trace += t
        res = all(results) if op == "all" else any(results)
        return res, trace + [TraceNode(path=path, op=op, result=res)]
    if op == "not":
        r, t = evaluate(node["not"], env, f"{path}.not")
        return (not r), t + [TraceNode(path=path, op="not", result=not r)]
    if op == "finding_equals":
        vals = env.values(node["finding"])
        res = bool(vals) and all(v == node["value"] for v in vals)
        return res, [TraceNode(path=path, op=op, result=res, detail=f"{node['finding']} observed={vals!r} expected={node['value']!r}")]
    if op == "finding_in":
        vals = env.values(node["finding"])
        res = bool(vals) and all(v in node["values"] for v in vals)
        return res, [TraceNode(path=path, op=op, result=res, detail=f"{node['finding']} observed={vals!r}")]
    if op == "exact_identifier_match":
        left, right = env.values(node["left"]), env.values(node["right"])
        res = bool(left) and bool(right) and len(set(left)) == 1 and len(set(right)) == 1 and left[0] == right[0] \
            and isinstance(left[0], str)
        return res, [TraceNode(path=path, op=op, result=res, detail=f"{node['left']} vs {node['right']} (exact, no normalisation)")]
    if op == "date_within_range":
        vals = env.values(node["finding"])
        lo, hi = _ref(node.get("not_before"), env), _ref(node.get("not_after"), env)
        ok = bool(vals) and all(isinstance(v, str) and DATE.match(v) and (lo is None or v >= lo) and (hi is None or v <= hi) for v in vals)
        return ok, [TraceNode(path=path, op=op, result=ok, detail=f"{node['finding']} observed={vals!r} range=[{lo},{hi}]")]
    if op == "count_independent_groups":
        n, _ = independent_count(env, node["role"], set(node["independence_criteria"]))
        res = n >= node["min"]
        return res, [TraceNode(path=path, op=op, result=res, detail=f"independent_groups={n} min={node['min']}")]
    raise ValueError(f"unknown operator {op}")


def walk(node: dict):
    """Yield every leaf/inner node (used to find referenced findings and dependency conditions)."""
    yield node
    op = _op(node)
    if op in ("all", "any"):
        for c in node[op]:
            yield from walk(c)
    elif op == "not":
        yield from walk(node["not"])


def referenced_findings(cond: dict) -> set[str]:
    out = set()
    for n in walk(cond):
        for k in ("finding", "left", "right"):
            if k in n:
                out.add(n[k])
    return out
