"""Independent checks for a DIC bundle. Each result is pass | fail | not_checked | not_applicable | incomplete.

Cryptographic validity is not signer trust, authority, truth or consumer acceptance, so there is deliberately no
single "accepted" verdict here: the caller reads the separate checks against their own trust config.
"""
import base64
import hashlib
import json
import zipfile

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

CHECKS = ["envelope_schema_valid", "signature_valid", "signer_trusted_under_config", "subject_matches_supplied_artefact",
          "observations_match_captures", "capture_attester_recognised", "capture_signatures_valid", "bundle_consistent",
          "revocation_or_supersession_status", "assessment_logic_reproduced"]
REQUIRED_FILES = ["dic.dsse.json", "manifest.json", "summary.txt", "VERIFY.txt", "schema_versions.json", "keys.json"]
PREDICATE_KEYS = ["schema_version", "dic_id", "request_id", "assessment_ids", "issued_at", "issuer", "artefacts", "scope",
                  "requirements", "evidence_manifest", "notice", "synthetic"]


def canonical_bytes(obj) -> bytes:
    def chk(o):
        if isinstance(o, float):
            raise TypeError("float in canonical object")
        if isinstance(o, dict):
            [chk(v) for v in o.values()]
        elif isinstance(o, list):
            [chk(v) for v in o]
    chk(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _pae(t: str, body: bytes) -> bytes:
    tb = t.encode()
    return b"DSSEv1 " + str(len(tb)).encode() + b" " + tb + b" " + str(len(body)).encode() + b" " + body


def _verify(alg: str, spki_b64: str, sig: bytes, data: bytes, expect_key_id: str) -> bool:
    try:
        der = base64.b64decode(spki_b64)
        if "sha256:" + sha256_hex(der) != expect_key_id:
            return False
        pub = serialization.load_der_public_key(der)
        if alg == "ecdsa-p256-sha256":
            pub.verify(sig, data, ec.ECDSA(hashes.SHA256()))
        elif alg == "ed25519" and isinstance(pub, Ed25519PublicKey):
            pub.verify(sig, data)
        else:
            return False
        return True
    except (InvalidSignature, ValueError, TypeError):
        return False


def check_bundle(bundle_path: str, trust: dict, artefact_paths: list[str] | None = None, status: dict | None = None,
                 now: str | None = None) -> dict:
    R: dict[str, dict] = {}

    def put(name, result, detail=""):
        R[name] = {"result": result, "detail": detail}

    try:
        z = zipfile.ZipFile(bundle_path)
        names = set(z.namelist())
        miss = [f for f in REQUIRED_FILES if f not in names]
        if miss:
            raise ValueError("missing files: " + ", ".join(miss))
        env = json.loads(z.read("dic.dsse.json"))
        manifest = json.loads(z.read("manifest.json"))
        keys = json.loads(z.read("keys.json"))
        stmt = json.loads(base64.b64decode(env["payload"]))
        pred = stmt["predicate"]
        if env.get("payloadType") != "application/vnd.in-toto+json" or stmt.get("_type") != "https://in-toto.io/Statement/v1":
            raise ValueError("unsupported payload type or statement type")
        absent = [k for k in PREDICATE_KEYS if k not in pred]
        if absent or not stmt.get("subject") or not env.get("signatures"):
            raise ValueError("payload is missing: " + ", ".join(absent or ["subject or signatures"]))
        captures = {n: json.loads(z.read(n)) for n in sorted(names) if n.startswith("captures/")}
        put("envelope_schema_valid", "pass", f"schema {pred['schema_version']}")
    except Exception as e:  # noqa: BLE001
        put("envelope_schema_valid", "fail", str(e))
        for c in CHECKS[1:]:
            put(c, "not_checked", "envelope is not valid")
        return {"checks": R}

    sig = env["signatures"][0]
    kid = sig["keyid"]
    k = keys.get(kid)
    alg = (k or {}).get("algorithm", pred["issuer"].get("algorithm", ""))
    ok = bool(k) and _verify(alg, k["public_key_spki_b64"], base64.b64decode(sig["sig"]), _pae(env["payloadType"], base64.b64decode(env["payload"])), kid)
    put("signature_valid", "pass" if ok else "fail", "signature checked against the key carried in the bundle (does not establish trust)")

    ti = [i for i in trust.get("trusted_issuers", []) if i.get("key_id") == kid and "dic_issuance" in i.get("purposes", [])]
    if ti and ti[0].get("public_key") and k and ti[0]["public_key"] != k["public_key_spki_b64"]:
        ti = []
    in_time = bool(ti) and ti[0].get("valid_from", "") <= pred["issued_at"] and pred["issued_at"] <= ti[0].get("valid_until", "9999")
    put("signer_trusted_under_config", "pass" if in_time else "fail",
        "signer recognised for dic_issuance by the supplied trust config" if in_time else "signer not recognised for dic_issuance (or outside its validity) in the supplied trust config")

    subj = {s["digest"]["sha256"] for s in stmt["subject"]}
    if artefact_paths:
        got = [sha256_hex(open(p, "rb").read()) for p in artefact_paths]
        bad = [p for p, g in zip(artefact_paths, got) if g not in subj]
        put("subject_matches_supplied_artefact", "fail" if bad else "pass",
            ("digest does not match the certificate subject: " + ", ".join(bad)) if bad else "recomputed digests match the certificate subject (binds file to certificate; not authenticity)")
    else:
        put("subject_matches_supplied_artefact", "not_checked", "no artefact supplied")

    blobs = {n: z.read(n) for n in names if n.startswith("blobs/")}
    if not blobs:
        put("observations_match_captures", "not_applicable", "no capture blobs were included in this bundle")
    else:
        body = {c["response"]["body_digest"].split(":")[-1] for c in captures.values()}
        bad = [n for n, b in blobs.items() if sha256_hex(b) != n.split("/", 1)[1] or n.split("/", 1)[1] not in body]
        put("observations_match_captures", "fail" if bad else "pass", ("mismatch: " + ", ".join(bad)) if bad else "included blobs match their capture records")

    att = {a["key_id"] for a in trust.get("trusted_capture_attesters", []) if "capture_attestation" in a.get("purposes", [])}
    if not captures:
        put("capture_attester_recognised", "not_applicable", "no capture records in bundle")
        put("capture_signatures_valid", "not_applicable", "no capture records in bundle")
    else:
        unrec = sorted({c["signature"]["key_id"] for c in captures.values() if c.get("signature", {}).get("key_id") not in att})
        put("capture_attester_recognised", "fail" if unrec else "pass",
            ("unrecognised capture signer: " + ", ".join(unrec)) if unrec else "capture signers recognised for capture_attestation (attester is not the source signer)")
        res, notes = [], []
        for c in captures.values():
            s = c.get("signature")
            ck = keys.get(s["key_id"]) if s else None
            if not s or not ck:
                res.append("incomplete")
                notes.append(c["capture_id"])
                continue
            data = canonical_bytes({x: v for x, v in c.items() if x != "signature"})
            res.append("pass" if _verify(s["algorithm"], ck["public_key_spki_b64"], base64.b64decode(s["value"]), data, s["key_id"]) else "fail")
        r = "fail" if "fail" in res else "incomplete" if "incomplete" in res else "pass"
        put("capture_signatures_valid", r, "capture-record signatures checked cryptographically" + (f"; no key for {notes}" if notes else ""))

    problems = []
    files = {f["path"]: f["sha256"] for f in manifest["files"]}
    for p, h in files.items():
        if p not in names or sha256_hex(z.read(p)) != h:
            problems.append(f"file digest mismatch: {p}")
    if set(files) | {"manifest.json", "dic.dsse.json"} != names:
        problems.append("manifest does not list exactly the bundle files")
    if manifest.get("dic_id") != pred["dic_id"]:
        problems.append("manifest dic_id differs from the certificate")
    if {a["sha256"].split(":")[-1] for a in pred["artefacts"]} != subj:
        problems.append("artefact digests differ between predicate and subject")
    cap_ids = {c["capture_id"] for c in captures.values()}
    man_ids = {m["capture_id"] for m in pred["evidence_manifest"]}
    if captures and cap_ids != man_ids:
        problems.append("capture records differ from the evidence manifest")
    for m in pred["evidence_manifest"]:
        c = next((c for c in captures.values() if c["capture_id"] == m["capture_id"]), None)
        if c and c["response"]["body_digest"] != m["body_digest"]:
            problems.append(f"body digest differs for {m['capture_id']}")
    put("bundle_consistent", "fail" if problems else "pass", "; ".join(problems) if problems else "IDs, digests, subject, scope and manifest agree")

    if status is None:
        put("revocation_or_supersession_status", "not_checked", "no status information supplied; offline verification cannot know the latest status")
    else:
        revoked = kid in status.get("revoked_key_ids", [])
        sup = pred["dic_id"] in status.get("superseded_dic_ids", {})
        stale = bool(now and status.get("as_of") and status["as_of"] < now[:10] and status.get("max_age_days") is None)
        put("revocation_or_supersession_status", "fail" if (revoked or sup) else "incomplete" if stale else "pass",
            f"status as of {status.get('as_of')}: revoked={revoked} superseded={sup}; freshness is limited to the supplied status")
    put("assessment_logic_reproduced", "not_checked", "MVP value: the verifier does not claim to rerun the Core")
    return {"checks": {c: R[c] for c in CHECKS}, "dic_id": pred["dic_id"], "synthetic": pred["synthetic"],
            "notice": pred["notice"]}
