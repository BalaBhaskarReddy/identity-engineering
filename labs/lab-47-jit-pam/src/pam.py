"""Lab 47 - just-in-time privileged access with vaulting, command limits and tamper-evident session recording
(teaching code, Python 3.13). Models Enterprise One's PAM platform C-13 (AZ-08, AF-07, TB-8).

Broker    eligible (not standing) assignments; time-bound activation with justification, ticket, AAL3 and an approver
          who is not the requester; automatic expiry; break-glass with alerts and mandatory review.
Vault     privileged credentials encrypted at rest (AES-256-GCM, key only in memory); checkout only under an active
          grant; rotation on check-in, so a checked-out password is never valid twice.
Recorder  runs the session's command in a real pseudo-terminal, writes an asciicast v2 recording whose events are
          hash-chained, and signs the final hash (Ed25519); any edit is detected.
JEA-style command allow-lists per role. Accounts, roles and periods are illustrative.
"""
import hashlib
import json
import os
import pty
import secrets
import subprocess
import time
import uuid
from dataclasses import dataclass

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HOUR = 3600


class PamError(Exception):
    pass


class Target:
    """A managed system with privileged local accounts (for example a database host)."""

    def __init__(self, name):
        self.name, self.passwords = name, {}

    def set_password(self, account, password):
        self.passwords[account] = password

    def login(self, account, password) -> bool:
        return secrets.compare_digest(self.passwords.get(account, ""), password)


class Vault:
    def __init__(self):
        self._aead, self._items, self.log = AESGCM(AESGCM.generate_key(bit_length=256)), {}, []

    def _seal(self, key, secret):
        nonce = os.urandom(12)
        return nonce + self._aead.encrypt(nonce, secret.encode(), key.encode())

    def onboard(self, target: Target, account: str):
        pw = secrets.token_urlsafe(24)
        target.set_password(account, pw)                  # nobody ever learns the onboarding password
        self._items[(target.name, account)] = {"target": target, "blob": self._seal(f"{target.name}/{account}", pw), "out": None}

    def checkout(self, grant, target_name, account, now) -> str:
        if not grant.active(now) or (target_name, account) not in grant.scope:
            raise PamError("no active grant for this account")
        item = self._items[(target_name, account)]
        if item["out"]:
            raise PamError("credential already checked out")
        item["out"] = grant.id
        self.log.append((now, "checkout", grant.user, f"{target_name}/{account}"))
        b = item["blob"]
        return self._aead.decrypt(b[:12], b[12:], f"{target_name}/{account}".encode()).decode()

    def checkin(self, grant, target_name, account, now):
        item = self._items[(target_name, account)]
        if item["out"] != grant.id:
            raise PamError("credential was not checked out under this grant")
        new = secrets.token_urlsafe(24)
        item["target"].set_password(account, new)         # rotate: the checked-out value is now useless
        item["blob"], item["out"] = self._seal(f"{target_name}/{account}", new), None
        self.log.append((now, "checkin+rotate", grant.user, f"{target_name}/{account}"))


@dataclass
class Eligibility:
    user: str
    role: str
    max_hours: int
    approvers: frozenset
    scope: frozenset                                      # (target, account) pairs the role may use
    commands: frozenset                                   # JEA-style allow-list


@dataclass
class Grant:
    id: str
    user: str
    role: str
    scope: frozenset
    commands: frozenset
    start: float
    expires: float
    approver: str | None
    break_glass: bool = False
    revoked: bool = False

    def active(self, now):
        return not self.revoked and self.start <= now < self.expires


class Broker:
    def __init__(self, eligibility: list[Eligibility]):
        self.elig = {(e.user, e.role): e for e in eligibility}
        self.requests, self.grants, self.alerts, self.reviews_due = {}, {}, [], []

    def request(self, user, role, justification, ticket, hours, aal, now) -> str:
        e = self.elig.get((user, role))
        if e is None:
            raise PamError("not eligible for this role")
        if aal < 3:
            raise PamError("activation requires AAL3 (hardware security key)")
        if hours > e.max_hours:
            raise PamError(f"requested {hours} h exceeds the role maximum of {e.max_hours} h")
        if not justification or not ticket:
            raise PamError("justification and change ticket are required")
        rid = uuid.uuid4().hex
        self.requests[rid] = {"user": user, "role": role, "hours": hours, "ticket": ticket, "why": justification, "at": now}
        return rid

    def approve(self, rid, approver, now) -> Grant:
        r = self.requests.pop(rid, None)
        if r is None:
            raise PamError("unknown or already decided request")
        e = self.elig[(r["user"], r["role"])]
        if approver == r["user"]:
            self.requests[rid] = r
            raise PamError("requester cannot approve their own elevation")
        if approver not in e.approvers:
            self.requests[rid] = r
            raise PamError("approver is not authorised for this role")
        g = Grant(uuid.uuid4().hex, r["user"], r["role"], e.scope, e.commands, now, now + r["hours"] * HOUR, approver)
        self.grants[g.id] = g
        return g

    def break_glass(self, user, reason, now) -> Grant:
        """Emergency access without approval: one hour, every account in scope, critical alert, mandatory review."""
        e = next((v for (u, _), v in self.elig.items() if u == user and v.role == "break-glass"), None)
        if e is None:
            raise PamError("not a break-glass custodian")
        g = Grant(uuid.uuid4().hex, user, "break-glass", e.scope, e.commands, now, now + HOUR, None, break_glass=True)
        self.grants[g.id] = g
        self.alerts.append(("critical", f"break-glass used by {user}: {reason}", now))
        self.reviews_due.append((g.id, now + 24 * HOUR))
        return g

    def standing(self, now) -> list:
        return sorted(g.user for g in self.grants.values() if g.active(now))

    def revoke(self, gid):
        self.grants[gid].revoked = True


class Recorder:
    def __init__(self):
        self.key = Ed25519PrivateKey.generate()

    def run(self, grant: Grant, argv: list[str], now: float, width=80, height=24) -> dict:
        if not grant.active(now):
            raise PamError("grant is not active")
        if argv[0] not in grant.commands:
            raise PamError(f"command {argv[0]!r} is not allowed for role {grant.role}")
        master, slave = pty.openpty()
        t0 = time.monotonic()
        proc = subprocess.Popen(argv, stdin=slave, stdout=slave, stderr=slave, close_fds=True)
        os.close(slave)
        events = []
        while True:
            try:
                data = os.read(master, 4096)
            except OSError:
                break
            if not data:
                break
            events.append([round(time.monotonic() - t0, 6), "o", data.decode(errors="replace")])
        proc.wait()
        os.close(master)
        header = {"version": 2, "width": width, "height": height, "timestamp": int(now),
                  "env": {"TERM": "xterm"}, "title": f"{grant.user} as {grant.role} grant {grant.id}"}
        lines = [json.dumps(header)] + [json.dumps(e) for e in events]
        chain, h = [], b"\x00" * 32
        for line in lines:
            h = hashlib.sha256(h + line.encode()).digest()
            chain.append(h.hex())
        return {"cast": "\n".join(lines) + "\n", "final": chain[-1], "signature": self.key.sign(bytes.fromhex(chain[-1])).hex(),
                "exit": proc.returncode}

    def verify(self, rec: dict) -> bool:
        h = b"\x00" * 32
        for line in rec["cast"].splitlines():
            h = hashlib.sha256(h + line.encode()).digest()
        if h.hex() != rec["final"]:
            return False
        try:
            self.key.public_key().verify(bytes.fromhex(rec["signature"]), h)
            return True
        except InvalidSignature:
            return False
