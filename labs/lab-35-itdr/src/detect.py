"""Lab 35 — identity threat detection (Chapter 53).

Detections run over OCSF-shaped events produced by Lab 44's pipeline from the SYNTHETIC Halyard fixtures.
Each rule is data (id, ATT&CK technique, thresholds) plus a function; thresholds are illustrative and are
tuned against the benign-day fixture. Correlation groups alerts into cases by shared entities; response
produces Shared Signals payloads (CAEP/RISC event types per the OpenID final specifications), which Lab 39
would sign and deliver. Teaching code, not a SIEM.
"""
from __future__ import annotations

import sys
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

LAB44 = Path(__file__).resolve().parents[2] / "lab-44-identity-telemetry"
sys.path.insert(0, str(LAB44 / "src"))
import pipeline as tel  # noqa: E402

MIN = 60_000                                    # milliseconds


@dataclass
class Alert:
    rule: str
    technique: str
    severity: int                               # 1 low .. 5 critical
    time: int
    entities: set
    summary: str
    evidence: list = field(default_factory=list)


def _src(e):
    return e["x_enterprise_one"]["source"]


def _user(e):
    return (e.get("user") or {}).get("name")


# ------------------------------------------------------------------ rules
def password_spray(events, window=30 * MIN, min_accounts=40, max_attempts_per_account=3):
    """T1110.003. Group by the *target* (relying party), not by source IP: residential proxies rotate
    addresses, so per-IP thresholds never fire. Many accounts, few attempts each, inside one window."""
    fails = [e for e in events if e["class_uid"] == tel.AUTHENTICATION and e["status_id"] == tel.FAILURE
             and e["activity_id"] == tel.LOGON and _src(e) == "adfs"]
    alerts, by_target = [], defaultdict(list)
    for e in fails:
        by_target[e["service"]["name"]].append(e)
    for target, rows in by_target.items():
        start = 0
        for end in range(len(rows)):
            while rows[end]["time"] - rows[start]["time"] > window:
                start += 1
            win = rows[start:end + 1]
            per = defaultdict(int)
            for e in win:
                per[_user(e)] += 1
            if len(per) >= min_accounts and max(per.values()) <= max_attempts_per_account:
                ips = {e["src_endpoint"]["ip"] for e in win}
                alerts.append(Alert("ITDR-01", "T1110.003", 3, win[-1]["time"], {f"target:{target}"},
                                    f"{len(per)} accounts, {len(ips)} source addresses, <= {max(per.values())} tries each",
                                    [id(e) for e in win[:5]]))
                break
    # Follow-up: any account that failed in the spray and then succeeded is a likely hit.
    hits = []
    if alerts:
        sprayed = {_user(e) for e in fails}
        for e in events:
            if (_src(e) == "adfs" and e["status_id"] == tel.SUCCESS and e["activity_id"] == tel.LOGON
                    and _user(e) in sprayed and e["src_endpoint"]["ip"].startswith(("198.51.100.", "203.0.113."))
                    and alerts[0].time - window <= e["time"] <= alerts[0].time + 2 * window):
                hits.append(Alert("ITDR-01b", "T1110.003", 4, e["time"], {f"user:{_user(e)}", f"ip:{e['src_endpoint']['ip']}"},
                                  "sprayed account signed in from the spray's address space"))
    return alerts + hits


def mfa_fatigue(events, window=10 * MIN, min_denies=3):
    """T1621. Repeated push denials followed by an approval for the same user inside the window."""
    out, recent = [], defaultdict(list)
    for e in events:
        if _src(e) != "mfa" or e["class_uid"] != tel.AUTHENTICATION:
            continue
        u = _user(e)
        if e.get("activity_name") == "push_denied":
            recent[u].append(e["time"])
        elif e.get("activity_name") == "push_approved":
            denies = [t for t in recent[u] if e["time"] - t <= window]
            if len(denies) >= min_denies:
                out.append(Alert("ITDR-02", "T1621", 4, e["time"], {f"user:{u}", f"ip:{e['src_endpoint']['ip']}"},
                                 f"{len(denies)} push denials then approval"))
            recent[u].clear()
    return out


def new_factor_after_risk(events, prior_alerts, window=60 * MIN):
    """T1556.006. An authenticator registered shortly after a risky authentication for the same user."""
    risky = {}
    for a in prior_alerts:
        for ent in a.entities:
            if ent.startswith("user:"):
                risky[ent[5:]] = max(risky.get(ent[5:], 0), a.time)
    return [Alert("ITDR-03", "T1556.006", 4, e["time"], {f"user:{_user(e)}", f"ip:{e['src_endpoint']['ip']}"},
                  "MFA factor registered within an hour of a risky sign-in")
            for e in events if e["class_uid"] == tel.ACCOUNT_CHANGE and e["activity_id"] == tel.MFA_FACTOR_ENABLE
            and _user(e) in risky and 0 <= e["time"] - risky[_user(e)] <= window]


def kerberoasting(events, window=10 * MIN, min_spns=4, exceptions=frozenset({"redteam01@halden.example"})):
    """T1558.003. One account requests RC4 (0x17) service tickets for many SPNs in a short window."""
    out, rows = [], defaultdict(list)
    for e in events:
        if e["activity_id"] == tel.SERVICE_TICKET and e["unmapped"]["ticket_encryption_type"] == "0x17":
            rows[_user(e)].append(e)
    for u, rs in rows.items():
        if u in exceptions:                            # sanctioned test, documented exception with expiry
            continue
        for i, e in enumerate(rs):
            spns = {x["service"]["name"] for x in rs[i:] if x["time"] - e["time"] <= window}
            if len(spns) >= min_spns:
                out.append(Alert("ITDR-04", "T1558.003", 4, e["time"], {f"user:{u}", f"ip:{e['src_endpoint']['ip']}"},
                                 f"RC4 service tickets for {len(spns)} SPNs"))
                break
    return out


