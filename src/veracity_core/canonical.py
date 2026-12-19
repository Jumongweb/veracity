"""Canonical JSON and digests. No floats in hashed/signed objects (brief 2.3, 18).

Decision D-002: sorted keys, no whitespace, UTF-8 (compatible with RFC 8785 for the
string/integer/boolean/null/array/object subset we allow; floats are rejected, so JCS number
formatting never applies). Differs from JCS only in key ordering for characters outside the BMP.
"""
import hashlib
import json
from typing import Any


def _check(o: Any, path: str = "$") -> None:
    if isinstance(o, float):
        raise TypeError(f"float not allowed in canonical object at {path}; use integers or decimal strings")
    if isinstance(o, dict):
        for k, v in o.items():
            if not isinstance(k, str):
                raise TypeError(f"non-string key at {path}")
            _check(v, f"{path}.{k}")
    elif isinstance(o, (list, tuple)):
        for i, v in enumerate(o):
            _check(v, f"{path}[{i}]")
    elif o is not None and not isinstance(o, (str, int, bool)):
        raise TypeError(f"unsupported type {type(o).__name__} at {path}")


def canonical_bytes(obj: Any) -> bytes:
    _check(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest(data: bytes) -> str:
    return "sha256:" + sha256_hex(data)


def digest_obj(obj: Any) -> str:
    return digest(canonical_bytes(obj))
