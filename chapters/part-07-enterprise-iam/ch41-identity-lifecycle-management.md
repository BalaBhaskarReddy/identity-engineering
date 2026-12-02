---
chapter: "41"
title: "Identity Lifecycle Management"
part: "VII"
status: COMPLETE
version: 0.1.3
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "SCIM protocol mechanics (resources, filters, PATCH, Bulk, errors): Chapter 19"
  - "Joiner (FS-01) and leaver (FS-08) reference walkthroughs: Chapter 19, extended here"
  - "Access requests, certification campaigns and SoD design in depth: Chapter 42"
  - "Proofing and enrolment: Chapter 11; non-human identity lifecycle: Chapter 29"
enterprise_one_elements: [C-01, C-02, C-08, C-09, C-11, C-06, C-12, C-13, C-19, C-29, C-30, C-31, C-37, C-38, AP-02, TB-2W, AF-01, AF-06, AZ-04, AZ-12, LF-01, LF-02, LF-03, R-11]
labs: ["46"]
code: [labs/lab-46-scim-jml/src/lifecycle.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 41 — Identity Lifecycle Management

## Chapter overview

Every workforce identity has a life: it is created before its owner's first day, gains access, changes as its owner changes jobs, goes quiet during a leave, ends when employment ends, and is eventually deleted. Each of those transitions changes what the identity may do, and each is a chance for access to be wrong — granted too early, kept too long, never removed. Most identity breaches that do not start with a stolen password start with an identity whose lifecycle failed: the leaver whose account still worked, the mover who kept a previous role's power, the test account nobody owned.

This chapter treats lifecycle management as a state machine driven by an authoritative source. It explains HR-driven identity, attribute synchronisation, account creation, the mover's access delta (the transition most organisations get wrong), suspension, deprovisioning and purge, access reviews and entitlement management as lifecycle controls, and the automation that keeps them honest. Chapter 19 owns the SCIM protocol and the reference walkthroughs of a joiner (FS-01) and a leaver (FS-08); this chapter extends both and adds the mover. Lab 46 — Chapter 19's SCIM lab — gains a lifecycle engine. The investigation analyses Microsoft's 2024 Midnight Blizzard intrusion, which began with a legacy test account.

## Learning objectives

After studying this chapter you will be able to:

1. Model a workforce identity's lifecycle as states and transitions driven by an authoritative source.
2. Design HR-driven provisioning with attribute synchronisation and a clear source of truth per attribute.
3. Compute a mover's access delta and prevent privilege accumulation.
4. Distinguish suspension, deprovisioning and purge, and choose retention periods.
5. Use access reviews, expiry and reconciliation as lifecycle controls.
6. Extend lifecycle discipline to contractors, test accounts and rehires.

## 41.1 Why

### 41.1.1 Historical background

Access used to be granted by tickets. A manager emailed IT, an administrator created an account in each system by hand, and when the person left — if anyone remembered — another ticket asked for removal. The problems were predictable: delays on day one, accounts that outlived their owners, and a different spelling of the same person in every system.

The first answer was the **central directory** (Chapter 44): one account, many applications. It removed duplicate passwords but not the lifecycle problem, because the directory still learned about joiners and leavers from tickets. The second answer was **provisioning**: connectors from an identity management system to applications, standardised in SCIM in 2015 (RFC 7643, RFC 7644; Chapter 19). Provisioning automated account creation and removal but made a new problem visible: *what* should each account have? The third answer was to drive everything from the **authoritative source of the person's existence** — the HR system — and compute access from attributes such as department and job, with **governance** (Chapter 42) for everything beyond that. Regulation pushed in the same direction: NIST SP 800-53's account-management control AC-2 lists enhancements for automated account management, disabling accounts within organisation-defined periods, and disabling accounts of high-risk individuals, and PCI DSS v4.0.1 requires that access for terminated users is immediately revoked, that inactive accounts are removed or disabled within 90 days, and that user accounts and privileges are reviewed at least every six months.

### 41.1.2 Problems being solved

- **Orphaned accounts** of leavers, contractors and test users that still work (risk R-11).
- **Privilege accumulation** by movers who keep each previous job's access.
- **Day-one delays** that push managers into workarounds outside governance.
- **Attribute drift**: directories and applications that disagree about who someone is and where they work.
- **No evidence**: auditors cannot be shown why access existed or when it was removed.

## 41.2 Foundations

### 41.2.1 Where this sits

<!-- html-figure: ch41-where -->
<!-- static-only -->
![Figure 41.0 — Where identity lifecycle management sits in the human identity lifecycle (CD-2)](../../diagrams/canonical/CD-2.svg)

Highlighted in the interactive edition: 1 Creation; 3 Enrollment; 6 Authorization; 11 Revocation; 12 Suspension; 13 Termination; 14 Audit; HR system (C-12); IGA (C-11); Workforce IdP (C-01); Directory (AD) (C-02); SCIM services (C-37); Apps and SaaS; Shared Signals (C-30).
<!-- /static-only -->

*Figure 41.0 — Where identity lifecycle management sits in the human identity lifecycle (CD-2).*

Lifecycle management is canonical diagram CD-2 read as a process. The HR system C-12 is authoritative for whether a person should have an identity, when it starts and ends, and the job attributes that drive access; the IGA platform C-11 turns HR events into identity states and access (lifecycle flows LF-01 joiner, LF-02 mover and LF-03 leaver). C-11 creates accounts in the workforce IdP C-01 and, where legacy applications need it, in Active Directory C-02, which synchronises into C-01 (Chapter 44); it pushes accounts and group memberships to applications through SCIM services C-37 and C-01's own provisioning (Chapter 19), and to AWS IAM Identity Center C-09 (Chapter 33). Enrolment of authenticators through C-08 follows proofing (Chapter 11). Group memberships become application roles (AZ-04; Chapter 22) governed by Chapter 42's requests, approvals and certifications. When an identity is suspended or terminated, sessions end through Shared Signals C-30 (AZ-12; Chapter 40A) and privileged credentials checked out in PAM C-13 are rotated (Chapter 43). Every transition is logged to C-38 and evidenced in C-29 and C-11. The workforce plane is separate from customers and partners (AP-02, TB-2W). This chapter extends flagship scenarios FS-01 and FS-08 (owned by Chapter 19) and adds the mover in Section 41.5.3.

### 41.2.2 Before you read

- **Chapter 19** — SCIM, FS-01 (joiner) and FS-08 (leaver).
- **Chapter 22** — roles and separation of duties.
- **Chapter 3** — identity types; who owns non-human identities.
- **Chapter 11** — proofing and enrolment.

### 41.2.3 Key terms

| Term | Meaning |
|---|---|
| Authoritative source | The system whose record decides an attribute or a state (HR for employment; IGA for entitlements). |
| Joiner, mover, leaver (JML) | The three HR-driven lifecycle events: start, change of job or organisation, end. |
| Birthright access | Access granted automatically from attributes (department, job, location) without a request. |
| Requested access | Access beyond birthright, granted by request and approval, with an expiry. |
| Access delta | The access to add and remove when an identity's attributes change. |
| Suspension | Sign-in disabled and sessions ended while entitlements are kept (leave, investigation). |
| Deprovisioning | Removal of accounts' ability to sign in and of their entitlements in target systems. |
| Purge | Deletion of accounts after a retention period. |
| Reconciliation | Comparing what target systems contain with what the lifecycle model says they should contain. |
| Orphan account | An account in a target system with no corresponding active identity. |

*Table 41.1 — Lifecycle terms.*

## 41.3 Mental models

### 41.3.1 The lifecycle is a state machine with one driver

An identity is always in exactly one state — pre-hire, active, suspended, terminated, purged — and moves between states only on events from its authoritative source or explicit, logged exceptions. Two drivers (HR and a help-desk ticket queue, say) produce contradictions; no driver produces drift.

**Rule:** drive every state change from the authoritative source, and treat every manual change as an exception with an owner and an expiry.

### 41.3.2 Each attribute has exactly one authoritative source

Department comes from HR; e-mail address from the IdP; group membership from IGA; device ownership from device management (C-31). Synchronisation copies from the source outward; it never writes back.

**Rule:** document the authoritative source of every attribute, and make every other copy read-only to humans.

### 41.3.3 A mover is a leaver and a joiner at once

A job change ends one set of responsibilities and starts another. Treating it as "add the new access" leaves the old access in place; over a career the union of every job becomes one person's privileges.

**Rule:** compute the mover's delta in both directions, remove at once what was birthright for the old job, and make requested access re-justify itself.

### 41.3.4 Disabled is not deprovisioned, and deprovisioned is not deleted

Disabling sign-in at the IdP stops new sessions but not existing ones, nor accounts in applications that do not federate. Deprovisioning removes access in every target. Deletion destroys audit trails and data ownership, so it waits for retention.

**Rule:** end sessions, deprovision everywhere, and purge only after retention — three steps, each verified.

### 41.3.5 Reconciliation is the safety net, not provisioning

Provisioning does what the model says; reconciliation discovers what the model does not know — hand-made accounts, failed jobs, applications outside the connectors.

**Rule:** reconcile every target on a schedule and treat every difference as either an exception with an owner or a defect to fix.

## 41.4 Mechanics

### 41.4.1 Identity states and transitions

Figure 41.1 shows Enterprise One's workforce identity states and the events that move between them.

```mermaid
flowchart LR
    PH["Pre-hire<br/>account inactive"] -- "start date" --> A["Active<br/>birthright + requested access"]
    A -- "mover: job or org change" --> A
    A -- "leave of absence" --> S["Suspended<br/>sign-in disabled, access kept"]
    S -- "return" --> A
    A -- "termination" --> T["Terminated<br/>disabled, access removed"]
    S -- "termination" --> T
    T -- "rehire before purge" --> A
    T -- "retention ends" --> P["Purged<br/>accounts deleted"]
    PH -- "offer withdrawn" --> P
```
<!-- html-figure: ch41-mmd-1 -->

*Figure 41.1 — Workforce identity states at Enterprise One. Each transition is driven by an HR event; the mover loop recomputes access; rehire before purge reactivates the same identity with birthright only.*

Each transition has defined effects: *start* activates sign-in and applies birthright; *mover* applies the access delta (Section 41.4.5); *leave* suspends; *termination* deprovisions and schedules purge; *rehire* reactivates; *retention ends* purges.

### 41.4.2 HR-driven identity

HR knows facts no identity system can infer: that a person has been hired, their start date, their department, job, manager, location and contract type, and when they leave. Enterprise One's C-12 sends events for each change to C-11, which also reads the full population nightly to catch missed events. Three practical problems recur. **Future-dated and back-dated changes**: HR records a transfer effective last Monday, or a termination effective at 17:00 on Friday; C-11 acts on effective dates, not entry dates, and treats back-dated terminations as immediate. **Identities HR does not know**: contractors, interns from agencies, and auditors need a sponsor-driven source with the same lifecycle rules (Section 41.4.9). **Data quality**: missing managers or invalid job codes block birthright computation; C-11 holds such identities in pre-hire with an alert rather than granting defaults.

### 41.4.3 Attribute synchronisation

Attributes flow from their authoritative source to the systems that need them: department and manager from HR to C-11, C-01, C-02 and SCIM targets; the e-mail address from C-01 back to HR (the one exception to "HR first", because the IdP assigns it). Synchronisation must be **idempotent** (running twice changes nothing), **directional** (no write-back from targets) and **observable** (each change logged with source and time). SCIM's `externalId` carries the HR employee number to every target, so reconciliation can match accounts to people without relying on names (Chapter 19).

### 41.4.4 Account creation

Accounts are created before the start date, inactive and without credentials, so that provisioning has time to complete and day one does not require workarounds (Chapter 19's FS-01 failure branch). Credentials are bound only after proofing on day one (Chapter 11), when C-01 unblocks sign-in. Each target account records the HR employee number; names are display attributes, not keys, so that two people with the same name, or one person who changes name, do not become the wrong account.

### 41.4.5 The mover's access delta

When HR changes a person's department or job, C-11 computes:

- **Birthright to remove**: entitlements that the old attributes granted and the new ones do not — removed at once.
- **Birthright to add**: entitlements the new attributes grant — added at once.
- **Requested access to re-justify**: entitlements granted by request for the old job get a short grace expiry (14 days at Enterprise One, illustrative) and are removed unless re-approved for the new job by the new manager or the entitlement owner.

Listing 41.1 is Lab 46's implementation.

*Listing 41.1 — The mover's access delta: old birthright removed, new birthright added by the caller, requested access put on a grace expiry (excerpt of `labs/lab-46-scim-jml/src/lifecycle.py`; Python 3.13; teaching code).*

```python
def _move(self, ident, r, now):
    old = self._birthright(ident.dept, ident.job)
    ident.dept, ident.job, ident.manager = r["dept"], r["job"], r.get("manager")
    new = self._birthright(ident.dept, ident.job)
    for ent in old - new:
        self._revoke(ident, ent, now, "mover: birthright of previous role")
    for ent, g in list(ident.grants.items()):
        if g.source == "request":
            g.expires = min(g.expires or float("inf"), now + self.grace)   # re-approve within the grace period
            ident.history.append((now, "grace", ent, "mover: re-approval required"))
    self.sp.handle("PATCH", f"/Users/{ident.scim_id}", self.token, {"schemas": [PATCH], "Operations": [
        {"op": "replace", "path": f"{ENTERPRISE}:department", "value": ident.dept}]})
    return [("mover", ident.emp)]
```

The grace period is a deliberate compromise: removing requested access on the day of the move breaks hand-overs; keeping it indefinitely is how privilege accumulates. Some organisations add a **temporary dual role** for hand-overs — explicitly requested, with an expiry, and visible in certification.

### 41.4.6 Account suspension

Suspension disables sign-in and ends sessions while keeping entitlements, for leaves of absence, investigations and contract pauses. It must end *sessions*, not only sign-in: C-01 revokes refresh tokens and transmits CAEP `session-revoked` (Chapter 40A). Entitlements stay, so that the return is not a rebuild — but requested grants keep their expiry dates, and certification continues during the suspension. Suspension for an investigation is a security event: the state change and its reason are restricted to those who need them.

### 41.4.7 Deprovisioning and purge

Deprovisioning follows FS-08 (Section 19.5.4): disable at the IdP, end sessions and tokens, deactivate accounts in every SCIM target, remove group memberships, revoke delegations, grants and personal tokens, recover devices, reconcile. Accounts are **deactivated, not deleted**, so that audit trails, data ownership and legal holds survive. **Purge** deletes accounts after a retention period set by legal and regulatory requirements (90 days at Enterprise One for application accounts, illustrative; HR and audit records follow their own retention). A **rehire** before purge reactivates the same identity and the same accounts — the employee number is the key — with birthright only: requested access from the previous employment does not return.

### 41.4.8 Access reviews and entitlement management

Lifecycle events catch the changes HR knows about. Reviews catch the rest: access that was appropriate when granted and is no longer, access granted outside the process, and access whose owner has changed. PCI DSS v4.0.1 requirement 7.2.4 requires that all user accounts and related access privileges, including third-party and vendor accounts, are reviewed at least once every six months, that inappropriate access is addressed, and that management acknowledges that access remains appropriate. Chapter 42 designs the campaigns; the lifecycle contributions are **expiry** on every requested grant, **event-triggered reviews** (a mover's requested access, a manager's departure) and **fail-closed certification** — undecided items are revoked, not kept (Lab 46).

**Entitlement management** keeps the catalogue the lifecycle engine works from: each entitlement has an owner, a description users can understand, a sensitivity, the birthright rules that grant it, the approvers for requests and any separation-of-duty conflicts (Chapter 22).

### 41.4.9 Lifecycle automation and the identities HR does not know

Automation is the point: every manual step is a step that will be skipped on a busy Friday. Enterprise One automates JML end to end, and applies the same states to identities outside HR:

- **Contractors and agency staff**: a sponsor (an employee) creates and renews the identity in C-11; every contractor identity has an end date no more than six months ahead (illustrative), and expires without renewal.
- **Partner users**: federated through the partner broker C-06 (AF-06), time-bound, and removed when the contract ends (Chapters 17 and 48) — not guest accounts in the workforce directory (Section 17.7.3).
- **Test and shared accounts**: owned by a named person, in a separate tenant or directory where possible, with expiry and the same reconciliation — the lesson of Section 41.10.3.
- **Non-human identities**: owned and retired with their workloads (Chapter 29).

Reconciliation compares every target with the model: accounts without an HR or sponsor record (orphans) and memberships the model did not grant (drift). Lab 46's reconciler reports both.

## 41.5 End-to-end flows

### 41.5.1 Joiner and leaver: what this chapter adds to FS-01 and FS-08

Chapter 19 owns the reference walkthroughs. This chapter extends them in three places. **FS-01, before step 3:** the identity is created in state *pre-hire* a week ahead, with an inactive account and no credential; data-quality checks (manager, job code) must pass before birthright is computed. **FS-08, after step 7:** the identity enters *terminated* with a purge date; a rehire before that date reactivates the same identity with birthright only; at the purge date every target account is deleted. **Both:** every transition is evidenced with effective date, actor (HR event, workflow, exception) and the access delta applied.

### 41.5.2 The lifecycle in one figure

Figure 41.2 is interactive in the HTML edition: joiner and mover, leave and return, leaver, rehire and purge, with the access delta at each event.

<!-- html-figure: ch41-jml -->
<!-- static-only -->
*Figure 41.2 — Joiner, mover, leave and leaver: the access deltas at each lifecycle event. Interactive in the HTML edition.*

| Step | Joiner and mover | Leave and return | Leaver, rehire, purge |
|---|---|---|---|
| 1 | HR: hire, start in 7 days → pre-hire | HR: leave of absence | HR: terminated 17:00 |
| 2 | Account created inactive | Sign-in disabled; entitlements kept | Disable; revoke sessions and tokens |
| 3 | Start date: identity active; birthright computed | CAEP session-revoked to receivers | SCIM deactivate; remove memberships; purge scheduled |
| 4 | SCIM: activate; add birthright groups | Return | Reconcile accounts SCIM cannot reach |
| 5 | Requested access: approved, with expiry | Sign-in enabled; access as before (expired grants stay expired) | Rehire before purge: same account, birthright only |
| 6 | Mover: treasury analyst → payments operations | — | After retention: DELETE everywhere |
| 7 | Old birthright removed, new added; requested access on 14-day grace | — | — |
| 8 | Grace ends: unapproved requested access removed | — | — |
<!-- /static-only -->

### 41.5.3 A treasury analyst moves to payments operations: a complete walkthrough

The analyst from FS-01 (employee number `E-104233`) moves after eighteen months from treasury operations to payments operations, with a new manager, effective 1 June. In treasury she held birthright access (all-staff, `dept-treasury-ops`, the treasury dashboard) and one requested entitlement, `fx-pricing`, approved by its owner. This walkthrough follows lifecycle flow LF-02.

1. **The event (C-12).** On 20 May HR records the transfer: department `payments`, job `ops`, manager `E-901`, effective 1 June. C-12 sends the change to C-11 the same day.
2. **Pending change (C-11).** C-11 stores the future-dated change and does nothing to access yet; it notifies both managers that a delta will apply on 1 June and lists the requested entitlements the new manager will be asked to re-justify. Nothing is granted early: payments access before the move would mean two jobs at once.
3. **Effective date: the delta (C-11).** At 00:00 on 1 June C-11 computes the delta from its birthright policy: remove `dept-treasury-ops` and `treasury-dashboard`; add `dept-payments-ops` and `payments-console`; `all-staff` is unchanged. `fx-pricing`, a requested grant justified by the treasury job, gets an expiry of 15 June.
4. **Separation-of-duty check (C-11).** Before adding `payments-console`, C-11 checks the conflicts in its catalogue against everything she will hold, including `fx-pricing` during the grace period. No rule matches (the payment-initiator/payment-approver conflict in Enterprise One's catalogue, Section 42.5.3, is not involved), so the delta proceeds; a match would have held the addition for the risk owner.
5. **Directories and IdP (C-01, C-02).** C-11 updates her department and manager in C-01 and C-02 and changes her group memberships; C-01's next token for her carries the new groups (AF-01).
6. **Applications (C-37, C-01 provisioning, C-09).** SCIM `PATCH` requests remove her from the treasury dashboard's groups and add her to the payments console's (Chapter 19); her AWS IAM Identity Center assignments change with her groups (C-09). Each response is recorded.
7. **Sessions with old claims (C-30).** Her existing sessions still carry treasury groups. C-01 emits CAEP `token-claims-change` for her groups to receivers that support it, and the access proxy C-19 re-evaluates her sessions (Chapter 40); elsewhere, old claims last only until the token lifetime ends (minutes for workforce access tokens, Chapter 13).
8. **Re-justification (C-11).** On 3 June her new manager is asked whether `fx-pricing` is needed in payments operations. He declines. On 15 June the grant expires and C-11 removes the membership; had he approved, the grant would have restarted with a new expiry and his name as approver.
9. **Reconciliation and evidence (C-11 → C-38, C-29).** The nightly reconciliation confirms that no target still holds her in treasury groups. The evidence record for the move lists the HR event, effective date, delta, SoD check result, each SCIM response, the re-justification decision and the expiry — what the next access review and an auditor will ask for.
10. **Final state.** Payments birthright only; no treasury access; no requested access without a current justification; a complete record.

**Failure branch — the access the delta could not see.** The treasury dashboard also has a local "power user" role that an application administrator granted her by hand a year ago, outside IGA — the day-one workaround of FS-01 in another form. Step 6 removed her group-based access but not the local role, because C-11 never knew it existed. She can still export treasury positions from payments operations. Two controls catch it. Reconciliation (step 9) reads the application's role assignments and reports a role membership the model did not grant (drift) — Lab 46's reconciler shows exactly this — and C-11 raises it to the application owner with a deadline. And the six-monthly review of the dashboard's privileged roles (Chapter 42) shows a payments operations employee holding a treasury role, which a reviewer should revoke. Neither control is instantaneous: the structural fix is that applications holding sensitive data must take roles only from IGA-governed groups, with local role assignment disabled — the same rule Chapter 19 drew from the joiner's workaround.

## 41.6 Failure modes

### 41.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Missed HR event | Integration outage, manual HR correction | Joiner without access; leaver still active | Nightly full reconciliation with HR; alert on differences |
| Bad HR data | Missing manager, invalid job code | Wrong or no birthright | Hold in pre-hire with alert; never grant defaults |
| Partial provisioning | One target fails | Inconsistent access across systems | Retries; per-target status; reconciliation; owner alerts |
| Back-dated termination | Leaver entered late | Access survives beyond the end date | Act on effective date; treat back-dated as immediate; review sign-ins after the end date |
| Session survival | Disable without session revocation | Leaver keeps working sessions | Revoke refresh tokens; CAEP; bounded lifetimes (Chapter 40) |
| Premature purge | Retention misconfigured | Audit trail and data lost | Purge only from a reviewed retention schedule; legal-hold flag |

*Table 41.2 — Operational failure modes of lifecycle management.*

### 41.6.2 Common mistakes

- Treating a mover as "add new access".
- Deleting accounts at termination instead of deactivating them.
- Contractors and test accounts with no end date and no owner.
- Keying accounts on names or e-mail addresses instead of an immutable employee number.
- Letting application administrators grant roles locally.
- Reviews that keep undecided items.

## 41.7 Trade-offs

### 41.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Authoritative source | HR · IGA · directory | HR for employment state and job attributes; IGA for entitlements; directory never | HR data quality becomes a security dependency |
| Birthright scope | Minimal · role-based by job | Job-based for stable populations; minimal plus requests where jobs vary | Role model maintenance (Chapter 42) |
| Mover handling | Remove all · remove birthright + grace for requests · keep | Remove birthright at once, grace for requests (Enterprise One) | Hand-over friction; grace exceptions |
| Termination action | Disable · deactivate everywhere · delete | Deactivate everywhere, purge after retention | Storage; retention management |
| Contractor source | HR · sponsor in IGA | Sponsor with mandatory end date | Sponsor accountability |
| Rehire | New identity · reactivate | Reactivate before purge with birthright only | Matching rules for returning employees |

*Table 41.3 — Lifecycle decisions.*

### 41.7.2 Comparison with alternatives

Ticket-driven administration is cheap to start and fails at scale and under audit. Directory-only lifecycle (create in AD, everything federates) covers applications that federate and misses those that do not — which reconciliation exists to find. Just-in-time provisioning at first sign-in (SAML/OIDC creating accounts in applications on first use) solves the joiner but not the leaver, because nothing tells the application the person has gone; it is acceptable only with SCIM deprovisioning or short session limits (Chapter 19).

### 41.7.3 When not to use it

Lifecycle automation driven by HR is the right default for employees. It is the wrong model, or needs a different source, for:

- **Customers.** Consumers manage their own lifecycle: self-registration, self-service changes and account deletion on request (Chapter 11). Applying HR-style JML to CIAM produces nothing to drive it; use customer lifecycle flows (LF-04, LF-05) and data-protection deletion rules.
- **Partner users managed by their own organisation.** The partner's IdP is the source of truth for whether its users exist; use federation with SCIM from the partner where possible, and contract-based end dates for the relationship itself (Chapter 48), not Enterprise One's HR.
- **Workloads and agents.** Non-human identities follow deployments, not employment; drive their lifecycle from the service catalogue and agent registry (LF-06, LF-10; Chapters 29 and 52), with a human owner who is in turn subject to JML.
- **Small organisations without an HR system of record.** Automating from a spreadsheet adds failure modes; use the IdP's own lifecycle features and a monthly manual review until HR data is reliable.
- **Break-glass and emergency accounts.** These must keep working when HR, IGA or the IdP are unavailable; manage them outside automated JML with dedicated controls (Chapter 43).

## 41.8 Production reality

### 41.8.1 Architecture at Enterprise One

- **Source:** C-12 events plus a nightly full extract; contractors via sponsor workflow in C-11 with a six-month maximum.
- **Engine:** C-11 lifecycle states and birthright policy per (department, job); requested access with expiry (90 days default, illustrative); mover grace 14 days; purge after 90 days.
- **Targets:** C-01 and C-02 (accounts and groups), SCIM-capable SaaS via C-01, internal applications via C-37, AWS via C-09; applications without SCIM on a managed list with owners and manual-removal deadlines.
- **Signals:** suspension and termination trigger CAEP `session-revoked`; group changes trigger `token-claims-change` where supported (Chapter 40A).
- **Evidence:** every transition, delta and SCIM response in C-11 and C-38.

### 41.8.2 Operations and monitoring

Metrics: time from HR effective date to access applied (joiner, mover, leaver), per target; failed provisioning jobs by target; orphans and drift found by reconciliation, and their age; requested grants past expiry not removed (should be zero); contractor identities without an end date (should be zero); sign-ins by terminated identities (should be zero, alert on any).

## 41.9 Security

| Category | Content |
|---|---|
| Assets | Identity records; HR feed; birthright policy; provisioning credentials; target accounts |
| Threat actors | Former employees; insiders exploiting slow movers; attackers using orphaned or test accounts; insiders tampering with HR data |
| Entry points | HR system and feed; IGA administration; application-local administration; test tenants |
| Trust boundaries | HR (external SaaS) ↔ IGA; IGA ↔ targets (provisioning channel, Chapter 19); production ↔ test tenants |
| Attack scenarios | Leaver uses a surviving account (Elevation of privilege); mover abuses retained access (Elevation); attacker uses an orphaned test account (Spoofing); HR record falsified to grant birthright (Tampering); provisioning credentials stolen (Elevation) |
| Preventive controls | HR-driven states; mover deltas; expiry; fail-closed certification; sponsor end dates; separate test tenants |
| Detective controls | Reconciliation; sign-ins by terminated identities; HR change audit; drift reports |
| Recovery | Emergency deprovisioning; session revocation; credential rotation (Chapter 56) |

*Table 41.4 — Lifecycle threat model.*

## 41.10 Practice

### 41.10.1 Practical implementation: Lab 46 (extended)

Lab 46 (`labs/lab-46-scim-jml/`), built in Chapter 19, gains `src/lifecycle.py`: a lifecycle engine over the same SCIM service provider with states pre-hire, active, suspended, terminated and purged; birthright from (department, job); the mover delta with grace expiry; requests with approver and separation-of-duty rules; leave that suspends without removing access; termination with purge after retention; rehire with birthright only; fail-closed certification; and reconciliation of orphans and drift. 9 new tests (25 in the lab). The lifecycle engine runs in-process, without HTTP or a workflow engine. Run `make test`.

### 41.10.2 Exercises

1. Add a temporary dual role to Lab 46's mover: both birthrights for a requested period, with SoD checks across both.
2. Implement future-dated changes: a transfer recorded on 20 May with effect on 1 June must change nothing before 1 June.
3. Add contractor identities with a sponsor and a mandatory end date; expire them without renewal.
4. Write the attribute ownership table for Enterprise One: for each of 15 attributes, its authoritative source and every system that copies it.
5. Design the reconciliation report for an application without SCIM that exposes only a CSV export of users and roles.

### 41.10.3 Investigation

Microsoft's guidance of 25 January 2024 describes how the actor it tracks as Midnight Blizzard, detected on 12 January 2024, used password spraying to compromise a legacy, non-production test tenant account that did not have multifactor authentication enabled, routing traffic through residential proxies; it then compromised a legacy test OAuth application that had elevated access to Microsoft's corporate environment, created additional malicious OAuth applications and a new user account to grant consent to them, and used the legacy test application to grant the Office 365 Exchange Online `full_access_as_app` role, giving access to corporate mailboxes. Analyse the case as a lifecycle failure: which lifecycle state should the test account and the test application have been in, and who owned them; which controls of this chapter — owner and expiry for test accounts, reconciliation, separation of test tenants, certification of applications' privileges — would have surfaced them; why a non-human identity (the OAuth application) carried the privilege that mattered (Chapter 29); and what evidence an investigator would want from the lifecycle system after detection.

### 41.10.4 Architecture challenge

Enterprise One merges with a company of 2,000 employees whose HR system, Active Directory forest and SaaS tenants remain separate for a year. Design the lifecycle for the transition: which HR system is authoritative for whom and when; how identities are matched across the two populations (and rehires between them); how birthright policies are merged; how movers between the two companies are handled; how the acquired company's applications are reconciled before they are connected; and how leavers are deprovisioned in both estates during the overlap.

### 41.10.5 Review questions

1. Name the identity states and the events that move between them.
2. Why must each attribute have exactly one authoritative source?
3. What does the mover's access delta remove, add and re-justify?
4. What is the difference between suspension, deprovisioning and purge?
5. Which PCI DSS v4.0.1 requirements constrain termination, inactivity and reviews?
6. Why is reconciliation necessary even with complete provisioning?

## Key takeaways

- Lifecycle management is a state machine driven by an authoritative source — HR for employment, IGA for entitlements.
- The mover is a leaver and a joiner at once: remove old birthright, add new, make requested access re-justify itself.
- Disable, deprovision and purge are three steps; deactivate first, delete after retention, rehire with birthright only.
- Expiry, event-triggered reviews and fail-closed certification are lifecycle controls.
- Reconciliation finds what provisioning cannot see — and test accounts and contractors need owners and end dates too.

## Further reading

- Chapter 19 of this book for SCIM and the FS-01 and FS-08 walkthroughs.
- NIST SP 800-53 Rev. 5, control AC-2 (Account Management) and its enhancements.
- PCI DSS v4.0.1, Requirements 7 and 8.
- Microsoft Security, "Midnight Blizzard: Guidance for responders on nation-state attack", 25 January 2024.

## Official references

- NIST SP 800-53 Rev. 5, *Security and Privacy Controls for Information Systems and Organizations*, AC-2 [NIST-SP-800-53r5].
- PCI Security Standards Council, *PCI DSS v4.0.1*, June 2024, Requirements 7.2.4, 8.2.4, 8.2.5, 8.2.6 [PCI-DSS-4.0.1].
- IETF RFC 7643 and RFC 7644, SCIM 2.0, September 2015 [RFC7643] [RFC7644].
- Microsoft, *Midnight Blizzard: Guidance for responders on nation-state attack*, 25 January 2024 [MS-MIDNIGHT-2024].
