"""Generate the SYNTHETIC raw identity logs for the Halyard incident thread (Chapters 53-56) and a benign day.

Everything here is synthetic: user names are fictitious, IP addresses come from the documentation ranges
(RFC 5737), autonomous system numbers from the private-use range (RFC 6996), and no record was copied from a
real tenant. Record shapes are *modelled on* the vendor formats named in Chapter 55 (AD FS audit events,
Windows event 4769, Keycloak events); they are not exports of those products. Every record carries
"_synthetic": true.

Usage: python3 fixtures/generate.py            -> fixtures/halyard/*.jsonl and fixtures/benign/*.jsonl
The output is deterministic (seeded) so tests and chapter figures agree.
"""
import json
import random
from pathlib import Path

T0 = 1794013200                 # 2026-11-07T01:00:00Z (illustrative incident day)
DAY = 86400
RP_BROKER = "https://broker.enterprise-one.example/realms/partners"
HALDEN = [f"user{n:03d}@halden.example" for n in range(1, 141)]
EMPLOYEES = [f"emp{n:03d}@enterprise-one.example" for n in range(1, 61)]
CORP_IPS = [f"192.0.2.{n}" for n in range(10, 40)]
ATTACK_IPS = [f"198.51.100.{n}" for n in range(2, 250)] + [f"203.0.113.{n}" for n in range(2, 60)]
SPNS = ["svc-adfs", "svc-sql01", "svc-backup", "svc-reporting", "svc-web02", "svc-crm"]


def rec(**kw):
    kw["_synthetic"] = True
    return kw


