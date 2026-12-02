---
chapter: "21"
title: "Authorization Fundamentals"
part: "IV"
status: COMPLETE
version: 0.2.1
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Hands-on laboratory: exercises only (LAB_STRATEGY §8); Labs 10-15 in Chapters 22-27 build on this chapter"
  - "Individual models (RBAC, ABAC, ReBAC) in depth: Chapters 22-24"
  - "Engines and enforcement architecture in depth: Chapters 26-27"
enterprise_one_elements: [AP-01, AP-06, AP-07, C-14, C-15, C-16, C-18, C-19, C-21, AZ-01, AZ-02, AZ-03, AZ-04, AZ-05, AZ-13, C-01, C-05, C-11, C-34, C-38, C-29, AZ-06, AZ-09]
labs: []
code: []
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 21.2.1 Where this sits with Figure 21.0 (CD-5); Section 21.5.2 rewritten as a numbered walkthrough of AZ-13's enforcement layers with a broken-object-level-authorization failure branch; Section 21.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch21-v0.1.1-rules/)"
---

# Chapter 21 — Authorization Fundamentals

## Chapter overview

Authentication answers *who is asking*; authorization answers *may this subject perform this action on this resource, now*. Chapter 2 introduced the access chain, the reference monitor and the confused deputy. This chapter opens Part IV by turning those ideas into an engineering vocabulary that every later chapter reuses: the authorization request (subject, action, resource, context), the decision and its obligations, the separation of decision from enforcement, the lifecycle through which authorization policy is authored, tested, deployed, evaluated and audited, and the choice between centralized and distributed authorization.

The emphasis is practical. The most common serious vulnerability in modern APIs is not broken cryptography but a missing or wrong authorization check on an object the caller names. The chapter shows why that happens, how to model authorization so that the check cannot be forgotten, and how Enterprise One places its decision and enforcement points. There is no lab; Chapters 22–27 build Labs 10–15 on this vocabulary.

## Learning objectives

After studying this chapter you will be able to:

1. Decompose any access request into subject, action, resource and context, and name the attributes each carries.
2. Distinguish permissions, policies, decisions, obligations and entitlements.
3. Explain why decision and enforcement are separated, and what the policy enforcement, decision, information and administration points do.
4. Describe the authorization lifecycle from policy authoring to audit and recertification.
5. Choose between centralized, distributed and hybrid authorization for a given system, with explicit costs.
6. Recognise broken object-level and function-level authorization and design them out.

## 21.1 Why

### 21.1.1 Historical background

Access control began inside operating systems. Lampson's access matrix (1971) gave a vocabulary of subjects, objects and rights; Saltzer and Schroeder (1975) contributed fail-safe defaults, complete mediation and least privilege; Anderson's reference monitor (1972) required that every access be mediated by a tamper-proof, verifiable component (Chapter 2, Section 2.4.6). Mandatory and discretionary access control followed in military and commercial systems, role-based access control was formalised in the 1990s and standardised as ANSI INCITS 359 in 2004 (revised 2012; Chapter 22), and attribute-based access control was described by NIST SP 800-162 in 2014 (Chapter 23).

Two shifts changed the problem. First, applications moved to the network: the "object" became a URL, a database row or an API resource identifier chosen by a remote caller, and the check moved from the kernel into application code written by every team. Second, authorization became distributed: one business action now crosses a gateway, several services, queues and data stores, each of which must enforce part of the decision. Google's Zanzibar (2019) showed authorization run as a shared global service; the OpenID Foundation's AuthZEN Authorization API 1.0 (Final, January 2026) standardised how an enforcement point asks a decision service for a decision. OWASP's API Security Top 10 2023 lists *Broken Object Level Authorization* as API1 and *Broken Function Level Authorization* as API5 — the same failure Lampson's matrix exists to prevent, rediscovered in every generation of software.

### 21.1.2 Problems being solved

- **Who may do what to which resource, under which conditions** — expressed once, applied everywhere.
- **Complete mediation in distributed systems** — every path to a resource passes an enforcement point.
- **Change at business speed** — people join, move and leave; resources are shared and unshared; policy changes without redeploying every service.
- **Explainability and evidence** — auditors, regulators and incident responders need to know *why* an access was permitted and under which policy version.
- **Least privilege at scale** — millions of resources and principals, without either role explosion or blanket access.

