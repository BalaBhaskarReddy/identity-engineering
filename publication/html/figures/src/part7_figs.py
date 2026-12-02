"""Interactive figure data for Part VII chapters 41-44. Run: python3 publication/html/figures/src/part7_figs.py [chNN ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"


def ch41():
    cols = [("hr", "HR system", "C-12, authoritative"), ("iga", "IGA", "C-11, lifecycle engine"),
            ("idp", "IdP + directory", "C-01, C-02"), ("app", "Applications", "SCIM via C-37"), ("sig", "Signals", "C-30")]
    jm = [
        dict(f="hr", t="iga", l="hire E-104233, start in 7 days", k="1 Pre-hire",
             d="HR creates the record a week before the start date. IGA creates the identity in state pre-hire and an account that cannot sign in yet."),
        dict(f="iga", t="idp", l="account created inactive", k="2 Account ahead of time",
             d="The account exists so that provisioning can complete before day one; it has no credential and sign-in is blocked."),
        dict(f="hr", t="iga", l="start date reached", k="3 Start",
             d="IGA activates the identity and computes birthright access from (department, job): all-staff, dept-treasury-ops, treasury-dashboard."),
        dict(f="iga", t="app", l="SCIM: activate user; add to 3 groups", k="4 Birthright provisioned",
             m="PATCH /Users/{id}  replace active=true\nPATCH /Groups/{dept-treasury-ops}  add members"),
        dict(f="iga", t="iga", l="request fx-pricing, approved by owner, expires in 90 days", k="5 Requested access",
             d="Anything beyond birthright needs a request, an approver who is not the requester, a separation-of-duty check and an expiry (Chapter 42)."),
        dict(f="hr", t="iga", l="transfer: treasury/analyst -> payments/ops", k="6 Mover", warn=True,
             d="Attack point for privilege creep: if nothing removes old access, movers accumulate the union of every job they have had."),
        dict(f="iga", t="app", l="remove treasury birthright; add payments birthright", k="7 Access delta",
             d="Old birthright is removed at once and new birthright added at once. The requested fx-pricing access gets a 14-day grace expiry: re-approve it for the new job or lose it."),
        dict(f="iga", t="iga", l="day 14: fx-pricing not re-approved -> removed", k="8 Grace ends"),
    ]
    leave = [
        dict(f="hr", t="iga", l="leave of absence from 1 March", k="1 Leave",
             d="Parental leave: the person remains employed and will return."),
        dict(f="iga", t="idp", l="disable sign-in; keep entitlements", k="2 Suspend",
             d="Sign-in is disabled and sessions are ended, but access is not removed, so the return is not a rebuild."),
        dict(f="idp", t="sig", l="CAEP session-revoked", k="3 Sessions end", d="Receivers end live sessions (Chapter 40A)."),
        dict(f="hr", t="iga", l="return from leave", k="4 Return"),
        dict(f="iga", t="idp", l="enable sign-in", k="5 Resume",
             d="Access is as it was, subject to any certification that ran meanwhile; requested grants that expired during the leave stay expired."),
    ]
    leaver = [
        dict(f="hr", t="iga", l="terminated 17:00", k="1 Leaver", d="FS-08 owns the full walkthrough (Section 19.5.4)."),
        dict(f="iga", t="idp", l="disable; revoke sessions and tokens", k="2 Disable"),
        dict(f="iga", t="app", l="SCIM: active=false; remove all memberships", k="3 Deprovision",
             d="Deactivate, not delete: audit trails and data ownership survive; purge is scheduled after the retention period (90 days, illustrative)."),
        dict(f="iga", t="iga", l="reconcile: find accounts SCIM cannot reach", k="4 Reconcile", warn=True,
             d="Applications without SCIM appear on a manual-removal report with an owner and a deadline."),
        dict(f="hr", t="iga", l="rehired 30 days later", k="5 Rehire",
             d="Same employee number, before purge: the same identity and account are reactivated with birthright only. Old requested access does not come back."),
        dict(f="iga", t="app", l="day 90 after a final leave: DELETE /Users/{id}", k="6 Purge",
             d="After retention the account is deleted everywhere; the identity record keeps only what retention rules require."),
    ]
    stepper("ch41-jml", "41.2", "Joiner, mover, leave and leaver — the access deltas at each lifecycle event",
            "Five columns: HR system, IGA, identity provider and directory, applications and signals. The first flow shows "
            "pre-hire, start with birthright access, a requested entitlement, and a mover whose old birthright is removed and "
            "whose requested access enters a grace period. The second shows a leave of absence that suspends without removing "
            "access. The third shows the leaver, reconciliation, a rehire with birthright only, and purge after retention.",
            cols, [("Joiner and mover", jm), ("Leave and return", leave), ("Leaver, rehire, purge", leaver)], play_label="Play the lifecycle")


def ch42():
    rows = ["A mover kept their previous team's payment-release role", "A user holds payment initiation and approval",
            "A local admin account exists in a SaaS tenant", "A service account's owner left last year",
            "A manager approves 400 items in five minutes", "The auditor asks: who approved this access, and when was it last reviewed?"]
    cards("ch42-certification", "42.2", "Three governance designs against six findings — choose a design",
          "Six governance findings evaluated for three designs: an annual spreadsheet campaign, a manager review with usage "
          "data and owner sign-off, and continuous governance with risk-based micro-certifications, preventive "
          "separation-of-duty checks and reconciliation. The continuous design detects or prevents all six; the spreadsheet "
          "campaign mostly produces evidence that a review took place.",
          rows, [
              ("Annual spreadsheet campaign", [
                  (B, "Found at the next annual review, if the reviewer notices it among hundreds of lines."),
                  (B, "Nothing checks combinations; the conflict sits in two different application exports."),
                  (B, "Not in the export: the account was never provisioned by IGA."),
                  (B, "Reviewed by nobody: the owner field is empty."),
                  (B, "Accepted: the campaign records 100% completion."),
                  (P, "A signed spreadsheet exists, but it cannot show why the access was granted.")]),
              ("Manager review with usage data", [
                  (P, "Flagged as unused for 90 days; revoked if the manager acts."),
                  (P, "Shown if both entitlements are in IGA's catalogue; still detected after the fact."),
                  (B, "Still invisible without reconciliation."),
                  (P, "Escalated to the application owner as an item without a reviewer."),
                  (P, "Usage data helps, but bulk approval remains possible."),
                  (P, "Review decisions are recorded with reviewer and date.")]),
              ("Continuous governance", [
                  (G, "Mover event removed old birthright; the requested role entered a grace period and expired without re-approval."),
                  (G, "Prevented: the second request failed the separation-of-duty check at request time."),
                  (G, "Reconciliation reported an account without an HR link within a day."),
                  (G, "Ownership transfer was part of the owner's leaver workflow; unowned NHIs are certified by the platform team."),
                  (G, "Micro-certifications of a few risky items; bulk approval disabled; rubber-stamp patterns flagged."),
                  (G, "Every grant has a request, an approver, a policy reason, an expiry and its review history.")])],
          group_label="Governance design", tags={"bad": "missed", "part": "detected late", "good": "prevented or caught"},
          summary=["prevented or caught", "detected late", "missed"])


def ch43():
    cols = [("adm", "Administrator", "PAW + hardware key"), ("pam", "PAM broker", "C-13"), ("apr", "Approver", "team lead"),
            ("gw", "Vault + session gateway", "C-13, recorded"), ("tgt", "Target", "ledger-db-01")]
    jit = [
        dict(f="adm", t="pam", l="activate db-admin, 2 h, CHG-4471, AAL3", k="1 Request",
             d="The DBA is eligible for db-admin, not assigned it. She signs in on a privileged access workstation with a hardware security key and asks for two hours with a change ticket.",
             m='{"role":"db-admin","hours":2,"ticket":"CHG-4471","justification":"vacuum ledger tables","acr":"aal3"}'),
        dict(f="pam", t="apr", l="approval request", k="2 Approve",
             d="An authorised approver who is not the requester approves. Self-approval and approval by someone outside the approver group are refused."),
        dict(f="apr", t="pam", l="approved", k="3 Grant", d="A grant exists from now until now + 2 h. Nothing was standing before; nothing will be standing after."),
        dict(f="adm", t="gw", l="open session to ledger-db-01 as postgres", k="4 Session through the gateway",
             d="The gateway checks the grant, checks out the vaulted credential and injects it; the administrator never sees the password."),
        dict(f="gw", t="tgt", l="connect with vaulted credential; allowed commands only", k="5 Recorded work",
             d="Commands outside the role's allow-list are refused; the session is recorded, hash-chained and signed."),
        dict(f="gw", t="tgt", l="session end: rotate postgres password", k="6 Rotate on check-in",
             d="The credential used in the session is rotated, so any copy (screen, clipboard, keylogger) is useless."),
        dict(f="pam", t="pam", l="grant expires; recording archived", k="7 Expiry and evidence"),
    ]
    glass = [
        dict(f="adm", t="pam", l="emergency activation: approvers unreachable", k="1 Emergency",
             d="During an incident the on-call administrator cannot reach an approver and activates her own eligible role through PAM's emergency path. (Sealed break-glass accounts are for when the IdP or PAM itself is down.)"),
        dict(f="pam", t="pam", l="1-hour grant, no approval; CRITICAL alert", k="2 Grant with alarm", warn=True,
             d="Emergency activation skips approval, so it must be loud: SIEM alert, notification to the CISO's on-call, review due in 24 hours."),
        dict(f="adm", t="gw", l="recorded session as usual", k="3 Still recorded",
             d="Emergency access is not unrecorded access."),
        dict(f="gw", t="tgt", l="credential rotated after use", k="4 Rotate"),
        dict(f="pam", t="apr", l="post-incident review within 24 h", k="5 Review",
             d="The review confirms the emergency, checks the recording and records lessons. Unreviewed emergency access is itself an incident."),
    ]
    attacks = [
        dict(f="adm", t="pam", l="phished admin session tries to elevate", k="A1 Stolen session", warn=True,
             d="Activation needs a fresh AAL3 hardware-key gesture on a managed workstation: a replayed cookie cannot produce it."),
        dict(f="adm", t="pam", l="admin approves own request", k="A2 Self-approval", warn=True, d="Refused: approver must differ from requester."),
        dict(f="adm", t="tgt", l="direct connection to ledger-db-01 bypassing PAM", k="A3 Bypass", warn=True,
             d="The target accepts administrative connections only from the gateway's network, and nobody knows the current password."),
        dict(f="adm", t="gw", l="keylogger on a home PC captures the vault master password", k="A4 LastPass pattern", warn=True,
             d="Vault access is bound to managed devices and hardware keys; a typed secret alone is not enough (Section 43.10.3)."),
        dict(f="adm", t="gw", l="edit the session recording", k="A5 Evidence tampering", warn=True,
             d="The hash chain and signature no longer verify; recordings are written to append-only storage."),
    ]
    stepper("ch43-jit", "43.2", "Just-in-time elevation through PAM — normal, emergency activation and five attacks",
            "Five columns: the administrator on a privileged access workstation, the PAM broker, the approver, the vault and "
            "session gateway, and the target database. The first flow shows request, approval, a recorded session with an "
            "injected credential and rotation at the end. The second shows emergency activation without approval, with an alert and review. The "
            "third shows a stolen session, self-approval, a bypass attempt, a keylogger and evidence tampering, each refused.",
            cols, [("Just-in-time elevation", jit), ("Emergency activation", glass), ("Attacks", attacks)], play_label="Play the elevation")


def ch44():
    rows = ["Help-desk account phished", "Service account with a human-chosen password (Kerberoasting)",
            "Domain controller unpatched for CVE-2020-1472 (Zerologon)", "Synchronisation server compromised",
            "Cloud global administrator synchronised from AD", "Application builds LDAP filters by concatenation"]
    cards("ch44-ad-paths", "44.2", "Directory designs against six attack paths — choose a design",
          "Six attack paths evaluated for three directory designs: a flat Active Directory with a single administration "
          "model, a tiered administration model with privileged access workstations, and tiering combined with cloud-first "
          "practices (cloud-only administrators, just-in-time roles, managed service accounts, synchronisation hardened as "
          "tier 0). Only the last contains the synchronisation and cloud-administrator paths.",
          rows, [
              ("Flat AD", [
                  (B, "Help desk can reset any password, including Domain Admins: phishing one help-desk account is domain compromise."),
                  (B, "Any user requests a ticket for the SPN and cracks the weak password offline."),
                  (B, "An unauthenticated attacker on the network resets the DC's machine password: domain compromise."),
                  (B, "The server holds credentials to read and write both directories; compromise reaches the cloud."),
                  (B, "A compromise on premises becomes a compromise of the cloud tenant."),
                  (B, "Filter injection enumerates or bypasses accounts.")]),
              ("Tiered model + PAWs", [
                  (G, "Help desk resets tier-2 accounts only; tier-0 resets need tier-0 administrators (Lab 49)."),
                  (P, "Still crackable if the password is weak; tiering limits what the account can reach."),
                  (B, "Tiering does not help against an unauthenticated protocol flaw on the DC itself: patching does."),
                  (P, "Treated as tier 0 if the model covers it; often forgotten."),
                  (B, "Still a cross-boundary path if cloud admins are synchronised accounts."),
                  (P, "Directory side unchanged; application code still the problem.")]),
              ("Tiering + cloud-first", [
                  (G, "Same tier restriction, plus phishing-resistant sign-in for help-desk staff."),
                  (G, "Group managed service accounts with random, rotated passwords; AES-only Kerberos; detections on ticket requests."),
                  (P, "Patched within days and enforcement mode enabled; unauthenticated network access to DCs restricted — but only patching closes it."),
                  (G, "Synchronisation server treated and monitored as tier 0; least-privilege sync account; cloud sync agents where possible."),
                  (G, "Cloud administrators are cloud-only accounts with PIM; AD compromise does not grant tenant control."),
                  (G, "Applications use maintained libraries with escaping, or federate instead of binding to LDAP.")])],
          group_label="Directory design", tags={"bad": "compromise", "part": "limited", "good": "contained"},
          summary=["contained", "limited", "compromise"])


if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
