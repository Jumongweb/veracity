import argparse
import json
import sys

from .check import check_bundle


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="veracity-verify", description="Offline DIC bundle checks (no network, no servers).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("bundle")
    c.add_argument("--trust", required=True, help="caller-controlled trust config (JSON)")
    c.add_argument("--artefact", action="append", default=[], help="original artefact to bind (repeatable)")
    c.add_argument("--status", help="optional JSON status file: revoked_key_ids, superseded_dic_ids, as_of")
    c.add_argument("--now", help="ISO date used to judge status freshness")
    c.add_argument("--format", choices=["text", "json"], default="text")
    a = ap.parse_args(argv)
    trust = json.load(open(a.trust, encoding="utf-8"))
    status = json.load(open(a.status, encoding="utf-8")) if a.status else None
    res = check_bundle(a.bundle, trust, a.artefact, status, a.now)
    if a.format == "json":
        print(json.dumps(res, indent=2, sort_keys=True))
    else:
        for k, v in res["checks"].items():
            print(f"{k:38s} {v['result']:15s} {v['detail']}")
        print("\nChecks are separate. Valid cryptography is not signer trust, authority, truth or acceptance.")
    return 1 if any(v["result"] == "fail" for v in res["checks"].values()) else 0


if __name__ == "__main__":
    sys.exit(main())
