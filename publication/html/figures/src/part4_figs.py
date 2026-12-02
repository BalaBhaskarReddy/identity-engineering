"""Interactive figure data for Part IV chapters 21-28. Run: python3 publication/html/figures/src/part4_figs.py [chNN ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"
MODEL_TAGS = {"bad": "wrong decision", "part": "workaround", "good": "right decision"}
MODEL_SUM = ["right", "workaround", "wrong"]


def ch21():
    rows = ["Teller reads any account in own branch", "Customer reads own statement", "Customer's adviser reads statements",
            "Approver approves a colleague's 25,000 EUR payment", "Analyst reads confidential data only from a managed device",
            "Leaver loses all access on termination"]
    cards("ch21-models", "21.2", "One set of questions, five authorization designs — choose a design",
          "Six Enterprise One authorization questions evaluated by access control lists, RBAC, ABAC, ReBAC and the combined "
          "design. Each single model gets at least one question wrong or needs a workaround; the combined design answers all six.",
          rows, [
              ("Access control lists", [
                  (P, "Possible only by writing an entry for every account into every teller's list, and rewriting them when tellers move."),
                  (G, "One entry per account for its owner: simple and exact."),
                  (P, "The customer adds the adviser to each account's list by hand; nothing expires or follows new accounts."),
                  (B, "An ACL cannot say 'anyone with the role except the initiator, at AAL3 above a threshold'."),
                  (B, "ACLs name principals, not conditions; device and classification are invisible."),
                  (B, "Entries are scattered over millions of objects; finding and removing every one is a project.")]),
              ("RBAC", [
                  (G, "Role teller-branch-12 grants read on branch-12 accounts: what roles are for."),
                  (B, "A role per customer account is role explosion; a shared 'customer' role lets every customer read every statement."),
                  (B, "No role expresses 'adviser for this customer only'."),
                  (P, "The approver role is right, but RBAC cannot see the initiator of this payment or the AAL; dynamic SoD on an instance needs extra logic."),
                  (B, "Roles do not know which device the request came from."),
                  (G, "Remove the role assignments and access is gone everywhere the roles are used.")]),
              ("ABAC", [
                  (G, "subject.branch == resource.branch, with the teller job-function attribute."),
                  (G, "subject.id == resource.owner."),
                  (P, "Needs an attribute listing each customer's advisers on every account; relationships squeezed into attributes go stale."),
                  (G, "Role attribute, subject.id != resource.initiator, and acr == aal3 when amount >= 25,000 (illustrative)."),
                  (G, "resource.classification == confidential requires device.managed and subject.clearance."),
                  (G, "employment_status != active denies everything, if the attribute feed is fresh.")]),
              ("ReBAC", [
                  (P, "Model branch membership as relationships: works, but this is a role in disguise."),
                  (G, "account#owner@customer, and statement inherits from its account."),
                  (G, "account#viewer@adviser granted by the owner, removable by the owner: what ReBAC is for."),
                  (P, "Relationships show who is approver; amount, AAL and the initiator check need conditions (caveats) or another model."),
                  (B, "Device posture is not a relationship."),
                  (P, "Every relationship tuple naming the leaver must be deleted; one missed tuple is residual access.")]),
              ("Combined PDP (Enterprise One)", [
                  (G, "RBAC from IGA-governed groups (AZ-04)."),
                  (G, "Ownership checked by the PDP from the account record (AZ-02)."),
                  (G, "Relationship store C-16 answers the adviser question (AZ-03)."),
                  (G, "C-15 policy combines role, separation of duties and AAL (AZ-13)."),
                  (G, "ABAC on classification and device posture (AZ-05)."),
                  (G, "Leaver event removes group memberships and relationship tuples and revokes sessions (Chapter 19).")])],
          group_label="Authorization design", tags=MODEL_TAGS, summary=MODEL_SUM)


SOD_TAGS = {"bad": "not prevented", "part": "partial", "good": "control holds"}


def ch22():
    rows = ["Auditor is also an approver", "Initiate and approve in one session", "Initiate Monday, approve own payment Tuesday",
            "Hierarchy edit makes an auditor a supervisor", "Two colleagues collude", "Only one approver on duty (emergency)"]
    cards("ch22-sod", "22.2", "Separation-of-duty controls against six audit questions — choose a control",
          "Four separation-of-duty designs: none, static SoD, dynamic SoD, and dynamic SoD plus object-level checks at the "
          "policy decision point. Only the last stops an initiator approving their own payment in a later session; none stops collusion.",
          rows, [
              ("No SoD", [
                  (B, "Nothing stops one person holding both roles."),
                  (B, "Same person, same session, both steps."),
                  (B, "Same person, two days, both steps."),
                  (B, "Edits to the hierarchy are not checked."),
                  (B, "Two people can always agree to defraud."),
                  (P, "Anyone available can approve; no evidence that it was an emergency.")]),
              ("Static SoD (assignment)", [
                  (G, "Assignment refused, including through inherited roles."),
                  (G, "If initiator and approver are an SSD pair, no one holds both."),
                  (P, "Blocked only if no one may ever hold both roles, which small teams cannot afford."),
                  (G, "Blocked if SSD is re-checked when the hierarchy changes (Lab 10 does)."),
                  (B, "SoD separates duties between people; it cannot stop two of them colluding."),
                  (B, "Strict SSD leaves no approver; teams invent shared accounts. Needs a break-glass role.")]),
              ("Dynamic SoD (activation)", [
                  (B, "DSD constrains sessions, so an auditor-approver can exist and switch hats."),
                  (G, "Activating approver while initiator is active is refused."),
                  (B, "Two sessions, each legal: RBAC sees roles, not the payment."),
                  (B, "Assignments are not re-checked; only activation is."),
                  (B, "Not addressed."),
                  (G, "A cover analyst holds both roles and uses one at a time.")]),
              ("DSD + object-level check at the PDP", [
                  (G, "Keep SSD for this pair: approvers are never auditors."),
                  (G, "Refused by DSD, and again by the object check."),
                  (G, "C-15 reads the payment record: initiator == subject, so deny (AZ-13)."),
                  (G, "SSD re-check on hierarchy edits, plus PDP-side role checks per request."),
                  (P, "Not prevented, but limited: four-eyes above a threshold, and decision logs feed collusion analytics."),
                  (P, "A break-glass role with time limit, alert and post-use review; the object check still applies.")])],
          group_label="Separation-of-duty control", tags=SOD_TAGS, summary=["control holds", "partial", "not prevented"])


def ch23():
    cols = [("u", "Approver", "operations console"), ("pep", "PEP", "payments service"), ("pip", "PIPs", "HR, devices, records"),
            ("pdp", "PDP", "C-15 OPA"), ("idp", "IdP", "C-01 step-up")]
    normal = [
        dict(f="u", t="pep", l="approve pay-889 (AAL2 token)", k="1 Request",
             d="The approver asks to approve payment pay-889. The access token says acr=aal2: she signed in with a passkey this morning.",
             m="POST /payments/pay-889/approve\nAuthorization: Bearer eyJ... (acr=aal2, roles=[payments-approver])"),
        dict(f="pep", t="pep", l="validate token", k="2 Subject attributes from the token",
             d="The PEP validates the token (Chapter 12A) and takes sub, roles and acr from it: authentication context only the IdP can assert."),
        dict(f="pep", t="pip", l="payment record, HR, device", k="3 Resource and environment attributes", warn=True,
             d="Attack point: the amount and initiator come from the payment record, not the request body. HR says active (as of 1 h ago, limit 24 h); device management says managed and compliant (10 min, limit 1 h).",
             m='{"amount_eur": 25000, "initiator": "u-1002"}  {"employment_status": "active"}  {"managed": true, "compliant": true}'),
        dict(f="pep", t="pdp", l="decide(subject, approve, payment, context)", k="4 Ask the PDP",
             d="The PEP sends the four-input request to C-15, which evaluates data.e1.abac.decision."),
        dict(f="pdp", t="pep", l="deny + obligation step_up:aal3", k="5 Deny with an obligation",
             d="Role present, not the initiator, but 25,000 EUR needs AAL3. Only authentication strength is missing, so the decision carries the obligation step_up:aal3.",
             m='{"allow": false, "reasons": ["AAL3 required at or above 25000 EUR"], "obligations": ["step_up:aal3"]}'),
        dict(f="pep", t="idp", l="step-up: acr_values=aal3", k="6 Fulfil the obligation",
             d="The console sends the approver to re-authenticate with her hardware security key (Chapter 7)."),
        dict(f="idp", t="pep", l="new token acr=aal3", k="7 Fresh authentication context",
             d="A new token arrives with acr=aal3 and a fresh auth_time."),
        dict(f="pep", t="pdp", l="decide again", k="8 Permit",
             d="Same request, new subject attribute: permit. The PEP logs subject, resource, decision, reasons and the policy bundle version, then approves."),
    ]
    attack = [
        dict(f="u", t="pep", l="approve pay-889, body says 20 EUR", k="1 Forged attribute", warn=True,
             d="Attack point: the request body claims the payment is for 20 EUR, below the AAL3 threshold.",
             m='POST /payments/pay-889/approve\n{"amount_eur": 20}'),
        dict(f="pep", t="pep", l="ignore body attributes", k="2 Facts come from authorities",
             d="The PEP never copies resource attributes from the request it is authorizing."),
        dict(f="pep", t="pip", l="payment record: 25,000 EUR", k="3 Record wins",
             d="The record says 25,000 EUR. The forged amount has no effect."),
        dict(f="pep", t="pip", l="HR record 3 days old", k="4 Stale attribute", warn=True,
             d="Attack point: the HR attribute cache for this user is 3 days old, beyond the 24 h limit. A leaver could hide behind a stale cache."),
        dict(f="pep", t="pep", l="deny: attributes stale", k="5 Fail closed",
             d="Missing or stale attributes deny without consulting the PDP. The deny reason is logged; the user is told to retry later or contact support."),
    ]
    stepper("ch23-abac", "23.2", "ABAC evaluation of a payment approval, with step-up — and with forged and stale attributes",
            "Five columns: the approver, the PEP in the payments service, the policy information points, the PDP and the IdP. "
            "In the normal flow the PEP gathers attributes from authorities, the PDP denies with a step-up obligation, the approver "
            "steps up to AAL3 and the second decision permits. In the attack flow a forged amount is ignored and a stale HR attribute causes a deny.",
            cols, [("Step-up flow", normal), ("Forged and stale attributes", attack)], play_label="Play the decision")


def ch24():
    cols = [("svc", "Service", "statements API"), ("chk", "Check engine", "C-16 OpenFGA"), ("model", "Model", "rewrite rules"),
            ("tup", "Tuple store", "relationships")]
    ravi = [
        dict(f="svc", t="chk", l="check(user:ravi, can_view, statement:s-2026-10)", k="1 The question",
             d="The statements service asks whether Ravi may view statement s-2026-10. It sends identifiers, not attributes."),
        dict(f="chk", t="model", l="statement.can_view = can_view_statements from account", k="2 Rewrite: tuple-to-userset",
             d="The model says: you can view a statement if you can view statements on its account. The engine needs the statement's account."),
        dict(f="chk", t="tup", l="read statement:s-2026-10#account", k="3 Follow the object link",
             d="One tuple: account:a-100 is the account of this statement.", m="statement:s-2026-10#account@account:a-100"),
        dict(f="chk", t="model", l="account.viewer = (owner or delegate) but not blocked", k="4 Rewrite: union and exclusion",
             d="can_view_statements is viewer, which is the union of owner and delegate, minus anyone blocked. Branches are evaluated concurrently."),
        dict(f="chk", t="tup", l="owner@user:ravi? none", k="5 Branch: owner",
             d="No owner tuple for Ravi. The union continues with delegate."),
        dict(f="chk", t="tup", l="delegate: household:h-7#member", k="6 Branch: delegate is a userset",
             d="The delegate relation contains a userset: every member of household h-7. Is Ravi a member?",
             m="account:a-100#delegate@household:h-7#member\nhousehold:h-7#member@user:ravi"),
        dict(f="chk", t="tup", l="blocked@user:ravi? none", k="7 Exclusion", warn=True,
             d="Attack point: exclusion must prove a negative. Engines and models get this wrong more often than unions (CVE-2024-31452 affected models with exclusion or intersection)."),
        dict(f="chk", t="svc", l="allowed: true", k="8 Permit by a path",
             d="Path: user:ravi -> member of household:h-7 -> delegate of account:a-100 -> account of statement:s-2026-10. Revoking means cutting this path."),
    ]
    mei = [
        dict(f="svc", t="chk", l="check(user:mei, can_view_statements, account:a-100, ctx)", k="1 The question with context",
             d="The service passes current_time in the request context, because the adviser's tuple carries a condition.",
             m='context: {"current_time": "2026-12-02T00:00:00Z"}'),
        dict(f="chk", t="model", l="viewer = (owner or delegate) but not blocked", k="2 Rewrite",
             d="Same rule as before; now the delegate branch matters."),
        dict(f="chk", t="tup", l="delegate@user:mei with not_expired", k="3 A conditional tuple",
             d="Asha shared the account with Mei for 30 days from 1 November 2026.",
             m='account:a-100#delegate@user:mei  condition not_expired {grant_time: 2026-11-01T00:00:00Z, grant_duration: 720h}'),
        dict(f="chk", t="model", l="current_time < grant_time + grant_duration ?", k="4 Evaluate the condition", warn=True,
             d="2 December is after 1 December: the condition is false, so this tuple contributes nothing. Nobody had to remember to delete it."),
        dict(f="chk", t="svc", l="allowed: false", k="5 Deny: no path",
             d="No other path reaches Mei. Delegations with built-in expiry are the safest kind (Chapter 28)."),
    ]
    stepper("ch24-check", "24.2", "Evaluating a relationship check by walking the graph",
            "Four columns: the calling service, the check engine, the authorization model and the tuple store. In the first mode the engine "
            "follows the statement to its account, evaluates owner or delegate, finds Ravi through his household's member userset and confirms "
            "he is not blocked. In the second mode the adviser's delegation tuple carries an expiry condition that is false, so the check is denied.",
            cols, [("Household member", ravi), ("Adviser after expiry", mei)], play_label="Walk the graph")


def ch25():
    rows = ["Fraud hold (deny) vs owner may transfer (permit)", "No rule applies", "Break-glass permit vs separation-of-duty deny",
            "A rule errors on a missing attribute", "Two teams add overlapping permits", "A broad permit is added by mistake"]
    tags = {"bad": "unsafe outcome", "part": "depends", "good": "intended outcome"}
    cards("ch25-combining", "25.2", "The same rules under four combining approaches — choose an approach",
          "Six conflicting-rule situations evaluated under deny-overrides, permit-overrides, first-applicable and Cedar's "
          "forbid-wins with default deny. Permit-overrides lets one mistaken permit override every deny; first-applicable makes "
          "rule order a security property.", rows, [
              ("Deny-overrides", [
                  (G, "Deny wins: the hold stops the transfer."),
                  (P, "Result is NotApplicable: safe only if every PEP maps it to deny."),
                  (G, "Deny wins; break-glass must be modelled as a narrower rule the deny excludes."),
                  (G, "An erroring deny rule yields Indeterminate, never Permit; the PEP denies."),
                  (G, "Harmless: both permit the same requests."),
                  (G, "Existing denies still hold; the mistake widens only where nothing denies.")]),
              ("Permit-overrides", [
                  (B, "Any permit wins: the owner transfers despite the fraud hold."),
                  (P, "NotApplicable again; the PEP must deny."),
                  (B, "Any permit wins, so every break-glass permit defeats every SoD rule, not just in emergencies."),
                  (B, "An erroring deny rule is ignored as soon as any permit applies: the hold is lost."),
                  (G, "Harmless."),
                  (B, "One mistaken permit overrides every deny in the policy set.")]),
              ("First-applicable", [
                  (P, "Correct only if the hold rule is ordered before the owner rule; a reordering flips it."),
                  (P, "NotApplicable; the PEP must deny."),
                  (P, "Depends on order; reviewers must read the whole list to know."),
                  (P, "Indeterminate at the first rule stops evaluation."),
                  (G, "Harmless, though order may hide one of them."),
                  (B, "If inserted near the top, it wins over everything below.")]),
              ("Cedar: forbid wins, default deny", [
                  (G, "forbid overrides permit: the hold wins."),
                  (G, "No permit means deny; no extra PEP logic needed."),
                  (G, "Deny, unless the forbid's condition explicitly excludes the break-glass principal: the exception is visible in review."),
                  (P, "An erroring policy is skipped and reported: an erroring forbid does not deny, so forbids must be written defensively."),
                  (G, "Harmless."),
                  (G, "Every forbid still holds; analysis tools can show what the new permit adds.")])],
          group_label="Combining approach", tags=tags, summary=["intended", "depends", "unsafe"])


def ch26():
    rows = ["Attribute rules with thresholds and context", "Relationship graphs at scale", "Analysability and validation",
            "Non-authorization policy (admission, IaC checks)", "Standard PEP-to-PDP interface", "In-process latency"]
    tags = {"bad": "poor fit", "part": "possible", "good": "strong fit"}
    cards("ch26-engines", "26.1", "Four engine families against six requirements — choose an engine",
          "OPA with Rego, Cedar, XACML engines and Zanzibar-style relationship engines compared on attribute rules, relationship "
          "graphs, analysability, non-authorization policy, standard PEP interfaces and in-process latency. No family wins everywhere; "
          "Enterprise One combines a rule engine with a relationship engine behind one decision API.", rows, [
              ("OPA / Rego", [
                  (G, "Any JSON input; arithmetic, sets, comparisons; Lab 11 and Lab 13."),
                  (P, "Relationship data must be shipped in bundles or fetched from a PIP; large graphs do not fit."),
                  (P, "opa test, coverage and strict checks; undefined values make some properties hard to prove."),
                  (G, "Kubernetes admission, Terraform plans, configuration checks: one language for all."),
                  (P, "REST API is OPA's own; put an AuthZEN service in front (Lab 15)."),
                  (G, "Go library or WebAssembly in-process; sidecar on loopback in about half a millisecond (lab measurement).")]),
              ("Cedar", [
                  (G, "permit/forbid over principal, action, resource and context; Lab 14."),
                  (P, "Entity hierarchies per request work for local structure, not global graphs."),
                  (G, "Schema validation, formally verified semantics, analysis tools; validator caught the skip-on-error trap."),
                  (B, "Designed only for authorization."),
                  (P, "Behind an AuthZEN service, or Amazon Verified Permissions' own API."),
                  (G, "Rust library with bindings; about 30 microseconds per decision through cedarpy (lab measurement).")]),
              ("XACML engine", [
                  (G, "The original attribute language, with obligations and combining algorithms."),
                  (P, "Through PIPs only."),
                  (P, "Depends on the product's tooling."),
                  (P, "Possible, rarely done."),
                  (G, "XACML defines its own request/response context; REST and JSON profiles exist."),
                  (B, "Mostly central servers; XML processing costs.")]),
              ("OpenFGA / SpiceDB", [
                  (P, "Conditions and caveats cover simple limits such as expiry; not a rule engine."),
                  (G, "Built for it: tuples, inheritance, reverse queries, consistency tokens (Lab 12)."),
                  (P, "Model tests; reasoning is about graphs, not rules."),
                  (B, "Not applicable."),
                  (P, "Own APIs; an AuthZEN service can front them."),
                  (B, "Stateful servers; network calls by design.")])],
          group_label="Engine family", tags=tags, summary=["strong fit", "possible", "poor fit"])


def ch27():
    cols = [("pep", "PEP", "accounts service"), ("pdp", "PDP", "AuthZEN service"), ("pip", "PIP", "systems of record"),
            ("eng", "Engines", "Cedar + OPA shadow"), ("log", "Decision log", "C-38 to SIEM")]
    normal = [
        dict(f="pep", t="pep", l="transfer from a-200", k="1 Intercept",
             d="The accounts service receives a transfer request for account a-200 from customer c-1 with an AAL2 token. It maps the route to action transfer on resource Account a-200."),
        dict(f="pep", t="pdp", l="POST /access/v1/evaluation (X-Request-ID)", k="2 Ask in AuthZEN shape",
             d="Identifiers for subject and resource, the action name, and request context (amount, acr). A request identifier is generated for correlation.",
             m='{"subject":{"type":"Customer","id":"c-1"},"action":{"name":"transfer"},\n "resource":{"type":"Account","id":"a-200"},"context":{"amount":10,"acr":"aal2"}}'),
        dict(f="pdp", t="pdp", l="authenticate PEP, validate shape", k="3 Gate the PDP", warn=True,
             d="Attack point: an unauthenticated PDP is an oracle that maps the policy. Unknown PEPs get 401; malformed requests get 400."),
        dict(f="pdp", t="pip", l="load account a-200", k="4 Context enrichment", warn=True,
             d="Attack point: owner, delegates, frozen flag and limit come from the account record. Any properties the caller sent are discarded.",
             m='{"owner":"c-1","delegates":[],"frozen":true,"branch":"b-12","transfer_limit":5000}'),
        dict(f="pdp", t="eng", l="Cedar decide; OPA shadow", k="5 Evaluate",
             d="Cedar: owner-transfer permits but frozen-no-transfer forbids, so deny. OPA evaluates the same facts in shadow and agrees; a disagreement would be flagged."),
        dict(f="pdp", t="log", l="decision record", k="6 Evidence",
             d="Decision and request identifiers, PEP name, subject and resource identifiers, deny, determining policy frozen-no-transfer, Cedar policy hash, OPA bundle revision, shadow result. No personal properties."),
        dict(f="pdp", t="pep", l='{"decision": false} + same X-Request-ID', k="7 Enforce",
             d="The PEP checks the echoed request identifier and treats anything other than decision true as deny. The transfer is refused with a generic message."),
    ]
    outage = [
        dict(f="pep", t="pep", l="transfer from a-100", k="1 Intercept", d="Same request shape, different account."),
        dict(f="pep", t="pdp", l="POST /access/v1/evaluation", k="2 PDP unreachable", warn=True,
             d="Connection refused or timeout after the route's budget. No decision exists."),
        dict(f="pep", t="pep", l="transfer: fail closed", k="3 Documented fail mode",
             d="AP-07: writes, payments and privileged actions fail closed. The PEP denies and emits a fail-closed event."),
        dict(f="pep", t="pep", l="read: fail open only if listed", k="4 Degraded reads", warn=True,
             d="Attack point: if reads are listed as fail-open, an attacker who can slow the PDP can read. Enterprise One prefers local replicas with the last good bundle to fail-open."),
        dict(f="pep", t="log", l="fail-mode event", k="5 Evidence", d="Fail-open and fail-closed events are security telemetry, alerted in the SIEM."),
    ]
    stepper("ch27-pep-pdp", "27.2", "One request through PEP, PDP, PIP and decision log — and the PEP when the PDP is down",
            "Five columns: the PEP in the accounts service, the AuthZEN decision service, the policy information point, the engines and the "
            "decision log. In the normal flow the PEP asks with identifiers, the PDP authenticates the PEP, enriches from the account record, "
            "Cedar denies because the account is frozen, OPA agrees in shadow, the decision is logged and enforced. In the outage flow the PEP fails closed for transfers.",
            cols, [("Normal decision", normal), ("PDP outage", outage)], play_label="Play the request")


def ch28():
    rows = ["The credential leaks", "Revoke it now", "Who approved it?", "Least privilege per task", "Offline verification",
            "Everyone forgets the grant"]
    tags = {"bad": "weak", "part": "partial", "good": "strong"}
    cards("ch28-grants", "28.2", "Four ways to give access, judged after the grant — choose a design",
          "A standing role, just-in-time elevation, a capability token and a consented delegation with expiry compared on six "
          "questions: leaked credentials, emergency revocation, approval evidence, least privilege, offline verification and forgotten grants.",
          rows, [
              ("Standing role", [
                  (B, "The attacker holds the role until someone notices."),
                  (P, "Remove the assignment; tokens and sessions already issued live on until they expire or are revoked."),
                  (B, "Often unknown years later; access reviews reconstruct it."),
                  (B, "The role covers every task, all the time."),
                  (B, "Needs the directory or a token issued from it."),
                  (B, "Persists until a review finds it.")]),
              ("JIT elevation", [
                  (G, "Useful only inside the activation window."),
                  (G, "End the activation; PAM revokes sessions."),
                  (G, "Approver, ticket and justification recorded (AZ-08)."),
                  (G, "Activated for one task and one window."),
                  (B, "Requires the PAM service."),
                  (G, "Expires by design.")]),
              ("Capability token", [
                  (B, "Works for whoever holds it, wherever, until expiry: the SAS-token lesson (Section 28.10.3)."),
                  (B, "Hard: needs a revocation list at every verifier or rotation of the signing key."),
                  (P, "Whoever minted it; attenuations are visible only if logged."),
                  (G, "Caveats narrow it to one resource, action and time."),
                  (G, "Verifiable offline: its main advantage."),
                  (P, "Expires only if an expiry was set, and only when it arrives.")]),
              ("Consented delegation with expiry", [
                  (P, "Bounded by the tuple's expiry and short token lifetimes."),
                  (G, "Delete the tuple with a consistency token and send a revocation event over the Shared Signals hub (Figure 28.1)."),
                  (G, "The consent record names who agreed, to what, for what purpose."),
                  (G, "Scoped to the shared account and actions."),
                  (B, "Checked against the relationship store."),
                  (G, "Expires by condition; renewal is a new consent.")])],
          group_label="Grant design", tags=tags, summary=["strong", "partial", "weak"])


if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
