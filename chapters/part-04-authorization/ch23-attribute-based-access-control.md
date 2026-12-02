---
chapter: "23"
title: "Attribute-Based Access Control"
part: "IV"
status: COMPLETE
version: 0.2.1
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Policy languages and engines in depth (Rego, Cedar, XACML): Chapters 25-26"
  - "Continuous re-evaluation on attribute change events (CAEP): Chapters 28, 40 and 40A"
  - "Cloud IAM condition keys in depth: Chapters 33 and 58"
enterprise_one_elements: [C-05, C-12, C-15, C-31, C-01, AP-07, AZ-05, AZ-07, AZ-13, C-11, C-14, C-19, C-38, C-29]
labs: ["11"]
code: [labs/lab-11-abac-opa/policy/abac.rego, labs/lab-11-abac-opa/src/abac_pep.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 23.2.1 Where this sits with Figure 23.0 (CD-5); Section 23.5.2 rewritten as a numbered walkthrough of AZ-05 data access with a fail-open-negation failure branch; Section 23.7.3 When not to use it with the ABAC-is-not-always-simpler correction; Foundations subsections renumbered; 0.1.1 archived in archive/ch23-v0.1.1-rules/)"
---

# Chapter 23 — Attribute-Based Access Control

## Chapter overview

Attribute-based access control (ABAC) decides by evaluating rules over **attributes** of the subject, the resource, the action and the environment. Where RBAC asks "does the subject hold a role that grants this permission?", ABAC asks "do the facts about this subject, this resource, this operation and this moment satisfy the policy?". That makes it the natural model for data classification, ownership, amounts and thresholds, device posture, time and risk — everything Chapter 22 showed RBAC cannot see.

The price is that the policy is only as good as its attributes. An ABAC system is a distributed system of attribute authorities, and whoever can change an attribute can change access. This chapter covers ABAC's architecture as NIST describes it, the four attribute categories, policy evaluation and context-aware decisions, attribute authorities and attribute quality, and how to implement ABAC so that missing or stale attributes deny. Lab 11 implements two Enterprise One policies in Rego with the real Open Policy Agent engine.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the ABAC architecture (PEP, PDP, PIP, PAP, attribute repositories) and how a decision is made.
2. Classify attributes into subject, resource, action and environment, and name the authoritative source for each.
3. Write ABAC rules that deny on missing attributes and return obligations for context-dependent requirements such as step-up.
4. Assess attribute quality — accuracy, freshness, provenance, integrity — and design freshness limits by risk.
5. Explain context-aware authorization and why decisions become time-dependent.
6. Compare ABAC with RBAC and ReBAC and combine them.

## 23.1 Why

### 23.1.1 Historical background

Rule-based access control over labels is old: mandatory access control compared subject clearances with object classifications decades before the term ABAC. The modern form came from two directions. OASIS standardised XACML (1.0 in 2003, 2.0 in 2005, 3.0 in 2013) as a general policy language over subject, resource, action and environment attributes, with the PEP/PDP/PIP/PAP architecture. NIST then defined ABAC as a model in SP 800-162, *Guide to Attribute Based Access Control (ABAC) Definition and Considerations* (January 2014, updated August 2019), followed by SP 800-178 (October 2016) comparing XACML with NIST's Next Generation Access Control and SP 800-205, *Attribute Considerations for Access Control Systems* (June 2019), which concentrates on the quality and management of attributes.

ABAC then moved into everyday platforms. Cloud IAM policies evaluate conditions on principal, resource and request attributes (in AWS, tags and condition keys such as `aws:PrincipalTag` and `aws:ResourceTag`), and general-purpose policy engines such as Open Policy Agent and Cedar (Chapter 26) made attribute rules ordinary code with tests.

### 23.1.2 Problems being solved

- **Fine-grained, context-aware decisions** — amount thresholds, ownership, classification, device posture, time, risk — without a role for every combination.
- **Avoiding role explosion** — scope (branch, tenant, region) as an attribute rather than in role names.
- **Data-centric control** — access follows the data's classification and permitted purposes, as data-protection law and internal policy require.
- **Dynamic populations** — partners, contractors, customers and workloads whose attributes come from many sources.
- **Policies that read like the requirement** — "payments of 25,000 EUR or more need AAL3" is one rule, not a set of roles.