## 21.2 Foundations

### 21.2.1 Where this sits

<!-- html-figure: ch21-where -->
<!-- static-only -->
![Figure 21.0 — Where authorization sits: the decision and enforcement architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: Caller; Access proxy (C-19); API gateway (C-18); Service mesh (C-21); Service; MCP gateway (C-34); Policy administration (C-14); Policy decision (C-15); IGA (C-11); ReBAC store (C-16); Risk engine (C-05); Systems of record; Decision log (C-38).
<!-- /static-only -->

*Figure 21.0 — Where authorization sits: the decision and enforcement architecture (CD-5).*

Figure 21.0 is the authorization architecture whose vocabulary this chapter defines, and every Part IV chapter zooms into one part of it. Enforcement points sit in the request path: the API gateway C-18 at TB-0 (coarse admission, AZ-01), the access proxy C-19 for workforce web access, the service mesh C-21 between services (AZ-06), the services themselves (object-level decisions, AZ-02, AZ-13) and the MCP gateway C-34 for agent tool calls (AZ-09). They ask the policy decision service C-15, which evaluates policy authored and tested in policy administration C-14 (Chapter 25) with information from policy information points: roles and entitlements from IGA C-11 (Chapter 22), relationships from the ReBAC store C-16 (Chapter 24), risk from C-05 (Chapter 7) and resource attributes from systems of record (Chapter 23). Every decision is logged with its policy version to the logging pipeline C-38 and SIEM/ITDR C-29. What arrives from the identity side is a token: the authorization server C-03 and token exchange C-17 tell the caller's identity, client and authentication strength (Chapters 13–15); this part of the book decides what that identity may do. Chapter 27 owns the full architecture and the flagship walkthrough of a decision (FS-07).

### 21.2.2 Before you read

- **Chapter 2** — the access chain (Section 2.3.4), authorization as a decision (2.4.5), the reference monitor and PEP/PDP separation (2.4.6), the models in one paragraph (2.4.7) and the confused deputy (2.5.2.2).
- **Chapter 13** — OAuth scopes are *delegation* of a client's access, not a full authorization model.
- **Chapter 15** — token exchange, `act`, and Rich Authorization Requests (RFC 9396), which Part IV uses as inputs.

### 21.2.3 Key terms

| Term | Meaning |
|---|---|
| Subject | The principal on whose authority the request is made: a user, workload, device or agent, with attributes and authentication context |
| Actor | The principal actually sending the request when it differs from the subject (Chapter 2, Section 2.3.3) |
| Resource / object | The thing acted on, identified by type and identifier; "object" is the operating-systems term |
| Action | The operation requested (`read`, `approve`, `transfer`), ideally a business verb rather than an HTTP method |
| Context | Facts about the request environment: time, network, device posture, authentication strength, risk, purpose |
| Permission | A pair (action, resource or resource type) that may be granted |
| Entitlement | A permission or role actually held by a subject (the governance view; Chapter 42) |
| Policy | A rule set mapping requests to decisions |
| Decision | Permit or deny, optionally with obligations, advice and a reason |
| Obligation | Something the enforcement point must do for the decision to stand (log, require step-up, redact fields) |
| PEP / PDP / PIP / PAP | Policy enforcement, decision, information and administration points (Section 21.4.3) |

*Table 21.1 — Key terms used throughout Part IV.*

## 21.3 Mental models

### 21.3.1 Every check is a function of four inputs

Every authorization check, however it is coded, answers `decide(subject, action, resource, context) → decision`. Code that checks only that a user is logged in has dropped three of the four inputs; code that checks a role but not which resource has dropped one. Writing the request out explicitly — as the AuthZEN API does — makes missing inputs visible in review.

**Rule:** write every authorization check as a four-input question, and treat a check that ignores the resource as a vulnerability until proven otherwise.

### 21.3.2 Decide in one place, enforce in many

The decision needs policy and data; enforcement needs to be in the path of the request. Mixing them scatters policy across code paths that drift apart. Separating them lets one policy be enforced by a gateway, a service, a mesh sidecar and a data layer, each catching what the others cannot see.

**Rule:** centralise policy and its governance; distribute enforcement to every path that reaches the resource.

### 21.3.3 Absence of a permit is a deny

Default deny is the only safe default (Saltzer and Schroeder's fail-safe defaults). An unknown action, an unknown resource type, a missing attribute, an evaluation error or an unreachable decision point all produce deny unless a documented exception says otherwise (AP-07).

**Rule:** permit only what a policy explicitly permits; make every error path deny, and make every exception to that explicit and reviewed.

### 21.3.4 Coarse at the edge, fine at the resource

An API gateway can check that a token is valid, intended for this API and carries the right scope; it cannot know who owns account 4711. The service that loads the account can. Authorization is layered: coarse checks early and cheaply, fine-grained checks where the resource and its relationships are known.

**Rule:** never let a coarse check (scope, role, route) stand in for the object-level check that only the resource owner can perform.

### 21.3.5 Authorization is a lifecycle, not a line of code

Policies are written, reviewed, tested, deployed, evaluated, logged, measured and retired; the entitlements they reference are granted, certified and revoked. A correct check backed by stale entitlements is still wrong.

**Rule:** govern policy like code and entitlements like inventory — versioned, tested, reviewed and recertified.

## 21.4 Mechanics

### 21.4.1 The authorization request

A complete request names four things, each with attributes:

| Element | Identifier | Typical attributes | Source |
|---|---|---|---|
| Subject | `type` and `id` (for example `user` / issuer-qualified subject) | roles, groups, department, clearance, employment status, `acr`, `amr`, `auth_time`, actor (`act`) | Token claims, directory, IGA (Chapter 42) |
| Action | `name` (`approve`, `read`) | business verb, sensitivity | Route or method mapping in the PEP |
| Resource | `type` and `id` (`payment` / `pay-889`) | owner, tenant, classification, amount, state, parent | The resource's own system of record |
| Context | — | time, IP and network zone, device posture, risk score, purpose, `authorization_details` | Request, risk engine (C-05), device management (C-31) |

*Table 21.2 — The four elements of an authorization request.*

The AuthZEN Authorization API 1.0 adopts exactly this shape: a `subject`, `resource` and `action` (each with required identifiers and optional `properties`) and an optional `context`, answered by a boolean `decision` with an optional response `context` (Chapter 27 uses it in Lab 15). An illustrative request:

```json
{
  "subject":  { "type": "user", "id": "u-1001", "properties": { "roles": ["payments-approver"], "acr": "aal3" } },
  "action":   { "name": "approve" },
  "resource": { "type": "payment", "id": "pay-889", "properties": { "initiator": "u-1002", "amount_eur": 25000 } },
  "context":  { "time": "2026-11-23T10:14:00Z", "network_zone": "corp-managed" }
}
```

▲ **Attack point.** Where do the attributes come from? Resource attributes supplied by the caller (`"initiator": "someone-else"` in a request body) can be forged; the PEP or PDP must take them from the system of record. Subject attributes come from a validated token or directory, never from a request parameter.

### 21.4.2 Permissions, policies and decisions

A **permission** is something grantable: `approve` on `payment`, or `read` on `account:4711`. A **policy** says under which conditions permissions apply; it may be expressed as role assignments (RBAC, Chapter 22), rules over attributes (ABAC, Chapter 23), relationships in a graph (ReBAC, Chapter 24) or code in a policy language (Chapters 25–26). A **decision** is the policy's output for one request. Mature decision formats carry more than a bit:

- **Obligations** — actions the PEP *must* perform, or the permit does not stand: "require step-up to AAL3", "mask the IBAN", "write a high-priority audit record". XACML has carried obligations in its decisions since its early versions (the 2.0 policy schema already has an `Obligations` element), and XACML 3.0 (OASIS Standard, January 2013) added *advice* and computed obligation expressions; AuthZEN carries such information in the response `context`, whose content is not standardised.
- **Advice** — information the PEP may use (a reason to show the user).
- **Reasons and policy identifiers** — for audit and troubleshooting, never shown verbatim to untrusted callers.

Ownership of a resource is itself just an attribute or relationship (`resource.owner == subject.id`); it is not a separate mechanism. The access matrix can be stored by resource (ACLs), by subject (capabilities) or computed (roles, attributes, relationships); Chapter 2, Section 2.4.7 summarised the options and Figure 21.2 compares them on real requests.

### 21.4.3 Decision and enforcement: PEP, PDP, PIP, PAP

The terms PEP and PDP predate XACML — the IETF policy framework introduced them (RFC 2753, Informational, January 2000) — and the XACML reference architecture assembled the four functions that later standards reuse:

| Function | Responsibility | Enterprise One |
|---|---|---|
| **PEP** — policy enforcement point | Intercepts the request, builds the authorization request, enforces the decision and obligations, fails safely | Gateway C-18 (coarse), identity-aware proxy C-19, services and sidecars (fine), mesh C-21 (service-to-service) |
| **PDP** — policy decision point | Evaluates policy against the request and returns a decision | Policy decision service C-15 (OPA and Cedar, AuthZEN interface); relationship store C-16 for ReBAC |
| **PIP** — policy information point | Supplies attributes the request lacks (directory, HR, risk, resource metadata) | Directory and IGA, risk engine C-05, resource services |
| **PAP** — policy administration point | Where policy is authored, reviewed, versioned and published | C-14: Git repository and CI policy pipeline |

*Table 21.3 — The four authorization functions and their Enterprise One components.*

NIST SP 800-207 (Zero Trust Architecture) uses the same split, naming the decision side a *policy engine* plus *policy administrator* and the enforcement side a PEP (Chapter 38). The split has a price — a network call, a new dependency, a fail-mode decision — which Chapter 27 addresses with local PDP replicas, caching and explicit fail modes.

▲ **Attack point.** The PEP is the reference monitor's mediation function: any route to the resource that bypasses it — an admin endpoint, a batch job reading the database, a second API version — bypasses all policy.

### 21.4.4 The authorization lifecycle

Authorization has two lifecycles that must meet: the **policy lifecycle** (rules) and the **entitlement lifecycle** (who holds what).

```mermaid
flowchart LR
    REQ["Requirement<br/>business rule, regulation"] --> AUTH["Author policy<br/>PAP C-14"]
    AUTH --> TEST["Test and review<br/>unit tests, decision diffs"]
    TEST --> PUB["Publish signed bundle<br/>versioned"]
    PUB --> PDP["Evaluate<br/>PDP C-15 / C-16"]
    PDP --> PEP["Enforce<br/>PEP C-18, C-19, services"]
    PEP --> LOG["Decision log<br/>policy version, inputs, result"]
    LOG --> REV["Measure and recertify<br/>unused permits, denials"]
    REV --> AUTH
    JML["Entitlements<br/>joiner, mover, leaver"] --> PIP["PIP<br/>directory, IGA, relationships"]
    PIP --> PDP
    REV -. "access reviews" .-> JML
```
<!-- html-figure: ch21-mmd-1 -->

*Figure 21.1 — The policy lifecycle (top) and the entitlement lifecycle (bottom) meet at the decision point. Decision logs feed both policy improvement and access reviews.*

Each stage has its own failure: a policy merged without tests, a bundle that never reached a PDP replica, a decision log that omits the policy version, a mover whose old role was never removed (Chapter 41). Chapter 25 develops policy governance; Chapter 42 develops access certification.

### 21.4.5 Centralized and distributed authorization

There are three placements, and real systems combine them:

- **Embedded** — policy compiled into, or evaluated as a library inside, each service. Fastest, no network dependency; policy drifts unless shared and governed.
- **Centralized service** — every PEP calls a shared PDP over the network. One policy, one log, one place to change; latency and availability coupling.
- **Distributed evaluation, central governance** — policy authored centrally, distributed as signed bundles to PDP sidecars or libraries next to each service; data is pushed or fetched. This is Enterprise One's principle **AP-06** (central policy, distributed enforcement).

Relationship-heavy authorization adds a fourth shape: a **shared relationship store** (Zanzibar-style, Chapter 24) that many services query, because the relationship data, unlike rules, cannot be copied everywhere.

## 21.5 End-to-end flows

### 21.5.1 One request, four models

Figure 21.2 runs six of Enterprise One's real authorization questions through four classic models and through Enterprise One's combination of them. It shows why no single model is enough and why the combination is anchored on a PDP that can use roles, attributes and relationships together.

<!-- html-figure: ch21-models -->
<!-- static-only -->
*Figure 21.2 — Six Enterprise One authorization questions answered by access control lists, RBAC, ABAC, ReBAC and the combined design. Interactive in the HTML edition.*

| Question | ACL | RBAC | ABAC | ReBAC | Combined (PDP) |
|---|---|---|---|---|---|
| Teller reads any account in own branch | Workaround (entries per account) | Right | Right | Workaround | Right |
| Customer reads own statement | Right | Wrong (role per account) | Right (owner attribute) | Right | Right |
| Customer's adviser reads statements | Workaround | Wrong | Workaround | Right | Right |
| Approver approves a colleague's 25,000 EUR payment | Wrong | Workaround (no SoD on the instance, no AAL) | Right | Workaround | Right |
| Analyst reads confidential data only from a managed device | Wrong | Wrong | Right | Wrong | Right |
| Leaver loses all access on termination | Wrong (entries scattered) | Right (remove assignments) | Right (employment status) | Workaround (delete tuples) | Right |
<!-- /static-only -->

### 21.5.2 Layered enforcement of a payment approval: a complete walkthrough

The workforce payment approval AZ-13 (Chapter 2) crosses four enforcement layers, each deciding a different question with different information. Each step names the component that acts.

1. **Proxy admission.** An approver opens the payments operations console. The identity-aware proxy C-19 admits only authenticated employees on managed devices: it relies on the workforce IdP C-01's ID token (Chapter 16) and device compliance from device management C-31 (Chapter 39). Question answered: *may this person reach the console at all?*
2. **Coarse permission.** The console's backend validates her access token (Chapter 12A) and checks the coarse permission "may use the payments console", derived from her IGA-governed group (AZ-04, Chapter 22). Question: *is she a payments-operations user?*
3. **Object-level decision.** She approves payment `pay-889`. The payments service — the enforcement point that owns the object — loads the payment from its own database (the system of record) and asks the policy decision service C-15: subject `u-1001` with her roles and `acr`, action `approve`, resource `pay-889` with the *stored* initiator `u-1002` and amount 25,000 EUR. Question: *may she approve this payment, now?*
4. **Policy evaluation.** C-15 evaluates the AZ-13 policy, published from policy administration C-14 as a signed bundle (Chapter 25): permit only if the subject holds the approver role, is not the initiator (separation of duties, Chapter 22), and authenticated at AAL3 for amounts of 25,000 EUR or more (illustrative threshold). Her token says AAL2, so C-15 returns *deny* with the reason "AAL3 required" and the obligation `step_up:aal3`.
5. **Obligation.** The service returns the denial with the obligation; the console sends her to C-01 for a security-key ceremony (Chapters 7, 8) and retries with a new token. C-15 now permits, and the service executes the approval.
6. **Records.** The service logs both decisions with the policy version, inputs and reasons; C-15 logs its decision log; both reach SIEM/ITDR C-29 through the logging pipeline C-38 (AP-08). An auditor can show which policy permitted the approval, and that the initiator could not approve her own payment.

Four layers, four questions: reachability, coarse role, object and context, accountability. Removing any one of them leaves a question unanswered; none of them can answer another's.

**Failure branch — broken object-level authorization.** A developer, to save a database read, builds step 3's decision request from the approval request body, which the console populates with the amount and initiator it displayed. An attacker who is an approver edits the request: initiator `u-9999` (not herself) and amount 20 EUR, for a payment she in fact initiated for 2,000,000 EUR. C-15 evaluates exactly what it is given and permits: different initiator, below the AAL3 threshold. Every layer above did its job — she is a legitimate approver on a managed device with a valid token — and the attack succeeded at the one layer that must use the system of record. The defence is a rule, not a product: resource attributes come from the system of record, never from the request being authorized (Section 21.4.1, Table 21.2; Chapter 23, Section 23.6.2), with a policy test that fails if the decision input contains request-supplied resource attributes (Chapter 25).

## 21.6 Failure modes

### 21.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| PDP unreachable | Network partition, overload, deployment error | Requests stall or the PEP falls back | Local replicas; explicit fail mode per route (AP-07); payment and privileged paths fail closed |
| Stale attributes | PIP caches or token claims outlive changes | A leaver or mover keeps access | Short token lifetimes, change events (Chapter 40A), cache TTLs tied to risk |
| Policy not deployed | Bundle distribution failure | Old or no policy evaluated | Bundle version in health checks and decision logs; alert on version skew |
| Missing attribute | Upstream schema change, optional claim absent | Evaluation error or silent permit | Treat missing as deny; validate inputs against a schema |
| Decision latency | Remote PDP per call, many checks per page | Timeouts, pressure to disable checks | Batch evaluation, local evaluation, caching with bounded TTL |
| Log loss | Decision logs dropped under load | No evidence for investigations | Durable buffering; alert on gaps |

*Table 21.4 — Operational failure modes of authorization.*

### 21.6.2 Common mistakes

- Checking authentication ("is logged in") and calling it authorization.
- Checking a role or scope but not the specific object (BOLA, API1:2023), or hiding admin functions in the user interface without checking them on the server (BFLA, API5:2023).
- Taking resource attributes (owner, amount, tenant) from the request instead of the system of record.
- Using sequential, guessable identifiers as if they were secrets.
- Different checks on different paths: the web API checks, the export job or the v1 API does not.
- Using OAuth scopes as the whole authorization model; a scope says what the *client* may request, not what the *user* may touch.
- Treating "deny" errors as bugs to be fixed by widening permissions instead of by fixing entitlements.
- Logging "permit" without the subject, resource, policy version and reason.

## 21.7 Trade-offs

### 21.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Where to decide | Embedded library · central PDP service · local PDP with central policy | Local PDP with central policy for most services; central service for low-volume or relationship queries; embedded for hot paths with stable policy | Bundle distribution and data sync; or latency; or drift |
| Policy model | RBAC · ABAC · ReBAC · combination | RBAC for workforce job functions; ABAC for context and data classification; ReBAC for sharing and hierarchies | Several models to govern; one PDP must combine them |
| Where to enforce | Gateway · service · data layer · all | Gateway for coarse admission; service for object-level; data layer for bulk access | Duplicate logic unless decisions are shared |
| Fail mode | Open · closed · degraded (read-only) | Closed for writes, payments, privileged; degraded for low-risk reads | Availability coupling to the PDP |
| Decision format | Boolean · boolean + obligations/reasons | Obligations where PEPs must act (step-up, masking) | PEPs must implement obligations correctly |

*Table 21.5 — Authorization architecture decisions.*

### 21.7.2 Comparison with alternatives

The alternative to explicit authorization architecture is ad hoc checks in code. It is fast to start and works for one service with one team; it fails at audit time (no inventory of who can do what), at change time (policy changes need code changes everywhere) and at review time (missing checks are invisible). Network controls (firewalls, segmentation) are not authorization: they constrain *where* traffic flows, not *who* may act on *which* resource (Part VI). OAuth scopes and token audiences (Chapter 13) are coarse, client-level authorization and complement rather than replace object-level checks.

### 21.7.3 When not to use it

Externalized, model-based authorization is the right target for an estate like Enterprise One's. Several of its patterns are the wrong choice in specific places:

- **A central PDP for one service with simple, stable rules.** A network hop, a fail-mode decision and a policy pipeline buy nothing when "owner may read" is the whole policy and one team owns it. Keep the check in code behind one function that can later call a PDP (Chapter 2, Section 2.7.3); externalize when several services must share policy or an auditor must review it separately (Section 21.7.2).
- **Every model at once.** Combining RBAC, ABAC and ReBAC in one PDP is powerful and expensive to govern; a workforce application whose access is fully described by job function needs roles and nothing else (Chapter 22). Add attributes or relationships only for questions roles cannot answer (Figure 21.2).
- **Authorization only at the gateway.** The gateway sees tokens and paths, not the stored owner, amount or initiator of the object. Gateway admission without object-level checks in the service is the precondition for broken object-level authorization (Section 21.5.2, failure branch).
- **OAuth scopes as object-level permissions.** A scope says what a *client* may ask for; it cannot express "this customer's account" or "not the initiator" (Section 21.7.2). Use scopes for coarse admission and a PDP for the object.
- **Fail-open for writes and payments.** A PDP outage that silently permits is an authorization bypass with an availability excuse. Fail closed for writes, payments and privileged actions; degrade to read-only where the business accepts it (Table 21.5).
- **Network controls as authorization.** Segmentation and firewalls decide where traffic may flow, not who may act on which resource; they remain necessary (Chapter 37) but answer a different question.

## 21.8 Production reality

### 21.8.1 Architecture at Enterprise One

Enterprise One's authorization catalogue (reference architecture §8) assigns each decision a PEP, a model and a fail mode:

- **AZ-01** coarse API admission at the gateway C-18 — token valid, audience, scope, client; fails closed.
- **AZ-02** fine-grained customer API authorization in services or sidecars, decided by C-15 (OPA and Cedar) through the AuthZEN interface; fails closed for writes.
- **AZ-03** customer sharing (family member, adviser) by relationships in C-16 (OpenFGA).
- **AZ-04** workforce entitlements by RBAC from IGA-governed groups (Chapter 22).
- **AZ-05** data-classification access by ABAC (Chapter 23).
- **AZ-13** workforce payment approval by C-15 policy combining role, separation of duties and AAL.

Policies live in C-14 (Git with CI tests and review), are published as signed bundles to PDP replicas next to services (AP-06), and every decision is logged with the policy version to the SIEM (C-29) via the logging pipeline (C-38).

### 21.8.2 Operations and monitoring

Monitor decision volume, latency percentiles and error rate per PDP; deny rate per route and per reason (a sudden rise often means a broken attribute feed, a fall can mean a policy that stopped denying); policy bundle version per replica; obligations issued versus fulfilled (step-up requested versus completed); and enumeration patterns — one subject requesting many sequential resource identifiers and receiving denials is a BOLA probe.

## 21.9 Security

| Category | Content |
|---|---|
| Assets | Resources and their data; policies; entitlement and relationship data; decision logs |
| Threat actors | Authenticated users probing other users' objects; malicious insiders; compromised services; attackers with stolen tokens; policy authors making mistakes |
| Entry points | Every API route and its parameters; batch and admin interfaces; PIP feeds; the PAP and its pipeline |
| Trust boundaries | TB-0 (edge), TB-3 (identity plane to runtime), TB-4 (service to service) |
| Attack scenarios | BOLA by identifier manipulation (Elevation of privilege); BFLA on hidden functions (Elevation); forged resource attributes in the request (Tampering); PEP bypass via an unguarded path (Elevation); PIP poisoning (Tampering); policy change without review (Tampering); confused deputy in a backend with broad rights (Elevation) |
| Preventive controls | Four-input checks; default deny; attributes from systems of record; enforcement on every path; policy as reviewed, tested code; least-privilege service credentials |
| Detective controls | Decision logs with policy version; enumeration detection; deny-rate anomalies; drift between policy repository and deployed bundles |
| Recovery | Revoke entitlements and tokens; roll back policy bundles; replay decision logs to find what an incorrect policy permitted |

*Table 21.6 — Authorization threat model.*

## 21.10 Practice

### 21.10.1 Practical implementation

This chapter has no lab. Labs 10–15 implement its vocabulary: RBAC with separation of duties (Lab 10, Chapter 22), ABAC with OPA (Lab 11), ReBAC with OpenFGA (Lab 12), the same policy in Rego and Cedar (Labs 13–14) and an AuthZEN-shaped decision service with PEP fail modes and decision logs (Lab 15).

### 21.10.2 Exercises

1. Take three endpoints of an API you know and write each authorization check as a four-input request (Table 21.2). Which inputs does the current code ignore?
2. For `GET /accounts/{id}/statements`, list every path by which statement data can be read (API versions, exports, search, support tools) and where each is enforced.
3. Classify each AZ-01 to AZ-13 decision as coarse or fine and justify its fail mode.
4. Design the decision log record for AZ-13 so that an auditor can reconstruct why a specific approval was permitted a year later.
5. Rewrite "only managers can see salaries" as a policy with subject, action, resource and context, and list the attributes and their sources.

### 21.10.3 Investigation

In May 2019 First American Financial was reported to have exposed some 885 million documents — mortgage and title records dating back to 2003 — through its EaglePro application: anyone holding a link to one document could view other customers' documents without authentication. New York's Department of Financial Services later settled with First American Title Insurance for 1 million US dollars (November 2023), and the US SEC had earlier fined the parent company over its disclosure controls. Using public reporting, explain: which of the four authorization inputs the application failed to evaluate; why an unguessable link is a *capability* and a guessable one is no control at all; which layers (gateway, service, data) could have caught the access; what an enumeration detector on decision logs would have seen; and how the design in Section 21.5.2 prevents the same failure.

### 21.10.4 Architecture challenge

Enterprise One acquires a small lending company whose loan-servicing application has authorization checks embedded in controllers, roles stored in its own database and no decision logs. Within a year the application must use Enterprise One's workforce identities, honour AZ-04 and AZ-13-style separation of duties for loan disbursement, and produce decision evidence for auditors. Design the migration: what you externalise first, how you run old and new decisions side by side (shadow evaluation), how you handle the application's batch jobs, and what you measure to decide that the old checks can be removed.

### 21.10.5 Review questions

1. Name the four inputs of an authorization request and one attribute of each.
2. Why must resource attributes come from the system of record rather than the request?
3. What do PEP, PDP, PIP and PAP each do, and which Enterprise One components play them?
4. What is an obligation, and what happens if the PEP cannot fulfil it?
5. Why is default deny necessary, and which error cases must it cover?
6. Compare embedded, centralized and distributed authorization in latency, consistency and governance.

## Key takeaways

- Authorization is a four-input decision: subject, action, resource, context — and the resource is the input most often forgotten.
- Decide centrally, enforce everywhere; every path to the resource needs a PEP.
- Default deny covers unknowns, errors and unreachable decision points; exceptions are explicit.
- Coarse checks at the edge never replace object-level checks at the resource.
- Policy is governed like code and entitlements like inventory; decision logs with policy versions are the evidence.

## Further reading

- OWASP API Security Top 10 2023 — API1 (BOLA), API3 (BOPLA) and API5 (BFLA) are the practical case for this chapter.
- OpenID Foundation, *Authorization API 1.0* — short, and the clearest statement of the four-input request.
- NIST SP 800-162 §2–3 — the ABAC reference model, including the PEP/PDP/PIP/PAP split.

## Official references

- OpenID Foundation, *Authorization API 1.0*, OpenID Final, January 2026 [OIDF-AUTHZEN].
- OWASP, *API Security Top 10 2023* [OWASP-API-2023].
- OASIS, *eXtensible Access Control Markup Language (XACML) Version 3.0*, OASIS Standard, January 2013, with Errata 01 (2017) [OASIS-XACML-3].
- NIST SP 800-162, *Guide to Attribute Based Access Control (ABAC) Definition and Considerations*, January 2014 (updated August 2019) [NIST-SP-800-162].
- NIST SP 800-207, *Zero Trust Architecture*, August 2020 [NIST-SP-800-207].
- IETF RFC 2753, *A Framework for Policy-based Admission Control*, Informational, January 2000 [RFC2753].
- B. Lampson, *Protection*, 1971; J. Saltzer and M. Schroeder, *The Protection of Information in Computer Systems*, 1975 [Lampson1971Protection] [Saltzer1975Protection].
- New York State Department of Financial Services, consent order with First American Title Insurance Company, November 2023 [NYDFS-FIRSTAM-2023].
