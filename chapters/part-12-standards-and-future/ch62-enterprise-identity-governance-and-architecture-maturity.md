---
chapter: "62"
title: "Enterprise Identity Governance and Architecture Maturity"
part: "XII"
status: COMPLETE
version: 1.0.2
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "Hands-on laboratory: exercises (governance is practised on the book's own records: the ADR index, the risk register and the labs' evidence)"
  - "Protocol operation, message formats, cryptography: not applicable (governance chapter); access-governance mechanics are in Chapter 42"
enterprise_one_elements: [C-01, C-03, C-06, C-07, C-11, C-12, C-13, C-14, C-15, C-22, C-26, C-29, C-30, C-34, C-35, C-37, C-38, TB-7, TB-8, TB-10, AF-13, AZ-04, AZ-08, AZ-09, AZ-10, LF-06, LF-10, AP-01, AP-02, AP-04, AP-07, AP-11, R-01, R-10, R-11]
labs: []
code: []
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 62 — Enterprise Identity Governance and Architecture Maturity

## Chapter overview

An identity architecture is not finished when it is built. Without governance it decays: identities lose their owners, entitlements accumulate, decisions are made in meetings and forgotten, exceptions become permanent, and nobody can say whether the architecture is getting better or worse. Chapter 42 covered *access* governance — who should hold which entitlement. This chapter covers the governance of the identity *architecture itself*: who decides what, how decisions are reviewed and recorded, how ownership is assigned for every kind of identity, how debt is tracked, and how maturity and progress are measured.

It describes Enterprise One's governance operating model and responsible, accountable, consulted, informed (RACI), its architecture review board and ADR practice, the identity debt register, the maturity models in use — the CISA Zero Trust Maturity Model as published and a maturity model that is this book's own — the key performance and risk indicators, and an honest self-assessment of Enterprise One against them.

## Learning objectives

After studying this chapter you will be able to:

1. Distinguish governance of the identity architecture from identity governance and administration (IGA).
2. Design an identity governance operating model with a RACI that gives every decision and every identity an owner.
3. Run an architecture review board and an ADR practice that record decisions a successor can challenge.
4. Identify, register and pay down identity debt.
5. Use published maturity models accurately, and build and apply an evidence-based maturity model.
6. Define identity KPIs and KRIs that measure outcomes rather than activity.

## 62.1 Why

### 62.1.1 The problem: architecture decays without owners

Every part of this book ends with a design that works on the day it is described. Five years later, the same design is weaker unless someone has kept it true. The workforce IdP gains a legacy authentication exception for one application, and the exception outlives the application. A service account created for a migration is still active three migrations later. A team builds an API outside the platform because the paved road was slow that month (Chapter 57). A decision to accept a risk is made in a meeting and nobody can later find who made it or why. None of these is a technical failure; each is a governance failure, and identity incidents repeatedly trace back to them.

### 62.1.2 What came before, and its limits

**Identity as a project.** Many organisations treated identity as a series of projects — a directory consolidation, an SSO rollout, an IGA implementation — each closed when delivered. Projects end; identity does not, and nobody owned the result.

**Compliance-driven governance.** The next generation was governed by audit findings: access reviews because the auditor asked, privileged access management because a regulation named it. This produced controls with evidence and no architecture: the access review ran, but nobody asked why ten thousand entitlements needed reviewing.

**Maturity models as targets.** Capability maturity models brought a vocabulary of levels. Applied badly, they became scores to raise for a board slide, with levels claimed rather than evidenced and organisations compared on numbers that measure different things.

The governance described here keeps what each predecessor got right — the project's delivery discipline, compliance's evidence, maturity models' vocabulary — and adds ownership of the architecture as a product (Chapter 57), recorded decisions, and measurement of outcomes.

### 62.1.3 Problems being solved

- Every identity, human or not, has an accountable owner, and orphans are found.
- Every significant architecture decision has a record, an owner and a review date.
- Exceptions to the paved road are visible, owned and time-limited.
- Debt is registered and paid down deliberately.
- Progress is measured by outcomes (how fast a leaver loses access) rather than by activity (how many reviews were sent).

## 62.2 Foundations

### 62.2.1 Where this sits

<!-- html-figure: ch62-where -->
<!-- static-only -->
![Figure 62.0 — Where identity governance, ownership and maturity measurement act on the enterprise identity platform (CD-8)](../../diagrams/canonical/CD-8.svg)

Highlighted in the interactive edition: MCP gateway (C-34); Workforce IdP (C-01); Customer IdP / AS (C-03); Federation broker (C-06); M2M auth server (C-07); Policy admin (C-14); Policy decision (C-15); HR system (C-12); IGA / CIEM (C-11); SCIM services (C-37); PAM (C-13); SPIRE (C-22); HSM / KMS (C-26); Logging pipeline (C-38); SIEM / ITDR (C-29); Shared Signals (C-30); Agent runtime (C-35).
<!-- /static-only -->

*Figure 62.0 — Where identity governance, ownership and maturity measurement act on the enterprise identity platform (CD-8).*

Governance acts on CD-8 in three ways. **Ownership** flows from the authoritative sources: the HR system C-12 makes the line manager the owner of a workforce identity, and IGA C-11 records owners for entitlements, service accounts and — through the service catalogue (LF-06) and the agent registry (LF-10) — for workloads in SPIRE C-22 and agents in C-35 (Chapters 29, 41, 52). **Decisions** flow through the policy and administration planes: changes to authorization go through the policy repository C-14 into the decision service C-15 (Chapter 25); changes to identity providers C-01, C-03, C-06 and C-07, to privileged access C-13 (TB-8) and to the agent gateway C-34 (TB-10) pass the architecture review board described in Section 62.4.4. **Measurement** flows from telemetry: the logging pipeline C-38, SIEM/identity threat detection and response (ITDR) C-29 and the Shared Signals hub C-30 produce the records from which every key performance indicator (KPI) in Section 62.4.7 is computed, the same records Chapter 55 uses as evidence. Key custody C-26 appears because the most consequential ownership question in identity — who owns each signing key and its rotation — is a governance question (Section 62.10.3).

