"""Lab 04 - a WebAuthn relying party and a software authenticator (Chapter 8). Python 3.13, cryptography 50.0.1.

TEACHING CODE. The relying party performs the registration and authentication checks of WebAuthn
Level 3 for ES256 credentials with "none" attestation; the software authenticator stands in for a
browser plus authenticator so the ceremonies can be tested without a browser. Production relying
parties use a maintained library (for example java-webauthn-server or webauthn4j in Java,
py_webauthn in Python) - Chapter 8, Section 8.7.1.
"""
from __future__ import annotations

import hashlib
import json
import os
import secrets
import struct
from base64 import urlsafe_b64encode
from dataclasses import dataclass, field

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

UP, UV, BE, BS, AT = 0x01, 0x04, 0x08, 0x10, 0x40       # authenticator data flags


def b64u(b: bytes) -> str:
    return urlsafe_b64encode(b).rstrip(b"=").decode()


# ------------------------------------------------------------------ minimal CBOR (enough for COSE keys)
def cbor_enc(v) -> bytes:
    def head(major, n):
        if n < 24:
            return bytes([major << 5 | n])
        for ai, fmt in ((24, ">B"), (25, ">H"), (26, ">I"), (27, ">Q")):
            if n < 1 << (8 * struct.calcsize(fmt)):
                return bytes([major << 5 | ai]) + struct.pack(fmt, n)
    if isinstance(v, bool):
        return b"\xf5" if v else b"\xf4"
    if isinstance(v, int):
        return head(0, v) if v >= 0 else head(1, -1 - v)
    if isinstance(v, bytes):
        return head(2, len(v)) + v
    if isinstance(v, str):
        e = v.encode()
        return head(3, len(e)) + e
    if isinstance(v, list):
        return head(4, len(v)) + b"".join(cbor_enc(x) for x in v)
    if isinstance(v, dict):
        return head(5, len(v)) + b"".join(cbor_enc(k) + cbor_enc(x) for k, x in v.items())
    raise TypeError(type(v))


def cbor_dec(b: bytes, i: int = 0):
    ib = b[i]; major, ai = ib >> 5, ib & 31; i += 1
    if ai < 24:
        n = ai
    else:
        size = {24: 1, 25: 2, 26: 4, 27: 8}[ai]
        n = int.from_bytes(b[i:i + size], "big"); i += size
    if major == 0:
        return n, i
    if major == 1:
        return -1 - n, i
    if major in (2, 3):
        raw = b[i:i + n]
        return (raw if major == 2 else raw.decode()), i + n
    if major == 4:
        out = []
        for _ in range(n):
            x, i = cbor_dec(b, i); out.append(x)
        return out, i
    if major == 5:
        out = {}
        for _ in range(n):
            k, i = cbor_dec(b, i); x, i = cbor_dec(b, i); out[k] = x
        return out, i
    if major == 7 and ai in (20, 21):
        return ai == 21, i
    raise ValueError("unsupported CBOR")


# ------------------------------------------------------------------ software authenticator (+ browser)
@dataclass
class SoftAuthenticator:
    """Holds credentials scoped to an RP ID, like a real authenticator. `synced` sets the
    backup-eligible and backed-up flags (a synced passkey); otherwise the key is device-bound."""
    synced: bool = False
    creds: dict[bytes, tuple[str, ec.EllipticCurvePrivateKey, int]] = field(default_factory=dict)

    def _flags(self, extra):
        return extra | UP | UV | ((BE | BS) if self.synced else 0)

    def create(self, rp_id: str, origin: str, challenge: bytes) -> dict:
        key = ec.generate_private_key(ec.SECP256R1())
        cred_id = os.urandom(16)
        self.creds[cred_id] = (rp_id, key, 0)
        n = key.public_key().public_numbers()
        cose = cbor_enc({1: 2, 3: -7, -1: 1, -2: n.x.to_bytes(32, "big"), -3: n.y.to_bytes(32, "big")})
        auth_data = (hashlib.sha256(rp_id.encode()).digest() + bytes([self._flags(AT)]) + struct.pack(">I", 0)
                     + bytes(16) + struct.pack(">H", len(cred_id)) + cred_id + cose)
        client_data = json.dumps({"type": "webauthn.create", "challenge": b64u(challenge), "origin": origin}).encode()
        att = cbor_enc({"fmt": "none", "attStmt": {}, "authData": auth_data})
        return {"id": cred_id, "clientDataJSON": client_data, "attestationObject": att}

    def get(self, rp_id: str, origin: str, challenge: bytes, cred_id: bytes | None = None) -> dict | None:
        """The browser passes the RP ID for the page's origin; a credential for another RP ID is never used."""
        candidates = [c for c, (rid, _, _) in self.creds.items() if rid == rp_id and (cred_id in (None, c))]
        if not candidates:
            return None
        cid = candidates[0]
        rid, key, count = self.creds[cid]
        count = 0 if self.synced else count + 1                # synced passkeys commonly report 0
        self.creds[cid] = (rid, key, count)
        auth_data = hashlib.sha256(rp_id.encode()).digest() + bytes([self._flags(0)]) + struct.pack(">I", count)
        client_data = json.dumps({"type": "webauthn.get", "challenge": b64u(challenge), "origin": origin}).encode()
        sig = key.sign(auth_data + hashlib.sha256(client_data).digest(), ec.ECDSA(hashes.SHA256()))
        return {"id": cid, "clientDataJSON": client_data, "authenticatorData": auth_data, "signature": sig}