## 23.2 Foundations

### 23.2.1 Where this sits

<!-- html-figure: ch23-where -->
<!-- static-only -->
![Figure 23.0 — Where attribute-based access control sits in the authorization architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: Service; Access proxy (C-19); Policy decision (C-15); Policy administration (C-14); IGA (C-11); Risk engine (C-05); Systems of record; Decision log (C-38).
<!-- /static-only -->

*Figure 23.0 — Where attribute-based access control sits in the authorization architecture (CD-5).*

Figure 23.0 highlights the attribute sources around the policy decision point. The PDP C-15 evaluates ABAC rules over four kinds of attribute, each with its own authority: **subject** attributes — clearance, department and employment status from the HR system C-12 through IGA C-11, roles and `acr` from the workforce token issued by C-01 (Chapters 16, 22); **resource** attributes — classification, owner, amount, initiator — from the data catalogue and the systems of record, never from the request; **environment** attributes — device posture from device management C-31 (Chapter 31A), session risk from the risk engine C-05 (Chapter 7), network zone and time; and the **action**. Enforcement points — the services and data layers, behind the access proxy C-19 for workforce access — gather or forward these attributes and enforce decisions with their obligations (Chapter 27). Policies are authored in C-14 against an attribute catalogue (Chapter 25), and decisions are logged with attribute ages to C-38. In AWS, the same idea appears as IAM conditions on principal and resource tags (AZ-07, Chapters 33, 58). Relationships, which ABAC can only approximate by copying them into attributes, are Chapter 24's subject.

### 23.2.2 Before you read

- **Chapter 21** — the four-input request and PEP/PDP/PIP/PAP.
- **Chapter 22** — what roles can and cannot express; roles become one subject attribute here.
- **Chapters 5 and 7** — assurance levels and step-up; `acr` is an attribute of the subject's authentication.

### 23.2.3 Key terms

| Term | Meaning |
|---|---|
| Subject attribute | A property of the requester: identifier, roles, department, clearance, employment status, authentication context |
| Resource (object) attribute | A property of the thing acted on: classification, owner, tenant, amount, state |
| Action attribute | A property of the operation: read or write, bulk export, sensitivity |
| Environment attribute (condition) | A property of the request's circumstances: time, network zone, device posture, risk score |
| Attribute authority | The system authoritative for an attribute (HR for employment status, the catalogue for classification) |
| Attribute assurance | Confidence that an attribute value is accurate, current, and from its authority |
| Rule / policy | A condition over attributes with an effect (permit or deny); policies group rules |
| Combining algorithm | How conflicting rule results are resolved (deny-overrides, permit-overrides, first-applicable) |
| Obligation | An action the PEP must perform with the decision (Chapter 21) |

*Table 23.1 — ABAC terms.*

## 23.3 Mental models

### 23.3.1 Whoever writes an attribute writes policy

A rule "permit read if subject.department == resource.department" delegates part of the policy to whoever can change departments and resource labels. In cloud ABAC, a principal allowed to tag resources may be able to tag its way into access.

**Rule:** treat every writer of a policy-relevant attribute as a policy administrator — control, review and log attribute changes accordingly.

### 23.3.2 Every attribute has one authority

The employment status in a token, in a cache and in the HR system may differ; only one is authoritative. Attributes asserted by the requester (a request body, a self-service profile field) are claims, not facts.

**Rule:** take each attribute from its authority, or from a signed assertion of that authority, never from the request being authorized.

### 23.3.3 Missing is not false

Engines treat an absent attribute differently: in Rego a reference to it is *undefined*, and `not` over an undefined expression is *true* (with one observed exception: when the undefined reference is the argument of a function call, as in `not is_boolean(input.x)`, the whole rule body is undefined — Chapter 26, Lab 13); Cedar raises an evaluation error (the policy is skipped); XACML yields an empty bag, or *Indeterminate* when the attribute is marked as required. In every case, a negated condition is where absence turns into a permit. "Deny if high value" written as "permit if not high value" permits when the amount is missing.

**Rule:** write permits positively over attributes that must be present; treat any missing or malformed attribute as deny.

### 23.3.4 Freshness is a security property

An attribute's value is a claim about the past. Employment status cached for a day keeps a leaver working for a day; device compliance cached for an hour lets a compromised laptop through for an hour.

**Rule:** give every attribute a maximum age derived from the risk of the decisions that use it, and deny when it is exceeded.

### 23.3.5 Context makes decisions perishable

When a decision depends on time, location, device or risk, the permit is valid only while the context holds. A permit cached or embedded in a long-lived session outlives its conditions.

**Rule:** bind context-dependent permits to short lifetimes or re-evaluate them on change events.

## 23.4 Mechanics

### 23.4.1 ABAC architecture

NIST SP 800-162 describes the ABAC functional flow: a subject requests an operation on an object; the PEP intercepts it and asks the PDP; the PDP evaluates the applicable policies (authored and managed through the PAP) using subject attributes, object attributes and environment conditions, retrieved from attribute repositories through PIPs; the PEP enforces the result (SP 800-162 §2.3 and §2.4.3, which also names a context handler). Figure 23.1 shows the flow at Enterprise One.

```mermaid
flowchart LR
    U["Subject<br/>employee, workload, customer"] --> PEP["PEP<br/>service or sidecar"]
    PEP -- "subject, action, resource ids, context" --> PDP["PDP C-15<br/>OPA, Cedar"]
    PDP -- "permit or deny, reasons, obligations" --> PEP
    PAP["PAP C-14<br/>policy repository and CI"] -- "signed policy bundle" --> PDP
    PDP <-- "attributes" --> PIP["PIPs"]
    PIP --- HR["HR C-12<br/>employment, department"]
    PIP --- IDP["IdP C-01<br/>roles, acr, amr"]
    PIP --- DEV["Device mgmt C-31<br/>managed, compliant"]
    PIP --- RISK["Risk engine C-05<br/>risk score"]
    PIP --- SOR["Systems of record<br/>classification, owner, amount"]
    PEP --> R["Resource"]
```
<!-- html-figure: ch23-mmd-1 -->

*Figure 23.1 — ABAC at Enterprise One: the attribute flows between the components highlighted in Figure 23.0 (CD-5), which remains the architecture view. Policies come from the PAP; attributes come from their authorities through PIPs, or arrive in validated tokens. The PEP supplies identifiers, not trusted resource attributes.*

Two placements of attribute retrieval are common. **Push:** the PEP gathers attributes (from tokens and systems of record) and sends them in the request; the PDP stays stateless and fast, but every PEP must gather correctly. **Pull:** the PDP fetches attributes through PIPs; PEPs stay thin and attribute logic is central, but the PDP gains dependencies and latency. Lab 11 uses push from a shared PIP library; Lab 15 shows a PDP that enriches requests.

### 23.4.2 Subject attributes

Subject attributes arrive in two ways: in the validated access token (`sub`, roles or groups, `acr`, `amr`, `auth_time`, `act` for actors; Chapters 13–16), or by lookup in directories, HR and IGA. Token attributes are signed by the issuer but frozen at issuance; looked-up attributes are current but cost a call. Authentication-context attributes (`acr`, `amr`, `auth_time`) belong in the token because only the IdP knows them; employment status and clearance belong to HR and security and should be looked up or carried in short-lived tokens. For workloads, the SPIFFE ID and workload metadata play the same role (Chapter 32).

### 23.4.3 Resource attributes

Resource attributes describe the object: owner, tenant, classification, permitted purposes, amount, state (draft, submitted, approved), parent. Their authority is the system that stores the resource, so the PEP or PDP must read them from there, not from the request. Classification labels need their own governance: who may label, who may *relabel downward*, and what happens to unlabelled data (Enterprise One: unlabelled means confidential).

▲ **Attack point.** A PEP that builds the authorization input from the request body lets the caller choose the facts. Lab 11's PEP ignores a forged `amount_eur` and reads the payment record.

### 23.4.4 Action attributes

Actions should be business verbs (`approve`, `export`, `read`) rather than HTTP methods, and can carry attributes such as "bulk" or "includes personal data". Distinguishing `read` of one record from `export` of all records is often the difference between a support tool and a data-exfiltration channel.

### 23.4.5 Environment attributes

Environment attributes describe the circumstances: time and calendar, network zone, geolocation, device identity and posture (managed, compliant, attested; Chapter 31A), session risk (C-05), threat level and the declared purpose of access. They are the most volatile category and the most likely to be spoofed when they originate on the client; device posture must come from device management or attestation, not from a header the client sets.

### 23.4.6 Attribute authorities and attribute quality

SP 800-205 frames attribute management as a first-class concern of ABAC. Table 23.2 condenses the properties an architect must decide for every policy-relevant attribute.

| Property | Question | Control at Enterprise One |
|---|---|---|
| Authority | Which system is authoritative? | One authority per attribute, recorded in the attribute catalogue |
| Accuracy | Is the value correct? | Source validation; reconciliation (Chapter 19); access reviews |
| Freshness | How old may it be? | Maximum age per attribute by decision risk: HR 24 h, device 1 h, payment record 5 min (Lab 11, illustrative) |
| Provenance and integrity | Did it come from the authority unaltered? | Signed tokens, mutually authenticated PIP calls, no client-supplied values |
| Semantics | Do all parties mean the same thing? | Shared vocabulary (`confidential` has one definition) and schemas |
| Completeness | What if it is missing? | Missing means deny; unlabelled data defaults to a restrictive label |
| Privacy | Is the attribute necessary? | Minimum attributes per decision; no sensitive attributes in logs |

*Table 23.2 — Attribute quality properties and controls.*

### 23.4.7 Policy evaluation

A policy is a set of rules, each a condition over attributes with an effect. Evaluation has to resolve three things. **Applicability:** which rules apply to this request (XACML uses targets; Rego and Cedar use rule conditions and scopes). **Conflicts:** XACML 3.0 defines combining algorithms such as deny-overrides, permit-overrides, first-applicable, deny-unless-permit and permit-unless-deny; Cedar fixes the semantics as "permit only if some permit applies and no forbid applies" (Chapter 26). **Undefined results:** XACML distinguishes *NotApplicable* and *Indeterminate* from *Deny*; the PEP must map all non-permit results to deny unless a reviewed exception says otherwise.

Listing 23.1 is the AZ-13 part of Lab 11's policy in Rego v1. Note the positive formulation of `strong_enough`.

*Listing 23.1 — Payment approval as an ABAC rule (excerpt of `labs/lab-11-abac-opa/policy/abac.rego`; OPA v1.22.4, Rego v1; teaching policy)*

```rego
# Written positively: "not high_value" would be true when the amount is missing, and fail open.
strong_enough if input.subject.acr == "aal3"

strong_enough if {
	is_number(input.resource.amount_eur)
	input.resource.amount_eur < 25000
}

approval_base if {
	input.action.name == "approve"
	input.resource.type == "payment"
	active_subject
	"payments-approver" in input.subject.roles
	input.subject.id != input.resource.initiator
}

allow if {
	approval_base
	strong_enough
}
```

The same file returns `reasons` and an `obligations` set; when the only failing condition is authentication strength it returns `step_up:aal3`, which tells the PEP how to cure the denial instead of simply refusing.

▲ **Attack point.** The first version of this rule in the lab read `strong_enough if not high_value`. A payment record without an amount — a schema change, a partial migration — made every such payment approvable at AAL2. The Rego test `test_missing_amount_does_not_fail_open` now guards it.

### 23.4.8 Context-aware authorization

Context-aware decisions combine environment attributes with the subject's authentication state. Three patterns recur: **step-up** (deny with an obligation to re-authenticate at a higher level, Chapter 7), **degraded permit** (permit read but deny export from an unmanaged device; permit with an obligation to mask fields), and **risk-adaptive** decisions (thresholds that tighten as the risk engine's score rises). Each makes the permit perishable (Section 23.3.5): Enterprise One binds them to short token lifetimes and continuous evaluation (Chapter 28).