### 62.2.2 Before you read

This chapter builds on Chapter 42 (IGA), Chapter 57 (the platform as a product and its teams), Chapter 60 (operational maturity, Table 60.3) and Chapter 61 (standards and the control mapping). Appendix C holds the ADR template and index referred to throughout.

### 62.2.3 Key terms

| Term | Meaning in this chapter |
|---|---|
| Identity architecture governance | The decision rights, processes and records by which the identity architecture is changed and kept true. |
| IGA | Identity governance and administration: governance of *access* (requests, certification, SoD; Chapter 42). |
| Operating model | Who does what: bodies, teams, roles, cadences and escalation. |
| RACI | Responsible, Accountable, Consulted, Informed — one Accountable per activity. |
| Architecture review board (ARB) | The body that reviews significant identity architecture changes and accepts ADRs. |
| ADR | Architecture decision record (Appendix C). |
| Identity debt | Deferred work in the identity architecture whose cost grows while it is deferred (exceptions, legacy protocols, unowned identities, unrecorded decisions). |
| Maturity model | Ordered levels of capability with observable criteria. |
| KPI / key risk indicator (KRI) | Key performance indicator (progress towards an objective) / key risk indicator (early warning of exposure). |

*Table 62.1 — Governance and maturity terms.*

## 62.3 Mental models

### 62.3.1 Governance decides who decides

Governance is not the decisions themselves; it is the allocation of decision rights and the records that show they were used. A good operating model makes most decisions boring — taken by the platform team that owns the capability, inside the guard-rails — and makes a few decisions deliberate.

**Rule:** for every identity decision, one role is accountable, and the record shows who decided.
### 62.3.2 An identity without an owner is debt

