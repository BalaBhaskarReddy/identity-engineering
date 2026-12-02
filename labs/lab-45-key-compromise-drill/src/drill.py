"""Lab 45 — signing-key compromise and IdP recovery drill (Chapters 56 and 60).

An issuer whose signing key is stolen keeps "working" for the attacker until every relying party stops
trusting the key. This lab measures how long that is for four relying-party behaviours, and checks a recovery
plan against its dependency order. Real ES256 signatures (pyca/cryptography via PyJWT); clocks are simulated
seconds so the drill is deterministic. Teaching code: the relying parties model behaviours, not products.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

import jwt
from cryptography.hazmat.primitives.asymmetric import ec


def _jwk(kid: str, key) -> dict:
    d = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(key.public_key()))
    return {**d, "kid": kid, "alg": "ES256", "use": "sig"}


@dataclass
class Issuer:
    iss: str
    keys: dict = field(default_factory=dict)          # kid -> private key (in production: a KMS/HSM handle)
    published: list = field(default_factory=list)     # kids in the JWKS, in order
    active: str | None = None
    families: dict = field(default_factory=dict)      # refresh-token family -> user
    revoked_families: set = field(default_factory=set)
    log: list = field(default_factory=list)

    def new_key(self, kid: str, publish=True):
        self.keys[kid] = ec.generate_private_key(ec.SECP256R1())
        if publish:
            self.published.append(kid)
        return kid

    def jwks(self) -> dict:
        return {"keys": [_jwk(k, self.keys[k]) for k in self.published]}

    def sign(self, claims: dict, kid: str | None = None) -> str:
        kid = kid or self.active
        return jwt.encode({"iss": self.iss, **claims}, self.keys[kid], algorithm="ES256", headers={"kid": kid, "typ": "at+jwt"})

    def scheduled_rotation(self, new_kid: str, t: float):
        """Publish first, sign later: RPs that cache the JWKS learn the key before they see it (Chapter 60)."""
        self.new_key(new_kid)
        self.log.append((t, f"published {new_kid}"))

    def activate(self, kid: str, t: float):
        self.active = kid
        self.log.append((t, f"signing with {kid}"))

    def retire(self, kid: str, t: float):
        self.published.remove(kid)
        self.log.append((t, f"unpublished {kid}"))

    def emergency_rotation(self, compromised: str, new_kid: str, t: float):
        """Compromise: no overlap. New key active and the stolen one unpublished in the same change."""
        self.new_key(new_kid)
        self.activate(new_kid, t)
        self.retire(compromised, t)

    def revoke_families(self, user: str | None = None) -> int:
        hit = {f for f, u in self.families.items() if user is None or u == user}
        self.revoked_families |= hit
        return len(hit)


class RelyingParty:
    """Base: validates ES256 tokens against a key set it obtains through fetch()."""
    name = "rp"

    def __init__(self, issuer: Issuer, audience: str):
        self.issuer, self.audience, self.cache, self.fetched_at = issuer, audience, {}, None

    def fetch(self, t: float):
        self.cache = {k["kid"]: jwt.PyJWK(k).key for k in self.issuer.jwks()["keys"]}
        self.fetched_at = t

    def keys_for(self, kid: str, t: float):
        return self.cache.get(kid)

    def accepts(self, token: str, t: float) -> bool:
        kid = jwt.get_unverified_header(token).get("kid")
        key = self.keys_for(kid, t)
        if key is None:
            return False
        try:
            claims = jwt.decode(token, key, algorithms=["ES256"], audience=self.audience, issuer=self.issuer.iss,
                                options={"verify_exp": False})
        except jwt.PyJWTError:
            return False
        return claims["exp"] >= t


class TtlCacheRP(RelyingParty):
    """Caches the JWKS for a fixed TTL; refetches only on expiry."""
    def __init__(self, issuer, audience, ttl: float):
        super().__init__(issuer, audience)
        self.ttl, self.name = ttl, f"TTL cache {int(ttl / 3600)} h"

    def keys_for(self, kid, t):
        if self.fetched_at is None or t - self.fetched_at >= self.ttl:
            self.fetch(t)
        return self.cache.get(kid)


class KidMissRP(TtlCacheRP):
    """TTL cache plus refetch on an unknown kid (rate-limited). Learns NEW keys quickly; forgets OLD keys only
    at TTL expiry — the asymmetry that matters during a compromise."""
    def __init__(self, issuer, audience, ttl, min_interval=300):
        super().__init__(issuer, audience, ttl)
        self.min_interval, self.name = min_interval, f"TTL {int(ttl / 3600)} h + refetch on unknown kid"

    def keys_for(self, kid, t):
        key = super().keys_for(kid, t)
        if key is None and t - self.fetched_at >= self.min_interval:
            self.fetch(t)
            key = self.cache.get(kid)
        return key


class PushRP(KidMissRP):
    """Also subscribes to an Enterprise One-defined key-revoked event (delivered over the SSF stream; not a CAEP
    event type) and drops the kid on receipt."""
    def __init__(self, issuer, audience, ttl, min_interval=300):
        super().__init__(issuer, audience, ttl, min_interval)
        self.name = "TTL + kid refetch + key-revoked push"

    def on_key_revoked(self, kid: str, t: float):
        self.cache.pop(kid, None)
        self.fetch(t)


class PinnedRP(RelyingParty):
    """SAML-style: certificates configured by an administrator. retains_previous models relying parties that keep
    the previous certificate after an update, so one rotation is not enough (rotate twice)."""
    def __init__(self, issuer, audience, retains_previous=False):
        super().__init__(issuer, audience)
        self.retains_previous, self.pinned, self.name = retains_previous, [], (
            "pinned, keeps previous" if retains_previous else "pinned certificate")

    def pin(self, kid: str):
        self.pinned = ([self.pinned[-1]] if self.retains_previous and self.pinned else []) + [kid]
        self.cache = {k: self.issuer.keys[k].public_key() for k in self.pinned}

    def keys_for(self, kid, t):
        return self.cache.get(kid)


def exposure(rp: RelyingParty, forge, start: float, end: float, step: float = 60) -> float | None:
    """Last simulated second at which a token forged with the stolen key was still accepted (None: never)."""
    last, t = None, start
    while t <= end:
        if rp.accepts(forge(t), t):
            last = t
        t += step
    return last


# ------------------------------------------------------------------ recovery plan
RECOVERY_DEPENDENCIES = {
    # action -> actions that must be complete first. Order from Chapter 56, Table 56.4 (Halyard case).
    "cut_partner_trust": [],
    "revoke_sessions_and_families": ["cut_partner_trust"],
    "isolate_adfs_farm": [],
    "reset_service_accounts": ["isolate_adfs_farm"],
    "reset_krbtgt_first": ["isolate_adfs_farm"],
    "reset_krbtgt_second": ["reset_krbtgt_first"],                 # after replication; >= 10 h in large forests
    "rotate_token_signing_first": ["isolate_adfs_farm", "reset_service_accounts"],
    "rotate_token_signing_second": ["rotate_token_signing_first"],
    "repin_broker": ["rotate_token_signing_second"],
    "reset_affected_credentials": ["reset_krbtgt_second", "rotate_token_signing_second"],
    "restore_partner_trust": ["repin_broker", "reset_affected_credentials", "revoke_sessions_and_families"],
    "heightened_monitoring": ["restore_partner_trust"],
}


def check_plan(plan: list[str], deps: dict = RECOVERY_DEPENDENCIES) -> list[str]:
    """Return violations: steps scheduled before their prerequisites, or missing steps."""
    done, problems = set(), []
    for step in plan:
        missing = [d for d in deps.get(step, []) if d not in done]
        if missing:
            problems.append(f"{step} before {', '.join(missing)}")
        done.add(step)
    problems += [f"missing {s}" for s in deps if s not in done]
    return problems


def recovery_order(deps: dict = RECOVERY_DEPENDENCIES) -> list[str]:
    """A valid order (Kahn's algorithm; ties broken by the dictionary's order, which lists containment first)."""
    indeg = {k: len(v) for k, v in deps.items()}
    order, ready = [], [k for k in deps if indeg[k] == 0]
    while ready:
        n = ready.pop(0)
        order.append(n)
        for k, v in deps.items():
            if n in v:
                indeg[k] -= 1
                if indeg[k] == 0:
                    ready.append(k)
    if len(order) != len(deps):
        raise ValueError("cycle in recovery dependencies")
    return order
