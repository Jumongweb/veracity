"""DIC bundle (brief 16.1-16.2). Default export is minimum necessary metadata and digests, not raw responses."""
import io
import json
import zipfile

from veracity_core.canonical import canonical_bytes, sha256_hex
from veracity_core.language import NOTICE, lint_text

from .envelope import SCHEMA_VERSION, decode
from .signing import Signer, b64

VERIFY_TXT = """HOW TO CHECK THIS BUNDLE
1. Install the standalone verifier: pip install veracity-verify (or run it from this repository).
2. Create or obtain a trust config you control. Trust is caller-configured; a valid signature alone does not
   establish signer authority, truth or acceptance.
3. veracity-verify check <bundle.zip> --trust <trust.json> [--artefact <original file> ...] [--status <status.json>]
The verifier works offline and with the Veracity service stopped. assessment_logic_reproduced is not_checked.
"""


def render_summary(statement: dict) -> str:
    p = statement["predicate"]
    lines = [f"Digital Integrity Certificate {p['dic_id']}", f"Issued {p['issued_at']} by key {p['issuer']['key_id']}", ""]
    if p["synthetic"]:
        lines += ["SYNTHETIC: this certificate describes data invented for demonstration or testing.", ""]
    lines.append("Artefacts (SHA-256 of original bytes):")
    lines += [f"  {a['artefact_id']}: {a['sha256']}" for a in p["artefacts"]]
    lines += ["", "Per-requirement results:"]
    for r in p["requirements"]:
        lines.append(f"  {r['requirement_id']}@{r['version']}: status={r['status']} state={r['integrity_state']} branch={r['rule_branch']}")
        lines += [f"    missing: {m['status']} ({m['evidence_role']})" for m in r["missing_data"]]
        lines += [f"    limitation: {x}" for x in r["limitations"]]
    if p["composite"]:
        lines += ["", f"Composite (defined by ratified profile): {p['composite']}"]
    lines += ["", NOTICE, ""]
    text = "\n".join(lines)
    bad = lint_text(text)
    if bad:
        raise ValueError(f"summary failed the language lint: {bad}")
    return text


def build_bundle(envelope: dict, captures: list[dict], signer_public_keys: dict[str, dict], *, permitted_blobs: dict[str, bytes] | None = None,
                 omitted: list[dict] | None = None, export: dict) -> tuple[bytes, dict]:
    """export = {actor, purpose, time, policy_decision}. Returns (zip bytes, export record)."""
    statement = decode(envelope)
    files: dict[str, bytes] = {
        "summary.txt": render_summary(statement).encode(),
        "VERIFY.txt": VERIFY_TXT.encode(),
        "schema_versions.json": canonical_bytes({"dic": SCHEMA_VERSION, "capture_record": "capture-record-0.3",
                                                 "trust_config": "0.1", "bundle": "bundle-0.3"}),
        "keys.json": canonical_bytes(signer_public_keys),
        "omitted_blobs.json": canonical_bytes(omitted or []),
    }
    for c in captures:
        files[f"captures/{c['capture_id']}.json"] = canonical_bytes(c)
    for dig, blob in (permitted_blobs or {}).items():
        files["blobs/" + dig.split(":")[-1]] = blob
    manifest = {"manifest_version": 1, "dic_id": statement["predicate"]["dic_id"],
                "files": [{"path": p, "sha256": sha256_hex(b), "size": len(b)} for p, b in sorted(files.items())]}
    allf = dict(files)
    allf["manifest.json"] = canonical_bytes(manifest)
    allf["dic.dsse.json"] = json.dumps(envelope, sort_keys=True).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n in sorted(allf):
            zi = zipfile.ZipInfo(n, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, allf[n])
    record = {"dic_id": statement["predicate"]["dic_id"], "actor": export["actor"], "purpose": export["purpose"],
              "time": export["time"], "policy_decision": export["policy_decision"],
              "contents": sorted(allf), "omitted_blobs": omitted or []}
    return buf.getvalue(), record


def keys_entry(signer: Signer) -> dict:
    return {signer.key_id: {"algorithm": signer.algorithm, "public_key_spki_b64": b64(signer.public_key_spki())}}
