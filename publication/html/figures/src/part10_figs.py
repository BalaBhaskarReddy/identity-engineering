"""Interactive figure data for Part X chapters 53-56. Run: python3 publication/html/figures/src/part10_figs.py [chNN ...]
All times are from the SYNTHETIC Halyard fixtures of Labs 35 and 44 (2026-11-07, UTC)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"


def ch53():
    cols = [("pidp", "Halden AD FS + MFA", "partner IdP"), ("dc", "Halden DCs", "Kerberos"), ("brk", "Broker C-06", "partner realm"),
            ("gw", "MCP gateway C-34", "AZ-09"), ("siem", "SIEM / ITDR C-29", "rules + cases"), ("ssf", "Shared Signals C-30", "CAEP / RISC")]
    found = [
        dict(f="pidp", t="siem", l="01:00-01:50 1203 failures: 279 failures: 140 accounts, 184 addresses, 1-2 tries each", k="1 ITDR-01 spray",
             d="Grouped by the relying party, not by source address: residential proxies make per-IP thresholds useless."),
        dict(f="pidp", t="siem", l="01:47 1202 success for user042 from 203.0.113.77", k="2 ITDR-01b spray hit"),
        dict(f="pidp", t="siem", l="02:10-02:18 six push denials, then approval", k="3 ITDR-02 MFA fatigue"),
        dict(f="pidp", t="siem", l="02:25 new authenticator for user042", k="4 ITDR-03 persistence", d="Factor registration within an hour of a risky sign-in."),
        dict(f="dc", t="siem", l="02:40 RC4 (0x17) tickets for 6 SPNs from user042", k="5 ITDR-04 Kerberoasting"),
        dict(f="brk", t="siem", l="03:04 rotated refresh token replayed from 203.0.113.9", k="6 ITDR-06 token replay", d="The broker already revoked the family (FS-09): the alert records a prevented replay and a stolen token."),
        dict(f="brk", t="siem", l="03:52 login for user101, no 1202/1200 at AD FS", k="7 ITDR-05 forged assertion", warn=True,
             d="Attack point: a validly signed assertion that the partner IdP never issued. Only cross-source correlation sees it."),
        dict(f="gw", t="siem", l="04:10 update_payout_account denied: no human approval", k="8 ITDR-07 agent misuse"),
        dict(f="siem", t="ssf", l="one case (tenant halden): session-revoked x2, credential-change-required x2", k="9 Respond",
             d="CAEP and RISC events to every receiver: the broker, the portal, the workforce IdP (Chapter 40A)."),
    ]
    per_ip = [
        dict(f="pidp", t="siem", l="per-IP rule: max 5 failures per address", k="1 Spray invisible", warn=True,
             d="Attack point: thresholds keyed on source IP never fire against rotating residential proxies (Midnight Blizzard, 2024)."),
        dict(f="pidp", t="siem", l="01:47 success from a new address: low-fidelity 'new ASN' alert", k="2 Buried in noise"),
        dict(f="pidp", t="siem", l="push denials: per-user rule fires", k="3 Caught late"),
        dict(f="siem", t="siem", l="analyst starts at the MFA alert, not at the spray", k="4 Scope underestimated"),
    ]
    no_context = [
        dict(f="pidp", t="siem", l="spray alert (target only)", k="1 Ticket A"),
        dict(f="pidp", t="siem", l="user042: fatigue, factor, roasting, replay", k="2 Ticket B"),
        dict(f="brk", t="siem", l="user101: assertion without issuance", k="3 Ticket C", warn=True,
             d="Attack point: without the partner-tenant link the forged session looks unrelated to user042, and the AD FS compromise between them is missed."),
        dict(f="siem", t="siem", l="three partial stories", k="4 Missed issuer compromise"),
    ]
    stepper("ch53-halyard", "53.1", "The Halyard incident through the detections: found, per-IP thresholds, no partner context",
            "Six columns: the partner identity provider with its MFA adapter, the partner's domain controllers, the federation broker, "
            "the MCP gateway, the SIEM and the Shared Signals hub. The first flow shows eight detections in time order on 7 November "
            "2026 (synthetic) and the response. The second shows per-IP thresholds missing the spray. The third shows the incident "
            "split into three tickets without partner-tenant context.",
            cols, [("Detected and correlated", found), ("Per-IP thresholds", per_ip), ("No partner context", no_context)],
            play_label="Play the detections")

    rows = ["Password spray via residential proxies", "MFA fatigue", "Attacker's own authenticator", "Kerberoasting",
            "Forged partner assertion", "Refresh-token replay", "Agent asked to change a payout account"]
    cards("ch53-layers", "53.2", "What each detection approach sees in the Halyard incident",
          "Seven incident stages against three detection designs: per-source static rules, identity-aware rules, and identity-aware "
          "rules with cross-source correlation. Static per-source rules miss the spray and the forged assertion; identity-aware "
          "rules catch most stages; only correlation catches the forged assertion and links the stages into one incident.",
          rows, [
              ("Per-source static rules", [(B, "Per-IP threshold never fires"), (P, "Fires if a push-deny rule exists"), (B, "Not watched"),
                                           (P, "Volume rule, noisy with sanctioned tests"), (B, "Signature valid, nothing to see"),
                                           (G, "Broker revokes and logs"), (P, "Deny logged, no alert")]),
              ("Identity-aware rules", [(G, "Grouped by target"), (G, "Denials then approval"), (G, "Factor after risky sign-in"),
                                        (G, "RC4 across SPNs, with exceptions"), (B, "Still invisible to one source"),
                                        (G, "ITDR-06"), (G, "High-risk deny alert")]),
              ("+ cross-source correlation", [(G, "Linked to the hit"), (G, "Linked"), (G, "Linked"), (G, "Linked"),
                                              (G, "No issuance at AD FS: ITDR-05"), (G, "Linked"), (G, "Linked via ticket author")]),
          ], group_label="Detection design", tags={"bad": "missed", "part": "partial", "good": "detected"},
          summary=["detected", "partial", "missed"])


def ch54():
    rows = ["Password spraying", "Credential stuffing", "MFA fatigue", "AiTM phishing", "Session or token theft",
            "Kerberoasting", "Golden SAML-style forgery", "JWT algorithm confusion", "OAuth redirect abuse", "CI trust wildcard"]
    cards("ch54-defences", "54.1", "Ten identity attacks against three Enterprise One configurations (Lab 43)",
          "Ten attacks against a baseline with passwords and push MFA, a configuration with phishing-resistant authentication and "
          "sender-constrained tokens, and the full design with hardware key custody, hardened validation and detection. Each card "
          "states the outcome demonstrated in Lab 43.",
          rows, [
              ("Passwords + push MFA", [(B, "Finds weak accounts under lockout"), (B, "Reused passwords accepted"), (B, "Approved on the 7th prompt"),
                                        (B, "OTP relayed"), (B, "Bearer token replayed"), (B, "Weak service password cracked"),
                                        (B, "Key on the AD FS host"), (P, "Depends on validator"), (P, "Depends on AS"), (B, "Any repository assumes the role")]),
              ("Phishing-resistant + bound tokens", [(G, "No password to spray"), (G, "No password to stuff"), (G, "No push to approve"),
                                                     (G, "Origin-bound passkey"), (G, "DPoP proof required"), (P, "Unchanged: directory issue"),
                                                     (B, "Unchanged: issuer key issue"), (P, "Depends on validator"), (G, "Exact match"), (B, "Unchanged")]),
              ("+ custody, hardened validation, detection", [(G, "Denylist; ITDR-01 for remnants"), (G, "Screening"), (G, "ITDR-02 for legacy"),
                                                             (G, "Passkeys"), (G, "Bound; ITDR-06 on replay"), (G, "Managed secrets, AES; ITDR-04"),
                                                             (P, "HSM blocks theft; ITDR-05 sees forgery"), (G, "Algorithm bound to key"), (G, "Exact match"),
                                                             (G, "Exact sub condition")]),
          ], group_label="Configuration")

    cols = [("att", "Attacker", "holds stolen key"), ("idp", "Halden AD FS", "partner IdP"), ("brk", "Broker C-06", "SP for Halden"),
            ("app", "Partner portal", "AZ-10"), ("siem", "SIEM C-29", "ITDR-05")]
    normal = [
        dict(f="brk", t="idp", l="AuthnRequest (SP-initiated)", k="1 Request"),
        dict(f="idp", t="idp", l="credential + MFA validated: 1202; token issued: 1200", k="2 IdP logs"),
        dict(f="idp", t="brk", l="signed assertion, Audience = broker", k="3 Assertion"),
        dict(f="brk", t="app", l="broker token for user101", k="4 Session"),
        dict(f="siem", t="siem", l="broker login matches 1202/1200 within 5 min", k="5 Correlated: benign"),
    ]
    forged = [
        dict(f="att", t="idp", l="svc-adfs credential (Kerberoasted) -> DKM -> token-signing key", k="1 Key theft", warn=True,
             d="Attack point: the key lived on the AD FS farm, readable by its service account. In an HSM it could not be exported."),
        dict(f="att", t="brk", l="starts SP-initiated sign-in to get an AuthnRequest ID", k="2 Request"),
        dict(f="att", t="att", l="signs assertion for user101", k="3 Forge", d="Lab 43 test_golden_saml_accepted_by_sp_and_caught_by_issuance_correlation."),
        dict(f="att", t="brk", l="assertion: pinned certificate, audience, recipient, time all valid", k="4 Accepted", warn=True,
             d="Every SP-side check passes: the signature is genuine. The SP alone cannot tell."),
        dict(f="brk", t="app", l="session for user101", k="5 Session"),
        dict(f="siem", t="siem", l="broker login with no 1202/1200 at AD FS -> ITDR-05 (critical)", k="6 Detected by absence"),
    ]
    hsm = [
        dict(f="att", t="idp", l="svc-adfs credential -> request key export", k="1 Export attempt"),
        dict(f="idp", t="att", l="key non-exportable (HSM): signing only on the IdP", k="2 Refused",
             d="Custody (Chapter 35) changes the attack from forgery anywhere to signing through the IdP, which logs."),
        dict(f="att", t="idp", l="abuse the IdP itself to sign?", k="3 Must use the IdP"),
        dict(f="idp", t="siem", l="issuance logged (1200) for an unusual user and source", k="4 Visible"),
    ]
    stepper("ch54-golden", "54.2", "Golden SAML-style forgery: a genuine signature on an assertion the IdP never issued",
            "Five columns: attacker, the partner's AD FS, the federation broker, the partner portal and the SIEM. The first flow is a "
            "normal SP-initiated SAML sign-in whose broker login matches AD FS events. The second shows an attacker with the stolen "
            "token-signing key forging an assertion that passes every SP check and is caught only because AD FS logged nothing. "
            "The third shows a non-exportable HSM key forcing the attacker through the IdP, where issuance is logged.",
            cols, [("Normal sign-in", normal), ("Forged with stolen key", forged), ("Key in HSM", hsm)], play_label="Play the sign-in")


def ch55():
    cols = [("src", "Sources", "IdPs, DCs, broker, C-34"), ("col", "Collector C-38", "normalise to OCSF"), ("store", "Evidence store", "hash chain + seals"),
            ("siem", "SIEM C-29", "detections"), ("aud", "Auditor", "evidence pack")]
    normal = [
        dict(f="src", t="col", l="raw: AD FS 1203, 4769 0x17, Keycloak REFRESH_TOKEN_ERROR ...", k="1 Collect"),
        dict(f="col", t="col", l="class_uid 3002/3001/6003, user, src_endpoint, time, status", k="2 Normalise", d="Unknown shapes are refused, not dropped (Lab 44)."),
        dict(f="col", t="store", l="append: h_n = SHA-256(h_n-1 || record); hourly signed seal", k="3 Seal"),
        dict(f="store", t="siem", l="same records feed detections (Lab 35)", k="4 Detect"),
        dict(f="store", t="aud", l="PCI 10.2.1.4: 293 records; 10.2.1.5: 1; chain verified", k="5 Evidence", m="evidence_pack(): control -> count, sample hashes, integrity"),
    ]
    tamper = [
        dict(f="store", t="store", l="insider edits record 40 (failure -> success)", k="1 Tamper", warn=True, d="Attack point: an administrator hides a failed sign-in."),
        dict(f="aud", t="store", l="verify(): recompute chain", k="2 Verify"),
        dict(f="store", t="aud", l="chain broken at record 40", k="3 Detected"),
    ]
    missing = [
        dict(f="src", t="col", l="MFA adapter stops sending enrolment events", k="1 Silent source", warn=True,
             d="Attack point: the most common audit failure is not tampering but a source that quietly stopped."),
        dict(f="store", t="aud", l="PCI 10.2.1.5: NO EVIDENCE", k="2 Pack says so"),
        dict(f="siem", t="siem", l="source-silence alert (PCI 10.7.2 intent)", k="3 Failure of a control is itself detected"),
    ]
    stepper("ch55-evidence", "55.1", "From raw identity log to audit evidence: normal, tampering, a silent source",
            "Five columns: log sources, the collector, the evidence store, the SIEM and the auditor. The first flow normalises, seals, "
            "detects and produces an evidence pack. The second shows an edited record caught by the hash chain. The third shows a "
            "source that stopped sending, which the evidence pack reports as missing evidence.",
            cols, [("Normal", normal), ("Tampering", tamper), ("Silent source", missing)], play_label="Play the pipeline")


def ch56():
    cols = [("ir", "IR lead", "incident commander"), ("brk", "Broker C-06", "partner trust"), ("pad", "Halden AD / AD FS", "partner estate"),
            ("idp", "C-01 / C-03", "Enterprise One IdPs"), ("ssf", "C-30 SSF", "receivers"), ("rp", "Relying parties", "portal, APIs")]
    right = [
        dict(f="ir", t="brk", l="T+0: disable Halden IdP trust at the broker", k="1 Contain", d="Cutting trust stops new forged sessions immediately, whatever the key."),
        dict(f="ir", t="ssf", l="session-revoked + families revoked for Halden users", k="2 Evict sessions"),
        dict(f="ssf", t="rp", l="receivers end sessions; refresh fails", k="3 Enforced"),
        dict(f="ir", t="pad", l="isolate AD FS farm; reset svc-adfs and service accounts", k="4 Evict persistence"),
        dict(f="pad", t="pad", l="krbtgt reset #1 ... >= 10 h ... reset #2", k="5 Kerberos", d="Two resets because the account keeps a two-password history."),
        dict(f="pad", t="pad", l="token-signing rotation #1, then #2 (new key in HSM)", k="6 Issuer key"),
        dict(f="ir", t="brk", l="re-pin new certificate; re-enable trust for a pilot group", k="7 Restore trust", d="Only after steps 4-6; Lab 45 check_plan() rejects any earlier order."),
        dict(f="ir", t="ir", l="monitor; lessons learned; migrate early", k="8 Recover"),
    ]
    early = [
        dict(f="ir", t="brk", l="disable trust", k="1 Contain"),
        dict(f="ir", t="pad", l="rotate token-signing once; re-enable trust", k="2 Restore too early", warn=True,
             d="Attack point: svc-adfs still compromised and krbtgt not reset: the attacker re-reads the new key."),
        dict(f="pad", t="brk", l="new forged assertions with the new key", k="3 Re-compromise"),
    ]
    once = [
        dict(f="ir", t="pad", l="rotate once; relying party keeps previous certificate", k="1 Rotate once"),
        dict(f="rp", t="rp", l="old (stolen) certificate still honoured", k="2 Window open", warn=True,
             d="Attack point: some relying parties retain the previous certificate; Microsoft's AD FS guidance is to create two certificates."),
        dict(f="ir", t="pad", l="rotate again", k="3 Rotate twice"),
    ]
    stepper("ch56-recovery", "56.1", "Recovering from a partner IdP signing-key compromise: right order, trust restored too early, rotated once",
            "Six columns: incident lead, federation broker, the partner's AD and AD FS, Enterprise One's identity providers, the Shared "
            "Signals hub and relying parties. The first flow contains, evicts, resets Kerberos twice, rotates the issuer key twice, "
            "and restores trust last. The second restores trust before eviction and is re-compromised. The third rotates once and "
            "leaves the stolen certificate trusted.",
            cols, [("Right order", right), ("Trust restored early", early), ("Rotated once", once)], play_label="Play the recovery")

    rows = ["24 h JWKS cache", "24 h cache + refetch on unknown kid", "1 h cache + refetch", "Key-revoked push", "Pinned (one re-pin)",
            "Pinned, keeps previous"]
    cards("ch56-exposure", "56.2", "How long a stolen signing key keeps working after rotation (Lab 45)",
          "Six relying-party behaviours after an emergency rotation, measured in Lab 45 on a simulated clock: 24-hour caches trust the "
          "stolen key for about a day; refetch on unknown kid learns new keys but does not forget old ones; a one-hour cache bounds the "
          "window; a key-revoked push closes it; pinned relying parties need a human, and some need two rotations.",
          rows, [("Exposure after rotation", [(B, "About 23 h"), (B, "About 23 h: refetch adds, never removes"), (P, "Under 1 h"),
                                              (G, "None"), (P, "Until an administrator re-pins"), (B, "Until the second rotation")])],
          group_label="Measured", tags={"bad": "long window", "part": "bounded", "good": "closed"}, summary=["closed", "bounded", "long window"])


if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