## 23.5 End-to-end flows

### 23.5.1 High-value approval with step-up

Figure 23.2 steps through AZ-13 for a 25,000 EUR payment, first with an approver at AAL2 who is asked to step up, then with a forged amount and stale attributes.

<!-- html-figure: ch23-abac -->
<!-- static-only -->
*Figure 23.2 — ABAC evaluation of a payment approval: attributes from authorities, a deny with a step-up obligation, and the permit after step-up; second mode shows forged and stale attributes. Interactive in the HTML edition.*

| Step | Normal flow | Attack flow |
|---|---|---|
| 1 | Approver submits `approve pay-889` with an AAL2 token | Request body claims amount 20 EUR |
| 2 | PEP validates token: `sub`, roles, `acr=aal2` | Same |
| 3 | PEP reads payment record: 25,000 EUR, initiator u-1002 | PEP ignores the body and reads 25,000 EUR from the record |
| 4 | PIP: HR status active (1 h old), device managed (10 min) | HR record 3 days old exceeds the 24 h limit |
| 5 | PDP: deny, reason "AAL3 required", obligation `step_up:aal3` | PDP not called: stale attribute, deny |
| 6 | Console triggers step-up with a hardware key (Chapter 7) | — |
| 7 | New token `acr=aal3`; PDP permits; decision logged with policy version | Deny logged with reason |
<!-- /static-only -->