def benign(rng, start, hours=20, attack_day=False):
    """Ordinary traffic: Halden users through AD FS and the broker, employees through the MCP gateway,
    AES Kerberos tickets, CI federation into AWS, a travelling user and a sanctioned roasting test."""
    out = {k: [] for k in ("adfs", "mfa", "dc", "broker", "mcp", "cloudtrail")}
    users = HALDEN[:80]
    for u in users:
        for _ in range(rng.randint(1, 3)):
            t = start + rng.randint(3600, hours * 3600)
            ip = rng.choice(CORP_IPS)
            if rng.random() < 0.08:                                   # a typo before success
                out["adfs"].append(rec(EventID=1203, TimeCreated=t - 30, UserId=f"HALDEN\\{u.split('@')[0]}",
                                       IpAddress=ip, RelyingParty=RP_BROKER, ErrorCode="BadPassword"))
            out["adfs"].append(rec(EventID=1202, TimeCreated=t, UserId=f"HALDEN\\{u.split('@')[0]}", IpAddress=ip,
                                   RelyingParty=RP_BROKER))
            out["mfa"].append(rec(ts=t + 5, user=u, event="push_sent", ip=ip))
            out["mfa"].append(rec(ts=t + 12, user=u, event="push_approved", ip=ip))
            out["adfs"].append(rec(EventID=1200, TimeCreated=t + 14, UserId=f"HALDEN\\{u.split('@')[0]}", IpAddress=ip,
                                   RelyingParty=RP_BROKER))
            out["broker"].append(rec(type="IDENTITY_PROVIDER_LOGIN", time=(t + 16) * 1000, realmId="partners",
                                     clientId="partner-portal", userId=u, ipAddress=ip,
                                     details={"identity_provider": "halden", "identity_provider_identity": u,
                                              "asn": 64600}))
            if rng.random() < 0.5:
                out["broker"].append(rec(type="REFRESH_TOKEN", time=(t + 1800) * 1000, realmId="partners",
                                         clientId="partner-portal", userId=u, ipAddress=ip,
                                         details={"token_family": f"fam-{u.split('@')[0]}-{t % 997}"}))
    # A Halden user travelling: two countries within an hour (the impossible-travel rule's false positive)
    t = start + 5 * 3600
    for ip, asn in (("192.0.2.200", 64601), ("203.0.113.250", 65010)):
        out["broker"].append(rec(type="IDENTITY_PROVIDER_LOGIN", time=t * 1000, realmId="partners", clientId="partner-portal",
                                 userId="user077@halden.example", ipAddress=ip,
                                 details={"identity_provider": "halden", "identity_provider_identity": "user077@halden.example", "asn": asn}))
        out["adfs"].append(rec(EventID=1202, TimeCreated=t - 20, UserId="HALDEN\\user077", IpAddress=ip, RelyingParty=RP_BROKER))
        out["adfs"].append(rec(EventID=1200, TimeCreated=t - 2, UserId="HALDEN\\user077", IpAddress=ip, RelyingParty=RP_BROKER))
        t += 2400
    # Kerberos: AES tickets all day; one sanctioned roasting test from the red-team account (exception list)
    for _ in range(400):
        t = start + rng.randint(0, hours * 3600)
        out["dc"].append(rec(EventID=4769, TimeCreated=t, TargetUserName=f"{rng.choice(users).split('@')[0]}@HALDEN.EXAMPLE",
                             ServiceName=rng.choice(SPNS), TicketEncryptionType="0x12", IpAddress=rng.choice(CORP_IPS)))
    for i, spn in enumerate(SPNS):
        out["dc"].append(rec(EventID=4769, TimeCreated=start + 7200 + i * 20, TargetUserName="redteam01@HALDEN.EXAMPLE",
                             ServiceName=spn, TicketEncryptionType="0x17", IpAddress="192.0.2.250"))
    # Employees' agents calling tools through C-34 (permits, and one ordinary deny)
    for _ in range(120):
        t = start + rng.randint(0, hours * 3600)
        out["mcp"].append(rec(ts=t, agent="spiffe://prod.enterprise-one.example/agent/support-assistant",
                              sub=f"emp:{rng.choice(EMPLOYEES).split('@')[0]}", tool=rng.choice(["read_ticket", "read_settlement", "draft_reply"]),
                              decision="permit", reason="policy", risk="low"))
    out["mcp"].append(rec(ts=start + 9000, agent="spiffe://prod.enterprise-one.example/agent/support-assistant",
                          sub="emp:emp007", tool="read_settlement", decision="deny", reason="not_owner", risk="low"))
    # A legitimate high-risk action with a fresh human approval (permit)
    out["mcp"].append(rec(ts=start + 9600, agent="spiffe://prod.enterprise-one.example/agent/support-assistant",
                          sub="emp:emp012", tool="update_payout_account", decision="permit", reason="approved",
                          risk="high", approval="appr-5531"))
    for _ in range(60):
        t = start + rng.randint(0, hours * 3600)
        out["cloudtrail"].append(rec(eventTime=t, eventSource="sts.amazonaws.com", eventName="AssumeRoleWithWebIdentity",
                                     sourceIPAddress="192.0.2.77", recipientAccountId="111111111111",
                                     userIdentity={"type": "WebIdentityUser", "identityProvider": "token.actions.ci.enterprise-one.example",
                                                   "userName": "repo:enterprise-one/payments-api:ref:refs/heads/main"},
                                     errorCode=None))
    return out


