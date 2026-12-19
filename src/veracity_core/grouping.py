"""Evidence grouping by union-find over DEPENDENCY_ESTABLISHED (brief 11). Requester-supplied evidence shares one
lineage group by default (brief 15.4) unless positive evidence of separate origins exists."""
from .models import Finding, Relationship

POSITIVE_STATE = "NO_DEPENDENCY_FOUND"


class UnionFind:
    def __init__(self, items):
        self.p = {i: i for i in items}

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


def positive_pairs(rels: list[Relationship], criteria: set[str] | None = None) -> set[frozenset]:
    out = set()
    for r in rels:
        if r.family == "evidence_dependency" and r.state == POSITIVE_STATE and (criteria is None or r.basis in criteria):
            out.add(frozenset((r.subject_id, r.object_id)))
    return out


def build_groups(findings: list[Finding], rels: list[Relationship]) -> list[list[str]]:
    ev = sorted({f.evidence_id for f in findings})
    uf = UnionFind(ev)
    for r in rels:
        if r.family == "evidence_dependency" and r.state == "DEPENDENCY_ESTABLISHED" and r.subject_id in uf.p and r.object_id in uf.p:
            uf.union(r.subject_id, r.object_id)
    requester = sorted({f.evidence_id for f in findings if f.origin == "requester_supplied"})
    pos = positive_pairs(rels)
    for i, a in enumerate(requester):
        for b in requester[i + 1:]:
            if frozenset((a, b)) not in pos:
                uf.union(a, b)
    groups: dict[str, list[str]] = {}
    for e in ev:
        groups.setdefault(uf.find(e), []).append(e)
    return sorted((sorted(g) for g in groups.values()), key=lambda g: g[0])
