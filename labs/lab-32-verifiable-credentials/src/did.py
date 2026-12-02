"""Lab 32 part A - DID resolution for did:key and did:web (Chapter 49).

TEACHING CODE (Python 3.13, cryptography 50). did:key: multibase base58btc ('z') of a multicodec-prefixed public key
(ed25519-pub 0xed01, p256-pub 0x1200 as varint 0x80 0x24, compressed point). did:web: the DID is transformed to an
HTTPS URL and the DID document fetched from it; here the fetcher is injected (a dict standing for the web), so the
lab has no network dependency. Not a conformant resolver: no DID URL dereferencing, no resolution metadata beyond
an error string, no did:web TLS checks.
"""
from __future__ import annotations

from urllib.parse import unquote

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519

B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
ED25519, P256 = b"\xed\x01", b"\x80\x24"


class ResolutionError(Exception):
    pass


def b58encode(data: bytes) -> str:
    n, out = int.from_bytes(data, "big"), ""
    while n:
        n, r = divmod(n, 58)
        out = B58[r] + out
    return "1" * (len(data) - len(data.lstrip(b"\0"))) + out


def b58decode(text: str) -> bytes:
    n = 0
    for ch in text:
        n = n * 58 + B58.index(ch)
    body = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return b"\0" * (len(text) - len(text.lstrip("1"))) + body


def did_key(public_key) -> str:
    if isinstance(public_key, ed25519.Ed25519PublicKey):
        raw = ED25519 + public_key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    elif isinstance(public_key, ec.EllipticCurvePublicKey) and public_key.curve.name == "secp256r1":
        raw = P256 + public_key.public_bytes(serialization.Encoding.X962, serialization.PublicFormat.CompressedPoint)
    else:
        raise ValueError("unsupported key type")
    return "did:key:z" + b58encode(raw)


def resolve_key(did: str) -> dict:
    """A did:key document is derived from the identifier itself: nothing to fetch, nothing to update, nothing to revoke."""
    if not did.startswith("did:key:z"):
        raise ResolutionError("invalidDid: not a base58btc did:key")
    raw = b58decode(did[len("did:key:z"):])
    if raw[:2] == ED25519:
        key = ed25519.Ed25519PublicKey.from_public_bytes(raw[2:])
    elif raw[:2] == P256:
        key = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), raw[2:])
    else:
        raise ResolutionError("invalidDid: unsupported multicodec")
    vm = f"{did}#{did[len('did:key:'):]}"
    return {"id": did, "verificationMethod": [{"id": vm, "type": "Multikey", "controller": did,
                                               "publicKeyMultibase": did[len("did:key:"):]}],
            "authentication": [vm], "assertionMethod": [vm], "_keys": {vm: key}}


def did_web_url(did: str) -> str:
    """did:web:example.com -> https://example.com/.well-known/did.json;
    did:web:example.com:users:alice -> https://example.com/users/alice/did.json; %3A encodes a port."""
    if not did.startswith("did:web:"):
        raise ResolutionError("invalidDid: not did:web")
    parts = did[len("did:web:"):].split(":")
    host = unquote(parts[0])
    path = "/".join(parts[1:])
    return f"https://{host}/{path}/did.json" if path else f"https://{host}/.well-known/did.json"


def resolve_web(did: str, web: dict) -> dict:
    """Trust in a did:web document is trust in DNS, TLS and whoever controls the web server."""
    doc = web.get(did_web_url(did))
    if doc is None:
        raise ResolutionError("notFound")
    if doc.get("id") != did:
        raise ResolutionError("invalidDidDocument: id does not match the DID")
    return doc


def assertion_key(doc: dict, vm_id: str):
    """Only keys listed under assertionMethod may sign credentials for this DID."""
    if vm_id not in doc.get("assertionMethod", []):
        raise ResolutionError("key is not authorized for assertionMethod")
    return doc["_keys"][vm_id]