### 23.5.2 Analyst on an unmanaged device: a complete walkthrough

AZ-05 data-classification access, step by step. An analyst with confidential clearance opens the cards dataset, classified *confidential*, to prepare a monthly report. Each step names the component that acts and the attribute authority behind each input.

1. **Request.** The analyst's browser reaches the data service through the access proxy C-19, which admits authenticated employees (Chapter 39). The data service — the enforcement point that owns the datasets — receives `read` on dataset `cards-monthly` with her access token from the workforce IdP C-01.
2. **Subject attributes.** From the token: her identifier and `acr`. From the HR system C-12 (through IGA C-11): employment status *active* and clearance *confidential*, with their retrieval time. HR is the authority for both; the token is not, because neither should be trusted at a token's age for a confidentiality decision (Table 23.2).
3. **Resource attributes.** From the data catalogue — the dataset's system of record — classification *confidential* and, for restricted data, the permitted purposes. Nothing about the dataset is taken from her request (Section 23.4.3).
4. **Environment attributes.** From device management C-31: her device's posture — *not managed* (it is a personal laptop), retrieved now; for restricted data the PEP would also send the declared purpose and the network zone.
5. **Freshness check.** The PEP checks each attribute's age against the catalogue's limits (HR 24 hours, device 1 hour; illustrative, Table 23.2). All are fresh; a stale value would end the request here with a deny, without calling the PDP (Figure 23.2, attack mode).
6. **Decision.** The PEP sends subject, resource, action and context to the policy decision service C-15. Lab 11's policy permits a dataset read only if the subject is active, cleared for the classification, on a managed device for confidential or restricted data, and — for restricted data — declares a permitted purpose from the corporate network. `device_ok` is false, so `allow` stays at its default, false; the reasons list "unmanaged or non-compliant device".
7. **Enforcement and explanation.** The data service refuses the read and shows the reason, which is safe to reveal to an employee and tells her what to do: use her managed laptop. On the managed laptop the same request is permitted.
8. **Records.** C-15's decision log records the inputs with their ages, the policy version and the reasons; the data service records the refusal. Both go to SIEM/ITDR C-29 through the logging pipeline C-38, where repeated attempts from unmanaged devices against classified data are a detection rule (Chapter 53).