def halyard(rng):
    """The attack: spray -> MFA fatigue -> factor registration -> Kerberoasting -> AD FS key theft (off-log) ->
    forged SAML for r.lund (no AD FS issuance) -> refresh-token replay -> agent misuse attempt."""
    out = {k: [] for k in ("adfs", "mfa", "dc", "broker", "mcp", "cloudtrail")}
    t = T0
    # 1. Low-and-slow spray: 140 accounts, two passwords each, rotating residential-proxy addresses
    for rnd in range(2):
        for i, u in enumerate(HALDEN):
            ts = t + rnd * 1500 + i * 10
            sam = u.split("@")[0]
            if sam == "user042" and rnd == 1:                      # h.berg's account: the second password works
                continue
            out["adfs"].append(rec(EventID=1203, TimeCreated=ts, UserId=f"HALDEN\\{sam}", IpAddress=rng.choice(ATTACK_IPS),
                                   RelyingParty=RP_BROKER, ErrorCode="BadPassword"))
    hit = T0 + 2820                                                # 01:47
    out["adfs"].append(rec(EventID=1202, TimeCreated=hit, UserId="HALDEN\\user042", IpAddress="203.0.113.77", RelyingParty=RP_BROKER))
    # 2. Push fatigue: six denials then an approval (02:10-02:18)
    p = T0 + 4200
    for k in range(7):
        out["mfa"].append(rec(ts=p + k * 70, user="user042@halden.example", event="push_sent", ip="203.0.113.77"))
        out["mfa"].append(rec(ts=p + k * 70 + 20, user="user042@halden.example",
                              event="push_denied" if k < 6 else "push_approved", ip="203.0.113.77"))
    # 3. Persistence: attacker's own authenticator registered (02:25)
    out["mfa"].append(rec(ts=T0 + 5100, user="user042@halden.example", event="factor_registered", device="unknown-android",
                          ip="203.0.113.77"))
    out["adfs"].append(rec(EventID=1200, TimeCreated=T0 + 4700, UserId="HALDEN\\user042", IpAddress="203.0.113.77", RelyingParty=RP_BROKER))
    out["broker"].append(rec(type="IDENTITY_PROVIDER_LOGIN", time=(T0 + 4710) * 1000, realmId="partners", clientId="partner-portal",
                             userId="user042@halden.example", ipAddress="203.0.113.77",
                             details={"identity_provider": "halden", "identity_provider_identity": "user042@halden.example", "asn": 65010}))
    # 4. Kerberoasting from the attacker's VDI session (02:40): RC4 tickets for every SPN within two minutes
    for i, spn in enumerate(SPNS):
        out["dc"].append(rec(EventID=4769, TimeCreated=T0 + 6000 + i * 15, TargetUserName="user042@HALDEN.EXAMPLE",
                             ServiceName=spn, TicketEncryptionType="0x17", IpAddress="192.0.2.180"))
    # 5. Token theft: the portal refresh token copied from the VDI profile is replayed after rotation (03:04)
    out["broker"].append(rec(type="REFRESH_TOKEN", time=(T0 + 7200) * 1000, realmId="partners", clientId="partner-portal",
                             userId="user042@halden.example", ipAddress="192.0.2.180", details={"token_family": "fam-u042-a"}))
    out["broker"].append(rec(type="REFRESH_TOKEN_ERROR", time=(T0 + 7440) * 1000, realmId="partners", clientId="partner-portal",
                             userId="user042@halden.example", ipAddress="203.0.113.9",
                             error="invalid_token", details={"token_family": "fam-u042-a", "reason": "rotated_token_reused",
                                                             "family_revoked": True}))
    # 6. Forged SAML (Golden SAML-style) for r.lund, a Halden finance admin, at 03:52: the broker logs a login,
    #    AD FS logs nothing for her (the assertion was signed outside AD FS with the stolen token-signing key).
    out["broker"].append(rec(type="IDENTITY_PROVIDER_LOGIN", time=(T0 + 10320) * 1000, realmId="partners", clientId="partner-portal",
                             userId="user101@halden.example", ipAddress="203.0.113.140",
                             details={"identity_provider": "halden", "identity_provider_identity": "user101@halden.example",
                                      "asn": 65020, "authn_instant_skew_s": 0}))
    # 7. Agent misuse: a ticket written by the forged session asks the support agent to change a payout account
    for k, (dec, reason) in enumerate((("deny", "human_approval_required"), ("deny", "approval_parameters_mismatch"))):
        out["mcp"].append(rec(ts=T0 + 11400 + k * 90, agent="spiffe://prod.enterprise-one.example/agent/support-assistant",
                              sub="emp:emp031", tool="update_payout_account", decision=dec, reason=reason, risk="high",
                              source_ticket="T-88412", ticket_author="user101@halden.example"))
    return out


def write(dirpath: Path, parts):
    dirpath.mkdir(parents=True, exist_ok=True)
    for name, rows in parts.items():
        rows.sort(key=lambda r: r.get("TimeCreated") or r.get("ts") or r.get("eventTime") or r.get("time", 0) / 1000)
        (dirpath / f"{name}.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def main():
    here = Path(__file__).parent
    rng = random.Random(20261107)
    day = benign(rng, T0 - 3600)
    attack = halyard(rng)
    write(here / "halyard", {k: day[k] + attack[k] for k in day})
    write(here / "benign", benign(random.Random(20261106), T0 - DAY - 3600))


if __name__ == "__main__":
    main()
