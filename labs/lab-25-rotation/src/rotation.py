"""Lab 25 — Credential rotation with overlap: certificates, trust bundles, database secrets, dynamic credentials,
signing keys, and leak scanning (Chapter 35).

Teaching code. Certificates come from Lab 20's CA and are exercised over real TLS; the secret rotation follows the four
steps and staging labels of AWS Secrets Manager rotation functions (createSecret, setSecret, testSecret, finishSecret;
AWSPENDING, AWSCURRENT, AWSPREVIOUS) against an in-memory database; dynamic credentials follow the lease model of
secret engines such as Vault/OpenBao. No cloud service, Vault or cert-manager is called (recorded deviation).
"""
import base64
import datetime as dt
import math
import random
import re
import secrets
import time
from dataclasses import dataclass, field

import jwt
from cryptography.hazmat.primitives.asymmetric import ec


# ---- certificates -----------------------------------------------------------------------------------------
def renewal_due(cert, now: dt.datetime, fraction: float = 2 / 3, jitter: float = 0.0) -> bool:
    """Renew once `fraction` of the lifetime has elapsed (minus up to `jitter` of the lifetime, spread per instance)."""
    life = cert.not_valid_after_utc - cert.not_valid_before_utc
    return now >= cert.not_valid_before_utc + life * (fraction - jitter)


def jittered_fraction(seed: str, base: float = 2 / 3, spread: float = 0.1) -> float:
    return base - random.Random(seed).uniform(0, spread)


# ---- generic secret rotation (Secrets Manager-style staging labels) -----------------------------------------
class FakeDatabase:
    def __init__(self):
        self.users: dict[str, str] = {}

    def login(self, user: str, password: str) -> bool:
        return self.users.get(user) == password


@dataclass
class Secret:
    versions: dict = field(default_factory=dict)        # version id -> {"user", "password"}
    labels: dict = field(default_factory=dict)          # label -> version id

    def get(self, label: str = "AWSCURRENT") -> dict:
        return self.versions[self.labels[label]]


class AlternatingUserRotation:
    """Two database users take turns, so the credential in use is never the one being changed."""

    def __init__(self, db: FakeDatabase, secret: Secret, users: tuple[str, str]):
        self.db, self.secret, self.users = db, secret, users

    def create_secret(self, token: str) -> None:
        if token in self.secret.versions:                              # idempotent, as rotation steps must be
            return
        current = self.secret.get("AWSCURRENT")["user"]
        nxt = self.users[1] if current == self.users[0] else self.users[0]
        self.secret.versions[token] = {"user": nxt, "password": secrets.token_urlsafe(24)}
        self.secret.labels["AWSPENDING"] = token

    def set_secret(self, token: str) -> None:
        cur = self.secret.get("AWSCURRENT")
        if not self.db.login(cur["user"], cur["password"]):
            raise RuntimeError("AWSCURRENT is not valid: abandon rotation")
        pending = self.secret.versions[token]
        self.db.users[pending["user"]] = pending["password"]

    def test_secret(self, token: str) -> None:
        pending = self.secret.versions[token]
        if not self.db.login(pending["user"], pending["password"]):
            raise RuntimeError("AWSPENDING credential does not work: rotation failed, AWSCURRENT unchanged")

    def finish_secret(self, token: str) -> None:
        if self.secret.labels.get("AWSCURRENT") == token:        # already finished: a retry must change nothing
            self.secret.labels.pop("AWSPENDING", None)
            return
        self.secret.labels["AWSPREVIOUS"] = self.secret.labels["AWSCURRENT"]
        self.secret.labels["AWSCURRENT"] = token
        self.secret.labels.pop("AWSPENDING", None)

    def rotate(self, token: str | None = None) -> str:
        token = token or secrets.token_hex(8)
        for step in (self.create_secret, self.set_secret, self.test_secret, self.finish_secret):
            step(token)
        return token


class CachingConsumer:
    """An application that caches the secret and re-reads it on authentication failure (the overlap's other half)."""

    def __init__(self, secret: Secret, db: FakeDatabase, ttl: float, clock=time.time):
        self.secret, self.db, self.ttl, self.clock = secret, db, ttl, clock
        self.cached, self.fetched = None, -math.inf

    def connect(self) -> bool:
        if self.cached is None or self.clock() - self.fetched > self.ttl:
            self.cached, self.fetched = dict(self.secret.get()), self.clock()
        if self.db.login(self.cached["user"], self.cached["password"]):
            return True
        self.cached, self.fetched = dict(self.secret.get()), self.clock()   # retry once with a fresh read
        return self.db.login(self.cached["user"], self.cached["password"])