**Failure branch — the missing attribute that permits.** The same pipeline fails open if a rule is written with a negation over an attribute that may be absent. While Lab 11 was being written, the AZ-13 approval rule was first expressed the natural way — "permit unless the amount is high", `not high_value` — and a test with the amount removed from the payment record showed the consequence: `high_value` was *undefined*, `not high_value` was *true*, and an approval at AAL2 was permitted whatever the real amount (Section 23.3.3). In production that record would come from a migration bug or a partially written payment; the PDP would return a well-formed permit and nothing would fail loudly. The fix is in the policy's shape, not in more data validation: `strong_enough` is written positively — AAL3, *or* a numeric amount below the threshold — so a missing amount can only lead to a deny (the comment in Lab 11's `abac.rego` records why). Enterprise One therefore requires every policy change to run a test suite that includes missing and malformed attributes (Chapter 25).

## 23.6 Failure modes

### 23.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Attribute source outage | HR or device service down | All decisions using it fail | Cached values within freshness limits; deny beyond; tiered by risk |
| Stale attributes | Caches, long tokens | Leavers and non-compliant devices admitted | Per-attribute maximum age; change events (CAEP, Chapter 40A) |
| Schema drift | Attribute renamed or type changed | Rules silently stop matching or fail open | Input schema validation; positive rules; policy tests on real samples |
| Vocabulary drift | Two systems use different labels | Inconsistent decisions | Shared attribute catalogue and enumerations |
| Policy sprawl | Many teams writing rules | Unreviewable interactions | Policy ownership, tests, decision diffing (Chapter 25) |
| Latency | Several PIP calls per decision | Timeouts, pressure to skip checks | Push attributes in tokens where stable; batch lookups; caches with TTL |

