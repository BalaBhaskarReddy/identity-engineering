"""Lab 43 — safe identity attack range (Chapter 54).

DELIBERATELY VULNERABLE — LABORATORY USE ONLY. Everything runs in-process against lab-owned objects: the toy
IdP below, and the components of Labs 05 (OAuth AS/RS), 07 (SAML IdP/SP), 22 (IAM trust policy evaluator),
35 (detections) and 38 (JOSE validators). Nothing here opens a socket, reads a real credential corpus or can be
pointed at a real service. Each attack is paired with the control that defeats it and, where one exists, the
Lab 35 detection that sees it (LAB_STRATEGY section 9).

Teaching models are labelled: the Kerberoasting and pass-the-hash sections model the *shape* of the weakness
with ordinary primitives; they do not implement Kerberos, RC4-HMAC or NTLM.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import sys
from dataclasses import dataclass, field
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

LABS = Path(__file__).resolve().parents[2]
for lab in ("lab-05-oauth-code-pkce", "lab-07-saml-sso", "lab-22-eks-workload-identity", "lab-38-jwt-jose", "lab-35-itdr"):
    sys.path.insert(0, str(LABS / lab / "src"))

# ------------------------------------------------------------------ 1. password spraying and credential stuffing
COMMON = ["Winter2026!", "Halden123!", "Password1!", "Welcome2026", "Autumn2026!"]      # synthetic "common" list


@dataclass
class ToyIdP:
    """A password IdP with per-account lockout. Passwords are synthetic and stored as salted scrypt hashes."""
    lockout_threshold: int = 5
    denylist: frozenset = frozenset()                     # banned/breached passwords screened at set time
    accounts: dict = field(default_factory=dict)
    failures: dict = field(default_factory=dict)
    events: list = field(default_factory=list)

    def _hash(self, pw: str, salt: bytes) -> bytes:
        return hashlib.scrypt(pw.encode(), salt=salt, n=2**10, r=8, p=1)

    def set_password(self, user: str, pw: str) -> bool:
        if pw in self.denylist:
            return False                                  # NIST SP 800-63B: compare against blocklist at set time
        salt = os.urandom(16)
        self.accounts[user] = (salt, self._hash(pw, salt))
        return True

    def login(self, user: str, pw: str, ip: str) -> str:
        if self.failures.get(user, 0) >= self.lockout_threshold:
            return "locked"
        salt, h = self.accounts[user]
        ok = hmac.compare_digest(self._hash(pw, salt), h)
        self.failures[user] = 0 if ok else self.failures.get(user, 0) + 1
        self.events.append({"user": user, "ip": ip, "ok": ok})
        return "ok" if ok else "bad_password"


def build_population(idp: ToyIdP, n=60, weak={7: "Winter2026!", 23: "Halden123!"}) -> list[str]:
    users = []
    for i in range(n):
        u = f"user{i:03d}@range.test"
        pw = weak.get(i) or secrets.token_urlsafe(18)
        if not idp.set_password(u, pw):                  # refused by the denylist: user must pick another
            idp.set_password(u, secrets.token_urlsafe(18))
        users.append(u)
    return users


def spray(idp: ToyIdP, users: list[str], passwords=COMMON[:2]) -> list[str]:
    """One or two guesses per account, rotating synthetic documentation-range addresses: stays under lockout."""
    found = []
    for k, pw in enumerate(passwords):
        for i, u in enumerate(users):
            if idp.login(u, pw, f"198.51.100.{(i + 7 * k) % 250 + 1}") == "ok":
                found.append(u)
    return found


def stuffing(idp: ToyIdP, corpus: list[tuple[str, str]]) -> list[str]:
    return [u for u, pw in corpus if u in idp.accounts and idp.login(u, pw, "203.0.113.5") == "ok"]


# ------------------------------------------------------------------ 2. MFA fatigue
def push_fatigue(method: str, prompts: int, user_gives_in_after: int = 7) -> bool:
    """Returns True if the attacker (who already has the password) completes MFA.
    push: the victim eventually approves. number_matching: the victim must type the number shown on the
    attacker's screen, which the victim cannot see. passkey: no prompt exists to approve."""
    if method == "push":
        return prompts >= user_gives_in_after
    if method in ("number_matching", "passkey"):
        return False
    raise ValueError(method)


# ------------------------------------------------------------------ 3. adversary-in-the-middle phishing
RP_ORIGIN, PHISH_ORIGIN = "https://login.enterprise-one.example", "https://login.enterprise-one-secure.example"


def totp_like(secret: bytes, step: int) -> str:
    return f"{int.from_bytes(hmac.new(secret, step.to_bytes(8, 'big'), 'sha256').digest()[:4], 'big') % 10**6:06d}"