# ---- dynamic credentials -----------------------------------------------------------------------------------
class DynamicCredentials:
    """Lease-based credentials: created on request, expire on their own, revocable individually or by prefix."""

    def __init__(self, db: FakeDatabase, clock=time.time, max_ttl: float = 3600):
        self.db, self.clock, self.max_ttl, self.leases = db, clock, max_ttl, {}

    def issue(self, role: str, ttl: float) -> dict:
        user = f"v-{role}-{secrets.token_hex(4)}"
        password = secrets.token_urlsafe(24)
        self.db.users[user] = password
        lease = f"database/creds/{role}/{secrets.token_hex(6)}"
        now = self.clock()
        self.leases[lease] = {"user": user, "expires": now + min(ttl, self.max_ttl), "issued": now}
        return {"lease_id": lease, "username": user, "password": password, "lease_duration": min(ttl, self.max_ttl)}

    def renew(self, lease: str, increment: float) -> float:
        l = self.leases[lease]
        l["expires"] = min(self.clock() + increment, l["issued"] + self.max_ttl)   # never beyond max TTL
        return l["expires"]

    def tick(self) -> None:
        for lease, l in list(self.leases.items()):
            if self.clock() >= l["expires"]:
                self.revoke(lease)

    def revoke(self, lease: str) -> None:
        l = self.leases.pop(lease)
        self.db.users.pop(l["user"], None)

    def revoke_prefix(self, prefix: str) -> int:
        doomed = [x for x in self.leases if x.startswith(prefix)]
        for lease in doomed:
            self.revoke(lease)
        return len(doomed)


# ---- signing keys ------------------------------------------------------------------------------------------
class SigningKeyRing:
    """Publish before use; sign with the active key; keep retired keys verifiable for the longest token lifetime."""

    def __init__(self, clock=time.time, max_token_lifetime: float = 300):
        self.clock, self.max_life = clock, max_token_lifetime
        self.keys: dict[str, dict] = {}
        self.active = None

    def add_pending(self) -> str:
        kid = secrets.token_hex(4)
        self.keys[kid] = {"key": ec.generate_private_key(ec.SECP256R1()), "state": "pending", "since": self.clock()}
        return kid

    def activate(self, kid: str, publish_lead: float = 0) -> None:
        if self.clock() - self.keys[kid]["since"] < publish_lead:
            raise RuntimeError("key not yet published long enough for verifiers to have fetched it")
        if self.active:
            self.keys[self.active].update(state="retired", since=self.clock())
        self.keys[kid].update(state="active", since=self.clock())
        self.active = kid

    def published(self) -> list[str]:
        now = self.clock()
        return [k for k, v in self.keys.items()
                if v["state"] in ("pending", "active") or (v["state"] == "retired" and now - v["since"] <= self.max_life)]

    def sign(self, claims: dict) -> str:
        return jwt.encode(claims, self.keys[self.active]["key"], algorithm="ES256", headers={"kid": self.active})

    def verify(self, token: str, published: list[str]) -> dict:
        kid = jwt.get_unverified_header(token).get("kid")
        if kid not in published:
            raise jwt.InvalidKeyError(f"kid {kid} not in the published key set")
        return jwt.decode(token, self.keys[kid]["key"].public_key(), algorithms=["ES256"], options={"verify_aud": False})


# ---- leak scanning -----------------------------------------------------------------------------------------
PATTERNS = {
    "aws_access_key_id": re.compile(r"\b(AKIA|ASIA)[A-Z0-9]{16}\b"),
    "private_key_block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----"),
    "github_token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "assignment": re.compile(r"(?i)(password|secret|api[_-]?key|token)\s*[:=]\s*['\"]?([A-Za-z0-9+/_\-]{20,})"),
}
ALLOW_MARKER = "illustrative"


def entropy(s: str) -> float:
    counts = {c: s.count(c) for c in set(s)}
    return -sum(n / len(s) * math.log2(n / len(s)) for n in counts.values())


def scan(text: str) -> list[tuple[int, str]]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARKER in line.lower():                       # the book's convention for example values
            continue
        for name, pattern in PATTERNS.items():
            m = pattern.search(line)
            if not m:
                continue
            if name == "assignment" and entropy(m.group(2)) < 3.5:
                continue                                       # low-entropy placeholders such as "changeme..."
            findings.append((lineno, name))
    return findings