# ------------------------------------------------------------------ relying party
class CeremonyError(Exception):
    pass


@dataclass
class StoredCredential:
    user: str
    public_key: ec.EllipticCurvePublicKey
    sign_count: int
    backup_eligible: bool
    backed_up: bool


@dataclass
class RelyingParty:
    rp_id: str
    origins: set[str]
    require_uv: bool = True
    challenges: dict[str, str] = field(default_factory=dict)      # challenge -> user (single use)
    creds: dict[bytes, StoredCredential] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    def new_challenge(self, user: str) -> bytes:
        c = secrets.token_bytes(32)
        self.challenges[b64u(c)] = user
        return c

    def _client_data(self, raw: bytes, typ: str) -> tuple[dict, str]:
        cd = json.loads(raw)
        if cd.get("type") != typ:
            raise CeremonyError("wrong ceremony type")
        user = self.challenges.pop(cd.get("challenge"), None)        # single use
        if user is None:
            raise CeremonyError("unknown or reused challenge")
        if cd.get("origin") not in self.origins:
            raise CeremonyError(f"origin {cd.get('origin')!r} not allowed")
        return cd, user

    def _auth_data(self, ad: bytes) -> tuple[int, int]:
        if ad[:32] != hashlib.sha256(self.rp_id.encode()).digest():
            raise CeremonyError("RP ID hash mismatch")
        flags, count = ad[32], struct.unpack(">I", ad[33:37])[0]
        if not flags & UP:
            raise CeremonyError("user not present")
        if self.require_uv and not flags & UV:
            raise CeremonyError("user verification required")
        if flags & BS and not flags & BE:
            raise CeremonyError("invalid backup flags")
        return flags, count

    def finish_registration(self, resp: dict) -> bytes:
        _, user = self._client_data(resp["clientDataJSON"], "webauthn.create")
        att, _ = cbor_dec(resp["attestationObject"])
        ad = att["authData"]
        flags, count = self._auth_data(ad)
        if not flags & AT:
            raise CeremonyError("no attested credential data")
        cid_len = struct.unpack(">H", ad[53:55])[0]
        cid = ad[55:55 + cid_len]
        cose, _ = cbor_dec(ad, 55 + cid_len)
        if cose.get(3) != -7 or cose.get(-1) != 1:
            raise CeremonyError("only ES256 on P-256 is accepted")
        if cid in self.creds:
            raise CeremonyError("credential already registered")
        pub = ec.EllipticCurvePublicNumbers(int.from_bytes(cose[-2], "big"), int.from_bytes(cose[-3], "big"),
                                            ec.SECP256R1()).public_key()
        self.creds[cid] = StoredCredential(user, pub, count, bool(flags & BE), bool(flags & BS))
        return cid

    def finish_authentication(self, resp: dict) -> str:
        cd, user = self._client_data(resp["clientDataJSON"], "webauthn.get")
        cred = self.creds.get(resp["id"])
        if cred is None or cred.user != user:
            raise CeremonyError("unknown credential for this user")
        flags, count = self._auth_data(resp["authenticatorData"])
        try:
            cred.public_key.verify(resp["signature"], resp["authenticatorData"] + hashlib.sha256(resp["clientDataJSON"]).digest(),
                                   ec.ECDSA(hashes.SHA256()))
        except InvalidSignature as exc:
            raise CeremonyError("signature invalid") from exc
        if count or cred.sign_count:                                     # counters in use
            if count <= cred.sign_count:
                self.warnings.append(f"signature counter did not increase for {b64u(resp['id'])}: possible cloned authenticator")
            cred.sign_count = max(count, cred.sign_count)
        cred.backed_up = bool(flags & BS)
        return user
