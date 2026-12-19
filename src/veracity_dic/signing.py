"""Versioned signing abstraction (brief 18). Private keys never live in source, DB, env vars or images in hosted use.

Algorithms (decision D-007, pending KMS confirmation): `ecdsa-p256-sha256` is the default because Cloud KMS supports
EC_SIGN_P256_SHA256 widely; `ed25519` is available for local development and for verifiers that prefer it.
"""
import base64
import hashlib
from typing import Protocol

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ALGORITHMS = ("ecdsa-p256-sha256", "ed25519")


def key_id_of_spki(spki_der: bytes) -> str:
    return "sha256:" + hashlib.sha256(spki_der).hexdigest()


class Signer(Protocol):
    key_id: str
    algorithm: str
    purpose: str

    def public_key_spki(self) -> bytes: ...
    def sign(self, data: bytes) -> bytes: ...


class LocalDevSigner:
    """DEV ONLY. Never use for beta or production signing; hosted signing must use managed KMS."""

    def __init__(self, purpose: str, algorithm: str = "ecdsa-p256-sha256"):
        if algorithm not in ALGORITHMS:
            raise ValueError(f"unsupported algorithm {algorithm}")
        self.purpose, self.algorithm = purpose, algorithm
        self._k = ec.generate_private_key(ec.SECP256R1()) if algorithm == "ecdsa-p256-sha256" else Ed25519PrivateKey.generate()
        self.key_id = key_id_of_spki(self.public_key_spki())

    def public_key_spki(self) -> bytes:
        return self._k.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)

    def sign(self, data: bytes) -> bytes:
        return self._k.sign(data, ec.ECDSA(hashes.SHA256())) if self.algorithm == "ecdsa-p256-sha256" else self._k.sign(data)


class GcpKmsSigner:
    """Cloud KMS signer. NOT TESTED in this repository (no GCP project available to the builder).

    VERIFY BEFORE BUILD (brief 18): algorithm, region and protection level; google-cloud-kms API surface. Use a separate
    key version for DIC issuance and for capture attestation. Requires the optional `google-cloud-kms` dependency.
    """

    def __init__(self, key_version_name: str, purpose: str, algorithm: str = "ecdsa-p256-sha256"):
        if algorithm != "ecdsa-p256-sha256":
            raise NotImplementedError("only ecdsa-p256-sha256 is wired for KMS until confirmed (see DECISIONS.md D-007)")
        from google.cloud import kms  # lazy import: Core and the verifier never import cloud SDKs
        self._kms, self._client = kms, kms.KeyManagementServiceClient()
        self._name, self.purpose, self.algorithm = key_version_name, purpose, algorithm
        pem = self._client.get_public_key(request={"name": key_version_name}).pem.encode()
        self._spki = serialization.load_pem_public_key(pem).public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
        self.key_id = key_id_of_spki(self._spki)

    def public_key_spki(self) -> bytes:
        return self._spki

    def sign(self, data: bytes) -> bytes:
        digest = hashlib.sha256(data).digest()
        return self._client.asymmetric_sign(request={"name": self._name, "digest": {"sha256": digest}}).signature


def b64(b: bytes) -> str:
    return base64.b64encode(b).decode("ascii")