def saml_without_issuance(events, skew=5 * MIN):
    """T1606.002. The broker accepted a partner assertion, but the partner IdP logged no credential validation
    or token issuance for that user near that time: the assertion was signed outside the IdP."""
    issued = defaultdict(list)
    for e in events:
        if _src(e) == "adfs" and e["status_id"] == tel.SUCCESS:
            issued[_user(e)].append(e["time"])
    out = []
    for e in events:
        if _src(e) == "broker" and e["activity_id"] == tel.LOGON and (e.get("unmapped") or {}).get("identity_provider") == "halden":
            if not any(abs(e["time"] - t) <= skew for t in issued[_user(e)]):
                out.append(Alert("ITDR-05", "T1606.002", 5, e["time"], {f"user:{_user(e)}", f"ip:{e['src_endpoint']['ip']}", "idp:halden"},
                                 "partner assertion accepted with no matching issuance at the partner IdP"))
    return out


def refresh_reuse(events):
    """T1550.001 (token replay; FS-09). A rotated refresh token was presented again; the family was revoked."""
    return [Alert("ITDR-06", "T1550.001", 4, e["time"], {f"user:{_user(e)}", f"ip:{e['src_endpoint']['ip']}",
                                                          f"family:{e['unmapped']['token_family']}"},
                  "rotated refresh token reused; family revoked")
            for e in events if e.get("activity_name") == "Token Refresh" and e["status_id"] == tel.FAILURE
            and e.get("status_detail") == "rotated_token_reused"]


def agent_high_risk_denied(events):
    """Agent tool misuse (AZ-09). High-risk tool denied for missing or mismatched human approval."""
    out = []
    for e in events:
        u = e.get("unmapped") or {}
        if _src(e) == "mcp" and e["status_id"] == tel.FAILURE and u.get("risk") == "high":
            ents = {f"user:{_user(e)}", f"agent:{e['actor']['app_name']}"}
            if u.get("ticket_author"):
                ents.add(f"user:{u['ticket_author']}")
            out.append(Alert("ITDR-07", "AZ-09", 4, e["time"], ents, f"{e['api']['operation']} denied: {e['status_detail']}"))
    return out


def new_asn_session(events, known_window_days=30):
    """Low-fidelity rule kept for the alert-fatigue exercise: a session from an ASN not seen for this user."""
    seen, out = defaultdict(set), []
    for e in events:
        if _src(e) == "broker" and e["activity_id"] == tel.LOGON:
            asn = e["src_endpoint"].get("asn")
            if seen[_user(e)] and asn not in seen[_user(e)]:
                out.append(Alert("ITDR-08", "T1078", 2, e["time"], {f"user:{_user(e)}"}, f"new ASN {asn}"))
            seen[_user(e)].add(asn)
    return out


def run(events, include_low_fidelity=False):
    alerts = password_spray(events) + mfa_fatigue(events)
    alerts += new_factor_after_risk(events, alerts)
    alerts += kerberoasting(events) + saml_without_issuance(events) + refresh_reuse(events) + agent_high_risk_denied(events)
    if include_low_fidelity:
        alerts += new_asn_session(events)
    return sorted(alerts, key=lambda a: a.time)


# ------------------------------------------------------------------ correlation and response
def correlate(alerts, link_partner_idp=True):
    """Union alerts that share an entity. Partner IdP compromise links users of the same partner tenant:
    a forged assertion for one user and a spray hit on another are one incident (Chapter 53, 53.4.7)."""
    parent = list(range(len(alerts)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    owner = {}
    for i, a in enumerate(alerts):
        ents = set(a.entities)
        if link_partner_idp and any(x.endswith("@halden.example") or x == "idp:halden" or x.startswith("target:https://broker")
                                    for x in ents):
            ents.add("tenant:halden")
        for ent in ents:
            if ent.startswith("agent:"):                # a shared agent is not evidence of one incident
                continue
            if ent in owner:
                parent[find(i)] = find(owner[ent])
            else:
                owner[ent] = i
    cases = defaultdict(list)
    for i, a in enumerate(alerts):
        cases[find(i)].append(a)
    return sorted(([sorted(c, key=lambda a: a.time) for c in cases.values()]), key=lambda c: -max(a.severity for a in c))


def respond(case, transmitter="https://ssf.enterprise-one.example"):
    """Shared Signals payloads for the case: CAEP session-revoked for every user, RISC
    account-credential-change-required for partner users. Unsigned here; Lab 39 signs and delivers SETs."""
    users = sorted({ent[5:] for a in case for ent in a.entities if ent.startswith("user:") and "@" in ent})
    sets = []
    for u in users:
        sub = {"format": "email", "email": u}
        sets.append({"iss": transmitter, "jti": uuid.uuid4().hex, "sub_id": sub, "events": {
            "https://schemas.openid.net/secevent/caep/event-type/session-revoked": {"event_timestamp": case[-1].time // 1000}}})
        if u.endswith("@halden.example"):
            sets.append({"iss": transmitter, "jti": uuid.uuid4().hex, "sub_id": sub, "events": {
                "https://schemas.openid.net/secevent/risc/event-type/account-credential-change-required": {}}})
    return sets


