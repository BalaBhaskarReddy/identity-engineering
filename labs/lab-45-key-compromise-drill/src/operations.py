"""Lab 45, part two — identity platform operations (Chapter 60): IdP migration parity and waves, multi-region
failover, and capacity. Teaching models with illustrative numbers from ENTERPRISE_ONE §1.3; not a product.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field


# ------------------------------------------------------------------ 1. migration: claim parity per application
def parity(app: str, old: dict, new: dict, ignore: frozenset = frozenset({"iat", "exp", "jti", "sid", "auth_time"})) -> list[str]:
    """Differences between the identity an application received from the old IdP and from the new one for the
    same user. Every difference is a potential authorization change at cutover (Chapter 60, Section 60.5.3)."""
    diffs = []
    for k in sorted((set(old) | set(new)) - ignore):
        a, b = old.get(k), new.get(k)
        if isinstance(a, list) and isinstance(b, list):
            if sorted(a) != sorted(b):
                diffs.append(f"{app}: {k} {sorted(set(a) - set(b))} lost, {sorted(set(b) - set(a))} gained")
        elif a != b:
            diffs.append(f"{app}: {k} {a!r} -> {b!r}")
    return diffs


@dataclass
class Wave:
    name: str
    users: int
    apps: list
    max_error_rate: float = 0.01          # rollback trigger: failed sign-ins / attempts in the wave


def plan_waves(population: int, apps_by_risk: dict[str, list[str]]) -> list[Wave]:
    """Pilot (IT staff, low-risk apps) -> early adopters -> by business unit -> privileged users last."""
    return [Wave("pilot", min(50, population), apps_by_risk["low"]),
            Wave("early", int(population * 0.1), apps_by_risk["low"] + apps_by_risk["medium"]),
            Wave("general", int(population * 0.85) - min(50, population), apps_by_risk["low"] + apps_by_risk["medium"] + apps_by_risk["high"]),
            Wave("privileged", population - int(population * 0.95), apps_by_risk["low"] + apps_by_risk["medium"] + apps_by_risk["high"],
                 max_error_rate=0.0)]


def wave_decision(wave: Wave, attempts: int, failures: int, parity_open: int) -> str:
    if parity_open:
        return "hold: unresolved claim differences"
    rate = failures / attempts if attempts else 0.0
    return "rollback" if rate > wave.max_error_rate else "proceed"


# ------------------------------------------------------------------ 2. multi-region failover
@dataclass
class Region:
    name: str
    up: bool = True
    signing_keys: set = field(default_factory=set)       # kids whose private keys are usable here
    sessions: set = field(default_factory=set)           # session IDs present in this region's store


@dataclass
class IdPDeployment:
    """Customer IdP (C-03) in two Regions. JWKS published from both lists the union of keys."""
    regions: dict
    jwks: set
    session_replication: str = "async"   # "async" | "none" | "sync"

    def failover(self, failed: str, healthy: str) -> dict:
        self.regions[failed].up = False
        r = self.regions[healthy]
        can_sign = bool(r.signing_keys & self.jwks)
        lost = self.regions[failed].sessions - r.sessions
        return {"can_issue_tokens": can_sign, "sessions_lost": len(lost),
                "note": "re-authentication required for lost sessions" if lost else "sessions continue"}


def replicate(src: Region, dst: Region, mode: str, inflight: set):
    """async: everything except in-flight writes; sync: everything; none: nothing."""
    if mode == "sync":
        dst.sessions |= src.sessions
    elif mode == "async":
        dst.sessions |= (src.sessions - inflight)


# ------------------------------------------------------------------ 3. capacity
def peak_rps(daily: int, peak_share_of_day_in_hour: float) -> float:
    return daily * peak_share_of_day_in_hour / 3600


def storm_rps(users: int, window_s: int) -> float:
    """Everyone re-authenticates within window_s (mass revocation, IdP failover without sessions)."""
    return users / window_s


def instances_needed(rps: float, per_instance_rps: float, headroom: float = 0.5, n_plus: int = 1) -> int:
    return math.ceil(rps / (per_instance_rps * (1 - headroom))) + n_plus
