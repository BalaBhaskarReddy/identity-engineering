"""Lab 02 - password verification done properly (Chapter 6). Python 3.13, cryptography 50.0.1.

Teaching code: complete enough to show every rule, not a drop-in library. Production services use
their platform's maintained implementation configured to the same parameters (Chapter 6, Section 6.6.2).

What it shows:
  - Argon2id storage in PHC string format with OWASP's minimum parameters, per-password salt,
    optional pepper held outside the database;
  - verification of legacy PBKDF2 and scrypt hashes, with transparent upgrade on successful sign-in;
  - NIST SP 800-63B-4 password rules: length (15 alone, 8 with MFA), a 64-character maximum of at
    least, no composition rules, Unicode normalization, blocklist and breached-password screening;
  - k-anonymity breached-password lookup (5-hex-character SHA-1 prefix, as the Pwned Passwords range
    API uses) against a pluggable range source - an offline one is provided for the lab;
  - uniform failures, a dummy hash for unknown accounts, and throttling instead of hard lockout.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import time
import unicodedata
from dataclasses import dataclass, field

from cryptography.exceptions import InvalidKey
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

# OWASP Password Storage Cheat Sheet minimum for Argon2id: m = 19 MiB, t = 2, p = 1.
ARGON2_MEMORY_KIB, ARGON2_TIME, ARGON2_LANES = 19456, 2, 1
MIN_LEN_SINGLE_FACTOR, MIN_LEN_WITH_MFA, MAX_LEN_ACCEPTED = 15, 8, 128   # NIST: support at least 64


# ------------------------------------------------------------------ normalization and policy
def normalize(password: str) -> bytes:
    """NFKC-normalize so the same password typed on different keyboards hashes the same."""
    return unicodedata.normalize("NFKC", password).encode("utf-8")


class PolicyError(ValueError):
    pass


def check_new_password(password: str, *, used_with_mfa: bool, username: str,
                       blocklist: set[str], breached: "BreachChecker | None" = None) -> None:
    """Raise PolicyError with a user-facing reason; no composition rules (NIST SP 800-63B-4)."""
    # Normalise once and run every check on the same string (review: length was checked on NFKC, the rest on raw).
    normalised = unicodedata.normalize("NFKC", password)
    n = len(normalised)
    minimum = MIN_LEN_WITH_MFA if used_with_mfa else MIN_LEN_SINGLE_FACTOR
    if n < minimum:
        raise PolicyError(f"use at least {minimum} characters")
    if n > MAX_LEN_ACCEPTED:
        raise PolicyError(f"use at most {MAX_LEN_ACCEPTED} characters")
    folded = normalised.casefold()
    name = unicodedata.normalize("NFKC", username).casefold().strip()
    if folded in blocklist or (name and name in folded):  # an empty username would match every password
        raise PolicyError("this password is too common or contains your username")
    if breached is not None and any(breached.is_breached(c) for c in dict.fromkeys((normalised, password))):
        raise PolicyError("this password has appeared in a data breach; choose another")


# ------------------------------------------------------------------ hashing and verification
def _b64(b: bytes) -> str:
    return base64.b64encode(b).decode().rstrip("=")


def _unb64(s: str) -> bytes:
    return base64.b64decode(s + "=" * (-len(s) % 4))


def _peppered(secret: bytes, pepper: bytes | None) -> bytes:
    # Pepper applied as an HMAC before hashing; the pepper lives in a KMS or secret store, not the DB.
    return hmac.new(pepper, secret, hashlib.sha256).digest() if pepper else secret


def hash_password(password: str, pepper: bytes | None = None) -> str:
    kdf = Argon2id(salt=os.urandom(16), length=32, iterations=ARGON2_TIME, lanes=ARGON2_LANES,
                   memory_cost=ARGON2_MEMORY_KIB)
    return kdf.derive_phc_encoded(_peppered(normalize(password), pepper))


def legacy_pbkdf2(password: str, iterations: int = 600_000) -> str:
    """PBKDF2-HMAC-SHA256 record, as an older system might have stored it (FIPS-friendly)."""
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", normalize(password), salt, iterations)
    return f"$pbkdf2-sha256$i={iterations}${_b64(salt)}${_b64(dk)}"


def legacy_scrypt(password: str, n: int = 2 ** 17, r: int = 8, p: int = 1) -> str:
    salt = os.urandom(16)
    dk = hashlib.scrypt(normalize(password), salt=salt, n=n, r=r, p=p, maxmem=256 * 1024 * 1024, dklen=32)
    return f"$scrypt$ln={n.bit_length() - 1},r={r},p={p}${_b64(salt)}${_b64(dk)}"


def _verify_record(password: str, record: str, pepper: bytes | None) -> bool:
    if record.startswith("$argon2id$"):
        try:
            Argon2id.verify_phc_encoded(_peppered(normalize(password), pepper), record)
            return True
        except InvalidKey:
            return False
    if record.startswith("$pbkdf2-sha256$"):
        _, _, params, salt, dk = record.split("$")
        got = hashlib.pbkdf2_hmac("sha256", normalize(password), _unb64(salt), int(params[2:]))
        return hmac.compare_digest(got, _unb64(dk))
    if record.startswith("$scrypt$"):
        _, _, params, salt, dk = record.split("$")
        kv = dict(x.split("=") for x in params.split(","))
        got = hashlib.scrypt(normalize(password), salt=_unb64(salt), n=2 ** int(kv["ln"]), r=int(kv["r"]),
                             p=int(kv["p"]), maxmem=256 * 1024 * 1024, dklen=len(_unb64(dk)))
        return hmac.compare_digest(got, _unb64(dk))
    return False


def needs_rehash(record: str) -> bool:
    return not record.startswith(f"$argon2id$v=19$m={ARGON2_MEMORY_KIB},t={ARGON2_TIME},p={ARGON2_LANES}$")


# ------------------------------------------------------------------ breached-password screening
class RangeSource:
    """Returns 'SUFFIX:COUNT' lines for a 5-hex-character SHA-1 prefix, as the Pwned Passwords
    range API does. The lab's offline source is built from a local list; a production source calls
    the API over HTTPS (padding requested) or a self-hosted copy of the corpus."""
    def __init__(self, breached_passwords: list[str]):
        self._by_prefix: dict[str, list[str]] = {}
        for pw in breached_passwords:
            h = hashlib.sha1(pw.encode("utf-8")).hexdigest().upper()
            self._by_prefix.setdefault(h[:5], []).append(f"{h[5:]}:1")
        self.queries: list[str] = []                     # what left the verifier: prefixes only

    def range(self, prefix: str) -> list[str]:
        self.queries.append(prefix)
        return self._by_prefix.get(prefix, [])


@dataclass
class BreachChecker:
    source: RangeSource

    def is_breached(self, password: str) -> bool:
        h = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
        return any(line.split(":")[0] == h[5:] for line in self.source.range(h[:5]))


# ------------------------------------------------------------------ sign-in with throttling
@dataclass
class Throttle:
    """Exponential delay per account after failures, plus a per-source budget - not hard lockout,
    which would let an attacker lock users out at will (Chapter 5, Section 5.6.1)."""
    base_delay: float = 1.0
    max_delay: float = 300.0
    per_source_limit: int = 20
    window: float = 3600.0
    fails: dict[str, int] = field(default_factory=dict)
    next_allowed: dict[str, float] = field(default_factory=dict)
    source_fails: dict[str, list[float]] = field(default_factory=dict)

    def allowed(self, account: str, source: str, now: float) -> bool:
        recent = [t for t in self.source_fails.get(source, []) if now - t < self.window]
        self.source_fails[source] = recent
        return now >= self.next_allowed.get(account, 0.0) and len(recent) < self.per_source_limit

    def failure(self, account: str, source: str, now: float) -> None:
        n = self.fails.get(account, 0) + 1
        self.fails[account] = n
        if n >= 5:                                        # first few failures are free (typos)
            self.next_allowed[account] = now + min(self.max_delay, self.base_delay * 2 ** (n - 5))
        self.source_fails.setdefault(source, []).append(now)

    def success(self, account: str) -> None:
        self.fails.pop(account, None)
        self.next_allowed.pop(account, None)


GENERIC_FAILURE = "The username or password is incorrect."
_DUMMY = hash_password("dummy-password-for-timing-equalization")


@dataclass
class PasswordVerifier:
    users: dict[str, str]                                # username -> stored record
    pepper: bytes | None = None
    throttle: Throttle = field(default_factory=Throttle)
    events: list[tuple] = field(default_factory=list)

    def sign_in(self, username: str, password: str, source: str, now: float | None = None) -> tuple[bool, str]:
        now = time.time() if now is None else now
        if not self.throttle.allowed(username, source, now):
            self.events.append(("throttled", username, source))
            return False, "Too many attempts. Try again later."
        record = self.users.get(username)
        ok = _verify_record(password, record or _DUMMY, self.pepper) and record is not None
        if not ok:
            self.throttle.failure(username, source, now)
            self.events.append(("failure", username, source, "unknown account" if record is None else "bad password"))
            return False, GENERIC_FAILURE                 # same message for both reasons
        self.throttle.success(username)
        if needs_rehash(record):                          # transparent upgrade of legacy records
            self.users[username] = hash_password(password, self.pepper)
            self.events.append(("rehash", username))
        self.events.append(("success", username, source))
        return True, "Signed in."
