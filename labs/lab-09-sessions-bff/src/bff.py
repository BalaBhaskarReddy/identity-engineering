"""Lab 09 - sessions after login: a backend-for-frontend (BFF) session layer (Chapter 10). Python 3.13, cryptography 50.

TEACHING CODE. Models what RFC 10017 (OAuth 2.0 for Browser-Based Applications) calls a BFF: OAuth tokens stay
on the server; the browser holds only a hardened session cookie. Adds refresh-token rotation with reuse detection
(RFC 9700), device-bound session refresh in the style of Chrome's Device Bound Session Credentials (DBSC, simplified),
an Origin check for state-changing requests, and revocation by OIDC back-channel logout and CAEP session-revoked events.
Clock values are passed in explicitly so tests are deterministic. Not production code: no persistence, no JWT
verification of logout tokens or SETs (Chapter 12A covers that), no concurrency control.
"""
from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass, field

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

# Reauthentication limits (seconds). AAL2 from SP 800-63B-4 primary text (register C5-01); AAL3 values are
# secondary-sourced (C5-01, ◐). Illustrative policy object: change it, do not hard-code it in handlers.
POLICY = {"aal2": {"absolute": 24 * 3600, "idle": 3600}, "aal3": {"absolute": 12 * 3600, "idle": 15 * 60}}
BOUND_COOKIE_TTL = 600                      # short-lived cookie when the session is device-bound (illustrative)
BACKCHANNEL_EVENT = "http://schemas.openid.net/event/backchannel-logout"
CAEP_SESSION_REVOKED = "https://schemas.openid.net/secevent/caep/event-type/session-revoked"


class SessionError(Exception):
    pass


def session_cookie(value: str, max_age: int | None = None) -> str:
    """The cookie the browser gets. __Host- requires Secure, Path=/ and no Domain, so a sibling subdomain
    cannot set or overwrite it; HttpOnly keeps it from page scripts; SameSite=Lax blocks most cross-site sends."""
    parts = [f"__Host-e1sid={value}", "Path=/", "Secure", "HttpOnly", "SameSite=Lax"]
    if max_age is not None:
        parts.append(f"Max-Age={max_age}")
    return "; ".join(parts)


@dataclass
class Session:
    sid: str                     # opaque, random; only its hash is stored
    user: str
    aal: str
    idp_sid: str                 # the IdP's session id ("sid" claim), for back-channel logout
    created: float
    last_seen: float
    tokens: dict                 # access and refresh tokens: never sent to the browser
    device_key: ec.EllipticCurvePublicKey | None = None
    cookie_expires: float | None = None


@dataclass
class RefreshFamily:
    """Rotation with reuse detection: each refresh token is single-use; presenting a used one revokes the family."""
    current: str
    used: set[str] = field(default_factory=set)
    revoked: bool = False


class AuthorizationServer:
    def __init__(self):
        self.families: dict[str, RefreshFamily] = {}
        self.by_token: dict[str, str] = {}

    def issue(self) -> dict:
        fam, rt = secrets.token_hex(8), secrets.token_urlsafe(32)
        self.families[fam] = RefreshFamily(rt)
        self.by_token[rt] = fam
        return {"access_token": secrets.token_urlsafe(32), "refresh_token": rt}

    def refresh(self, rt: str) -> dict:
        fam_id = self.by_token.get(rt)
        if fam_id is None:
            raise SessionError("unknown refresh token")
        fam = self.families[fam_id]
        if fam.revoked:
            raise SessionError("refresh token family revoked")
        if rt != fam.current:                       # a rotated-out token came back: someone copied it
            fam.revoked = True
            raise SessionError("refresh token reuse detected; family revoked")
        fam.used.add(rt)
        fam.current = secrets.token_urlsafe(32)
        self.by_token[fam.current] = fam_id
        return {"access_token": secrets.token_urlsafe(32), "refresh_token": fam.current}


