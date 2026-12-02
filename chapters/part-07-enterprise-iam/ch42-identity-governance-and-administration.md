---
chapter: "42"
title: "Identity Governance and Administration"
part: "VII"
status: COMPLETE
version: 0.1.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "RBAC models and SoD semantics (static and dynamic): Chapter 22"
  - "Lifecycle states and JML automation: Chapter 41"
  - "Privileged elevation workflows: Chapter 43"
  - "Hands-on laboratory: exercises only (request, approval, SoD and certification are exercised in Labs 10 and 46)"
enterprise_one_elements: [C-01, C-09, C-10, C-11, C-12, C-13, C-14, C-15, C-29, C-37, C-38, AP-06, TB-2W, TB-5, AZ-04, AZ-07, AZ-08, AZ-13, LF-02]
labs: []
code: [labs/lab-46-scim-jml/src/lifecycle.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 42 — Identity Governance and Administration

## Chapter overview

Identity governance and administration (IGA) answers the questions an auditor, a regulator and an incident responder all ask: *who has access to what, why, who approved it, and is it still right?* Provisioning (Chapters 19 and 41) moves accounts; governance decides what those accounts should hold and keeps the decision honest over time. It does so with a catalogue of entitlements and their owners, request and approval workflows, separation-of-duty rules, roles, periodic and event-driven certifications, and the evidence that all of this happened.

This chapter explains IGA's architecture and each of its functions — entitlement governance, access requests, approval workflows, separation of duties, access certification, role mining, policy compliance, audit evidence and governance automation — with an engineer's view of where each succeeds and where it degenerates into box-ticking. It has no laboratory of its own; requests, approvals, separation of duties and fail-closed certification run in Lab 46 (Chapter 41) and Lab 10 (Chapter 22). The investigation reads the 2020 enforcement action against Capital One for what it says about governing cloud entitlements.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the components of an IGA platform and how it differs from runtime authorization.
2. Govern an entitlement catalogue with owners, sensitivity and conflicts.
3. Design request and approval workflows that are fast for low risk and strict for high risk.
4. Implement preventive and detective separation-of-duty controls across applications.
5. Run certifications that produce real decisions rather than rubber stamps.
6. Use role mining carefully, map controls to regulation, and produce audit evidence automatically.

## 42.1 Why

### 42.1.1 Historical background

Early identity management was about efficiency: create accounts faster, reset passwords less often. Governance arrived with financial regulation. After the accounting scandals of the early 2000s, Section 404 of the Sarbanes–Oxley Act of 2002 required US public companies' annual reports to include management's assessment of the effectiveness of internal control over financial reporting and, for larger companies, the external auditor's attestation on it — and auditors began testing who could change financial systems, who had approved that access, and whether anyone reviewed it. The answer, for years, was the **spreadsheet campaign**: export every application's users, send them to managers, collect signatures. It produced evidence that a review had happened and little else — managers approved hundreds of lines they did not understand.

IGA platforms industrialised the process — connectors to collect entitlements, a catalogue with owners, request workflows, automated campaigns — and then had to fix what industrialisation exposed: **role explosion** (more roles than people), **certification fatigue** (reviewers approving everything), and **blind spots** (cloud permissions, SaaS-local roles and non-human identities outside the connectors). The current answer combines **prevention** at request time (separation of duties, expiry), **event-driven** micro-certifications instead of everything-every-quarter, **usage data** to inform decisions, and **cloud infrastructure entitlement management** (CIEM) for cloud permissions. Standards and regulation set the floor: NIST SP 800-53 includes separation of duties (AC-5), least privilege with review of user privileges (AC-6(7)) and privileged accounts (AC-6(5)), and PCI DSS v4.0.1 requires six-monthly review of user accounts and privileges and periodic review of application and system accounts at a frequency set by a targeted risk analysis.

### 42.1.2 Problems being solved

- **Unexplained access**: entitlements nobody can justify, held by people nobody remembers granting them to.
- **Toxic combinations**: one person able to initiate and approve, or to change and deploy, across applications.
- **Accumulation**: access that was right once and is no longer (Chapter 41's movers).
- **Unowned entitlements**: roles and groups with no one accountable for who holds them.
- **Audit cost**: evidence assembled by hand, every year, for every regulator.

## 42.2 Foundations

### 42.2.1 Where this sits

<!-- html-figure: ch42-where -->
<!-- static-only -->
![Figure 42.0 — Where identity governance and administration sits in the human identity lifecycle (CD-2)](../../diagrams/canonical/CD-2.svg)

Highlighted in the interactive edition: IGA (C-11); HR system (C-12); 6 Authorization; 7 Delegation; 14 Audit; Apps and SaaS; Policy decision (C-15); Logging (C-38); SIEM / ITDR (C-29).
<!-- /static-only -->

*Figure 42.0 — Where identity governance and administration sits in the human identity lifecycle (CD-2).*

Governance acts on the authorization and audit steps of canonical diagram CD-2. The IGA platform C-11 holds the entitlement catalogue and the identity warehouse (built from the HR system C-12 and from every target), runs request and approval workflows, enforces separation-of-duty rules, and runs certifications; what it grants becomes group memberships in the workforce IdP C-01 and accounts and roles in applications through SCIM services C-37 (Chapters 19 and 41). Those memberships are the inputs of role-based authorization AZ-04 (Chapter 22), and the policy decision service C-15 enforces at run time the rules — such as AZ-13's separation of duties for payment approval — that governance makes possible (Chapter 27). Cloud permissions in AWS IAM C-10 and IAM Identity Center C-09 (AZ-07, TB-5) are governed through C-11's CIEM function (Chapter 33). Privileged roles are granted as *eligibility* in PAM C-13, which governance certifies (AZ-08, Chapter 43). Every request, approval, decision and certification is logged to C-38 and kept as evidence; SIEM/ITDR C-29 uses it to tell legitimate access from abuse. Governance decides *who should hold* access; C-15 and the other PEPs decide *each request* — the distinction of Section 42.3.1.

### 42.2.2 Before you read

- **Chapter 22** — roles, role hierarchies, static and dynamic separation of duties.
- **Chapter 41** — lifecycle states, birthright, mover deltas.
- **Chapter 21** — authorization models and least privilege.

### 42.2.3 Key terms

| Term | Meaning |
|---|---|
| IGA | Identity governance and administration: the processes and platform that decide, record and review who holds which access. |
| Entitlement | A grantable unit of access: a group, role, permission set or application right. |
| Entitlement catalogue | The governed list of entitlements with owners, descriptions, sensitivity, approvers and conflicts. |
| Access request | A user's or manager's request for an entitlement, routed for approval. |
| Access package | A bundle of entitlements requested together for a purpose, with a policy and expiry. |
| Separation of duties (SoD) | A rule that one person must not hold, or exercise, two conflicting entitlements. |
| Access certification | A review in which a responsible person confirms or revokes access. |
| Micro-certification | A small, event-triggered certification of a few items. |
| Role mining | Analysis of existing assignments to propose roles. |
| CIEM | Cloud infrastructure entitlement management: analysis and governance of cloud permissions. |

*Table 42.1 — Governance terms.*

## 42.3 Mental models

### 42.3.1 Governance decides who should hold access; authorization decides each request

IGA works on assignments over days and months; the PDP works on requests in milliseconds. Governance cannot stop a misuse of legitimately held access, and authorization cannot tell whether an assignment should exist. Each needs the other: the PDP's role inputs are only as good as governance's assignments.

**Rule:** keep governance and runtime authorization separate but connected — governance produces assignments and constraints; PEPs enforce them per request.

### 42.3.2 A decision is only as good as the reviewer's information

A manager shown "SAP_FI_ROLE_X7" for 400 people approves all of them. The same manager shown "Can post journal entries over 1M EUR — last used 11 months ago — no one else in the team holds it" decides.

**Rule:** never ask a reviewer to decide without a description, the usage history and the risk of the item.

### 42.3.3 Prevent at request time, detect at review time

A separation-of-duty conflict found at the quarterly review has already existed for months. The same conflict refused at request time never existed. Detection remains necessary for what prevention cannot see — local grants, cross-application combinations, data that changed.

**Rule:** put SoD and expiry into the request path, and keep certification for what slipped past.

### 42.3.4 Roles are a product with an owner

A role is a promise: "people in this job need exactly this". Without an owner who maintains it as jobs change, roles drift into bundles of historical accidents, and new roles are created instead of fixing old ones.

**Rule:** give every role and entitlement an accountable owner, a description and a review date, and retire unowned ones.

### 42.3.5 Evidence is a by-product, not a project

If evidence is assembled for audits, it is late, partial and expensive. If every grant, approval and decision is recorded as it happens, evidence is a query.

**Rule:** design every governance action to leave a machine-readable record of who, what, why, when and under which policy.

## 42.4 Mechanics

### 42.4.1 IGA architecture

An IGA platform has seven parts:

1. **Identity warehouse**: identities from the authoritative sources (HR, sponsors) joined with accounts from every target.
2. **Connectors**: read (and, for provisioning, write) accounts and entitlements in targets — SCIM, directory, database, API, file.
3. **Entitlement catalogue**: owners, descriptions, sensitivity, approvers, conflicts, birthright rules.
4. **Policy engine**: birthright, SoD, expiry and approval rules.
5. **Workflow**: requests, approvals, escalations, provisioning tasks for targets without connectors.
6. **Certification**: campaigns, micro-certifications, decision capture and remediation.
7. **Analytics and audit**: usage, outliers, role mining, evidence reports.

Enterprise One's C-11 is product-neutral in this book (Appendix A, §4); its CIEM function reads AWS IAM policies, permission sets and role trust policies across accounts (TB-5) and treats them as entitlements like any other. IGA's connectors hold write access to nearly every system, which makes the platform itself a tier-0 system (Section 42.9).

### 42.4.2 Entitlement governance

Every entitlement in the catalogue carries: an **owner** (accountable for who holds it); a **description** in business language; a **sensitivity** (which drives approval levels and review frequency); its **grant paths** (birthright rule, request, or not grantable); **approvers**; **conflicts** with other entitlements; and **usage data** where the target provides it. Entitlements without an owner are reviewed by the platform team and retired if nobody claims them. Cloud permissions are catalogued at the level users request them (permission sets, roles), with CIEM analysing the underlying policies for excess — permissions granted and never used.

### 42.4.3 Access requests

Users or managers request entitlements or **access packages** — bundles for a purpose, such as "payments operations analyst — month-end close", each with its policy, approvers and expiry. Requests carry a business justification; the platform checks eligibility (is the requester's job allowed to hold it?), SoD conflicts against everything the person already holds, and the maximum duration. Microsoft Entra, for example, offers access reviews and entitlement-management access packages as the platform features for these functions; other IGA products have equivalents.

### 42.4.4 Approval workflows

Approvals scale with risk: low-sensitivity entitlements are auto-approved within policy (birthright-adjacent, with expiry); medium need the manager; high need the manager and the entitlement owner; privileged entitlements create PAM eligibility rather than standing access (Chapter 43). Rules every workflow enforces: the requester never approves their own request; approvers must be current and active (a departed manager's queue escalates); timeouts *deny*, not approve; and the approval record names the policy that required it. Lab 46's request function implements the first two and SoD.

### 42.4.5 Separation of duties

Chapter 22 owns SoD semantics — static SoD (conflicting roles never assigned together), dynamic SoD (not activated in the same session) and object-level SoD (the initiator of a payment is not its approver, AZ-13). Governance adds three things. **Rule sets** expressed in business terms across applications: "post vendor master data" in the ERP conflicts with "release payments" in the treasury system. **Preventive enforcement** at request time and at mover deltas (Section 41.5.3, step 4). **Detective analysis** of actual holdings across all targets, including grants made outside IGA, with each violation either remediated or accepted as an exception by the risk owner with compensating controls and an expiry. NIST SP 800-53's AC-5 is the control most auditors map this to.

### 42.4.6 Access certification

Certifications come in four shapes:

| Type | Reviewer | Scope | Best for |
|---|---|---|---|
| User (manager) review | Manager | Everything a direct report holds | Catching movers and role drift |
| Entitlement (owner) review | Entitlement owner | Everyone holding a sensitive entitlement | Privileged and sensitive access |
| Account review | Application owner | Accounts in one application, incl. local and orphaned | Applications with local administration |
| Micro-certification | Manager or owner | A few items after an event (move, SoD exception, dormant access) | Timely decisions with context |

*Table 42.2 — Certification types.*

Decision quality depends on three design choices. **Context**: description, last use, peer comparison ("no one else in the team holds this"), and the original justification. **Small batches**: risk-based selection rather than everything; bulk "approve all" disabled for sensitive items. **Fail closed**: an item without a decision by the deadline is revoked, not kept (Lab 46's certification); a campaign that keeps undecided items is a ritual. Reviewers cannot certify their own access, and patterns such as approving everything within seconds are themselves flagged for the reviewer's manager.

### 42.4.7 Role mining

Role mining analyses existing assignments to propose roles. **Bottom-up** mining clusters people with similar entitlements; **top-down** engineering starts from job functions and business processes. Bottom-up is fast and dangerous: it encodes today's excess access as tomorrow's role, and the cluster "everyone in treasury who also has the payments console" may be an SoD violation, not a job. Enterprise One uses mining to *suggest* candidate roles, which an owner then defines top-down against the job description, tests against SoD rules, and publishes with a review date. Chapter 22 explains why roles remain the right expression for most entitlements; mining is a way to find them, not to define them.

### 42.4.8 Policy compliance

Governance maps controls to requirements once and reports against them continuously. Table 42.3 shows the mapping Enterprise One maintains for its principal regimes.

| Requirement | Governance control at Enterprise One |
|---|---|
| PCI DSS v4.0.1 7.2.4 — user accounts and privileges reviewed at least every six months; inappropriate access addressed; management acknowledgement | Six-monthly entitlement-owner certification of all cardholder-data-environment access; fail-closed |
| PCI DSS v4.0.1 7.2.5.1 — application and system account access reviewed at a frequency defined by targeted risk analysis | Non-human identities certified by owners quarterly (Chapter 29) |
| PCI DSS v4.0.1 8.2.4 — addition, deletion and modification of user IDs authorized with approval, implemented with only the privileges approved | Request/approval records; provisioning only from approved requests |
| NIST SP 800-53 AC-2 — account management and its enhancements | Lifecycle automation (Chapter 41) |
| NIST SP 800-53 AC-5 — separation of duties; AC-6(7) — review of user privileges | SoD rule sets; certification |
| SOC 2 trust services criteria for logical access | Same evidence, mapped by the audit team |

*Table 42.3 — Compliance mapping of governance controls (Enterprise One's selection).*

### 42.4.9 Audit evidence

For each entitlement assignment, the evidence record holds: the identity (with HR link), the entitlement and its owner, how it was granted (birthright rule, request with justification, exception), who approved and when, the SoD check result, the expiry, every certification decision with reviewer and date, and the removal with reason. For each campaign: scope, reviewers, completion, decisions and remediation timestamps. These records answer the auditor's question in a query, and they answer the incident responder's question — "how did this account get that access?" — the same way.

### 42.4.10 Governance automation

Automation closes the loop: decisions are executed, not ticketed. A revoke decision removes the membership through the connector within hours and is verified by reconciliation; an expiry removes access on the date; a mover triggers micro-certifications of requested access; an SoD exception expires and re-alerts. Lab 46's `certify` and `expire` functions show the core: revoke undecided items, remove expired grants, and purge after retention. What cannot be automated — targets without connectors — becomes a tracked task with an owner and a deadline, and appears in reconciliation until done.

## 42.5 End-to-end flows

### 42.5.1 From request to revocation

Figure 42.1 shows the life of a requested entitlement at Enterprise One.

```mermaid
flowchart LR
    R["Request<br/>entitlement + justification"] --> E{"Eligible?<br/>job, sensitivity"}
    E -- "no" --> X["Refused with reason"]
    E -- "yes" --> S{"SoD check<br/>vs current holdings"}
    S -- "conflict" --> RO["Risk owner:<br/>exception with expiry or refuse"]
    S -- "clear" --> A["Approvals<br/>manager, owner (by sensitivity)"]
    RO --> A
    A -- "approved" --> P["Provision<br/>SCIM / connector"]
    A -- "denied or timed out" --> X
    P --> U["In use<br/>usage data collected"]
    U --> C{"Certification<br/>or event review"}
    C -- "keep" --> U
    C -- "revoke or no decision" --> V["Revoke + reconcile"]
    U -- "expiry" --> V
```
<!-- html-figure: ch42-mmd-1 -->

*Figure 42.1 — The life of a requested entitlement: eligibility and SoD before approval, approvals by sensitivity, provisioning, then review or expiry. Timeouts and missing decisions end in refusal or revocation.*

### 42.5.2 Governance designs compared

Figure 42.2 is interactive in the HTML edition: three governance designs against six findings.

<!-- html-figure: ch42-certification -->
<!-- static-only -->
*Figure 42.2 — Three governance designs against six findings. Interactive in the HTML edition.*

| Finding | Annual spreadsheet campaign | Manager review with usage data | Continuous governance |
|---|---|---|---|
| Mover kept previous team's payment-release role | Missed | Detected late | Prevented or caught |
| User holds payment initiation and approval | Missed | Detected late | Prevented or caught |
| Local admin account in a SaaS tenant | Missed | Missed | Prevented or caught |
| Service account whose owner left | Missed | Detected late | Prevented or caught |
| Manager approves 400 items in five minutes | Missed | Detected late | Prevented or caught |
| Auditor asks who approved and when reviewed | Detected late | Detected late | Prevented or caught |
<!-- /static-only -->

### 42.5.3 Granting and governing the payment-approver role: a complete walkthrough

A senior analyst in payments operations, `u-1003`, needs the `payment-approver` entitlement, which lets holders approve workforce payments in the operations console behind the access proxy (AZ-13). It is a sensitive entitlement: its owner is the head of payments operations, it conflicts with `payment-initiator`, and holders must approve at AAL3 at or above 25,000 EUR (illustrative).

1. **Request (C-11).** Her manager requests `payment-approver` for her in C-11's catalogue with the justification "cover for month-end approvals; team approver leaving in July". C-11 records requester, beneficiary, justification and the policy that applies (sensitive: manager and owner approval, maximum 12 months).
2. **Eligibility and SoD (C-11).** C-11 checks that her job (`payments/ops-senior`) is eligible for the entitlement and checks SoD against everything she holds across all connected targets. She holds `payment-initiator` from a previous request. Conflict.
3. **Resolution (C-11 → risk owner).** The request cannot proceed with both. Chapter 22's model would let one person hold both roles under dynamic SoD — never active in the same session — with the object-level rule stopping anyone approving their own payment (Section 22.5.2). Enterprise One's catalogue is deliberately stricter for payment roles: it treats holding both as a static conflict that needs the risk owner's exception, so that no one person can both create and release payments. C-11 offers the two compliant options: drop `payment-initiator` as part of the request, or ask the risk owner for an exception. Her manager chooses to drop it; the request now contains a removal and an addition.
4. **Approvals (C-11).** The manager's approval is implicit in the request; the entitlement owner receives an approval task showing the justification, her current holdings after the change, the SoD result, and that four others in the team hold the role. He approves for 12 months. Had he not acted within five working days, the request would have been denied, not approved.
5. **Provisioning (C-11 → C-01, C-37).** C-11 removes her from the `payment-initiator` group and adds her to `payment-approver` in C-01; the operations console reads roles from C-01's groups (AZ-04). The SCIM responses and the effective time are recorded.
6. **Runtime enforcement (C-15).** When she approves a payment, the console asks the policy decision service C-15 (AZ-13): approver role present, initiator is not the approver, AAL3 for amounts at or above the threshold (Chapter 22, Lab 10). Governance made her an approver; C-15 decides each approval.
7. **Micro-certification after events (C-11).** In September she moves to a team-lead job in the same department. As for every requested grant, the mover delta (Chapter 41, Section 41.4.5) puts `payment-approver` on its 14-day grace expiry, and C-11 sends the re-justification to her new manager as a micro-certification with usage (she approved 212 payments in three months). He keeps it, so the grant restarts with a new 12-month expiry and his name as approver.
8. **Periodic review (C-11).** In the six-monthly owner certification of all `payment-approver` holders (Enterprise One's rule for sensitive entitlements; PCI DSS 7.2.4 requires it where the access is in cardholder-data scope), the owner sees each holder's last use and justification and confirms or revokes; undecided holders would be revoked at the deadline.
9. **Expiry and evidence (C-11 → C-38, C-29).** Twelve months after the latest approval the grant expires unless re-requested. The evidence record holds every step: request, SoD conflict and its resolution, approval, provisioning, both certifications, and expiry — one query for the auditor, one for an investigator.

**Failure branch — the rubber stamp and the conflict across two systems.** Two failures survive a well-built workflow. (a) *The rubber stamp*: in a later campaign, a reviewer approves all 380 items in her queue in four minutes, including `payment-approver` for someone who moved to marketing months ago and whose access was granted locally in the console, outside C-11 — so the mover delta never saw it. Enterprise One's controls: bulk approval is disabled for sensitive items; review speed is measured and an implausibly fast campaign is reopened with the reviewer's manager; and account reconciliation of the console reports role assignments not granted by C-11 as drift. (b) *The cross-system conflict*: a user holds "create vendor bank details" in the ERP and `payment-approver` in the console — each harmless alone, together a fraud path. No single application's SoD rule sees it; only C-11's cross-application rule set does, and only if both targets are connected. The rule set is therefore reviewed with the fraud team every year, and new applications that touch payments cannot go live without a connector. Detective controls caught both — late. The lesson for design is Section 42.3.3: what can be prevented should be.

## 42.6 Failure modes

### 42.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Certification fatigue | Too many items, too little context | Rubber-stamping | Risk-based scope; micro-certifications; usage data; speed checks |
| Role explosion | Roles created per request | Roles nobody understands | Owners, review dates, retirement of unused roles |
| Connector gaps | Applications not connected | Blind spots for SoD and review | Connector as a go-live requirement; account reconciliation via exports |
| Approval bottlenecks | Few approvers, long queues | Workarounds outside IGA | Delegation with audit; auto-approval for low risk within policy |
| Stale catalogue | Entitlements without owners or descriptions | Meaningless reviews | Ownership attestation; retire unowned |
| Remediation lag | Revokes ticketed, not executed | Decisions without effect | Automated revocation and verification |

*Table 42.4 — Operational failure modes of governance.*

### 42.6.2 Common mistakes

- Treating certification completion rate as the success metric.
- Mining roles bottom-up and publishing them as-is.
- Approvals that default to approve on timeout.
- SoD rules only within single applications.
- Governing human access and ignoring cloud permissions and non-human identities.
- Assembling audit evidence by hand each year.

## 42.7 Trade-offs

### 42.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Certification model | Periodic campaigns · event-driven micro-certifications · both | Both: periodic for regulated scope, event-driven for everything else | Event plumbing from lifecycle |
| Review scope | Everything · risk-based | Risk-based, with full coverage of regulated and privileged access | Risk model upkeep |
| SoD enforcement | Detective only · preventive + detective | Preventive at request and mover; detective for gaps | Rule-set maintenance with the business |
| Role definition | Bottom-up mining · top-down engineering · hybrid | Hybrid: mine to suggest, define top-down | Owner time |
| Approval on timeout | Approve · escalate · deny | Escalate then deny | Requesters must chase approvers |
| Platform | IGA suite · IdP-native governance · custom | Suite for many heterogeneous targets; IdP-native where most apps federate to one IdP | Licences versus coverage |

*Table 42.5 — Governance decisions.*

### 42.7.2 Comparison with alternatives

IdP-native governance (access reviews and access packages in the workforce IdP) covers applications that federate to that IdP and is often enough for SaaS-heavy organisations; IGA suites add connectors to heterogeneous on-premises and custom systems, cross-application SoD and richer analytics. Runtime policy (Chapters 25–27) is not an alternative: it enforces per request what governance grants. PAM (Chapter 43) governs privileged *use*; IGA governs who is *eligible*.

### 42.7.3 When not to use it

- **A heavyweight IGA suite in a small, SaaS-only organisation.** Where every application federates to one IdP, its native access reviews, groups and access packages deliver the controls at a fraction of the cost; buy a suite when connectors to heterogeneous systems and cross-application SoD are needed.
- **Certification as the primary control.** Reviews are slow and error-prone; expiry, event-driven removal and preventive SoD do most of the work. Use campaigns for regulated scope and as a backstop, not as the mechanism that keeps access right.
- **Role mining as role definition.** Mined clusters reproduce today's excess. Use mining to propose candidates, and define roles top-down with owners.
- **Governance of customer access.** Customers own their accounts and consents; IGA's request-approve-certify model does not apply. Use CIAM consent and account management (Chapters 11 and 46).
- **Governance as runtime authorization.** A certification does not stop misuse of legitimately held access in the next minute. Use PDPs and PEPs for each request (Chapter 27), PAM for privileged use (Chapter 43) and detection for abuse (Chapter 55).
- **Quarterly review of everything.** Reviewing every entitlement every quarter guarantees fatigue. Scope by risk and let expiry handle the long tail.

## 42.8 Production reality

### 42.8.1 Architecture at Enterprise One

- **C-11** with connectors to C-01, C-02, the ERP, the treasury and payments systems, AWS (CIEM), the SaaS estate via SCIM, and CSV-based reconciliation for 23 applications without APIs (illustrative).
- **Catalogue:** every entitlement owned; sensitivity in three levels; SoD rule set (cross-application) owned by the operational-risk team with the fraud team.
- **Requests:** access packages per job family; maximum durations by sensitivity; deny on timeout.
- **Certifications:** six-monthly owner reviews for PCI scope and privileged eligibility; quarterly for non-human identities; event-driven micro-certifications after moves, SoD exceptions and 90 days of non-use; fail-closed.
- **Evidence:** all records in C-11, mirrored to C-38; audit queries maintained as code.

### 42.8.2 Operations and monitoring

Metrics: revocation rate per campaign (near zero suggests rubber-stamping); median decision time per item; items decided in under five seconds; SoD violations open and their age; entitlements without owners; drift from reconciliation; time from revoke decision to verified removal.

## 42.9 Security

| Category | Content |
|---|---|
| Assets | Catalogue, policies and SoD rules; connector credentials with write access to targets; evidence records |
| Threat actors | Insiders seeking access through requests or approvals; compromised approvers; attackers who compromise IGA itself |
| Entry points | Request and approval interfaces; IGA administration; connector service accounts; reconciliation imports |
| Trust boundaries | IGA ↔ every target (write channel); IGA ↔ HR; workforce plane TB-2W |
| Attack scenarios | Collusion between requester and approver (Elevation of privilege); compromised approver account (Spoofing); IGA administrator grants access outside workflow (Elevation/Repudiation); connector credential theft (Elevation); evidence tampering (Repudiation) |
| Preventive controls | Self-approval impossible; approver eligibility; phishing-resistant approver sign-in; IGA as tier 0 with PAM for its administrators; connector credentials vaulted and scoped |
| Detective controls | Grants without workflow records; approval anomalies; reconciliation drift; changes to SoD rules |
| Recovery | Revoke grants from a compromised period; rotate connector credentials; re-run certifications (Chapter 56) |

*Table 42.6 — Governance threat model.*

## 42.10 Practice

### 42.10.1 Practical implementation

This chapter has no laboratory of its own. Requests with approver rules and separation of duties, expiry, fail-closed certification and reconciliation run in Lab 46's lifecycle engine (Chapter 41); role hierarchies and static and dynamic SoD in Lab 10 (Chapter 22); runtime enforcement of AZ-13 in Labs 11 and 15.

### 42.10.2 Exercises

1. Extend Lab 46's certification with usage data: items unused for 90 days are pre-marked "revoke" and need an explicit "keep" with a reason.
2. Write a cross-application SoD rule set for Enterprise One's procure-to-pay process (vendor master, purchase orders, goods receipt, invoice, payment release) and test it against invented holdings.
3. Design an access package for "month-end close — treasury" with entitlements, approvers, duration and SoD checks.
4. Define the evidence record schema for an entitlement assignment and write the query that answers "who approved access X for person Y, and when was it last reviewed?".
5. Propose metrics that would show a certification programme is producing decisions rather than signatures.

### 42.10.3 Investigation

On 6 August 2020 the US Office of the Comptroller of the Currency assessed an $80 million civil money penalty against Capital One, stating that the bank had failed to establish effective risk assessment processes before migrating significant information technology operations to the public cloud and had failed to correct the resulting deficiencies in a timely manner. The penalty followed the 2019 intrusion in which, according to the US Department of Justice's announcement of 29 July 2019, data was accessed "through a misconfigured web application firewall that enabled access to the data"; a GitHub user alerted Capital One on 17 July 2019, and Capital One contacted the FBI on 19 July. Analyse the case from a governance perspective: what a cloud entitlement inventory (CIEM) would have to contain to show which roles a component such as a web application firewall could assume and what data those roles could read; which governance controls — entitlement ownership, certification of non-human identities' permissions, least-privilege analysis of unused permissions — map to "risk assessment before migration"; why cloud permissions are often outside traditional IGA; and what evidence a regulator would expect an IGA programme to produce after such an incident. Distinguish what the public sources state from what they do not.

### 42.10.4 Architecture challenge

Enterprise One's auditors report that its last three certification campaigns revoked 0.4% of items while reconciliation found 6% drift. Redesign the governance programme: which reviews to stop, which to make event-driven, what context reviewers see, how SoD moves into the request path, how cloud and non-human entitlements enter the catalogue, how evidence is produced continuously, and how you would show the auditors within two quarters that the new design works.

### 42.10.5 Review questions

1. How does governance differ from runtime authorization, and why does each need the other?
2. What must every entitlement in the catalogue carry?
3. Why should approval timeouts deny rather than approve?
4. Name the four certification types and when each fits.
5. What is the danger of bottom-up role mining?
6. Which PCI DSS v4.0.1 and NIST SP 800-53 requirements do governance controls map to?

## Key takeaways

- IGA decides who should hold access and proves it; PDPs decide each request. Neither replaces the other.
- Owned, described entitlements and context for reviewers are what make decisions real.
- Prevent separation-of-duty conflicts at request time; detect the rest across applications.
- Certify by risk and by event, fail closed, and measure revocations, not completion.
- Evidence should be a query over records created as governance happens.

## Further reading

- NIST SP 800-53 Rev. 5, controls AC-2, AC-5 and AC-6 with enhancements.
- PCI DSS v4.0.1, Requirement 7 (restrict access by business need to know) and Requirement 8.
- Microsoft Learn, *Microsoft Entra ID and PCI-DSS Requirement 7* — an example mapping of governance features to requirements.
- OCC, News Release 2020-101, 6 August 2020.

## Official references

- NIST SP 800-53 Rev. 5, *Security and Privacy Controls for Information Systems and Organizations*, AC-2, AC-5, AC-6 [NIST-SP-800-53r5].
- PCI Security Standards Council, *PCI DSS v4.0.1*, June 2024, Requirements 7.2.4, 7.2.5.1, 8.2.4 [PCI-DSS-4.0.1].
- Office of the Comptroller of the Currency, *OCC Assesses $80 Million Civil Money Penalty Against Capital One*, News Release 2020-101, 6 August 2020 [OCC-2020-101].
- US Department of Justice, USAO Western District of Washington, press release, 29 July 2019 [DOJ-CAPITALONE-2019].
