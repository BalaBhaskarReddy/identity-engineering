"""Enterprise One identity inventory checks (Chapter 3, Listing 3.1).

TEACHING CODE, version 0.3.1. A small, in-memory model of an identity inventory record and a
set of hygiene checks. Each check applies only to the identity types for which it is
meaningful, and names the risk it addresses: an OWASP Non-Human Identities Top 10 (2025) entry
where one applies, otherwise the Enterprise One principle (AP-xx) or chapter that sets the rule.

It is NOT a production component. A real inventory is assembled from authoritative sources
(HR, IGA, cloud IAM, the service catalogue, SPIRE, the application and agent registries) and
evaluated by the governance and detection pipelines of Chapters 41-42 and 53. Thresholds are
illustrative Enterprise One policy values, not values taken from a standard.

Standard library only (Python 3.11+). All identifiers are illustrative.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from enum import Enum


class IdentityType(Enum):
    """The twelve identity types of Chapter 3 (Figure 3.1), defined by what the identity is."""
    WORKFORCE = "workforce"
    CONSUMER = "consumer"
    PARTNER = "partner"
    PRIVILEGED = "privileged"            # a dedicated administrative account of a workforce person
    APPLICATION = "application"          # an OAuth client or SAML service provider registration
    SERVICE = "service"                  # an account record created for software in an identity store
    MACHINE = "machine"                  # a host: server or operating-system instance, physical or virtual
    DEVICE = "device"                    # a physical endpoint or IoT device
    WORKLOAD = "workload"                # an identifier for running software from a workload identity platform
    API = "api"                          # a protected resource identifier (token audience)
    AGENT = "agent"                      # an AI agent
    DECENTRALIZED = "decentralized"      # a holder-held credential presented by a person, organization or thing


HUMAN = {IdentityType.WORKFORCE, IdentityType.CONSUMER, IdentityType.PARTNER, IdentityType.PRIVILEGED}
# Types that authenticate as software or hardware and hold their own credentials. API identities
# (an audience, not a caller) and decentralized credentials (held by their subject) are excluded.
NON_HUMAN_CALLERS = {IdentityType.APPLICATION, IdentityType.SERVICE, IdentityType.MACHINE,
                     IdentityType.DEVICE, IdentityType.WORKLOAD, IdentityType.AGENT}
# Types that must have an owner of record.
OWNED = NON_HUMAN_CALLERS | {IdentityType.API}

# Credential kinds that are stored, replayable secrets, as opposed to keys bound to hardware or
# credentials issued by a platform for minutes or hours.
STATIC_SECRETS = {"password", "api_key", "client_secret", "keytab", "access_key", "ssh_key", "personal_access_token",
                  "refresh_token"}
# Credentials that stay usable after the account record is disabled, until they are revoked or expire.
# (Passwords and passkeys are checked against the account at every sign-in, so disabling the record stops them.)
OUTLIVE_ACCOUNT = {"x509_cert", "tpm_device_cert", "x509_svid", "client_secret", "api_key", "access_key", "ssh_key",
                   "keytab", "refresh_token", "user_refresh_token", "personal_access_token", "verifiable_credential"}
STATUSES = {"active", "suspended", "disabled"}
BINDINGS = {"bearer", "key", "hardware_key"}
# Credential maturity (Section 3.3.4): what kind of credential it is, and how it is bound.
KIND_CATEGORY = {**{k: "static secret" for k in STATIC_SECRETS},
                 "managed_password": "platform-managed secret",
                 "x509_cert": "long-lived key pair", "private_key_jwt": "long-lived key pair", "tpm_device_cert": "long-lived key pair",
                 "x509_svid": "short-lived platform-issued", "jwt_svid": "short-lived platform-issued",
                 "sts_session": "short-lived platform-issued", "k8s_projected_token": "short-lived platform-issued",
                 "oidc_federation": "short-lived platform-issued", "delegated_token": "short-lived platform-issued"}


@dataclass(frozen=True)
class Credential:
    kind: str                            # e.g. "passkey", "client_secret", "x509_svid", "access_key"
    issued: date
    expires: date | None = None          # None means it never expires
    subject: str | None = None           # whose identity it represents; None means the record's own
    actor: str | None = None             # for a delegated token: the identity allowed to act for the subject
    binding: str | None = None           # "bearer" | "key" (proof of possession) | "hardware_key" (non-exportable);
                                         # None means the default for the kind

    def __post_init__(self) -> None:
        category = KIND_CATEGORY.get(self.kind, "unclassified")
        default = "key" if category == "long-lived key pair" or self.kind == "x509_svid" else "bearer"
        b = self.binding or default
        if b not in BINDINGS:
            raise ValueError(f"unknown binding {b!r}")
        if category in ("static secret", "platform-managed secret") and b != "bearer":
            raise ValueError(f"a {category} cannot be key-bound")
        if category == "long-lived key pair" and b == "bearer":
            raise ValueError("a key pair is never a bearer credential")
        object.__setattr__(self, "binding", b)


def credential_maturity(c: Credential) -> tuple[str, str]:
    """Return (category, binding): the two parts of credential maturity recorded in the inventory."""
    return KIND_CATEGORY.get(c.kind, "unclassified"), c.binding


@dataclass
class IdentityRecord:
    identity_id: str
    type: IdentityType
    status: str = "active"               # "active" | "suspended" | "disabled"
    created: date | None = None
    owner: str | None = None             # accountable person (subject id) for a non-human identity
    owner_active: bool = True            # is the owner still employed / responsible?
    source_active: bool = True           # does the authoritative source still list it?
    privileged: bool = False
    credentials: list[Credential] = field(default_factory=list)
    last_used: date | None = None
    used_by: set[str] = field(default_factory=set)        # distinct workloads (not replicas) or people using it
    environments: set[str] = field(default_factory=set)   # e.g. {"prod"}, {"nonprod", "test"}
    interactive_logins: int = 0          # interactive (human) sign-ins recorded in the review window
    platform_federation_available: bool = False           # can the platform issue short-lived credentials instead?


@dataclass(frozen=True)
class Finding:
    rule: str
    identity_id: str
    severity: str                        # "high" | "medium" | "low"
    risk: str                            # the OWASP NHI entry or Enterprise One rule addressed
    message: str


# Illustrative Enterprise One policy thresholds (not values from a standard).
MAX_STATIC_SECRET_LIFETIME = timedelta(days=90)
NEW_IDENTITY_GRACE = timedelta(days=30)
DORMANT_AFTER = {                        # consumer inactivity is a CIAM policy, not an IGA finding
    IdentityType.WORKFORCE: timedelta(days=90), IdentityType.PARTNER: timedelta(days=90),
    IdentityType.PRIVILEGED: timedelta(days=30), IdentityType.APPLICATION: timedelta(days=90),
    IdentityType.SERVICE: timedelta(days=90), IdentityType.MACHINE: timedelta(days=30),
    IdentityType.DEVICE: timedelta(days=60), IdentityType.WORKLOAD: timedelta(days=30),
    IdentityType.AGENT: timedelta(days=30),
}


PROD_PREFIXES = {"prod", "production", "prd"}       # "prod", "prod-eu", "production-eu", "prd-eu"
PROD_EXACT = {"dr", "live"}                         # disaster recovery is a production tier; "dr-test" is not


def env_class(name: str) -> str:
    """Normalize an environment name to 'prod' or 'nonprod' (illustrative Enterprise One naming)."""
    n = name.strip().lower().replace("_", "-")
    return "prod" if n in PROD_EXACT or n.split("-")[0] in PROD_PREFIXES else "nonprod"


def _live(c: Credential, today: date) -> bool:
    return c.expires is None or c.expires >= today


def check(record: IdentityRecord, today: date) -> list[Finding]:
    """Return the hygiene findings for one inventory record."""
    f: list[Finding] = []
    rid, t = record.identity_id, record.type

    def add(rule: str, severity: str, risk: str, message: str) -> None:
        f.append(Finding(rule, rid, severity, risk, message))

    status = record.status.strip().lower()
    if status not in STATUSES:
        add("INV-00", "high", "Inventory data quality", f"unknown status {record.status!r}; record cannot be assessed")
        return f
    future = [c for c in record.credentials if c.issued > today]
    if future:
        add("INV-00", "medium", "Inventory data quality", f"{len(future)} credential(s) dated in the future; excluded from checks")
    creds = [c for c in record.credentials if c.issued <= today]
    if status != "active":
        # INV-13 Disabling a record does not revoke credentials that work without it (Table 3.4: "left valid").
        live = [c.kind for c in creds if _live(c, today) and c.kind in OUTLIVE_ACCOUNT]
        if live:
            risk = ("NHI1:2025 Improper Offboarding" if t in NON_HUMAN_CALLERS
                    else "Issuer revocation and status (Chapter 50)" if t is IdentityType.DECENTRALIZED
                    else "Leaver process (Chapter 41)")
            add("INV-13", "high", risk, f"{status} identity still holds credentials that work without it: {', '.join(sorted(live))}")
        return f

    live_creds = [c for c in creds if _live(c, today)]
    nhi = t in NON_HUMAN_CALLERS

    # INV-01 Every non-human identity, and every API, needs an accountable owner.
    if t in OWNED and not record.owner:
        add("INV-01", "high", "NHI1:2025 Improper Offboarding" if nhi else "API catalogue ownership (Chapter 45)",
            "no accountable owner, so nobody will retire it")

    # INV-02 Orphans: the source no longer lists it, or its owner has left.
    if not record.source_active:
        add("INV-02", "high", "NHI1:2025 Improper Offboarding" if nhi else "Leaver process (Chapter 41)",
            "authoritative source no longer lists this identity but it is still active")
    elif t in OWNED and record.owner and not record.owner_active:
        add("INV-02", "high", "NHI1:2025 Improper Offboarding" if nhi else "API catalogue ownership (Chapter 45)",
            "owner has left; reassign ownership or retire the identity")

    # INV-03 Long-lived static secrets: judged by lifetime, not by age.
    for c in live_creds:
        if nhi and c.kind in STATIC_SECRETS and (c.expires is None or c.expires - c.issued > MAX_STATIC_SECRET_LIFETIME):
            add("INV-03", "high", "NHI7:2025 Long-Lived Secrets",
                f"static {c.kind} " + ("never expires" if c.expires is None else f"is valid for {(c.expires - c.issued).days} days"))

    # INV-04 Platform-issued credentials should replace stored secrets where available (AP-04).
    if nhi and record.platform_federation_available and any(credential_maturity(c)[0] == "static secret" for c in live_creds):
        add("INV-04", "medium", "AP-04 No long-lived credentials for workloads",
            "a platform-issued short-lived credential is available but a stored secret is in use")

    # INV-05 Dormant identities, with a per-type threshold and a grace period for new ones.
    limit = DORMANT_AFTER.get(t)
    new = record.created is not None and today - record.created < NEW_IDENTITY_GRACE
    if limit and not new and (record.last_used is None or today - record.last_used > limit):
        add("INV-05", "medium", "NHI1:2025 Improper Offboarding" if nhi else "Dormant account review (Chapter 42)",
            "not used in the review period" if record.last_used else "never used")

    # INV-06 One identity, one workload.
    if nhi and len(record.used_by) > 1:
        add("INV-06", "medium", "NHI9:2025 NHI Reuse", f"presented by {len(record.used_by)} different workloads")

    # INV-07 Environment isolation.
    if nhi and {env_class(e) for e in record.environments} == {"prod", "nonprod"}:
        add("INV-07", "high", "NHI8:2025 Environment Isolation", "the same identity is used in production and non-production")

    # INV-08 Humans must not sign in as non-human identities. (Signing in *at* a laptop or server is a
    # human sign-in to the person's own account, not use of the device or host identity.)
    if t in NON_HUMAN_CALLERS - {IdentityType.MACHINE, IdentityType.DEVICE} and record.interactive_logins > 0:
        add("INV-08", "high", "NHI10:2025 Human Use of NHI",
            f"{record.interactive_logins} interactive sign-ins to a non-human identity")

    # INV-09 Privilege belongs on a dedicated administrative identity (Chapter 43).
    if t in (IdentityType.WORKFORCE, IdentityType.PARTNER, IdentityType.CONSUMER) and record.privileged:
        add("INV-09", "high", "Separate privileged identities (Chapter 43)",
            "administrative privilege is attached to an everyday account")

    # INV-10 Agents act with their own identity plus delegation, never with a user's credentials (AP-11).
    # A delegated token names the agent as actor and is allowed; a credential of another identity is not.
    if t is IdentityType.AGENT and any(c.subject not in (None, rid) and not (c.kind == "delegated_token" and c.actor == rid)
                                      for c in live_creds):
        add("INV-10", "high", "AP-11 Agents are principals, never proxies of unlimited user power",
            "agent holds another identity's credential instead of a delegated token naming the agent as actor")

    # INV-11 Privileged non-human identities must not rest on static secrets. (Whether the privilege itself is
    # excessive, NHI5:2025 Overprivileged NHI, needs entitlement analysis that this checker does not do.)
    if nhi and record.privileged and any(credential_maturity(c)[0] == "static secret" for c in live_creds):
        add("INV-11", "high", "Privileged credentials (Chapter 43)",
            "privileged non-human identity authenticates with a stored secret")

    # INV-12 Human accounts belong to one person.
    if t in HUMAN and len(record.used_by) > 1:
        add("INV-12", "high", "Shared human accounts (Chapter 43)",
            f"used by {len(record.used_by)} people; individual accountability is lost")

    return f


def check_all(records: list[IdentityRecord], today: date) -> list[Finding]:
    order = {"high": 0, "medium": 1, "low": 2}
    out = [x for r in records for x in check(r, today)]
    return sorted(out, key=lambda x: (order[x.severity], x.rule, x.identity_id))