class BFF:
    def __init__(self, origin: str, as_: AuthorizationServer):
        self.origin, self.as_ = origin, as_
        self.sessions: dict[str, Session] = {}       # keyed by SHA-256 of the cookie value
        self.challenges: dict[str, bytes] = {}

    @staticmethod
    def _key(sid: str) -> str:
        return hashlib.sha256(sid.encode()).hexdigest()

    # ---- login and lookup
    def login(self, user: str, aal: str, idp_sid: str, now: float, old_sid: str | None = None) -> tuple[str, str]:
        """Called after a successful OIDC code exchange. Always issues a NEW session id (prevents fixation)."""
        if old_sid:
            self.sessions.pop(self._key(old_sid), None)
        sid = secrets.token_urlsafe(32)              # 256 bits; SP 800-63B-4 requires at least 64
        self.sessions[self._key(sid)] = Session(sid, user, aal, idp_sid, now, now, self.as_.issue())
        return sid, session_cookie(sid)

    def _get(self, sid: str | None, now: float) -> Session:
        s = self.sessions.get(self._key(sid or ""))
        if s is None:
            raise SessionError("no session")
        p = POLICY[s.aal]
        if now - s.created > p["absolute"] or now - s.last_seen > p["idle"]:
            self.sessions.pop(self._key(s.sid))
            raise SessionError("session expired: reauthenticate")
        if s.device_key is not None and (s.cookie_expires is None or now > s.cookie_expires):
            raise SessionError("bound cookie expired: refresh with device proof")
        return s

    # ---- requests from the browser
    def request(self, sid: str | None, method: str, origin: str | None, now: float) -> str:
        if method not in ("GET", "HEAD", "OPTIONS") and origin != self.origin:
            raise SessionError("cross-origin state-changing request refused")
        s = self._get(sid, now)
        s.last_seen = now
        return s.tokens["access_token"]              # used server-side to call the API; never returned to JS

    def refresh_tokens(self, sid: str, now: float) -> None:
        s = self._get(sid, now)
        s.tokens = self.as_.refresh(s.tokens["refresh_token"])

    # ---- device binding (DBSC-style, simplified)
    def bind_device(self, sid: str, public_key: ec.EllipticCurvePublicKey, now: float) -> str:
        s = self._get(sid, now)
        s.device_key, s.cookie_expires = public_key, now + BOUND_COOKIE_TTL
        return session_cookie(sid, BOUND_COOKIE_TTL)

    def device_challenge(self, sid: str) -> bytes:
        c = secrets.token_bytes(32)
        self.challenges[self._key(sid)] = c
        return c

    def device_refresh(self, sid: str, signature: bytes, now: float) -> str:
        s = self.sessions.get(self._key(sid))
        c = self.challenges.pop(self._key(sid), None)
        if s is None or s.device_key is None or c is None:
            raise SessionError("no bound session or challenge")
        try:
            s.device_key.verify(signature, c, ec.ECDSA(hashes.SHA256()))
        except InvalidSignature as exc:
            raise SessionError("device proof failed") from exc
        s.cookie_expires = now + BOUND_COOKIE_TTL
        return session_cookie(sid, BOUND_COOKIE_TTL)

    # ---- revocation
    def logout(self, sid: str) -> str:
        self.sessions.pop(self._key(sid), None)
        return session_cookie("", 0)                 # tells the browser to delete the cookie

    def backchannel_logout(self, claims: dict) -> int:
        """Claims of an already-verified OIDC logout token. Kills sessions by IdP sid, or by sub if no sid."""
        if BACKCHANNEL_EVENT not in claims.get("events", {}) or "nonce" in claims:
            raise SessionError("not a logout token")
        if "sid" in claims:
            victims = [k for k, s in self.sessions.items() if s.idp_sid == claims["sid"]]
        elif "sub" in claims:
            victims = [k for k, s in self.sessions.items() if s.user == claims["sub"]]
        else:
            raise SessionError("logout token needs sid or sub")
        for k in victims:
            self.sessions.pop(k)
        return len(victims)

    def caep_event(self, set_claims: dict) -> int:
        """Claims of an already-verified CAEP Security Event Token (RFC 8417 SET). The subject is the SSF `sub_id`
        (an RFC 9493 subject identifier); this lab handles the "email" and "iss_sub" formats only."""
        if CAEP_SESSION_REVOKED not in set_claims.get("events", {}):
            return 0
        sub_id = set_claims.get("sub_id", {})
        user = sub_id.get("email") or sub_id.get("sub")
        victims = [k for k, s in self.sessions.items() if s.user == user]
        for k in victims:
            self.sessions.pop(k)
        return len(victims)