Every identity — employee, contractor, partner user, service account, workload, agent, signing key — needs an owner who can say why it exists and when it should stop existing. Orphans are where attackers hide (OWASP's Non-Human Identities Top 10 lists improper offboarding first).

**Rule:** no identity is created without an owner and an end condition.
### 62.3.3 A decision not recorded is a decision that will be made again

Unrecorded decisions are re-argued, reversed by accident, or followed without anyone knowing the conditions under which they were sound. An ADR is short, but it preserves the requirement, the options rejected and the consequences accepted.

**Rule:** record significant decisions as ADRs, with the conditions that would reopen them.
### 62.3.4 Maturity is per capability and must be evidenced

An organisation is not "level 3". Its workforce authentication may be optimised while its agent governance is ad hoc. A level is a claim; it is worth only the evidence behind it.

**Rule:** assess maturity per dimension, and record the evidence for every level claimed.
### 62.3.5 Measure outcomes, and expect gaming

Activity metrics (reviews sent, trainings completed) are easy to raise without reducing risk. Outcome metrics (leaver revocation time, standing privileged accounts) are harder to game but can still be — any measure that becomes a target changes behaviour.

**Rule:** prefer outcome KPIs, pair each with a counter-metric, and review them for gaming.
## 62.4 Mechanics

### 62.4.1 The governance operating model

Enterprise One governs identity through four bodies and the platform teams of Chapter 57.

- **Identity steering group** (quarterly). Chaired by the chief information security officer (CISO) with the chief information officer (CIO), the heads of payments and lending, compliance, internal audit (as observer) and the identity architecture lead. Sets objectives, accepts residual risk above the platform teams' authority, approves the roadmap (Chapter 64) and receives KPI and maturity reports.
- **Architecture review board — identity** (fortnightly, plus on demand). Chaired by the identity architecture lead; members from each platform team, security architecture, security operations, and compliance as consulted. Reviews changes that meet the triggers of Section 62.4.4 and accepts or rejects ADRs.
- **Policy council** (monthly). Owners of authorization policy domains (payments, lending, customer data, workforce applications) agree on shared policy conventions, review high-risk policy changes and own the policy test suites (Chapters 25–27).
- **Access governance forum** (monthly). Run by the governance platform team with application and role owners: certification outcomes, SoD conflicts, role design (Chapter 42).
- **Platform teams** (continuous). Access; Authorization and enforcement; Workload identity and custody; Identity governance and detection (Section 57.8.1). Each owns its capabilities' objectives, on-call and change.

The model is federated in delivery and central in decision rights: product teams build on the platform, platform teams own capabilities, the ARB owns cross-cutting decisions, and the steering group owns risk acceptance.

### 62.4.2 Ownership and the RACI

| Activity | Steering group | ARB / identity architecture | Platform team (owning) | Application or product owner | HR | Compliance / GRC | Security operations | Internal audit |
|---|---|---|---|---|---|---|---|---|
| Identity strategy and roadmap | **A** | R | C | C | I | C | C | I |
| Significant architecture decision (ADR) | I | **A** / R | R | C | — | C | C | I |
| Standards and regulatory watch (Chapter 61) | I | **A** / R | C | I | — | R | I | I |
| Workforce identity lifecycle (LF-01…LF-03) | I | C | R | I | **A** (source) | I | I | I |
| Entitlement definition and role ownership (AZ-04) | — | C | R (C-11) | **A** | — | C | — | I |
| Access certification | I | — | R (C-11) | **A** (reviewers) | — | C | — | I |
| Authorization policy for a domain (C-14, C-15) | — | C | R | **A** (domain owner) | — | C | C | I |
| Workload and service-account ownership (LF-06) | — | C | R (C-22, C-23) | **A** | — | — | I | I |
| Agent registration and delegation scope (LF-10, AZ-09) | I | C | R (C-34, C-17) | **A** (agent owner) | — | C | C | I |
| Privileged access policy (AZ-08, TB-8) | I | C | R (C-13) | C | — | C | C | I |
| Signing-key custody and rotation (LF-09, TB-9) | I | C | **A** / R (custody team) | I | — | I | C | I |
| Identity incident response (Chapter 56) | I | C | R | C | — | C | **A** | I |
| Evidence for audits (Chapter 55) | — | I | R | R | — | **A** | C | C |
| KPI and maturity reporting | **A** | R | R | I | — | C | C | I |
| Risk acceptance above team authority | **A** | R | C | C | — | C | C | I |

*Table 62.2 — Identity governance RACI at Enterprise One (A = accountable, R = responsible, C = consulted, I = informed).*

Two rules make the RACI work. Every activity has exactly one A. And every identity type has an ownership rule enforced by the system that creates it: the HR record names the manager (C-12); a service account cannot be created in C-11 without an owner and an expiry review; a workload cannot receive an SPIFFE Verifiable Identity Document (SVID) without a service-catalogue entry with an owner (LF-06); an agent cannot be registered without a human owner, a sponsoring team and a retirement date (LF-10; AP-11). When an owner leaves, the mover/leaver process of Chapter 41 reassigns their identities and entitlements to the successor named by HR; unassigned items become debt (Section 62.4.5) within one day.

### 62.4.3 Control frameworks and risk management

Chapter 61 maps regulatory obligations to one set of identity controls. Governance adds the risk view: Enterprise One's identity risk register starts from the baseline risks R-01…R-12 (Appendix A, §11), each with an owner, the controls that mitigate it, the KRIs that warn of it (Section 62.4.7) and the residual rating accepted by the steering group. Chapter 64 consolidates the final threat model behind the register. Risk acceptance is explicit: a platform team may accept a low residual risk within its capability; the ARB may accept a medium one with an ADR; only the steering group accepts high residual risk, for a stated period. Every acceptance has an expiry date.

### 62.4.4 Architecture review and the ADR practice

**Triggers.** A change goes to the ARB when it does any of the following: creates or removes an identity plane, IdP, authorization server or trust anchor; creates a trust relationship across a boundary (TB-0…TB-10), such as a new partner federation type or a new cloud federation; introduces a new credential or authenticator type; changes a fail mode (AP-07) of an enforcement point; grants agents a new class of action (TB-10); depends on a draft specification in a critical path (Chapter 61); or departs from the paved road for more than 30 days. Everything else is a standard change owned by the platform team.

**Review.** The proposer brings a short design note that answers the same questions this book asks of every chapter: where the change sits on the canonical diagrams; which flows it touches, with a complete walkthrough and one failure branch; the fail modes; the threat model delta; the evidence it will emit; and when *not* to use it. The ARB checks the answers, not the format.

**Record.** Accepted decisions become ADRs using the template of Appendix C, numbered once and never reused, with status Proposed, Accepted, Superseded or Deprecated. An ADR names the conditions that would reopen it.

**The state of Enterprise One's ADR register (December 2026).** The index lists 22 ADRs, and none is Planned. Twenty-one are Accepted: the five that form the blueprint's spine (ADR-003 workload identity foundation, ADR-004 separate identity planes, ADR-010 cloud identity across accounts and clouds, ADR-019 CIAM multi-Region topology, ADR-020 post-quantum sequencing), the two baseline decisions of the reference architecture (ADR-001 Keycloak as reference IdP, ADR-002 OIDC as default federation protocol), and fourteen that document decisions built on the spine. One is Accepted in part, with a Proposed remainder: ADR-011 (the partner broker is decided; OpenID Federation for the bilaterally onboarded partners is not). Until November 2026, fifteen of these decisions had been made — for example JWT versus opaque tokens per API class in Table 45.5 (ADR-005) and sidecar versus ambient mesh in Table 36.3 (ADR-012) — but lived only in decision tables inside design documents, and one of them (signing-key custody, ADR-022) was described differently in two of those documents. That was *decision debt*: the choice is made but its requirements, rejected options and reopening conditions are not recorded where a successor will look, and copies drift apart. A backfill exercise in November 2026 wrote the fifteen as short-form ADRs and settled the custody question, which paid most of the debt down. What remains is smaller: the open part of ADR-011, and reopening conditions that the short-form ADRs do not yet name. Section 62.4.9 still counts it against Enterprise One's maturity, and Chapter 64's roadmap pays it down first.

### 62.4.5 Identity debt

Identity debt is any deferral whose cost grows. Enterprise One's register classifies it so that the interest can be estimated.

| Class | Enterprise One examples (December 2026) | Interest (why it grows) | Paid down by |
|---|---|---|---|
| Decision debt | Open part of ADR-011; reopening conditions not yet named in the fifteen backfilled ADRs (Section 62.4.4) | Decisions re-argued; conditions forgotten | Deciding the open parts; adding reopening conditions at each ADR's review |
| Protocol debt | SAML applications not yet moved to OIDC (ADR-002); Kerberos-only applications behind C-19 (Chapter 44); Halden's AD FS until its migration completes (Chapter 60) | Each legacy protocol keeps its attack class (Golden SAML, Kerberoasting) alive | Migration waves with parity tests (Chapter 60) |
| Credential debt | Customer password-plus-OTP fallback beside passkeys (AF-04); remaining static secrets outside workload identity (AP-04) | Phishable and leakable credentials remain targets (R-02, R-06) | Passkey adoption campaigns; workload-identity migration (Chapters 8, 33) |
| Ownership debt | Service accounts and entitlements whose owners left; agents without retirement dates | Orphans accumulate privilege unseen (R-11) | Reassignment on leave; quarterly orphan sweeps (Chapter 41) |
| Entitlement debt | Roles mined but not owned; entitlements granted by exception and never certified | Review fatigue; SoD violations (Chapter 42) | Role ownership; exception expiry |
| Exception debt | Paved-road exceptions older than 30 days; legacy-authentication exceptions in C-01 | Exceptions become architecture | Expiry enforced by the ARB |
| Cryptographic debt | Quantum-vulnerable signatures on long-lived trust anchors (Chapter 60A) | Deadlines fixed by others (NIST IR 8547) approach | ADR-020 waves |

*Table 62.3 — Identity debt classes, with Enterprise One examples.*

The register is reviewed monthly by the ARB. Each item has an owner, an estimate of the interest (incidents, audit findings, operational toil it causes), and a target date. The steering group sees the total by class each quarter, not the items.

### 62.4.6 Maturity models: what they measure, and the book's own

**CISA Zero Trust Maturity Model, version 2.0** (April 2023). The CISA model organises Zero Trust into five pillars — Identity, Devices, Networks, Applications and Workloads, and Data — with three cross-cutting capabilities: Visibility and Analytics, Automation and Orchestration, and Governance. Version 2.0 added an *Initial* stage, so each function is described at four stages: Traditional, Initial, Advanced and Optimal. The Identity pillar's functions are Authentication, Identity Stores, Risk Assessments and Access Management, with the three cross-cutting capabilities also described for identity. For Authentication, for example, the model describes Initial as MFA that may include passwords as one factor, Advanced as beginning to authenticate all identities with phishing-resistant MFA (including initial passwordless MFA via FIDO2 or Personal Identity Verification (PIV) cards), and Optimal as continuously validating identity with phishing-resistant MFA, not only when access is first granted. The model was written for US federal agencies; it is a useful external reference for any organisation, but it is not a certification and its stages are not a compliance target outside the federal context.

**NIST Cybersecurity Framework 2.0 Tiers.** CSF 2.0 defines four Tiers — Partial, Risk Informed, Repeatable and Adaptive — that describe how rigorous an organisation's cybersecurity risk governance and management practices are. NIST describes the Tiers as a progression from informal, ad hoc responses to agile, risk-informed and continuously improving approaches, and encourages progression to higher Tiers when risks or mandates are greater; it does not present them as a scoring scheme. Enterprise One uses them to describe its risk governance to the board, not to score identity capabilities.

**Chapter 37** covers the DoD Zero Trust Strategy's capabilities and activities; **Chapter 60** (Table 60.3) gives an operations maturity scale for the identity platform.

**The book's own identity architecture maturity model.** The models above either cover Zero Trust as a whole or one aspect of identity. To assess an identity architecture end to end, this book defines its own model: ten dimensions, five levels named as in Table 60.3, and observable evidence for each level. *It is this book's construction, not a published standard*, and it is calibrated against the designs of earlier chapters rather than against industry surveys.

| Dimension | 1 Ad hoc | 2 Managed | 3 Defined | 4 Measured | 5 Optimising |
|---|---|---|---|---|---|
| D1 Authentication (Ch 5–11) | Passwords; MFA where mandated | MFA for all workforce; SMS/OTP common | Phishing-resistant for workforce and admins; passkeys offered to customers; recovery designed | Phishing-resistant coverage and recovery fraud measured per population; fallbacks shrinking | Phishing-resistant by default for all populations; recovery as strong as sign-in |
| D2 Federation and SSO (Ch 12–20) | Per-application credentials | SSO for most SaaS | One OP per plane; broker for partners; profiles at external boundaries | Coverage and assertion-validation failures measured; partner onboarding time tracked | Federation as code; automated partner trust (metadata, OpenID Federation where justified) |
| D3 Authorization (Ch 21–28, 45) | In application code | Roles in IdP groups | Central PDP with tested policy for high-risk decisions; PEP fail modes documented | Decision logs analysed; policy coverage measured; broken object-level authorization (BOLA) tests in CI | Policy as code everywhere justified; continuous verification of policy intent |
| D4 Lifecycle and access governance (Ch 19, 41–42) | Ticket-driven | HR feed for joiners | HR-driven JML; certification; SoD rules | Leaver latency and certification quality measured | Event-driven lifecycle; certification focused by risk; near-zero orphans |
| D5 Privileged access (Ch 43–44) | Standing admin accounts | Vaulted credentials | JIT elevation, AAL3, session recording; tiered AD | Standing privilege counted; break-glass drills | Zero standing privilege except break-glass; privileged actions policy-checked |
| D6 Machine identity (Ch 29–36) | Shared secrets in config | Secrets manager | Workload identity (SPIFFE, cloud federation) for most services; owners for NHIs | Long-lived secret count and age measured; rotation automated | No long-lived workload secrets; non-human identity (NHI) lifecycle event-driven |
| D7 Agent identity (Ch 52, 52A) | Agents use user tokens or service accounts | Agent inventory | Agents as principals with delegation via exchange; tool gateway | Delegations measured (scope, expiry, human approvals); misuse detected | Delegation bounded and revocable in real time across organisations |
| D8 Detection and response (Ch 53–56) | Logs exist somewhere | Central logs for IdPs | Common schema; ITDR detections; identity playbooks | Detection coverage and mean time to detect and to respond (MTTD/MTTR) measured; drills | Signals shared and acted on across organisations (Shared Signals Framework (SSF)) automatically |
| D9 Operations and resilience (Ch 60) | As Table 60.3 level 1 | As level 2 | As level 3 | As level 4 | As level 5 |
| D10 Architecture governance (this chapter, Ch 61) | Decisions in meetings | Some ADRs; ad hoc reviews | ARB with triggers; ADRs for all significant decisions; standards watch; debt register | KPIs and debt reported quarterly; ADR coverage complete | Governance metrics drive the roadmap; reopening conditions monitored |

*Table 62.4 — The book's identity architecture maturity model (the book's own construction; levels named as in Table 60.3).*