*Table 23.3 — Operational failure modes of ABAC.*

### 23.6.2 Common mistakes

- Taking resource or environment attributes from the request being authorized.
- Negated conditions over attributes that may be missing.
- Letting subjects edit attributes that grant access (self-service department, user-settable tags).
- No owner or authority for an attribute; "whatever the directory says".
- Long-lived permits for context-dependent decisions.
- Logging every attribute, including sensitive ones, in decision logs.
- Treating ABAC as "no more roles": roles remain useful subject attributes.

## 23.7 Trade-offs

### 23.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Attribute delivery | In token · looked up by PEP (push) · looked up by PDP (pull) | Token for authentication context and stable claims; lookup for volatile or sensitive attributes | Staleness · PEP complexity · PDP dependencies |
| Freshness | Per request · cached with TTL · event-driven | Per request for payments and privileged actions; TTL for low-risk reads; events for leavers and device changes | Latency and load · exposure window · event infrastructure |
| Unknown or missing values | Deny · default label · not applicable | Deny for writes and sensitive reads; restrictive default label for unlabelled data | Availability; labelling backlog |
| Combining | Deny-overrides · permit-overrides · first-applicable | Deny-overrides (or Cedar's forbid-wins) by default | Exceptions need explicit modelling |
| Policy language | XACML · Rego · Cedar · code | Rego or Cedar for new systems (Chapter 26) | Skills and tooling |

*Table 23.4 — ABAC design decisions.*

### 23.7.2 Comparison with alternatives

RBAC (Chapter 22) answers "who can do X?" directly from role memberships and is easy to certify; ABAC answers "may this request proceed?" precisely, but "who can do X?" requires analysis of rules and attribute data (Cedar's analysis tools and partial evaluation in OPA help; Chapter 26). ReBAC (Chapter 24) handles relationships — ownership chains, sharing, hierarchies — that ABAC can only approximate by copying relationship data into attributes. Enterprise One combines them: roles and relationships are attributes and facts available to one PDP.

### 23.7.3 When not to use it

**ABAC is not always simpler.** This is the misconception the chapter most needs to correct. ABAC is often sold as the cure for role explosion: "one rule instead of a thousand roles". The rule is shorter; the system is not. Three costs move from role administration to places that are harder to see:

- **Attribute quality.** Every permit is only as good as the attributes behind it. Each needs an authority, an owner, a freshness limit and integrity protection (Table 23.2); a department field that HR updates weekly, or a device flag the client reports about itself, quietly becomes an access-control input. Role assignments are at least reviewed; attributes often are not.
- **Explainability and review.** "Who can read restricted card data?" is a list of role members under RBAC. Under ABAC it is the set of subjects whose current attributes satisfy the rule, which requires analysis tooling and current data (Section 23.7.2). Auditors and managers can certify roles; they struggle to certify rules.
- **Testing.** Rules interact; missing attributes take different values in different engines (Section 23.3.3); negations over absent attributes fail open (Section 23.5.2, failure branch). ABAC policy needs a test suite, coverage measurement and decision diffing before deployment (Chapter 25) — engineering effort that role tables never needed.

**When not to use ABAC:**

- **Stable job-function access.** Where access follows the job and changes when the job changes, roles are simpler to grant, review and explain (Chapter 22). Keep roles, and use them as one attribute.
- **Where attribute authorities do not exist.** If nobody owns the attribute — "data owner" filled in by whoever created the dataset — do not let it grant access. Fix the source first, or use roles and explicit grants.
- **Ownership, sharing and hierarchies.** Copying relationship data into attributes produces stale, duplicated facts; use ReBAC (Chapter 24).
- **Low-risk applications with a handful of rules and one team.** A few conditions in code, tested, beat a PDP with an attribute pipeline (Chapter 21, Section 21.7.3).
- **Self-asserted or user-editable attributes.** Anything the subject can set — a self-service department, a resource tag a developer can change — must not grant access (Section 23.6.2). Restrict who may set authorization-relevant attributes, as Enterprise One does for AWS tags (Section 23.8.1).

## 23.8 Production reality

### 23.8.1 Architecture at Enterprise One

- **AZ-05** data access: classification from the data catalogue, clearance and employment status from HR (C-12), device posture from C-31, decided by C-15.
- **AZ-13** approvals: roles and `acr` from the workforce token (C-01), payment record from the payments service, risk from C-05; deny with `step_up:aal3` obligation; fails closed (AP-07).
- **AZ-07** AWS: IAM policies with principal and resource tag conditions; only the platform team's pipeline may set authorization-relevant tags (Chapters 33, 58).
- **Attribute catalogue**: every policy-relevant attribute has an authority, owner, freshness limit and sensitivity; policies may reference only catalogued attributes, enforced by a CI check on the policy repository (C-14).

### 23.8.2 Operations, monitoring and performance

Monitor attribute age at decision time (distribution per attribute), PIP error and latency rates, decisions denied for stale or missing attributes, obligation fulfilment (step-ups requested versus completed), and changes to attributes that appear in permits (who changed a classification label or a tag, and which decisions changed as a result). For performance, push stable attributes in tokens, fetch volatile ones in parallel, and cache by attribute with its freshness limit rather than caching whole decisions (Chapter 27).

## 23.9 Security

| Category | Content |
|---|---|
| Assets | Attribute stores and their write paths; policies; decision logs |
| Threat actors | Insiders able to edit attributes or labels; attackers with stolen tokens; compromised PIPs; careless policy authors |
| Entry points | Request bodies and headers; directory and HR updates; tagging APIs; device-posture signals; PIP connections |
| Trust boundaries | TB-2W, TB-3, TB-4 (PIP calls between services), TB-5 (cloud tags) |
| Attack scenarios | Forged resource attributes in requests (Tampering); self-relabelling or tagging into access (Elevation of privilege); spoofed client-side device posture (Spoofing); fail-open on missing attributes (Elevation); stale attributes after termination (Elevation); attribute harvesting from verbose decision logs (Information disclosure) |
| Preventive controls | Attributes from authorities; restricted attribute write paths; positive rules and missing-means-deny; freshness limits; attested device posture |
| Detective controls | Alerts on changes to access-relevant attributes; deny-reason analytics; comparison of PIP values with authorities |
| Recovery | Correct attributes at the authority; flush caches; re-evaluate sessions; review decisions made on bad attributes |

*Table 23.5 — ABAC threat model.*

## 23.10 Practice

### 23.10.1 Practical implementation: Lab 11

Lab 11 (`labs/lab-11-abac-opa/`) uses the real Open Policy Agent (v1.22.4, Rego v1). The policy implements AZ-05 and AZ-13 with reasons and a step-up obligation; 13 Rego unit tests run under `opa test` (95% line coverage), and the policy passes `opa check --strict` and `opa fmt`. A Python PEP builds the input through a PIP with per-source freshness limits, ignores forged request attributes and denies on stale or missing attributes and on engine failure (9 Python tests). Run `make tools` once, then `make opa-test` and `make test`.

### 23.10.2 Exercises

1. Add a time-of-day rule: restricted datasets only between 07:00 and 20:00 in the reader's office time zone. Where does the time zone come from, and what happens when it is missing?
2. Add a risk attribute from C-05 and lower the AAL3 threshold to 5,000 EUR when risk is high. Write the Rego tests first.
3. Write the attribute-catalogue entry (authority, owner, freshness, sensitivity) for `clearance` and `device.compliant`.
4. Replace the push PIP with PDP-side lookup using OPA's `http.send` and discuss the security of the PDP's outbound calls.
5. Design a CI check that rejects policies referencing attributes not in the catalogue.

### 23.10.3 Investigation

In 2019 an attacker exploited a server-side request forgery weakness in a misconfigured web application firewall at Capital One to obtain the temporary credentials of the firewall's IAM role and used them to copy data from S3 buckets, affecting more than 106 million people in the United States and Canada; the US Office of the Comptroller of the Currency imposed an 80 million US dollar penalty in August 2020. Using public analyses, examine the authorization side: which attributes of the request (the network origin of the call, the classification of the buckets, the role's purpose) were available to the cloud's policy engine but not used; how environment conditions (such as requiring calls from the organisation's own network endpoints) and resource-classification conditions would have changed the outcome for stolen credentials; and which Enterprise One controls (Sections 23.8.1 and 23.4.6) correspond.

