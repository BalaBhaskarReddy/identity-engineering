"""Lab 03 - multi-factor and adaptive authentication (Chapter 7). Python 3.13, standard library only.

Teaching code: shows each rule of Chapter 7 in a few lines; not a product.
  - HOTP (RFC 4226) and TOTP (RFC 6238), checked against the RFCs' published test vectors;
  - TOTP verification with a small clock-skew window, one-time use (no replay) and attempt limits;
  - push approval with number matching and a cap on outstanding prompts (anti-fatigue);
  - a resource server that returns an RFC 9470 step-up challenge when the token's `acr` or
    `auth_time` does not meet the operation's requirement.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import struct
from dataclasses import dataclass, field


# ------------------------------------------------------------------ HOTP / TOTP
def hotp(key: bytes, counter: int, digits: int = 6, digest=hashlib.sha1) -> str:
    """RFC 4226: HMAC over the 8-byte counter, dynamic truncation, modulo 10^digits."""
    mac = hmac.new(key, struct.pack(">Q", counter), digest).digest()
    offset = mac[-1] & 0x0F
    code = struct.unpack(">I", mac[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(code % 10 ** digits).zfill(digits)


def totp(key: bytes, unix_time: float, step: int = 30, digits: int = 6, digest=hashlib.sha1) -> str:
    """RFC 6238: HOTP with counter = floor(time / step)."""
    return hotp(key, int(unix_time // step), digits, digest)


@dataclass
class TotpVerifier:
    key: bytes
    step: int = 30
    window: int = 1                      # accept one step either side for clock skew
    max_failures: int = 5
    last_used_step: int = -1             # one-time use: a step's code is accepted once
    failures: int = 0

    def verify(self, code: str, now: float) -> tuple[bool, str]:
        if self.failures >= self.max_failures:
            return False, "too many failures; use another method or recover"
        current = int(now // self.step)
        for s in range(current - self.window, current + self.window + 1):
            if s > self.last_used_step and hmac.compare_digest(hotp(self.key, s), code):
                self.last_used_step, self.failures = s, 0
                return True, "ok"
        self.failures += 1
        return False, "invalid or already used"


# ------------------------------------------------------------------ push with number matching
@dataclass
class PushService:
    """Out-of-band approval. The sign-in page shows a two-digit number; the user must type it into
    the authenticator app, so a prompt the user did not start cannot be approved blindly."""
    max_outstanding: int = 1
    max_per_hour: int = 3
    pending: dict[str, dict] = field(default_factory=dict)
    sent: dict[str, list[float]] = field(default_factory=dict)

    def start(self, user: str, now: float) -> str | None:
        recent = [t for t in self.sent.get(user, []) if now - t < 3600]
        outstanding = [p for p in self.pending.values() if p["user"] == user and now - p["t"] < 120]
        if len(recent) >= self.max_per_hour or len(outstanding) >= self.max_outstanding:
            return None                                   # fatigue control: no new prompt
        tx = secrets.token_urlsafe(12)
        self.pending[tx] = {"user": user, "number": f"{secrets.randbelow(90) + 10}", "t": now}
        self.sent[user] = recent + [now]
        return tx

    def shown_on_sign_in_page(self, tx: str) -> str:
        return self.pending[tx]["number"]

    def respond(self, tx: str, typed_number: str, now: float) -> bool:
        p = self.pending.pop(tx, None)
        return bool(p) and now - p["t"] < 120 and hmac.compare_digest(p["number"], typed_number)


# ------------------------------------------------------------------ RFC 9470 step-up
ACR_RANK = {"urn:e1:acr:aal1": 1, "urn:e1:acr:aal2": 2, "urn:e1:acr:aal3": 3}   # illustrative acr values


@dataclass
class Requirement:
    acr: str
    max_age: int | None = None           # seconds since authentication


def check_step_up(token_claims: dict, req: Requirement, now: float) -> tuple[int, dict]:
    """Return (HTTP status, headers). 401 with an RFC 9470 challenge if the token's authentication
    is too weak or too old; 200 otherwise. The client then sends the user back to the authorization
    server with acr_values and max_age taken from the challenge."""
    weak = ACR_RANK.get(token_claims.get("acr"), 0) < ACR_RANK[req.acr]
    stale = req.max_age is not None and now - token_claims.get("auth_time", 0) > req.max_age
    if weak or stale:
        params = [f'error="insufficient_user_authentication"',
                  f'error_description="{"A stronger" if weak else "A more recent"} authentication is required"',
                  f'acr_values="{req.acr}"']
        if req.max_age is not None:
            params.append(f'max_age="{req.max_age}"')
        return 401, {"WWW-Authenticate": "Bearer " + ", ".join(params)}
    return 200, {}
