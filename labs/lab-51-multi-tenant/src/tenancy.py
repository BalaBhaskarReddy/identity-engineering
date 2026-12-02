"""Lab 51 - tenant resolution, per-tenant issuer validation, tenant lifecycle and data isolation for Enterprise One's
partner portal (Chapter 48).

TEACHING CODE (Python 3.13, PyJWT 2.15, cryptography 50). The federation broker C-06 accepts partner IdPs; the portal
must decide which tenant a user belongs to *from verified data only*. Authorization inside a tenant is the OpenFGA
model in model/tenants.fga (run by the real fga CLI). All tenants, domains and keys are illustrative and generated
per run.
"""
from __future__ import annotations

import secrets
from dataclasses import dataclass, field

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

STATES = ("onboarding", "active", "suspended", "terminated")


class TenancyError(Exception):
    pass


@dataclass
class Tenant:
    tenant_id: str
    issuer: str                         # the partner IdP's issuer, configured at onboarding
    verified_domains: set
    public_key: object
    state: str = "onboarding"
    mfa_asserted_required: bool = True  # the partner IdP must assert MFA (amr) for portal sign-in


@dataclass
class Registry:
    portal_audience: str
    tenants: dict = field(default_factory=dict)          # tenant_id -> Tenant
    by_issuer: dict = field(default_factory=dict)        # issuer -> tenant_id
    accounts: dict = field(default_factory=dict)         # (issuer, sub) -> local account

    # -- onboarding and lifecycle -------------------------------------------------------------------------------
    def onboard(self, tenant_id: str, issuer: str, domains: set, public_key, dns_proof: dict) -> Tenant:
        """Domains are claimed only with proof (a DNS TXT record with a per-tenant token); issuers are unique."""
        if issuer in self.by_issuer:
            raise TenancyError("issuer already bound to another tenant")
        for d in domains:
            if any(d in t.verified_domains for t in self.tenants.values()):
                raise TenancyError(f"domain {d} already verified by another tenant")
            if dns_proof.get(d) != f"e1-verify={tenant_id}":
                raise TenancyError(f"domain {d} not verified")
        t = Tenant(tenant_id, issuer, set(domains), public_key)
        self.tenants[tenant_id], self.by_issuer[issuer] = t, tenant_id
        return t

    def transition(self, tenant_id: str, new_state: str):
        allowed = {"onboarding": {"active", "terminated"}, "active": {"suspended", "terminated"},
                   "suspended": {"active", "terminated"}, "terminated": set()}
        t = self.tenants[tenant_id]
        if new_state not in allowed[t.state]:
            raise TenancyError(f"cannot go from {t.state} to {new_state}")
        t.state = new_state

    # -- home-realm discovery -------------------------------------------------------------------------------------
    def discover(self, email: str) -> str:
        """Routes a sign-in to a tenant's IdP. A hint only: the token decides, not the typed address."""
        domain = email.rsplit("@", 1)[-1].lower()
        for t in self.tenants.values():
            if domain in t.verified_domains and t.state == "active":
                return t.tenant_id
        raise TenancyError("no active tenant has verified this domain")

    # -- sign-in: the broker-issued token for the portal ----------------------------------------------------------
    def authenticate(self, token: str, now: float) -> dict:
        """Tenant comes from the verified issuer; the stable key is (iss, sub); never email."""
        unverified = jwt.decode(token, options={"verify_signature": False})
        tenant_id = self.by_issuer.get(unverified.get("iss"))
        if tenant_id is None:
            raise TenancyError("issuer is not a configured tenant IdP")         # the any-tenant mistake
        t = self.tenants[tenant_id]
        try:
            claims = jwt.decode(token, t.public_key, algorithms=["ES256"], audience=self.portal_audience, issuer=t.issuer,
                                options={"require": ["sub", "exp", "iat"], "verify_exp": False, "verify_iat": False})
        except jwt.PyJWTError as exc:
            raise TenancyError(f"token invalid: {exc}") from exc
        if claims["exp"] <= now:
            raise TenancyError("token expired")
        if t.state != "active":
            raise TenancyError(f"tenant is {t.state}")
        if "tenant" in claims and claims["tenant"] != tenant_id:
            raise TenancyError("tenant claim does not match the issuer's tenant")
        if t.mfa_asserted_required and "mfa" not in claims.get("amr", []):
            raise TenancyError("partner IdP did not assert MFA")
        key = (t.issuer, claims["sub"])
        account = self.accounts.setdefault(key, {"tenant": tenant_id, "user": f"{claims['sub']}@{tenant_id}",
                                                 "email": claims.get("email")})
        return {"tenant": tenant_id, "user": account["user"]}


class TenantScopedStore:
    """Data isolation in the application: every query carries the tenant from the authenticated context."""

    def __init__(self):
        self.rows = []

    def insert(self, tenant: str, row: dict):
        self.rows.append({**row, "tenant": tenant})

    def query(self, ctx: dict | None, **filters) -> list:
        if not ctx or "tenant" not in ctx:
            raise TenancyError("query without tenant context refused")
        if "tenant" in filters and filters["tenant"] != ctx["tenant"]:
            raise TenancyError("cross-tenant filter refused")
        return [r for r in self.rows if r["tenant"] == ctx["tenant"] and all(r.get(k) == v for k, v in filters.items())]


class PartnerIdP:
    """Stand-in for a partner's IdP as seen through the broker C-06 (illustrative)."""

    def __init__(self, issuer: str):
        self.issuer, self.key = issuer, ec.generate_private_key(ec.SECP256R1())

    def token(self, sub: str, audience: str, now: float, **extra) -> str:
        claims = {"iss": self.issuer, "sub": sub, "aud": audience, "iat": int(now), "exp": int(now) + 300,
                  "jti": secrets.token_hex(8), "amr": ["pwd", "mfa"], **extra}
        return jwt.encode(claims, self.key, algorithm="ES256")