### 23.10.4 Architecture challenge

Enterprise One must enforce purpose limitation for customer data under data-protection law: analysts may read personal data only for a declared, approved purpose (fraud investigation, complaint handling), and every access must be attributable to a case. Design the attributes (purpose, case identifier, case assignment), their authorities and freshness, the policy, the PEP behaviour when the purpose is missing, the decision-log content needed for regulators, and how to prevent analysts from declaring purposes they are not assigned to.

### 23.10.5 Review questions

1. Name the four attribute categories and the authority for one attribute in each.
2. Why can a negated condition fail open, and how do you write the rule safely?
3. What does SP 800-205 add to SP 800-162?
4. Compare pushing attributes from the PEP with pulling them in the PDP.
5. How do obligations make a deny recoverable?
6. Why must context-dependent permits be short-lived?

## Key takeaways

- ABAC decides on facts about subject, resource, action and environment; the facts are the policy.
- Take every attribute from its authority; never from the request being authorized.
- Missing or stale attributes deny; write permits positively.
- Obligations such as step-up turn a deny into a recoverable decision.
- Govern attribute write paths as strictly as policy; combine ABAC with roles and relationships rather than replacing them.

## Further reading

- NIST SP 800-162 §2–4 — the ABAC model, functional flow and enterprise considerations.
- NIST SP 800-205 — attribute assurance, metadata and management; the part of ABAC most often neglected.
- Open Policy Agent documentation, *Policy testing* and *Policy reference* — how Lab 11's tests and rules work.

## Official references

- NIST SP 800-162, January 2014 (updated August 2019) [NIST-SP-800-162].
- NIST SP 800-205, *Attribute Considerations for Access Control Systems*, June 2019 [NIST-SP-800-205].
- NIST SP 800-178, *A Comparison of Attribute Based Access Control (ABAC) Standards for Data Service Applications: XACML and NGAC*, 2016 [NIST-SP-800-178].
- OASIS, XACML Version 3.0, OASIS Standard [OASIS-XACML-3].
- Open Policy Agent documentation [OPA-DOCS].
- Office of the Comptroller of the Currency, consent order and civil money penalty, Capital One, August 2020 [OCC-CAPONE-2020].