def aitm_otp(secret: bytes, step: int) -> bool:
    """The proxy relays the code the victim typed; the code is valid wherever it is replayed within the step."""
    typed_on_phishing_page = totp_like(secret, step)
    return typed_on_phishing_page == totp_like(secret, step)          # relayed to the real IdP: accepted


def webauthn_assertion(key, origin: str, challenge: bytes) -> tuple[bytes, bytes]:
    """Minimal model of a WebAuthn assertion: the browser writes the origin it is really on into clientDataJSON."""
    client_data = json.dumps({"type": "webauthn.get", "challenge": base64.urlsafe_b64encode(challenge).decode(),
                              "origin": origin}).encode()
    auth_data = hashlib.sha256(b"login.enterprise-one.example").digest() + b"\x05" + (1).to_bytes(4, "big")
    sig = key.sign(auth_data + hashlib.sha256(client_data).digest(), ec.ECDSA(hashes.SHA256()))
    return client_data, sig + auth_data          # authenticator data is a fixed 37 bytes here


def rp_verify(pub, client_data: bytes, blob: bytes, challenge: bytes) -> str:
    sig, auth_data = blob[:-37], blob[-37:]
    cd = json.loads(client_data)
    if cd["origin"] != RP_ORIGIN:
        return "rejected: origin " + cd["origin"]
    if cd["challenge"] != base64.urlsafe_b64encode(challenge).decode():
        return "rejected: challenge"
    pub.verify(sig, auth_data + hashlib.sha256(client_data).digest(), ec.ECDSA(hashes.SHA256()))
    return "accepted"


# ------------------------------------------------------------------ 4. Kerberoasting (teaching model)
def tgs_blob(service_password: str, salt: bytes) -> bytes:
    """TEACHING MODEL: a 'service ticket' MAC'd with a key derived from the service account password by a fast,
    unsalted-per-ticket function — the property that makes RC4-era tickets crackable offline. Not Kerberos."""
    key = hashlib.sha256(service_password.encode()).digest()           # fast KDF: the weakness being modelled
    return hmac.new(key, salt, "sha256").digest()


def offline_crack(blob: bytes, salt: bytes, wordlist: list[str]) -> str | None:
    for w in wordlist:
        if hmac.compare_digest(tgs_blob(w, salt), blob):
            return w
    return None


# ------------------------------------------------------------------ 5. pass-the-hash (teaching model)
def nt_like(password: str) -> bytes:
    return hashlib.sha256(b"nt-teaching:" + password.encode()).digest()   # stand-in, not MD4/NTLM


def challenge_response(stored_hash: bytes, challenge: bytes) -> bytes:
    return hmac.new(stored_hash, challenge, "sha256").digest()


def pass_the_hash(stolen_hash: bytes, server_hash: bytes) -> bool:
    """Protocols in which the hash *is* the secret accept anyone who holds the hash: no password needed."""
    ch = secrets.token_bytes(16)
    return hmac.compare_digest(challenge_response(stolen_hash, ch), challenge_response(server_hash, ch))


# ------------------------------------------------------------------ 6. OAuth redirect URI matching
def lenient_redirect_ok(registered: str, presented: str) -> bool:
    """DELIBERATELY VULNERABLE: prefix matching, as some early deployments did."""
    return presented.startswith(registered)


# ------------------------------------------------------------------ 7. Golden SAML-style issuer compromise
def golden_saml(idp_key_pem: bytes, idp_cert_pem: bytes, sp, victim: str, now: float) -> dict:
    """With the partner IdP's token-signing key, the attacker signs an assertion outside the IdP. The SP's checks
    (pinned certificate, audience, recipient, time) all pass: the signature is genuine."""
    from saml_lab import IdentityProvider
    request_id = sp.authn_request_id(now)              # the attacker starts an ordinary SP-initiated sign-in
    forged = IdentityProvider(sp.idp_entity_id, idp_key_pem, idp_cert_pem).response(
        user=victim, attrs={"role": "partner-finance-admin"}, sp_entity_id=sp.entity_id, acs_url=sp.acs_url,
        in_response_to=request_id, now=now)
    return sp.consume(forged, now)


# ------------------------------------------------------------------ 8. supply chain: CI federation trust
def ci_trust(sub_pattern: str) -> list[dict]:
    provider = "token.actions.ci.enterprise-one.example"
    return [{"effect": "Allow", "actions": ["sts:AssumeRoleWithWebIdentity"],
             "principals": [{"type": "Federated", "identifiers": [f"arn:aws:iam::111111111111:oidc-provider/{provider}"]}],
             "conditions": [{"test": "StringEquals", "variable": f"{provider}:aud", "values": ["sts.amazonaws.com"]},
                            {"test": "StringLike", "variable": f"{provider}:sub", "values": [sub_pattern]}]}]
