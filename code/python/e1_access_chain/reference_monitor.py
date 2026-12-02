"""Enterprise One access chain — a teaching reference monitor (Chapter 2, Listing 2.1).

TEACHING CODE, version 0.2.0. It separates the five functions of the access chain so that
each can be read and tested on its own: identification, authentication, authorization
(decision), enforcement and accountability (audit). It is deliberately small and in-memory.

It is NOT a production component. In particular:
  * the second factors are SIMULATED (a hardware key and an OTP are represented by
    enrolled values, not by WebAuthn or TOTP; see Chapters 7 and 8);
  * the transport peer identity is SIMULATED (in production it is the SPIFFE ID
    authenticated by mutual TLS; see Chapter 30);
  * the delegation token is a minimal HMAC-signed stand-in for an RFC 8693 token-exchange
    result (Chapter 15) and the audit notary is a stand-in for an external anchor such as
    write-once storage or a transparency log (Chapter 55).

Standard library only (Python 3.11+). All names, passwords and keys used with it are
illustrative values, not real credentials.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import math
import secrets
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Callable, Mapping

DENIED = "access denied"   # the only reason a caller ever sees for a denial; details go to the audit log
FAILED = "operation failed"   # permitted, attempted, failed: distinct from a denial so clients do not blindly retry


# ---------------------------------------------------------------- data model
@dataclass(frozen=True)
class Principal:
    """An entity known to the system: one identity of it, with attributes."""
    subject_id: str                      # stable, never-reassigned internal identifier
    kind: str                            # "person" | "workload" | "agent"
    attributes: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class AuthenticationResult:
    """The outcome of authentication: an event with a subject, methods, strength and time."""
    subject_id: str
    aal: int                             # authentication assurance level achieved (1-3)
    methods: tuple[str, ...]             # RFC 8176 AMR values, e.g. ("pwd", "hwk")
    auth_time: datetime


@dataclass(frozen=True)
class Request:
    claimed_identifier: str              # what the caller presents (identification)
    action: str
    resource_id: str                     # only the identifier; attributes come from the resource store
    credential: Mapping[str, object] = field(default_factory=dict)   # direct user authentication
    delegation: str | None = None        # delegated token, when an actor acts for the subject
    client: str = "unknown-client"
    correlation_id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass(frozen=True)
class Decision:
    permit: bool
    reason: str
    policy_version: str


# ---------------------------------------------------------------- identification
class Directory:
    """Maps presented identifiers to principals.

    Identifiers are matched exactly, except that Enterprise One's own ASCII e-mail addresses
    are matched case-insensitively (an Enterprise One policy choice; RFC 5321 leaves the local
    part's case to the receiving domain). Subject IDs and SPIFFE IDs are case-sensitive.
    Registration is all-or-nothing, an identifier is never rebound to another principal, and a
    registered principal is never silently replaced (attribute changes go through governance,
    Chapter 41).
    """

    EMAIL_DOMAIN = "@enterprise-one.example"

    def __init__(self) -> None:
        self._by_identifier: dict[str, Principal] = {}

    @classmethod
    def _key(cls, identifier: str) -> str:
        if identifier.isascii() and identifier.lower().endswith(cls.EMAIL_DOMAIN):
            return identifier.lower()
        return identifier

    def register(self, principal: Principal, *identifiers: str) -> None:
        keys = [self._key(i) for i in (principal.subject_id, *identifiers)]
        for k in keys:                                        # check everything before changing anything
            existing = self._by_identifier.get(k)
            if existing is not None and existing is not principal:
                raise ValueError(f"identifier {k!r} is already bound to a principal")
        for k in keys:
            self._by_identifier[k] = principal

    def identify(self, identifier: str) -> Principal | None:
        return self._by_identifier.get(self._key(identifier))


# ---------------------------------------------------------------- authentication
class Verifier:
    """Verifies that a claimant controls authenticators bound to the subscriber account.

    Passwords are stored salted and hashed with scrypt (Chapter 6 covers parameters).
    Second factors are SIMULATED by enrolled values. AAL mapping used here, following the
    two-distinct-factor rule of NIST SP 800-63B-4: password + hardware key -> AAL3 (the
    hardware key stands for a phishing-resistant authenticator with a non-exportable key);
    password + OTP -> AAL2; password alone -> AAL1.
    """

    _SCRYPT = dict(n=2**14, r=8, p=1, dklen=32)
    _DUMMY_SALT = secrets.token_bytes(16)

    def __init__(self) -> None:
        self._password: dict[str, tuple[bytes, bytes]] = {}
        self._second: dict[tuple[str, str], str] = {}     # (subject_id, method) -> enrolled value

    def enroll_password(self, subject_id: str, password: str) -> None:
        salt = secrets.token_bytes(16)
        self._password[subject_id] = (salt, hashlib.scrypt(password.encode(), salt=salt, **self._SCRYPT))

    def enroll_hardware_key(self, subject_id: str, key_id: str) -> None:
        self._enroll_second(subject_id, "hwk", key_id)

    def enroll_otp(self, subject_id: str, code: str) -> None:
        self._enroll_second(subject_id, "otp", code)

    def _enroll_second(self, subject_id: str, method: str, value: str) -> None:
        if not isinstance(value, str) or not value:
            raise ValueError("an authenticator value must be a non-empty string")
        self._second[(subject_id, method)] = value

    def _second_ok(self, subject_id: str, method: str, presented: object) -> bool:
        enrolled = self._second.get((subject_id, method))
        if enrolled is None or not isinstance(presented, str) or not presented:
            return False                     # nothing enrolled or nothing presented: never a match
        return hmac.compare_digest(presented.encode(), enrolled.encode())

    def verify(self, principal: Principal | None, credential: Mapping[str, object],
               now: datetime) -> AuthenticationResult | None:
        pw = credential.get("password")
        stored = self._password.get(principal.subject_id) if principal is not None else None
        if stored is None:
            # Unknown subject: do equivalent work so that response time does not reveal which
            # identifiers exist (account enumeration).
            hashlib.scrypt(b"dummy", salt=self._DUMMY_SALT, **self._SCRYPT)
            return None
        if not isinstance(pw, str):
            hashlib.scrypt(b"dummy", salt=self._DUMMY_SALT, **self._SCRYPT)    # equal work: no timing oracle
            return None
        salt, digest = stored
        if not hmac.compare_digest(digest, hashlib.scrypt(pw.encode(), salt=salt, **self._SCRYPT)):
            return None
        sid = principal.subject_id
        if self._second_ok(sid, "hwk", credential.get("hardware_key")):
            return AuthenticationResult(sid, 3, ("pwd", "hwk"), now)
        if self._second_ok(sid, "otp", credential.get("otp")):
            return AuthenticationResult(sid, 2, ("pwd", "otp"), now)
        return AuthenticationResult(sid, 1, ("pwd",), now)


# ---------------------------------------------------------------- delegation (SIMULATED token exchange)
class DelegationService:
    """Issues short-lived delegated tokens binding subject, actor, scope and audience.

    A minimal stand-in for an RFC 8693 token-exchange result: the *issuer* sets both the
    subject and the actor ("act"), so neither can be asserted by the caller, and it issues a
    token only if the subject has consented to that actor (the role of `may_act`). The
    subject's authentication context travels in the token.
    """

    def __init__(self, clock: Callable[[], datetime]) -> None:
        self._key = secrets.token_bytes(32)          # issuer signing key, held only here (SIMULATED)
        self._clock = clock
        self._consent: dict[str, set[str]] = {}       # subject_id -> actors it has allowed

    def record_consent(self, subject_id: str, actor_id: str) -> None:
        self._consent.setdefault(subject_id, set()).add(actor_id)

    def issue(self, auth: AuthenticationResult, actor_id: str, scope: tuple[str, ...], audience: str,
              ttl: timedelta = timedelta(minutes=5)) -> str:
        if actor_id not in self._consent.get(auth.subject_id, set()):
            raise PermissionError("subject has not allowed this actor to act on its behalf")
        claims = {"sub": auth.subject_id, "act": {"sub": actor_id}, "scope": list(scope), "aud": audience,
                  "acr_aal": auth.aal, "amr": list(auth.methods), "auth_time": auth.auth_time.isoformat(),
                  "exp": (self._clock() + ttl).isoformat()}
        body = base64.urlsafe_b64encode(json.dumps(claims, sort_keys=True).encode()).decode()
        return body + "." + hmac.new(self._key, body.encode(), hashlib.sha256).hexdigest()

    def validate(self, token: str, audience: str) -> dict[str, object] | None:
        body, _, mac = token.rpartition(".")
        if not body or not hmac.compare_digest(mac, hmac.new(self._key, body.encode(), hashlib.sha256).hexdigest()):
            return None
        claims = json.loads(base64.urlsafe_b64decode(body))
        if claims.get("aud") != audience or datetime.fromisoformat(claims["exp"]) <= self._clock():
            return None
        return claims


# ---------------------------------------------------------------- policy information
class ResourceStore:
    """Authoritative resource attributes (a policy information point).

    The decision uses attributes from here, never values supplied in the request: a caller
    could otherwise claim to be the owner, name someone else as the initiator, or understate
    an amount to avoid the assurance requirement.
    """

    def __init__(self) -> None:
        self._records: dict[str, Mapping[str, object]] = {}

    def put(self, resource_id: str, **attributes: object) -> None:
        self._records[resource_id] = dict(attributes)

    def get(self, resource_id: str) -> Mapping[str, object] | None:
        return self._records.get(resource_id)


# ---------------------------------------------------------------- authorization (decision)
class PolicyDecisionPoint:
    """Decides; never enforces. Policy for Enterprise One payment operations (AZ-13)."""

    VERSION = "payments-policy/2026-11-12.2"
    HIGH_VALUE = 25_000                # EUR; illustrative Enterprise One threshold requiring AAL3

    def __init__(self, resources: ResourceStore) -> None:
        self.resources = resources

    def decide(self, subject: Principal, auth: AuthenticationResult, req: Request,
               actor: Principal | None, scope: tuple[str, ...] | None) -> Decision:
        res = self.resources.get(req.resource_id)
        if res is None:
            return Decision(False, "unknown resource", self.VERSION)
        roles = set(subject.attributes.get("roles", ()))
        if actor is not None:                                   # delegated request: intersect
            if req.action not in (scope or ()):
                return Decision(False, "action outside delegated scope", self.VERSION)
            if req.action not in actor.attributes.get("delegable", ()):
                return Decision(False, "actor not permitted to perform this action for a subject", self.VERSION)
        if req.action == "payments:view":
            if res.get("owner") == subject.subject_id or "payments-operator" in roles:
                return Decision(True, "owner or operator may view", self.VERSION)
            return Decision(False, "not owner or operator", self.VERSION)
        if req.action == "payments:approve":
            if actor is not None:
                return Decision(False, "approval cannot be delegated to an actor", self.VERSION)
            if "payments-approver" not in roles:
                return Decision(False, "missing role payments-approver", self.VERSION)
            if res.get("initiator") == subject.subject_id:
                return Decision(False, "separation of duties: initiator cannot approve", self.VERSION)
            amount = res.get("amount")
            if (not isinstance(amount, (int, float)) or isinstance(amount, bool)
                    or not math.isfinite(amount) or amount < 0):
                return Decision(False, "payment amount missing or invalid", self.VERSION)
            needed = 3 if amount >= self.HIGH_VALUE else 2
            if auth.aal < needed:
                return Decision(False, f"authentication assurance AAL{auth.aal} below required AAL{needed}", self.VERSION)
            return Decision(True, "approver, not initiator, sufficient assurance", self.VERSION)
        return Decision(False, "no policy for action (default deny)", self.VERSION)


# ---------------------------------------------------------------- accountability
class AuditFailure(RuntimeError):
    """Raised when an audit record cannot be written."""


class Notary:
    """External anchor for the audit chain (SIMULATED).

    Periodically signs the chain's length and head hash with a key the log writer cannot
    read. In production the anchor is write-once storage, a separate account, or a
    transparency log (Chapter 55).
    """

    def __init__(self) -> None:
        self.__key = secrets.token_bytes(32)          # SIMULATED separation: in production a separate service
        self.checkpoints: list[tuple[int, str, str]] = []

    def sign(self, count: int, head: str) -> tuple[int, str, str]:
        return count, head, hmac.new(self.__key, f"{count}:{head}".encode(), hashlib.sha256).hexdigest()

    def check(self, checkpoint: tuple[int, str, str]) -> bool:
        count, head, mac = checkpoint
        return hmac.compare_digest(mac, self.sign(count, head)[2])


class AuditLog:
    """Append-only, hash-chained log: each record commits to its predecessor.

    The chain alone detects naive edits. Someone who can rewrite the store can also
    recompute every later hash, or delete the newest records, so the head must be anchored
    outside their control: verify against a notarised checkpoint.
    """

    GENESIS = "0" * 64

    def __init__(self) -> None:
        self.records: list[dict[str, object]] = []

    @staticmethod
    def _digest(body: Mapping[str, object]) -> str:
        return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()

    def append(self, event: Mapping[str, object]) -> None:
        prev = str(self.records[-1]["hash"]) if self.records else self.GENESIS
        body = dict(event, prev=prev)
        body["hash"] = self._digest(body)
        self.records.append(body)

    def head(self) -> tuple[int, str]:
        return len(self.records), (str(self.records[-1]["hash"]) if self.records else self.GENESIS)

    def verify_chain(self, checkpoint: tuple[int, str, str] | None = None, notary: Notary | None = None) -> bool:
        prev = self.GENESIS
        for rec in self.records:
            body = {k: v for k, v in rec.items() if k != "hash"}
            if body.get("prev") != prev or self._digest(body) != rec["hash"]:
                return False
            prev = str(rec["hash"])
        if checkpoint is not None:
            count, head, _ = checkpoint
            if notary is None or not notary.check(checkpoint):
                return False
            if len(self.records) < count:                       # truncated
                return False
            if (str(self.records[count - 1]["hash"]) if count else self.GENESIS) != head:   # rewritten
                return False
        return True


# ---------------------------------------------------------------- enforcement
class ReferenceMonitor:
    """Policy enforcement point: complete mediation, fail closed, every outcome audited.

    Transport precondition (SIMULATED here): `peer` is the identity the transport layer
    authenticated - the SPIFFE ID from mutual TLS - and is never read from the request.
    Every request arrives over an authenticated channel. Human requests arrive only through the
    identity-aware access proxy (C-19), the one peer allowed to forward user credentials; any
    other non-human peer must present a delegated token, so an agent cannot act as a user
    without being recorded as the actor. Agents never hold user credentials (AP-11).

    The caller learns permit, "access denied" or "operation failed"; reasons go to the audit
    log. A permit is recorded before the operation runs; if that record cannot be written the
    operation does not run. A notary checkpoint is taken every `checkpoint_every` records.
    """

    AUDIENCE = "payments-api"

    def __init__(self, directory: Directory, verifier: Verifier, pdp: PolicyDecisionPoint,
                 audit: AuditLog, delegation: DelegationService, user_proxy: str,
                 clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
                 notary: Notary | None = None, checkpoint_every: int = 100) -> None:
        self.directory, self.verifier, self.pdp = directory, verifier, pdp
        self.audit, self.delegation, self.user_proxy, self.clock = audit, delegation, user_proxy, clock
        self.notary, self.checkpoint_every = notary, checkpoint_every
        self.audit_degraded = False

    def handle(self, req: Request, operation: Callable[[], object], peer: str | None) -> tuple[bool, object]:
        event: dict[str, object] = {"time": self.clock().isoformat(), "correlation_id": req.correlation_id,
                                    "client": req.client, "peer": peer, "claimed": req.claimed_identifier,
                                    "action": req.action, "resource": req.resource_id}
        try:
            caller = self.directory.identify(peer) if peer is not None else None
            if caller is None or caller.kind == "person":
                return self._deny(event, "no authenticated non-human transport peer")
            subject = self.directory.identify(req.claimed_identifier)                 # 1 identification
            actor, scope = None, None
            if peer != self.user_proxy:
                # A workload or agent never presents user credentials; it must hold a delegated
                # token, and the actor is the authenticated peer - it cannot be omitted.
                if req.delegation is None:
                    self.verifier.verify(None, {}, self.clock())                     # equal work
                    return self._deny(event, "non-human peer without delegated token")
                claims = self.delegation.validate(req.delegation, self.AUDIENCE)      # 2 authentication
                if claims is None or subject is None or claims["sub"] != subject.subject_id \
                        or claims["act"]["sub"] != caller.subject_id:
                    return self._deny(event, "invalid delegated token")
                actor, scope = caller, tuple(claims["scope"])
                auth = AuthenticationResult(subject.subject_id, int(claims["acr_aal"]), tuple(claims["amr"]),
                                            datetime.fromisoformat(claims["auth_time"]))
            else:
                auth = self.verifier.verify(subject, req.credential, self.clock())    # 2 authentication
                if subject is None:
                    return self._deny(event, "identification failed")
                if auth is None:
                    event["subject"] = subject.subject_id
                    return self._deny(event, "authentication failed")
            event.update(subject=subject.subject_id, actor=actor.subject_id if actor else None,
                         aal=auth.aal, amr=list(auth.methods), auth_time=auth.auth_time.isoformat())
            decision = self.pdp.decide(subject, auth, req, actor, scope)            # 3 authorization
            event.update(policy=decision.policy_version, reason=decision.reason)
            if not decision.permit:                                                 # 4 enforcement
                return self._deny(event, decision.reason)
            self._record(dict(event, decision="permit", outcome="started"))         # 5 accountability, first
        except Exception as exc:  # fail closed: any error before the operation denies
            return self._deny(event, f"error: {type(exc).__name__}")
        try:
            result = operation()
        except Exception as exc:
            self._record_best_effort(dict(event, decision="permit", outcome="failed", error=type(exc).__name__))
            return False, FAILED
        # If this completion record cannot be written, the action has still happened: the
        # "started" record proves it was permitted and attempted, and audit_degraded raises an alert.
        self._record_best_effort(dict(event, decision="permit", outcome="completed"))
        return True, result

    def _record(self, record: Mapping[str, object]) -> None:
        try:
            self.audit.append(record)
        except Exception as exc:
            self.audit_degraded = True
            raise AuditFailure("audit record could not be written") from exc
        if self.notary is not None and len(self.audit.records) % self.checkpoint_every == 0:
            self.notary.checkpoints.append(self.notary.sign(*self.audit.head()))

    def _record_best_effort(self, record: Mapping[str, object]) -> None:
        try:
            self._record(record)
        except AuditFailure:
            pass   # audit_degraded is set; monitoring alerts on it (Chapter 55)

    def _deny(self, event: dict[str, object], reason: str) -> tuple[bool, object]:
        self._record_best_effort(dict(event, decision="deny", outcome="denied", reason=reason))
        return False, DENIED
