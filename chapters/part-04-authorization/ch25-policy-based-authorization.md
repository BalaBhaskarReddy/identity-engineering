---
chapter: "25"
title: "Policy-Based Authorization"
part: "IV"
status: COMPLETE
version: 0.2.1
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Hands-on laboratory: exercises only (LAB_STRATEGY §8); the policy pipeline is exercised by Labs 11, 13 and 14"
  - "Engine-specific languages in depth (Rego, Cedar, XACML): Chapter 26"
  - "Runtime distribution, caching and fail modes: Chapter 27"
enterprise_one_elements: [C-14, C-15, C-16, C-26, C-29, C-38, AP-06, AP-07, AP-08, AZ-02, AZ-05, AZ-13, C-11, C-18, AZ-01]
labs: []
code: []
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 25.2.1 Where this sits with Figure 25.0 (CD-5); new Section 25.5.3 numbered walkthrough of a policy change from pull request to production decisions with a tampered-bundle failure branch; Section 25.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch25-v0.1.1-rules/)"
---

# Chapter 25 — Policy-Based Authorization

## Chapter overview

Chapters 22 to 24 described *models* — roles, attributes, relationships. This chapter is about the *policies* that use them, treated as engineering artefacts: written in a language, stored in a repository, reviewed, tested, versioned, distributed to decision points, evaluated, measured and eventually retired. "Policy-based authorization" (also called policy as code, or externalised authorization) means that authorization rules live outside application code, in a form that can be analysed and governed on its own.

The chapter covers policy models and languages, policy administration, evaluation semantics, versioning and distribution, the policy lifecycle, dynamic policies, conflicts and how combining rules resolve them, and governance. It has no lab of its own; Labs 11, 13 and 14 exercise the pipeline it describes, and Lab 15 adds decision logs carrying policy versions.

## Learning objectives

After studying this chapter you will be able to:

1. Explain what externalised, policy-based authorization adds over authorization in application code.
2. Compare the main families of policy languages and their evaluation semantics.
3. Design a policy lifecycle: authoring, review, testing, versioning, signed distribution, rollout and rollback.
4. Explain policy conflicts and choose a combining approach.
5. Design dynamic policies (data-driven, templated, risk-adaptive) without losing reviewability.
6. Set up governance: ownership, change control, evidence and metrics.

## 25.1 Why

### 25.1.1 Historical background

Early systems compiled authorization into code or stored it as ACLs. Policy languages separated the rules from the program: XACML (OASIS, 2003 onwards) offered an XML language, a reference architecture and combining algorithms; enterprise "entitlement management" products built PAPs around it. XACML's verbosity and tooling limited its reach outside large enterprises, and the 2010s brought general-purpose policy engines designed for cloud-native systems: Open Policy Agent with the Rego language (a CNCF graduated project), AWS's Cedar language (open-sourced in May 2023 and a CNCF Sandbox project since late 2025) behind Amazon Verified Permissions, and Zanzibar-style relationship systems. Cloud IAM policy languages became the most widely written authorization policies of all.

The engineering practices followed software: policies in Git, pull requests, unit tests, continuous integration, signed artefacts, progressive rollout and observability. The failure modes followed too: untested defaults, unreviewed changes and drift between what is written and what runs.

### 25.1.2 Problems being solved

- **Change without redeployment** — authorization rules change faster than the services they protect.
- **One rule, many enforcement points** — the same policy at the gateway, in services and in batch jobs.
- **Review and evidence** — auditors and security engineers read and test policy separately from application code.
- **Analysis** — "who can approve payments?" and "what changed on 3 March?" become answerable.
- **Separation of duties for authorization itself** — those who change policy are not those who benefit from it.

## 25.2 Foundations

### 25.2.1 Where this sits