### 62.4.7 KPIs and KRIs

| Indicator | Type | Definition | Source | Enterprise One now (illustrative) | Target (illustrative) | Counter-metric |
|---|---|---|---|---|---|---|
| Phishing-resistant workforce sign-ins | KPI | Share of interactive workforce sign-ins with a phishing-resistant authenticator | C-01 logs via C-38 | 95% (Halden's 400 users not yet migrated) | 99% | Help-desk recovery volume |
| Customer passkey sign-ins | KPI | Share of customer sign-ins using a passkey | C-03 | 38% | 60% | Recovery requests; abandonment |
| Leaver revocation time | KPI | p95 time from HR termination to sessions and tokens revoked everywhere (FS-08) | C-11, C-30, C-29 | 11 min | ≤ 15 min (Continuous Access Evaluation Profile (CAEP) receivers ≤ 1 min) | Accounts disabled in error |
| Orphaned identities | KRI | Service accounts, workloads and agents without a current owner | C-11, service catalogue, agent registry | 140 | 0 older than 7 days | Reassignment churn |
| Standing privileged accounts | KRI | Accounts with standing administrative privilege, excluding break-glass | C-13, C-02, C-10 | 12 | 0 | Emergency elevations |
| Long-lived workload secrets | KRI | Static secrets used by workloads, and their age | C-27, scanner | 63 (oldest 400 days) | Decreasing to 0 where an alternative exists | Rotation failures |
| Paved-road coverage | KPI | Share of APIs onboarded through the platform (Chapter 57) | Catalogue, C-18 | 94% | 100% | Onboarding lead time |
| API onboarding lead time | KPI | Working days from registration to first production call | Catalogue | 2.5 days | < 3 days | Exceptions granted |
| Certification quality | KRI | Revocation rate and median time per decision in certifications | C-11 | 3% revoked; 4 s per item | Rubber-stamp alarm below 6 s | Campaign completion |
| Detection coverage | KPI | Share of CD-9 attack classes with a tested ITDR detection (Chapter 53) | C-29 | 12 of 14 | 14 of 14 | False-positive rate |
| Identity MTTD / MTTR | KPI | Median time to detect and to contain identity incidents | Case records | 35 min / 3 h | 15 min / 1 h | Incidents closed without root cause |
| Agent delegations bounded | KPI | Share of agent delegations with scope, expiry and named human owner (AP-11) | C-17, C-34 | 100% (pilot) | 100% | Human approvals per day per approver |
| Decision debt | KRI | ADRs with an open part; ADRs without reopening conditions | ADR index | 1; 15 | 0; 0 | ADRs written without review |
| Standards inventory freshness | KPI | Volatile rows checked within cadence (Chapter 61) | Watch inventory | 100% | 100% | — |

*Table 62.5 — Identity KPIs and KRIs (values illustrative except decision debt, which is counted from the ADR index).*

The counter-metric column is the defence against gaming. A rising phishing-resistant share with rising help-desk recoveries means the recovery path is absorbing the attack (Chapter 11). A falling certification revocation rate with a falling time per item means reviewers are approving without reading.

### 62.4.8 Audit readiness

Audit readiness is a by-product of the architecture, not a season. Evidence is a query over sealed records (Chapter 55, Section 55.3.4); the control mapping of Chapter 61 tells an auditor which query answers which clause; the RACI tells them who to interview; the ADR register tells them why a control is designed as it is. Enterprise One measures readiness by one number: the share of mapped controls whose evidence query ran successfully in the last month. Missing evidence is treated as a finding before an auditor finds it (Section 55.3.5).

### 62.4.9 Enterprise One's self-assessment

Figure 62.1 shows Enterprise One's assessment against the book's model in November 2026 and its target for the end of 2028. The evidence for each level is the chapter text cited in Table 62.4; where Enterprise One falls short of a level, the gap is named.

<!-- html-figure: ch62-radar -->
<!-- static-only -->
*Figure 62.1 — Enterprise One's self-assessment against the book's identity architecture maturity model: November 2026 and target end-2028. Interactive in the HTML edition.*

| Dimension | Nov 2026 | Evidence and gap | Target end-2028 |
|---|---|---|---|
| D1 Authentication | 3 | Workforce passkeys and AAL3 for admins (Ch 8, 43); gap: Halden users on push MFA until migration; customer OTP fallback | 4 |
| D2 Federation | 3 | One workforce OP, partner broker, FAPI 2.0 for partner APIs (ADR-004, Ch 20); gap: SAML estate | 4 |
| D3 Authorization | 3 | Central PDP with tested Cedar/OPA policy for payments (Ch 26–27); gap: coverage of internal applications | 4 |
| D4 Lifecycle and governance | 3 | HR-driven JML, certification, SoD (Ch 41–42); gap: certification quality measured only since 2026 | 4 |
| D5 Privileged access | 3 | JIT, AAL3, session recording (Ch 43); gap: 12 standing privileged accounts | 4 |
| D6 Machine identity | 3 | SPIRE and Pod Identity (ADR-003); gap: 63 static workload secrets | 4 |
| D7 Agent identity | 2 | Registry, exchange and tool gateway in pilot (Ch 52, 52A); gap: not yet for all internal tools | 3 |
| D8 Detection and response | 3 | OCSF telemetry, ITDR rules, playbooks (Ch 53–56); gap: 12 of 14 attack classes covered | 4 |
| D9 Operations | 3 | Table 60.3 (level 4 for C-03) | 4 |
| D10 Architecture governance | 2 | ARB and watch exist; gap: fifteen ADRs backfilled in November 2026 without reopening conditions; open part of ADR-011 | 4 |
<!-- /static-only -->

Three points about the assessment matter more than the numbers. **It is uneven on purpose**: agent identity is at level 2 because the capability is new, and pushing it to level 4 by 2028 would mean governing a pilot as if it were mature. **The lowest score is governance**: Enterprise One has built well and recorded poorly, which is common in organisations that grew their architecture through projects. **Level 4 everywhere is not the goal**: level 5 in a dimension makes sense only where risk justifies the cost; Enterprise One targets it nowhere before 2028.

Against the CISA model's Identity pillar, Enterprise One's own reading (not a CISA assessment) is that its workforce authentication meets the model's Advanced description — phishing-resistant MFA for all workforce identities is in place except Halden's — while the Optimal description, continuous validation with phishing-resistant MFA, is reached only for sessions covered by CAEP and the access proxy (Chapter 40).

## 62.5 End-to-end flows

### 62.5.1 A partner agent asks for write access: a complete walkthrough

A partner merchant platform asks that its agent — a partner-operated agent (Appendix A, §1.2, E1-A7(c)) — be allowed to change payout accounts through `settlement-api` (Chapter 57, Section 57.5.3), which today permits agents only to read. The walkthrough follows the request through Enterprise One's governance.

1. **Request (product owner, partner management).** The settlement product owner receives the request with a business case: fewer manual changes, faster settlement. The product owner is Accountable for the API's authorization policy (Table 62.2) and opens a design note.
2. **Triage (identity architecture).** The change grants agents a new class of action across TB-7 (partner) and TB-10 (agent tools) on a payment-adjacent path whose fail mode is closed (AP-07). It meets two ARB triggers; it is not a standard change.
3. **Design note (product team with the Authorization and enforcement platform team).** The note places the change on CD-5 and CD-4: partner agent → C-07 (client credentials with agent identifier claims, AF-13) → C-18 (AZ-01) → `settlement-api` → C-15 (AZ-02, AZ-10 tenant scope). It walks the flow and a failure branch — prompt injection in the partner's agent changing a payout account to an attacker's (AT-14, risk R-10) — and proposes that `payout:update` from an agent creates a *pending* change that a partner finance administrator must approve in the partner portal at AAL2 within five minutes, with four-eyes, as Section 57.5.3 already requires for human callers.
4. **Review (ARB).** Security operations asks for a detection; compliance asks whether the change creates a payment-services obligation (it does not: payout account changes are account administration, and the approval stays with a human); the Access platform team asks how the agent identifier claim is bound to the partner's client. The ARB accepts the design with conditions and records a new ADR (Accepted; the next free number) naming the reopening condition: "any proposal to let partner agents complete payout changes without a human approval".
5. **Ownership (C-11, partner delegated administration).** The partner's agent receives a new entitlement `payout-change-preparer`, owned by the partner's administrator under AZ-10 and certified quarterly; Enterprise One's product owner owns the policy; the agent's registration names the partner-side human owner and a retirement date.
6. **Policy (C-14 → C-15).** The policy change goes through the repository with tests for the new effect (pending, not permit) and for denial when the approval is missing, stale or from the same partner user who configured the agent. The bundle is signed and distributed (Chapter 25).
7. **Measurement (C-38, C-29).** Two indicators are added to Table 62.5's reporting: pending agent-prepared changes per partner per day, and the share approved without modification (a rubber-stamp alarm). An ITDR rule alerts on agent-prepared changes to accounts first seen in the last 24 hours.
8. **Risk register.** R-10 (agent privilege escalation) gains this control and these KRIs; its residual rating is reviewed by the ARB and reported to the steering group.
9. **Final state.** One new capability, one ADR, one entitlement with an owner, one tested policy change, two KPIs, one detection, and a reopening condition — all findable by a successor.

**Failure branch — the decision made in a chat thread.** Suppose instead that the product owner, under pressure, had asked a platform engineer to "just allow the agent scope" and the engineer had added `payout:update` to the partner client's allowed scopes in C-07. The gateway would admit the calls (AZ-01 checks scope, not intent); the PDP policy for agents had no pending effect, so the first prompt-injected request would change a payout account directly. Nothing records why the scope exists or who decided. Enterprise One's governance catches this in three places, in order of preference: C-07 client changes for partner clients are configuration as code and require an ARB-tagged change ticket (prevention); the KPI "agent delegations bounded" falls below 100% because the scope has no expiry or human approval (detection within a day); the monthly debt review lists a scope without an ADR (late detection). The lesson is not that engineers are careless, but that governance must be cheaper than bypassing it: the ARB meets fortnightly and on demand, and a design note is two pages.

```mermaid
flowchart TB
    A["Change proposed"] --> B{"Crosses a trust boundary,<br/>adds a plane, IdP or credential type,<br/>or changes a fail mode?"}
    B -- "yes" --> F["Design note and ARB review"]
    B -- "no" --> C{"Agents gain a new class of action,<br/>or a draft standard on a critical path?"}
    C -- "yes" --> F
    C -- "no" --> D{"Departs from the paved road<br/>for more than 30 days?"}
    D -- "yes" --> E["Exception with owner and expiry<br/>entered in the debt register"]
    D -- "no" --> S["Standard change by the platform team"]
    F --> G{"Accepted?"}
    G -- "yes" --> H["ADR accepted with reopening conditions<br/>owner, policy, KPIs, detection"]
    G -- "no" --> R["Rejected or redesigned<br/>reasons recorded"]
    H --> K["Risk register and KPIs updated"]
```
<!-- html-figure: ch62-mmd-1 -->

*Figure 62.2 — The ARB triage decision tree: which changes need a design note and an ADR.*

## 62.6 Failure modes

### 62.6.1 Operational failure modes

| Failure | Cause | Effect | Prevention |
|---|---|---|---|
| Governance theatre | Bodies meet and minute, but decisions happen elsewhere | Records describe a fiction; real decisions unreviewed | Measure ADR coverage and changes without ADRs; small, fast ARB |
| ARB as bottleneck | Every change reviewed; slow cadence | Teams bypass governance; side roads | Clear triggers; on-demand reviews; standard changes delegated |
| Maturity inflation | Levels claimed for a board slide | Investment withheld where needed | Evidence per level; internal audit samples the evidence |
| KPI gaming | Targets without counter-metrics | Metric improves, risk does not | Counter-metrics (Table 62.5); review indicators yearly |
| Ownerless identities | Owner leaves; no reassignment | Orphans with privilege (R-11) | Reassignment in the leaver flow; orphan KRI |
| Permanent exceptions | No expiry on exceptions | Exceptions become architecture | Expiry enforced; debt register |
| Model mismatch | Using a federal Zero Trust model as a compliance target in a private firm | Effort on the wrong gaps | Use external models as references; own model for decisions |

*Table 62.6 — Failure modes of identity architecture governance.*

### 62.6.2 Common mistakes

- Treating IGA as identity governance, so that access is governed and architecture is not.
- One RACI with several accountable roles for the same activity.
- Writing ADRs after implementation to justify a decision already made, without the options that were rejected.
- Reporting maturity as one number.
- Measuring the number of access reviews instead of the speed and accuracy of revocation.

## 62.7 Trade-offs

### 62.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Governance model | Central; federated; central decision rights with federated delivery | The last for any organisation with several product lines and a platform team | Coordination; clear triggers needed |
| ARB weight | Heavyweight (every change); trigger-based; none | Trigger-based for most; heavier only where regulation demands prior approval | Triggers must be maintained |
| Maturity model | Published model only; own model only; both | Both: published for external reference, own for decisions | Calibration effort for the own model |
| Indicators | Many activity metrics; few outcome KPIs with counter-metrics | Few outcome KPIs | Some outcomes are slow to measure |
| ADR scope | Every decision; significant decisions | Significant decisions as defined by the ARB triggers | Judgement at the boundary |

*Table 62.7 — Governance and maturity decisions.*

### 62.7.2 Comparison with alternatives

A **compliance-led** model, where GRC owns identity governance, produces strong evidence and weak architecture; it suits organisations whose identity is bought entirely as SaaS. A **platform-led** model without an ARB, where each platform team decides within its capability, is fast and fails at the boundaries between capabilities — exactly where the failure branch of Section 62.5.1 occurred. Enterprise One combines platform ownership with a light ARB for cross-cutting decisions.

### 62.7.3 When not to use it

- **A formal ARB in a small organisation.** A firm with one identity engineer needs a decision log and a peer review, not a board. Use lightweight ADRs in the repository instead.
- **A published maturity model as a target.** The CISA model's stages describe federal Zero Trust progress; adopting "Optimal in every function" as a private-sector target wastes effort on functions that do not match the firm's risks. Use it as a reference and set targets from the risk register.
- **Maturity scores to compare organisations.** Self-assessed levels in different firms measure different things; benchmark outcomes (leaver latency, phishing-resistant coverage) instead.
- **KPIs without owners or counter-metrics.** An indicator nobody owns is noise; an indicator without a counter-metric invites gaming. Drop it rather than report it.
- **ADRs for reversible, local choices.** A library version or a dashboard layout does not need an ADR; record it in the change history.

## 62.8 Production reality

### 62.8.1 Cadence and reporting

Monthly: debt review and KPI review by the ARB; access governance forum; policy council. Quarterly: steering group with KPIs, KRIs, maturity changes (with evidence), debt totals by class, risk acceptances due for renewal. Yearly: re-assessment of all ten dimensions with internal audit sampling the evidence; review of the indicator set itself.

### 62.8.2 Tooling

The ADR register lives in the architecture repository (Appendix C reproduces it); the debt register and risk register in the GRC tool with links to ADRs; KPIs are queries over C-38 records published to a dashboard owned by the governance and detection platform team. Nothing important lives only in slides.

### 62.8.3 People

Governance depends on the identity architecture lead's authority and on platform teams' willingness to bring decisions forward. Enterprise One makes the latter rational: ARB-accepted designs get priority from the platform teams, and an accepted ADR is the fastest route to production for anything that crosses a boundary.

## 62.9 Security

| Category | Content |
|---|---|
| Assets | Decision rights; the integrity of the ADR, risk and debt registers; the accuracy of KPIs; ownership data |
| Threat actors | Insiders bypassing review; attackers seeking unowned identities; teams under delivery pressure |
| Entry points | Configuration changes outside the change process; exceptions without expiry; certifications approved without review |
| Trust boundaries | TB-8 privileged plane (who may change identity systems); TB-7 and TB-10 (where new trust is most often granted informally) |
| Attack scenarios | Scope granted informally to a partner client (Elevation of privilege); orphaned service account used for persistence (Spoofing); KPI data manipulated to hide a backlog (Tampering); decision reversed with no record (Repudiation) |
| Preventive controls | Configuration as code with ARB-tagged changes for boundary components; ownership enforced at creation; expiry on exceptions |
| Detective controls | Orphan and standing-privilege KRIs; changes without ADR reference; certification-quality alarms; ITDR rules on new trust (Chapter 53) |
| Recovery | Revert configuration from code; revoke informal grants; record the decision retrospectively with the steering group's risk acceptance or reversal |

*Table 62.8 — Threat model of identity architecture governance.*

## 62.10 Practice

### 62.10.1 Practical implementation: exercises on the book's own records

The book's records are a realistic governance data set: Appendix C (the ADR index), Appendix A, §11 (the risk register) and §12 (open items), and the labs' evidence (Lab 44). Use them for the exercises below.

### 62.10.2 Exercises

1. Extend ADR-012 (sidecar versus ambient mesh, in Appendix C) from its short form to the full template of Appendix C, using Table 36.3 and Section 36.7.3. Name its reopening conditions.
2. Assess one organisation you know against Table 62.4. For each level claimed, write the evidence; for each gap, the debt class from Table 62.3.
3. Define a counter-metric for "customer passkey sign-ins" other than the one in Table 62.5, and explain what gaming it detects.
4. Assign owners in Table 62.2 for the identity of a CI/CD pipeline (C-33, AF-14).

### 62.10.3 Investigation: Storm-0558 as a governance failure

The US Cyber Safety Review Board's report on the 2023 compromise of Microsoft-hosted email (Chapters 53 and 55 discuss the logs and the token-validation flaw) concluded that the intrusion was preventable and described Microsoft's security culture as inadequate; the key the attacker used was a 2016 consumer Microsoft account (MSA) signing key (secondary summary of the report). Read the board's findings with governance in mind. Questions: (a) Which activities of Table 62.2 — signing-key custody and rotation in particular — correspond to the failures the board described, and who should have been Accountable? (b) Which KRI in Table 62.5, or which new one, would have shown the risk of an old signing key remaining trusted? (c) Write the reopening condition you would attach to an ADR on signing-key rotation (Chapters 35 and 60).

### 62.10.4 Architecture challenge

Enterprise One expects a thousand internal agent instances across forty agent types by 2028, many created by product teams. Design their governance: the registration and ownership rules (LF-10), the ARB triggers for agent capabilities, the KPIs and KRIs for agent delegation, the debt classes specific to agents, and how D7 in Table 62.4 moves from level 2 to level 3. State what you would refuse to govern centrally.

### 62.10.5 Review questions

1. How does governance of the identity architecture differ from IGA?
2. Why must each activity in a RACI have exactly one accountable role?
3. Name four ARB triggers and explain why each is a trigger.
4. What is decision debt, and how much of it does Enterprise One carry?
5. What are the four stages of the CISA Zero Trust Maturity Model v2.0, and what does the Authentication function look like at Advanced?
6. Why does the book's model assess ten dimensions rather than give one level?

## Key takeaways

- Governance allocates decision rights and records their use; IGA is one part of it.
- Every identity needs an owner and an end condition; orphans are debt with interest.
- ADRs preserve requirements, rejected options and reopening conditions; Enterprise One backfilled fifteen of its 22, and their missing reopening conditions, with the open part of ADR-011, remain its largest decision debt.
- Use published maturity models accurately and as references; assess your own architecture per dimension, with evidence.
- Measure outcomes, pair each KPI with a counter-metric, and make governance cheaper than bypassing it.

## Further reading

- Chapter 42 — identity governance and administration (access governance mechanics).
- Chapter 57, Section 57.8 — platform teams, objectives and roadmap.
- CISA, *Zero Trust Maturity Model, Version 2.0* (April 2023).
- NIST, *The NIST Cybersecurity Framework (CSF) 2.0*, NIST CSWP 29 (26 February 2024) — the Tiers and the Govern function.
- OWASP Non-Human Identities Top 10 (2025) — ownership and offboarding of machine identities.

## Official references

- CISA, "CISA Releases Zero Trust Maturity Model Version 2" (11 April 2023): https://www.cisa.gov/news-events/alerts/2023/04/11/cisa-releases-zero-trust-maturity-model-version-2 ; Identity pillar functions and Authentication stage descriptions as rendered by Microsoft Learn, "Configure Microsoft cloud services for the CISA Zero Trust Maturity Model, Identity pillar": https://learn.microsoft.com/en-us/security/zero-trust/cisa-zero-trust-maturity-model-identity (accessed 2026-11-24).
- NIST, *The NIST Cybersecurity Framework (CSF) 2.0*, NIST CSWP 29: https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf ; NIST news release, 26 February 2024 (accessed 2026-11-24).
- OWASP Non-Human Identities Top 10 — 2025: https://owasp.github.io/www-project-non-human-identities-top-10/2025/top-10-2025/ (as cited in Chapter 29).
- Cyber Safety Review Board, *Review of the Summer 2023 Microsoft Exchange Online Intrusion*, released April 2024 [INC-2024-CSRB-M365].
