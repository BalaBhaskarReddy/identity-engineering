"""Interactive figure data for Part VI chapters 37-40A. Run: python3 publication/html/figures/src/part6_figs.py [chNN ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"


def ch37():
    rows = ["Identity", "Devices", "Networks", "Applications and workloads", "Data",
            "Visibility and analytics (cross-cutting)", "Automation and orchestration (cross-cutting)", "Governance (cross-cutting)"]
    cards("ch37-ztmm", "37.2", "Enterprise One against the CISA Zero Trust Maturity Model 2.0 — choose a stage",
          "Eight rows: the five pillars of CISA's Zero Trust Maturity Model 2.0 (identity, devices, networks, applications and "
          "workloads, data) and its three cross-cutting capabilities (visibility and analytics, automation and orchestration, "
          "governance). For each of the four stages - Traditional, Initial, Advanced, Optimal - the card describes what that "
          "stage looks like at Enterprise One. The descriptions are the book's illustration of the stages, not CISA's text.",
          rows, [
              ("Traditional", [
                  (B, "Passwords plus SMS codes; separate directories per system; access granted once and reviewed annually by spreadsheet."),
                  (B, "An asset list in a spreadsheet; corporate and personal laptops reach the same applications over VPN."),
                  (B, "One flat internal network behind a VPN concentrator; anything on the network is trusted."),
                  (B, "Applications reachable from the internal network; each does its own login, or none."),
                  (B, "Data classified on paper; access by file-share group with no expiry."),
                  (B, "Logs kept per system, searched after an incident."),
                  (B, "Accounts created and removed by tickets."),
                  (B, "Policies are documents, enforced by hand.")]),
              ("Initial", [
                  (P, "Single sign-on for most applications through C-01; MFA for everyone, phishing-resistant for administrators."),
                  (P, "Devices enrolled in management (C-31); compliance reported but not yet used in access decisions."),
                  (P, "VPN still in place; first segments separate payments from the office network."),
                  (P, "New applications federate to the IdP; legacy ones still rely on the network."),
                  (P, "Classification labels on the most sensitive stores; DLP in monitoring mode."),
                  (P, "Identity and network logs reach the SIEM (C-29) in a common schema."),
                  (P, "HR-driven joiner and leaver provisioning for the main applications (Chapter 41)."),
                  (P, "Access policy written down per application, reviewed twice a year.")]),
              ("Advanced", [
                  (P, "Passkeys for the workforce; risk-based step-up (Chapter 7); sessions revocable by event (Chapter 40A)."),
                  (P, "Device compliance is an input to every workforce decision; device certificates are TPM-backed (Chapter 31A)."),
                  (P, "Workforce web access through the identity-aware proxy C-19; VPN only for a shrinking legacy list; mesh mTLS inside clusters."),
                  (P, "Services authenticate each other with SPIFFE IDs and are authorized per call (AZ-06)."),
                  (P, "Attribute-based rules on classified data (AZ-05) enforced at the data layer."),
                  (P, "Detections correlate identity, device and network signals (ITDR)."),
                  (P, "Policies as code with tests (Chapter 25); provisioning and deprovisioning automated end to end."),
                  (P, "Exceptions have owners and expiry dates; certification campaigns are risk-based (Chapter 42).")]),
              ("Optimal", [
                  (G, "Continuous evaluation of user risk and authentication strength; standing privilege eliminated (Chapter 43)."),
                  (G, "Posture re-evaluated during sessions; a non-compliant device loses access within minutes (Chapter 40)."),
                  (G, "No implicit network trust anywhere; every flow, east-west and north-south, authorized by identity."),
                  (G, "Every application behind a PEP with central policy and decision logs; no application trusts the network."),
                  (G, "Access decided per request from data attributes and purpose; data flows monitored and limited."),
                  (G, "Signals drive automated response: SSF events revoke sessions across the estate (Chapter 40A)."),
                  (G, "Policy changes, revocation and recovery are automated, tested and audited."),
                  (G, "Policy is measured: coverage, exceptions and drift are reported to the risk committee.")])],
          group_label="Maturity stage", tags={"bad": "traditional", "part": "in progress", "good": "optimal"},
          summary=["optimal", "in progress", "traditional"])


def ch38():
    cols = [("sub", "Subject + device", "employee laptop"), ("pep", "PEP", "access proxy C-19"),
            ("pa", "Policy administrator", "session control"), ("pe", "Policy engine", "C-15, trust algorithm"),
            ("src", "Data sources", "IdM, CDM, TI, logs")]
    grant = [
        dict(f="sub", t="pep", l="request ops-console (device cert + ID token)", k="1 Request",
             d="An analyst on a managed laptop opens the operations console. The PEP authenticates the device certificate and the user's ID token; it knows who and on what, but has decided nothing."),
        dict(f="pep", t="pa", l="access request: subject, device, resource", k="2 Ask the PA",
             d="The PEP forwards the request on the control plane. In SP 800-207 the PE and PA together form the policy decision point."),
        dict(f="pa", t="pe", l="evaluate", k="3 Ask the PE",
             d="The PA asks the policy engine for a decision about this subject, device and resource, now."),
        dict(f="pe", t="src", l="HR status, groups, posture, IP reputation, recent denials", k="4 Gather inputs",
             d="ID management: active, in ops-console. CDM: managed, compliant, posture 10 minutes old. Threat intelligence: address clean. Activity log: no recent denials.",
             m="subject.hr_status=active  subject.aal=2\ndevice.managed=true compliant=true posture_age=600s\nenv.ip_reputation=clean recent_denials=0"),
        dict(f="pe", t="pe", l="trust algorithm: criteria-based, contextual", k="5 Decide",
             d="Every criterion holds and AAL2 suffices for a confidential resource: grant, with a 30-minute session lifetime. The decision and its inputs are logged."),
        dict(f="pe", t="pa", l="grant, ttl 1800 s", k="6 Decision", d="The PE returns grant with reasons (none) and a session lifetime chosen by resource sensitivity. It keeps no session state; the PA does."),
        dict(f="pa", t="pep", l="per-session credential bound to subject, device, resource", k="7 Configure the PEP",
             d="The PA issues a signed session credential for this PEP only and opens the path. Nothing else on the network has become reachable."),
        dict(f="pep", t="sub", l="200 OK - session admitted", k="8 Enforce",
             d="Each request presents the session credential; the PEP checks signature, binding and expiry. After 30 minutes the PEP sends the subject back through the PA."),
    ]
    revoke = [
        dict(f="sub", t="pep", l="requests on the live session", k="1 Session in use",
             d="The session from the first flow is in use; the PEP admits each request with the session credential."),
        dict(f="src", t="pa", l="CAEP device-compliance-change: not-compliant", k="2 Signal", warn=True,
             d="Device management reports that endpoint protection stopped on the laptop. The signal arrives at the PA (Chapter 40A carries it as a SET)."),
        dict(f="pa", t="pe", l="re-evaluate every live session of the subject", k="3 Re-evaluate",
             d="The PA does not decide itself: it asks the PE again with the new posture."),
        dict(f="pe", t="pa", l="deny: device is not compliant", k="4 New decision"),
        dict(f="pa", t="pep", l="tear down session", k="5 Revoke",
             d="The PA tells the PEP to end the session. The PEP refuses the next request even though the credential has not expired."),
        dict(f="sub", t="pep", l="next request", k="6 Refused", warn=True,
             d="403 with a reason the help desk can act on. When the device is compliant again, a new request starts at step 1 of the first flow."),
    ]
    stepper("ch38-pe-pa-pep", "38.2", "SP 800-207 components in action — a grant, then re-evaluation and revocation",
            "Five columns: subject and device, policy enforcement point, policy administrator, policy engine and data sources. "
            "The first flow shows a request, the policy engine gathering identity, device, threat and activity inputs, a grant "
            "with a session lifetime, and the policy administrator configuring the PEP with a bound session credential. The "
            "second flow shows a device-compliance signal leading to re-evaluation and the PEP tearing the session down.",
            cols, [("Grant", grant), ("Re-evaluate and revoke", revoke)], play_label="Play the decision")


def ch39():
    rows = ["Stolen password and MFA fatigue (Uber, 2022)", "Exploited remote-access appliance (Ivanti, 2024)",
            "Malware on a managed laptop scans internal hosts", "Contractor needs one application",
            "Compromised service inside a cluster calls the ledger", "Volumetric DDoS against public endpoints"]
    cards("ch39-access-models", "39.2", "Four network access architectures against six situations — choose an architecture",
          "Six situations evaluated for four architectures: a VPN onto a flat network, a VPN with network segmentation, "
          "zero trust network access through an identity-aware proxy, and the proxy combined with identity-based "
          "microsegmentation inside. Later architectures contain more situations, but none of them removes the need for "
          "edge DDoS protection.",
          rows, [
              ("VPN, flat network", [
                  (B, "Once the push is accepted the attacker is on the network and can reach every internal host it can find."),
                  (B, "The appliance is the perimeter: its compromise exposes credentials and the network behind it."),
                  (B, "Every host and port is reachable; scanning succeeds."),
                  (B, "The contractor gets the whole network to use one application."),
                  (B, "Anything in the cluster can call the ledger."),
                  (P, "Edge DDoS protection still works - it is independent of the access model.")]),
              ("VPN + segmentation", [
                  (P, "The attacker reaches the user's segment; other segments need a second foothold."),
                  (B, "The appliance still terminates trust; segments reachable from the VPN pool are exposed."),
                  (P, "Scanning is limited to the segment, which is still large."),
                  (P, "A contractor segment helps, if someone maintains it."),
                  (P, "Network policy narrows reachability but cannot tell a compromised ledger client from the real one."),
                  (P, "Unchanged: the edge still needs DDoS protection.")]),
              ("ZTNA / identity-aware proxy", [
                  (P, "Device certificate and posture are required too: a password plus an approved push from an unmanaged machine is not enough; on a managed one, per-app policy limits it."),
                  (P, "No inbound VPN appliance; the proxy is itself an internet-facing system that must be patched and monitored."),
                  (G, "Applications are not network-reachable from the laptop; only the proxy is."),
                  (G, "Per-application policy: the contractor sees one application."),
                  (B, "The proxy governs users, not service-to-service calls inside the cluster."),
                  (P, "Unchanged: the proxy's own endpoints need DDoS protection at the edge.")]),
              ("Proxy + identity microsegmentation", [
                  (G, "Per-app, per-session decisions with device posture; the session is revocable by signal (Chapter 40)."),
                  (P, "Smaller blast radius, but any internet-facing component still needs patching within days (Section 39.10.3)."),
                  (G, "Nothing reachable except through a PEP; scans find nothing to talk to."),
                  (G, "One application, one policy, one review."),
                  (G, "Mesh policy admits only payments-api's SPIFFE ID for POST /entries (Lab 30)."),
                  (P, "Unchanged: Zero Trust does not replace DDoS protection or edge filtering.")])],
          group_label="Architecture", tags={"bad": "exposed", "part": "limited", "good": "contained"},
          summary=["contained", "limited", "exposed"])


def ch40():
    cols = [("usr", "User + device", "laptop, browser"), ("rs", "Application / API", "PEP, CAE-aware"),
            ("idp", "IdP / AS", "C-01"), ("pdp", "Policy", "C-15, device-aware"), ("sig", "Signal sources", "UEM C-31, risk C-05")]
    device = [
        dict(f="usr", t="rs", l="request with access token (AAL2, device LT-4411)", k="1 Normal use",
             d="The session was admitted at sign-in: managed, compliant laptop, AAL2, low risk."),
        dict(f="sig", t="rs", l="device-compliance-change: not-compliant", k="2 Signal", warn=True,
             d="Endpoint protection stops on the laptop. Device management emits a CAEP event to its receivers (Chapter 40A)."),
        dict(f="rs", t="pdp", l="re-evaluate session: posture changed", k="3 Re-evaluate",
             d="The application does not wait for the token to expire: it asks the policy again with current posture."),
        dict(f="pdp", t="rs", l="deny: endpoint protection is not healthy", k="4 Decision"),
        dict(f="rs", t="usr", l="401 invalid_token - session ended", k="5 Enforce",
             d="The next request fails. The user sees why and what to do: restore endpoint protection, then sign in again."),
        dict(f="usr", t="idp", l="sign-in after remediation", k="6 Recovery",
             d="Once device management reports compliance, a new sign-in and a new evaluation succeed. The old session stays dead."),
    ]
    risk = [
        dict(f="usr", t="rs", l="request with access token", k="1 Normal use", d="Same session as before."),
        dict(f="sig", t="rs", l="risk-level-change: USER MEDIUM", k="2 Signal", warn=True,
             d="The risk engine sees the session used from a new network shortly after an unusual sign-in attempt elsewhere."),
        dict(f="rs", t="pdp", l="re-evaluate: risk medium, sensitive app", k="3 Re-evaluate"),
        dict(f="pdp", t="rs", l="step_up, acr_values=aal2 (fresh)", k="4 Decision",
             d="Medium risk on a sensitive application: not a sign-out, but proof that the user is present."),
        dict(f="rs", t="usr", l='401 error="insufficient_user_authentication"', k="5 Challenge",
             d="RFC 9470 challenge with acr_values (and max_age). The client knows exactly what to ask the IdP for.",
             m='WWW-Authenticate: Bearer error="insufficient_user_authentication",\n  error_description="fresh authentication required", acr_values="aal2", max_age="0"'),
        dict(f="usr", t="idp", l="re-authenticate with passkey", k="6 Step-up",
             d="The user approves with the device-bound passkey; the IdP issues a new token with a fresh auth_time."),
        dict(f="usr", t="rs", l="retry with the new token", k="7 Resume",
             d="The policy now allows; if the risk engine had said HIGH, the decision would have been deny and the IdP would have revoked the session."),
    ]
    stepper("ch40-reevaluation", "40.2", "Continuous evaluation in a live session — a device falls out of compliance, then risk rises",
            "Five columns: user and device, the application acting as enforcement point, the identity provider, the policy and "
            "the signal sources. In the first flow a device-compliance event makes the application re-evaluate and end the "
            "session. In the second a medium risk signal produces an RFC 9470 step-up challenge, the user re-authenticates and "
            "the request resumes.", cols, [("Device falls out of compliance", device), ("Risk rises", risk)],
            play_label="Play the session")


def ch40a():
    cols = [("src", "Event source", "IdP C-01, IGA C-11"), ("tx", "Transmitter", "Shared Signals hub C-30"),
            ("rx", "Receiver", "access proxy C-19"), ("app", "Receiver state", "sessions, tokens")]
    push = [
        dict(f="src", t="tx", l="leaver: disable u-2001, revoke sessions", k="1 Cause",
             d="The leaver workflow of FS-08 disables the account in C-01; C-01 reports it to the hub."),
        dict(f="tx", t="tx", l="build SET: session-revoked, sub_id email, txn", k="2 Build the SET",
             d="One SET per stream that requested the event and covers the subject. Signed ES256 with typ secevent+jwt; no exp, no sub.",
             m='{"iss":"https://signals.enterprise-one.example","jti":"6b1f...","iat":1795400000,\n "aud":"https://iap.enterprise-one.example","txn":"8c2e...",\n "sub_id":{"format":"email","email":"u-2001@enterprise-one.example"},\n "events":{"https://schemas.openid.net/secevent/caep/event-type/session-revoked":\n   {"event_timestamp":1795400000,"initiating_entity":"policy"}}}'),
        dict(f="tx", t="rx", l="POST application/secevent+jwt (RFC 8935)", k="3 Push",
             d="To the endpoint_url the receiver registered, with the authorization header it supplied."),
        dict(f="rx", t="rx", l="typ, alg, kid, signature, iss, aud, sub_id", k="4 Validate before acknowledging",
             d="RFC 8935: the recipient validates and persists the SET before it returns success. A SET it cannot validate gets 400 with an error code."),
        dict(f="rx", t="tx", l="202 Accepted", k="5 Acknowledge"),
        dict(f="rx", t="app", l="end every session of u-2001", k="6 Act",
             d="The proxy deletes the subject's sessions; the next request goes to sign-in, which fails because the account is disabled."),
    ]
    poll = [
        dict(f="tx", t="tx", l="queue SET for stream (poll)", k="1 Queue",
             d="Receivers that cannot expose an endpoint use poll delivery (RFC 8936); the transmitter supplied the poll URL when the stream was created."),
        dict(f="rx", t="tx", l='POST {"maxEvents":10,"returnImmediately":true}', k="2 Poll"),
        dict(f="tx", t="rx", l='{"sets":{jti: SET, ...},"moreAvailable":false}', k="3 Batch"),
        dict(f="rx", t="rx", l="validate each SET", k="4 Validate", d="Same checks as push."),
        dict(f="rx", t="tx", l='POST {"ack":[jti...],"setErrs":{...}}', k="5 Acknowledge in the next poll",
             d="Acknowledged SETs may be discarded by the transmitter; unacknowledged ones may be redelivered, so the receiver de-duplicates by jti."),
        dict(f="rx", t="app", l="apply events in timestamp order", k="6 Act"),
    ]
    attacks = [
        dict(f="tx", t="rx", l="forged session-revoked (attacker's key)", k="A1 Forged SET", warn=True,
             d="Signature does not verify against the transmitter's JWKS: 400 invalid_key. Without this check, anyone could sign users out en masse."),
        dict(f="tx", t="rx", l="SET for another receiver's audience", k="A2 Wrong audience", warn=True,
             d="400 invalid_audience: a SET meant for one relying party must not act at another."),
        dict(f="tx", t="rx", l="POST without the agreed Authorization header", k="A3 Unauthenticated push", warn=True,
             d="400 authentication_failed. The push URL is not a secret; the header and the signature are the controls."),
        dict(f="tx", t="rx", l="same jti delivered twice", k="A4 Redelivery",
             d="Acknowledged, not reprocessed. Redelivery is normal in poll mode, so idempotence is a requirement, not an optimisation."),
        dict(f="rx", t="tx", l="add subject for an arbitrary user", k="A5 Harvesting", warn=True,
             d="SSF warns that add-subject requests can be used to learn about users. The transmitter treats them as expressions of interest and checks it may share."),
    ]
    stepper("ch40a-ssf-delivery", "40A.2", "Delivering a CAEP event over SSF — push, poll, and five attacks",
            "Four columns: the event source, the transmitter, the receiver and the receiver's session state. The push flow "
            "builds a signed session-revoked SET, posts it, validates it before acknowledging and ends the sessions. The poll "
            "flow fetches a batch, validates and acknowledges in the next request. The attack flow shows a forged SET, a wrong "
            "audience, an unauthenticated push, a redelivered SET and subject harvesting.",
            cols, [("Push (RFC 8935)", push), ("Poll (RFC 8936)", poll), ("Attacks", attacks)], play_label="Play the delivery")


if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