<!-- html-figure: ch25-where -->
<!-- static-only -->
![Figure 25.0 — Where policy-based authorization sits in the authorization architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: Policy administration (C-14); Policy decision (C-15); IGA (C-11); ReBAC store (C-16); Systems of record; Decision log (C-38); SIEM / ITDR (C-29).
<!-- /static-only -->

*Figure 25.0 — Where policy-based authorization sits in the authorization architecture (CD-5).*

Figure 25.0 highlights the policy lifecycle around the decision point. Policy administration C-14 is where policy is written, reviewed, tested and released: a Git repository with per-domain owners, a CI pipeline that runs unit tests, schema validation and decision diffs against replayed decision logs, and a release job that signs bundles with a key held in HSM/KMS C-26 under dual control (AP-09; Chapter 35). Signed bundles flow to the PDP replicas of the policy decision service C-15 next to each service (AP-06), which verify the signature before loading and report the revision they run (Chapter 26). Policies reference data from policy information points — roles from IGA C-11 (Chapter 22), relationships from C-16 (Chapter 24), resource attributes from systems of record (Chapter 23) — and every decision is logged with the bundle revision to the logging pipeline C-38 and SIEM/ITDR C-29, which is how an auditor traces a regulation to a rule to a decision. Upstream, the requirements come from risk, compliance and product owners; downstream, enforcement points apply decisions and obligations (Chapter 27). Tampering with this pipeline is attack AT-13 of the attack-surface diagram (CD-9; Section 25.9).

### 25.2.2 Before you read

- **Chapter 21** — PEP/PDP/PIP/PAP and the authorization lifecycle.
- **Chapters 22–24** — the models policies express.
- **Chapter 23, Section 23.4.7** — applicability, conflicts and undefined results.

### 25.2.3 Key terms

| Term | Meaning |
|---|---|
| Policy as code | Authorization policy kept as versioned, tested, reviewed source files |
| Policy language | A language for authorization rules: declarative (Rego, Cedar, XACML) or general-purpose code |
| Effect | The outcome a rule contributes: permit or deny (forbid) |
| Combining algorithm | The rule that resolves several applicable rules (deny-overrides, permit-overrides, first-applicable) |
| Policy bundle | A versioned, usually signed, package of policies and data distributed to PDPs |
| Policy template | A policy with placeholders instantiated per grant (Cedar templates) |
| Shadow evaluation | Evaluating a candidate policy alongside the live one and comparing decisions without enforcing the candidate |
| Decision diff | The set of requests whose decision changes between two policy versions |
| Policy owner | The accountable person or team for a policy's content and its evidence |

*Table 25.1 — Policy-based authorization terms.*

## 25.3 Mental models

### 25.3.1 Policy is code that grants access

A policy change is a deployment that changes who can do what in production. It deserves the same review, testing and rollout discipline as code — more, because its failures are silent: a wrong permit raises no error.

**Rule:** no policy reaches a PDP without review by someone other than its author, passing tests, and a recorded version.

### 25.3.2 Test decisions, not lines

A policy test that checks "the rule compiles" proves little. Useful tests assert decisions for representative and adversarial requests, including denials and missing attributes, and the decision diff between versions shows what a change actually does.

**Rule:** for every policy change, review the decision diff on recorded or synthetic traffic, not only the text diff.

### 25.3.3 Conflicts are design decisions

When one rule permits and another denies, the combining semantics decide. Deny-wins makes exceptions explicit; permit-wins makes exceptions dangerous; first-applicable makes order a security property.

**Rule:** pick deny-overrides (forbid wins) with default deny, and model exceptions as narrower permits or explicit carve-outs that are themselves reviewed.

### 25.3.4 Every PDP must know which policy it runs

A decision is evidence only if it can be tied to the exact policy version that produced it. Fleets of PDPs drift: one replica fails to download the new bundle and keeps the old one.

**Rule:** sign and version every bundle, log the version with every decision, and alert on version skew across PDPs.

## 25.4 Mechanics

### 25.4.1 Policy models

Policies express one or more of the models of Chapters 22–24, and most real policy sets mix them:

| Model expressed | Typical policy form | Example (Enterprise One) |
|---|---|---|
| RBAC | Role-to-permission tables; "permit if role in subject.roles" | AZ-04 workforce application roles |
| ABAC | Conditions over subject, resource, action, environment | AZ-05 classification and device posture |
| ReBAC | Relationship lookups (`principal in resource.owners`, calls to C-16) | AZ-03 sharing |
| Obligation-bearing | Permit or deny plus actions for the PEP | AZ-13 step-up obligation |
| Capability | A token carries the grant; policy validates the token's caveats | Chapter 28 |

*Table 25.2 — Policy models and their typical forms.*

### 25.4.2 Policy languages

Four families matter in 2026:

- **XACML 3.0** (OASIS Standard): XML policies with targets, rules, combining algorithms, obligations and advice, and attribute designators resolved through PIPs. Mature, expressive, verbose; still found in large enterprise and government deployments (Chapter 26).
- **Rego** (Open Policy Agent): a declarative query language over JSON input and data, general enough for any structured decision (authorization, admission control, configuration checks). Rego v1 syntax became the default with OPA 1.0.
- **Cedar**: a purpose-built authorization language with `permit` and `forbid` policies over principal, action, resource and context; schemas for validation; deliberately limited expressiveness so policies can be analysed; semantics specified and formally verified in the Lean theorem prover.
- **Relationship models**: OpenFGA and SpiceDB schemas (Chapter 24), which describe derivation of relations rather than rules.

General-purpose code (a library function per decision) is also a policy language — the least analysable one. Chapter 26 compares the engines; Labs 13 and 14 express the same Enterprise One policy in Rego and Cedar.

### 25.4.3 Policy administration

The PAP is where policies are authored and published. At Enterprise One, C-14 is a Git repository with one directory per policy domain (payments, data, customer APIs), CODEOWNERS files naming policy owners, branch protection requiring approval by an owner who is not the author, CI that runs tests and analysis, and a release job that builds and signs bundles. Graphical PAPs (vendor consoles, Amazon Verified Permissions' policy store) offer the same functions with different ergonomics; whatever the tool, the PAP must record who changed what, when, why and who approved it.

▲ **Attack point.** The PAP is the most privileged authorization component: whoever can merge to the policy repository or sign bundles can grant themselves anything. It needs its own strong authentication, separation of duties and monitoring (TB-8).

### 25.4.4 Policy evaluation

Evaluation semantics differ in ways that change outcomes:

- **Default:** all mainstream languages can express default deny; Cedar *is* default deny (a request is allowed only if at least one `permit` applies and no `forbid` applies). In Rego, default deny is the policy author's `default allow := false`.
- **Undefined and errors:** in Rego, an expression over a missing value is undefined and the rule simply does not fire (Chapter 23's fail-open negation); in Cedar, a policy whose condition raises an error is skipped and the error reported in diagnostics, so an erroring `permit` does not allow and an erroring `forbid` does not deny; in XACML, errors produce *Indeterminate*, which the PEP must treat as deny.
- **Determinism:** decisions must not depend on evaluation order, time of day (unless time is an input) or external calls without timeouts.

### 25.4.5 Policy versioning

Each published policy set carries a version (a Git commit, a semantic version, or an engine-native revision). OPA bundles carry a manifest revision that appears in each decision-log event as `bundles.<name>.revision`; Amazon Verified Permissions stores policies with identifiers and change history in a policy store. Versioning applies to **data** too: a role-to-permission table or a list of high-risk countries is policy, and its changes need the same treatment. Enterprise One's decision record carries the bundle revision, the policy identifiers that applied, and the data revision.

### 25.4.6 Policy distribution

Distribution moves policies from the PAP to PDPs. Three patterns: **pull** (PDPs poll a bundle server and verify signatures before activation; OPA's bundle service and signed bundles), **push** (a control plane pushes to PDPs, as in managed services), and **embedded** (policy compiled into the application artefact, updated by redeployment). Whatever the pattern, the PDP must verify integrity (signature from the PAP's key), authenticity (expected signer), freshness (bundle not older than a limit) and compatibility (schema and engine version), and must keep serving the last good bundle — or fail closed — if a new one is invalid. Figure 25.1 shows Enterprise One's pipeline.

```mermaid
flowchart LR
    DEV["Policy author<br/>branch and pull request"] --> REV["Review<br/>policy owner, not author"]
    REV --> CI["CI<br/>unit tests, schema validation,<br/>decision diff, analysis"]
    CI --> SIGN["Release<br/>build bundle, sign with KMS key"]
    SIGN --> BS["Bundle server<br/>versioned, immutable"]
    BS --> SH["Shadow PDPs<br/>evaluate candidate, compare"]
    SH -- "diff within expectation" --> CAN["Canary PDPs<br/>5 percent of traffic"]
    CAN --> ALL["All PDP replicas C-15"]
    ALL --> LOG["Decision logs<br/>bundle revision per decision"]
    LOG --> SIEM["SIEM C-29"]
    ALL -. "verify signature, keep last good bundle" .- BS
```
<!-- html-figure: ch25-mmd-1 -->

*Figure 25.1 — Enterprise One's policy pipeline (C-14 to C-15): reviewed changes are tested, signed, evaluated in shadow, rolled out by canary, and every decision records the bundle revision.*

### 25.4.7 Dynamic policies

"Dynamic" covers three different things, each with its own governance:

- **Data-driven policies** — the rule is fixed, the data changes ("deny transfers to countries in the high-risk list"). Govern the data's authority and freshness like an attribute (Chapter 23).
- **Templated policies** — one reviewed template, many instances created at run time: Cedar templates link a policy with placeholders such as `?principal` and `?resource` to concrete entities when a user shares a document; the placeholders may appear only in the policy scope, not in `when` or `unless` conditions. The template is reviewed once and instances are audited as grants — but linked policies stay linked, so a change to the template changes every instance at once and must be reviewed as a mass permission change.
- **Risk-adaptive policies** — thresholds that move with risk signals (Chapter 23, Section 23.4.8). Review the signal and its bounds, not each threshold value.

Policies that are rewritten at run time by programs, without review, are not dynamic policies but an unguarded PAP.

### 25.4.8 Policy conflicts

Conflicts arise when several rules apply with different effects. XACML defines combining algorithms including deny-overrides, permit-overrides, first-applicable, only-one-applicable (for policies only), deny-unless-permit and permit-unless-deny, plus ordered variants of the first two. Cedar fixes one semantics: forbid overrides permit, and no permit means deny. Rego leaves combination to the author, who must write it explicitly (for example `allow if { some_permit; not any_forbid }`). Figure 25.2 shows how the same six rules produce different outcomes under different combining approaches.

<!-- html-figure: ch25-combining -->
<!-- static-only -->
*Figure 25.2 — Six conflicting-rule situations under four combining approaches. Interactive in the HTML edition.*

| Situation | Deny-overrides | Permit-overrides | First-applicable | Cedar (forbid wins, default deny) |
|---|---|---|---|---|
| Fraud hold (deny) vs owner may transfer (permit) | Deny ✔ | Permit ✘ | Depends on order | Deny ✔ |
| No rule applies | Not applicable → PEP must deny | Same | Same | Deny ✔ |
| Break-glass permit vs separation-of-duty deny | Deny (break-glass must be modelled as narrower rule) | Permit (any permit wins, too broad) | Depends on order | Deny unless the forbid excludes break-glass explicitly |
| A rule errors on a missing attribute | An erroring deny rule gives Indeterminate, never Permit → PEP denies | An erroring deny rule is ignored when any permit applies ✘ | Indeterminate at the first rule stops evaluation | Erroring policy skipped; reported |
| Two teams add overlapping permits | Harmless | Harmless | Harmless | Harmless |
| A broad permit is added by mistake | Existing denies still hold | Overrides all denies ✘ | Depends on order | Existing forbids still hold |
<!-- /static-only -->

## 25.5 End-to-end flows

### 25.5.1 Changing the AAL3 threshold

Risk asks to lower the AZ-13 step-up threshold from 25,000 EUR to 10,000 EUR (illustrative values). The policy owner opens a pull request changing one constant and the tests that pin it. CI runs the unit tests and replays a day of anonymised decision inputs from the decision log against old and new bundles: 3,412 approvals now return the `step_up:aal3` obligation instead of a permit; no new permits appear. A second reviewer from risk approves. The release job signs the bundle with a KMS key (C-26); shadow PDPs confirm the diff on live traffic for 24 hours; canary PDPs serve 5% for a day; all replicas follow. Decision logs show the new bundle revision, and the step-up completion rate is watched for user friction.

### 25.5.2 A bad bundle

A developer's change inverts a condition in the customer-API policy. Tests catch it only partly; the decision diff in CI shows 18% of reads flipping from permit to deny, and the pipeline stops for an explicit override. Had it reached production, the canary's deny-rate alert would have rolled it back automatically; had it been a permit-widening change, the diff would have been the only line of defence — which is why decision diffs are mandatory for every change.

### 25.5.3 A policy change from pull request to production: a complete walkthrough

Section 25.5.1's threshold change, step by step, with the component that acts at each step and the evidence each produces.

1. **Request.** Risk raises a change request to lower the AZ-13 step-up threshold from 25,000 to 10,000 EUR (illustrative), with the control it implements.
2. **Change.** The policy owner for the payments domain opens a pull request in policy administration C-14, changing one constant and the tests that pin it; the pull request references the change request.
3. **Static checks.** CI runs `opa check --strict` and formatting for the Rego policies and schema validation for the Cedar ones, then the unit tests, including the missing-attribute cases (Chapter 23, Section 23.5.2).
4. **Decision diff.** CI replays a day of anonymised decision inputs from the decision log against the current and proposed bundles: 3,412 approvals change from *permit* to *deny with `step_up:aal3`*; no new permits appear. A change that widened access would show permits appearing — the most important line in the report.
5. **Review.** A second reviewer from risk approves; domain ownership rules require it.
6. **Build and sign.** The release job builds the bundle (policy only, tests excluded) with a revision identifier and a manifest, and signs it with a key in HSM/KMS C-26 held under dual control; the bundle goes to the immutable bundle server.
7. **Shadow.** Shadow PDPs load the new bundle, verify its signature, and evaluate live traffic in parallel without enforcing; for 24 hours the observed diff is compared with step 4's prediction.
8. **Canary and rollout.** Canary PDP replicas of C-15 serve 5% of traffic for a day; then all replicas load the bundle. Each replica verifies the signature, reports the revision it runs, and fails closed on payment paths if it has no valid bundle (Section 25.8.1).
9. **Evidence.** Decision logs in C-38 and SIEM/ITDR C-29 now carry the new revision; the step-up completion rate is watched for friction. An auditor can trace regulation → change request → pull request → tests and diff → signed revision → decisions.

**Failure branch — a tampered bundle.** An attacker who has compromised a CI runner's credentials, but not the signing key, uploads a modified bundle to the distribution path with one line removed from the AZ-13 policy — the separation-of-duty check — so that initiators can approve their own payments (attack AT-13, policy tampering). At step 8 each PDP verifies the bundle's signature before loading it: the policy file's digest no longer matches the signed manifest, and the PDP refuses the bundle — exactly what Lab 13 demonstrates with the real OPA engine — keeps serving the last valid revision, and reports the failure. C-29 alerts on a verification failure and on a bundle that appears on the server without a matching release-job record. Without signing, the same change would have been applied faithfully by every replica, and only a decision diff against live behaviour — run by someone looking — could have revealed it.

## 25.6 Failure modes

### 25.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Version skew | Some PDPs fail to fetch the new bundle | Inconsistent decisions; old permits survive | Bundle revision in health checks; alert on skew; maximum bundle age |
| Invalid bundle | Syntax error, schema mismatch, unsupported engine version | PDP refuses to load or loads partial policy | Validate in CI with the production engine version; keep last good bundle |
| Signature failure | Key rotation not propagated | PDPs reject all new bundles | Overlapping key validity; staged rotation |
| Silent permit widening | Logic error that grants more | Over-privilege without errors | Decision diffs; deny-rate and permit-rate monitoring |
| Data dependency drift | Policy data (lists, tables) updated outside review | Untracked policy change | Treat data as policy: versioned and reviewed |
| Emergency change bypass | Pressure during incidents | Unreviewed policy in production | Break-glass change path with retrospective review and expiry |

*Table 25.3 — Operational failure modes of policy-based authorization.*

### 25.6.2 Common mistakes

- Policies without owners; nobody can say whether a rule is still needed.
- Testing only that policies compile; no denial or missing-attribute tests.
- Permit-overrides or order-dependent combining for security policies.
- Rewriting policies at run time from application code.
- One giant policy file that every team edits.
- Decision logs without policy versions.
- Defaults that permit (a new resource type, a new API) until someone writes a rule.

## 25.7 Trade-offs

### 25.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Language | Rego · Cedar · XACML · code | Cedar where its model fits and analysability matters; Rego for broad, data-heavy or non-authorization policy; XACML for existing estates | Skills, tooling, engine choice (Chapter 26) |
| Repository layout | Monorepo · per-domain repos | Monorepo with per-domain ownership for a single PDP fleet | Merge contention vs fragmentation |
| Combining | Forbid-wins · permit-wins · ordered | Forbid-wins with default deny | Exceptions must be modelled explicitly |
| Rollout | Immediate · shadow then canary | Shadow and canary for customer-facing and payment policies | Time to change |
| Dynamic behaviour | Data-driven · templates · risk-adaptive | Templates for user-created grants; data-driven for lists; risk-adaptive within reviewed bounds | Each needs its own governance |
| Emergency changes | Normal path only · break-glass path | Break-glass with expiry and retrospective review | Process overhead |

*Table 25.4 — Policy-based authorization decisions.*

### 25.7.2 Comparison with alternatives

Authorization in application code is fast to start, invisible to reviewers outside the team, impossible to analyse across services and changes only with deployments. Configuration-driven authorization (role tables in a database) changes quickly but without review or tests. Policy as code costs a pipeline and new skills; it pays back in evidence, consistency and safer change. The right boundary is pragmatic: keep trivial, local checks in code if they are tested, and externalise everything that auditors, other teams or other enforcement points need to see.

### 25.7.3 When not to use it

Policy as code, with a pipeline, is the right way to run authorization policy that several services, teams or auditors depend on. It is overhead, or the wrong tool, in these situations:

- **A trivial, local check owned by one team.** "Owner may read" inside one service, tested in that service's test suite, gains nothing from a policy repository, a bundle and a PDP (Section 25.7.2). Externalise when other teams, enforcement points or auditors need to see or change the rule.
- **Business logic dressed as policy.** Payment limits that depend on account balances, fee calculations or workflow state belong in the business service, which owns the data and its consistency. A policy that re-implements business rules from copied data drifts from the system it imitates (Chapter 1, Section 1.7.2).
- **Rapidly changing per-user grants.** "Ravi may see this document" is data, not policy: model it as relationships (Chapter 24) or template-linked policies (Cedar templates), not as edits to the policy source that each need review and release (Section 25.4.7).
- **Shadow and canary rollout for every change.** For internal low-risk policies the full shadow-then-canary sequence adds days to each change; keep it for customer-facing, payment and privileged policies, and use tests plus decision diffs for the rest (Table 25.4).
- **Risk-adaptive policy without bounds.** A policy that lets a model's score decide outcomes unbounded is a policy nobody reviewed. Let risk *raise* requirements within reviewed bounds (Chapter 7, Section 7.4.4), and keep the bounds in the policy.
- **Unsigned bundles or a mutable bundle server.** Without signatures, anyone who can write to the distribution path can change every decision — and the PDPs will apply the change faithfully (Section 25.5.3). If signing cannot be done, policy as code loses most of its integrity argument.

## 25.8 Production reality

### 25.8.1 Architecture at Enterprise One

- **C-14 PAP:** Git with per-domain owners, CI (unit tests, Cedar schema validation, `opa check --strict`, decision diffs against replayed logs), bundles signed with a KMS key held under dual control (C-26, AP-09), immutable bundle server.
- **C-15 PDPs:** OPA and Cedar replicas next to services (AP-06), verifying signatures, reporting bundle revision, failing closed on payment and privileged paths when no valid bundle is present (AP-07).
- **Evidence:** every decision is logged with bundle revision, policy identifiers and reasons to C-38 and C-29 (AP-08); policy changes are linked to change tickets and control identifiers, so an auditor can trace "AAL3 above threshold" from regulation to rule to decisions.
- **Inventory:** a policy catalogue lists each policy, owner, models used, attributes referenced, tests and last review date.

### 25.8.2 Operations and monitoring

Track change lead time and the share of changes with decision diffs reviewed, bundle version skew across replicas, bundle activation failures, permit and deny rates per policy before and after each change, unused rules (never matched in 90 days), and break-glass changes. Review policies with no matches and policies whose owner has left.

## 25.9 Security

| Category | Content |
|---|---|
| Assets | Policy repository, signing keys, bundle server, PDP configuration, policy data |
| Threat actors | Insiders granting themselves access; attackers with CI or repository access; careless authors |
| Entry points | Pull requests, CI runners, signing service, bundle server, PDP management APIs, policy data sources |
| Trust boundaries | TB-8 (privileged administration), TB-9 (key custody), TB-4 (bundle delivery) |
| Attack scenarios | Self-approved policy change (Elevation of privilege); malicious bundle served to PDPs (Tampering); signing key theft (Spoofing); downgrade to an old permissive bundle (Tampering); policy data poisoning (Tampering); verbose policy errors leaking structure (Information disclosure) |
| Preventive controls | Owner review, branch protection, signed bundles verified by PDPs, KMS-held keys with dual control, bundle freshness and anti-rollback checks, policy data under review |
| Detective controls | Alerts on policy merges outside business process, skew and rollback detection, decision-rate anomalies after changes |
| Recovery | Revert to last known good, rotate signing keys, replay logs to find decisions made under a bad policy |

*Table 25.5 — Policy-based authorization threat model.*

## 25.10 Practice

### 25.10.1 Practical implementation

This chapter has no lab of its own. The pipeline is practised in Lab 11 (Rego unit tests, `opa check --strict`, `opa fmt`), Lab 13 (signed OPA bundles and coverage), Lab 14 (Cedar schema validation and a cross-engine decision table) and Lab 15 (decision logs with policy versions).

### 25.10.2 Exercises

1. Write the CODEOWNERS and branch-protection settings for C-14 so that no one can approve their own payment-policy change.
2. Design a decision-diff job: inputs, sampling, privacy controls for logged attributes, and the threshold that blocks a merge.
3. Write a break-glass policy-change procedure with expiry and retrospective review.
4. Express "fraud hold overrides everything except the fraud team's investigation access" under forbid-wins semantics.
5. Define the fields of the policy catalogue and a query that finds policies referencing attributes without an authority.

### 25.10.3 Investigation

In August 2021 UpGuard reported that Microsoft Power Apps portals had exposed some 38 million records across hundreds of portals — COVID-19 contact-tracing and vaccination data, job applicants' Social Security numbers, employee records — because lists exposed through the portals' OData feeds were anonymously accessible unless the developer enabled *table permissions*, which were off by default for lists. Microsoft, which had initially considered the behaviour "by design", released a portal-checker tool and changed new portals to enable table permissions by default. Analyse the incident as a policy failure: what the effective default policy was; why each portal owner's configuration was a policy nobody reviewed; which controls in Section 25.4 (defaults, tests, decision diffs, inventory) would have caught it; and how platform providers should choose defaults for authorization settings.

### 25.10.4 Architecture challenge

Enterprise One is merging two policy estates: a legacy XACML PDP that protects the lending platform and the OPA/Cedar fleet of C-15. Design the migration: how you inventory and translate the XACML policies, how you prove equivalence (decision diffs over recorded traffic, including Indeterminate results), how you handle XACML obligations, how long both run in parallel, and how evidence for auditors stays continuous across the cut-over.

### 25.10.5 Review questions

1. What makes a policy change riskier than a code change, and what compensates?
2. How do Rego, Cedar and XACML treat missing attributes and errors?
3. Why should every decision log record the policy version?
4. Compare deny-overrides, permit-overrides and first-applicable.
5. What are the three kinds of dynamic policy and how is each governed?
6. What must a PDP verify before activating a new bundle?

## Key takeaways

- Policy as code turns authorization into reviewable, testable, versioned artefacts — and makes the PAP the most privileged component.
- Test decisions and review decision diffs, not only text.
- Use forbid-wins with default deny; model exceptions explicitly.
- Sign, version and log policy bundles; alert on skew and rollback.
- Govern policy data, templates and risk signals as policy.

## Further reading

- Open Policy Agent documentation, *Bundles*, *Decision Logs* and *Policy Testing*.
- Cedar documentation, *Policy templates* and *Validation*; Cutler et al., *Cedar: A New Language for Expressive, Fast, Safe, and Analyzable Authorization*, OOPSLA 2024.
- UpGuard, *By Design: How Default Permissions on Microsoft Power Apps Exposed Millions*, 2021.

## Official references

- OASIS, XACML Version 3.0 [OASIS-XACML-3].
- Open Policy Agent documentation [OPA-DOCS].
- Cedar documentation and language specification [CEDAR-DOCS]; AWS, *Cedar joins CNCF as a Sandbox project*, December 2025 [AWS-CEDAR-CNCF-2025].
- UpGuard, Power Apps portals data exposure, August 2021 [UPGUARD-POWERAPPS-2021].
