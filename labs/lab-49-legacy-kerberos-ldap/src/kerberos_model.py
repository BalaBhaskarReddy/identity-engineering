"""Lab 49 — A teaching model of Kerberos V5 exchanges and the attacks on them (Chapter 18).

NOT Kerberos: messages are JSON sealed with AES-GCM from `cryptography`, and long-term keys come from PBKDF2-HMAC-SHA256 as a
stand-in for Kerberos string-to-key functions. The model keeps what matters for the security argument — who holds which
key, what each ticket is encrypted with, and why weak service-account passwords and the krbtgt key are critical. Names,
realm and passwords are illustrative.
"""
import hashlib
import json
import os
import secrets

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SKEW = 300  # seconds; the conventional Kerberos clock-skew tolerance


class KrbError(Exception):
    pass


def string_to_key(password: str, principal: str) -> bytes:
    """Stand-in for a Kerberos string-to-key function: the key is derived from the password and a principal salt."""
    return hashlib.pbkdf2_hmac("sha256", password.encode(), principal.encode(), 4096, 32)


def seal(key: bytes, obj: dict) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, json.dumps(obj).encode(), None)


def unseal(key: bytes, blob: bytes) -> dict:
    try:
        return json.loads(AESGCM(key).decrypt(blob[:12], blob[12:], None))
    except InvalidTag as exc:
        raise KrbError("decryption failed (wrong key or modified)") from exc


class KDC:
    """Authentication Service (AS) and Ticket-Granting Service (TGS) of one realm."""

    def __init__(self, realm: str):
        self.realm = realm
        self.keys = {f"krbtgt/{realm}": secrets.token_bytes(32)}   # the realm's most sensitive key
        self.preauth_required, self.spns = {}, {}

    def add_principal(self, name: str, password: str | None = None, preauth: bool = True, spn: str | None = None):
        self.keys[name] = string_to_key(password, name) if password is not None else secrets.token_bytes(32)
        self.preauth_required[name] = preauth
        if spn:
            self.spns[spn] = name                                      # service principal name -> account

    def as_exchange(self, client: str, now: float, padata: bytes | None = None) -> dict:
        """AS-REQ/AS-REP: returns a TGT (sealed with krbtgt's key) and the session key sealed with the client's key."""
        if client not in self.keys:
            raise KrbError("KDC_ERR_C_PRINCIPAL_UNKNOWN")
        if self.preauth_required[client]:
            if padata is None:
                raise KrbError("KDC_ERR_PREAUTH_REQUIRED")
            ts = unseal(self.keys[client], padata)["ts"]               # encrypted timestamp proves the password
            if abs(ts - now) > SKEW:
                raise KrbError("KRB_AP_ERR_SKEW")
        session = secrets.token_bytes(32)
        tgt = seal(self.keys[f"krbtgt/{self.realm}"], {"client": client, "key": session.hex(), "end": now + 36000})
        return {"tgt": tgt, "enc_part": seal(self.keys[client], {"key": session.hex(), "end": now + 36000})}

    def tgs_exchange(self, tgt: bytes, authenticator: bytes, spn: str, now: float) -> dict:
        """TGS-REQ/TGS-REP: any holder of a valid TGT may ask for a ticket to any SPN (authorization is the service's job)."""
        t = unseal(self.keys[f"krbtgt/{self.realm}"], tgt)
        if now > t["end"]:
            raise KrbError("KRB_AP_ERR_TKT_EXPIRED")
        a = unseal(bytes.fromhex(t["key"]), authenticator)
        if a["client"] != t["client"] or abs(a["ts"] - now) > SKEW:
            raise KrbError("KRB_AP_ERR_BADMATCH or SKEW")
        account = self.spns.get(spn)
        if account is None:
            raise KrbError("KDC_ERR_S_PRINCIPAL_UNKNOWN")
        skey = secrets.token_bytes(32)
        ticket = seal(self.keys[account], {"client": t["client"], "key": skey.hex(), "end": t["end"], "spn": spn})
        return {"ticket": ticket, "enc_part": seal(bytes.fromhex(t["key"]), {"key": skey.hex()})}


class Service:
    """A Kerberized service: holds its own long-term key (keytab), never contacts the KDC to accept a ticket."""

    def __init__(self, spn: str, key: bytes):
        self.spn, self.key, self.replay = spn, key, set()

    def ap_exchange(self, ticket: bytes, authenticator: bytes, now: float) -> str:
        t = unseal(self.key, ticket)
        if t["spn"] != self.spn or now > t["end"]:
            raise KrbError("ticket for another service or expired")
        a = unseal(bytes.fromhex(t["key"]), authenticator)
        if a["client"] != t["client"] or abs(a["ts"] - now) > SKEW:
            raise KrbError("authenticator mismatch or clock skew")
        if (a["client"], a["ts"], a["n"]) in self.replay:
            raise KrbError("KRB_AP_ERR_REPEAT (replay)")
        self.replay.add((a["client"], a["ts"], a["n"]))
        return t["client"]


class Client:
    def __init__(self, name: str, password: str):
        self.name, self.key = name, string_to_key(password, name)

    def login(self, kdc: KDC, now: float) -> dict:
        rep = kdc.as_exchange(self.name, now, padata=seal(self.key, {"ts": now}))
        return {"tgt": rep["tgt"], "key": bytes.fromhex(unseal(self.key, rep["enc_part"])["key"])}

    def authenticator(self, key: bytes, now: float) -> bytes:
        return seal(key, {"client": self.name, "ts": now, "n": secrets.token_hex(4)})

    def service_ticket(self, kdc: KDC, creds: dict, spn: str, now: float) -> dict:
        rep = kdc.tgs_exchange(creds["tgt"], self.authenticator(creds["key"], now), spn, now)
        return {"ticket": rep["ticket"], "key": bytes.fromhex(unseal(creds["key"], rep["enc_part"])["key"])}


def offline_guess(blob: bytes, principal: str, wordlist) -> str | None:
    """What Kerberoasting and AS-REP roasting do: try candidate passwords against a captured ciphertext, offline."""
    for word in wordlist:
        try:
            unseal(string_to_key(word, principal), blob)
            return word
        except KrbError:
            continue
    return None


def forge_tgt(krbtgt_key: bytes, client: str, now: float) -> tuple[bytes, bytes]:
    """A 'golden ticket': whoever holds the krbtgt key can mint TGTs for any principal."""
    session = secrets.token_bytes(32)
    return seal(krbtgt_key, {"client": client, "key": session.hex(), "end": now + 36000}), session
