"""Lab 08 — Federation broker: two upstream IdPs, home realm discovery, safe account linking, claim mapping (Chapter 17).

Teaching code: an in-process identity broker in the role of Enterprise One's C-06. Upstream assertions are JWTs (standing
in for validated OIDC ID tokens or SAML assertions translated by the broker's protocol adapters); downstream tokens are
the broker's own JWTs. Signing and verification use PyJWT/cryptography. Names, domains and groups are illustrative.
"""
import secrets
from dataclasses import dataclass, field

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

ASSURANCE = ["aal1", "aal2", "aal3"]


class FederationError(Exception):
    pass


@dataclass
class Upstream:
    alias: str
    issuer: str
    public_key: object
    domains: set                          # verified e-mail domains this IdP is authoritative for
    max_acr: str = "aal2"                 # trust-framework cap: the broker never asserts more than this
    role_map: dict = field(default_factory=dict)          # upstream group -> internal role (allowlist)
    released_claims: set = field(default_factory=lambda: {"given_name", "family_name", "email"})
    enabled: bool = True


class Broker:
    TTL = 300

    def __init__(self, issuer: str):
        self.issuer, self.key = issuer, ec.generate_private_key(ec.SECP256R1())
        self.upstreams, self.links, self.users, self.sessions = {}, {}, {}, {}

    def add_upstream(self, up: Upstream):
        for other in self.upstreams.values():
            if other.domains & up.domains:
                raise FederationError(f"domain overlap with {other.alias}: one authoritative IdP per domain")
        self.upstreams[up.alias] = up

    # -- home realm discovery ------------------------------------------------------------------------------
    def discover(self, login_hint: str) -> str:
        domain = login_hint.rsplit("@", 1)[-1].lower()
        for up in self.upstreams.values():
            if domain in up.domains and up.enabled:
                return up.alias
        return "local"                    # not a partner domain: Enterprise One's own IdP or an IdP chooser

    # -- accepting an upstream assertion -------------------------------------------------------------------
    def accept(self, alias: str, assertion: str, now: float) -> str:
        up = self.upstreams.get(alias)
        if up is None or not up.enabled:
            raise FederationError("upstream IdP unknown or disabled")
        try:
            c = jwt.decode(assertion, up.public_key, algorithms=["ES256"], audience=self.issuer, issuer=up.issuer,
                           options={"verify_exp": False, "require": ["iss", "sub", "aud", "exp"]})
        except jwt.PyJWTError as exc:
            raise FederationError(f"assertion invalid for {alias}: {exc}") from exc
        if c["exp"] < now:
            raise FederationError("assertion expired")
        email = c.get("email", "")
        if email and email.rsplit("@", 1)[-1].lower() not in up.domains:
            raise FederationError(f"{alias} is not authoritative for {email.rsplit('@', 1)[-1]}")
        link = (alias, c["sub"])                                    # federated identity: (IdP, upstream subject)
        user_id = self.links.get(link)
        if user_id is None:                                          # just-in-time provisioning, never e-mail matching
            user_id = "u-" + secrets.token_hex(6)
            self.links[link] = user_id
            self.users[user_id] = {"idp": alias}
        profile = {k: v for k, v in c.items() if k in up.released_claims}   # attribute release by agreement
        roles = sorted({up.role_map[g] for g in c.get("groups", []) if g in up.role_map})
        acr = c.get("acr", "aal1") if c.get("acr") in ASSURANCE else "aal1"
        acr = min(acr, up.max_acr, key=ASSURANCE.index)              # cap at the partner's trust level
        self.users[user_id].update(profile=profile, roles=roles)
        session = secrets.token_urlsafe(12)
        self.sessions[session] = {"user": user_id, "idp": alias, "acr": acr}
        return session

    def downstream_token(self, session: str, client_id: str, now: float) -> str:
        s = self.sessions.get(session)
        if s is None:
            raise FederationError("no session")
        u = self.users[s["user"]]
        claims = {"iss": self.issuer, "sub": s["user"], "aud": client_id, "iat": int(now), "exp": int(now) + self.TTL,
                  "idp": s["idp"], "acr": s["acr"], "roles": u["roles"], **u["profile"]}
        return jwt.encode(claims, self.key, algorithm="ES256", headers={"typ": "JWT"})

    # -- lifecycle -----------------------------------------------------------------------------------------
    def disable(self, alias: str) -> int:
        """Federation off-boarding or incident: refuse new assertions and end every session from that IdP."""
        self.upstreams[alias].enabled = False
        ended = [k for k, v in self.sessions.items() if v["idp"] == alias]
        for k in ended:
            del self.sessions[k]
        return len(ended)

    def rotate_upstream_key(self, alias: str, new_public_key):
        self.upstreams[alias].public_key = new_public_key            # in production: from refreshed, verified metadata


class UpstreamIdP:
    """A partner IdP (test double) that signs assertions for the broker."""

    def __init__(self, issuer: str):
        self.issuer, self.key = issuer, ec.generate_private_key(ec.SECP256R1())

    def assertion(self, sub: str, audience: str, now: float, **claims) -> str:
        return jwt.encode({"iss": self.issuer, "sub": sub, "aud": audience, "iat": int(now), "exp": int(now) + 120, **claims},
                          self.key, algorithm="ES256")
