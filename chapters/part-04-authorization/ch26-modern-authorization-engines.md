---
chapter: "26"
title: "Modern Authorization Engines"
part: "IV"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "PEP/PDP integration patterns, decision caching and fail modes in depth: Chapter 27"
  - "Kubernetes admission control with OPA Gatekeeper and Kyverno: Chapter 59"
  - "Gateway integration (Envoy ext_authz): Chapter 45"
enterprise_one_elements: [C-14, C-15, C-16, C-18, C-21, C-26, AP-06, AP-07, AP-09, AZ-02, AZ-03, AZ-07, C-38, C-29, AZ-10]
labs: ["13", "14"]
code: [labs/lab-13-opa-rego/policy/customer_api.rego, labs/lab-13-opa-rego/src/opa_tools.py, labs/lab-14-cedar/policy/customer_api.cedar, labs/lab-14-cedar/src/cedar_lab.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 26.2.1 Where this sits with Figure 26.0 (CD-5); new Section 26.5.3 walkthrough of one AZ-02 request inside Cedar and OPA (extending FS-07 at engine level) with a skip-on-error failure branch; Section 26.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch26-v0.1.1-rules/)"
---

# Chapter 26 — Modern Authorization Engines

## Chapter overview

An authorization engine evaluates policy against a request and returns a decision. In 2026 an architect chooses among a small number of mature options: **Open Policy Agent** with its Rego language, a general-purpose policy engine; **Cedar**, a purpose-built authorization language and engine designed to be analysable; **XACML** engines, the standard of the 2000s still running in many enterprises; and **Zanzibar-style** relationship engines such as OpenFGA and SpiceDB. Each can run as a library embedded in the application, as a sidecar or local daemon, or as a central decision service.

This chapter explains how each engine works, what its language can and cannot express, how it is deployed and operated, and how to reason about performance, caching and distributed evaluation. Labs 13 and 14 implement the same Enterprise One customer-API policy in Rego and in Cedar, run a shared decision table through both real engines, and exercise signed bundles and schema validation.

## Learning objectives

After studying this chapter you will be able to:

1. Explain OPA's architecture (policies, data, bundles, decision logs) and the essentials of Rego v1.
2. Explain Cedar's model (principals, actions, resources, entities, schema, permit and forbid) and why it is analysable.
3. Place XACML and Zanzibar-style engines relative to OPA and Cedar.
4. Choose between embedded, sidecar and centralized decision services for a given workload.
5. Reason about decision latency, caching and distributed evaluation.
6. Select an engine — or a combination — for a set of authorization requirements.

## 26.1 Why

### 26.1.1 Historical background

XACML engines (from 2003) were the first widely used general authorization engines, typically as central PDP servers called over SOAP or REST by application PEPs. Cloud-native systems needed something lighter and more general. **Open Policy Agent** started in 2016, joined the CNCF and became a graduated project; its Rego language evaluates policies over arbitrary JSON, so the same engine serves API authorization, Kubernetes admission control, infrastructure-as-code checks and more. OPA 1.0 made Rego v1 syntax the default (`if` and `contains` required; deprecated built-ins removed; the server binds to `localhost` by default). In August 2025 OPA's core maintainers joined Apple; the project remains under CNCF governance.

**Cedar** came from AWS, which open-sourced it in May 2023 and launched Amazon Verified Permissions, a managed Cedar service, in June 2023; Cedar joined the CNCF as a Sandbox project in December 2025. Its specification is formally verified with the Lean theorem prover, and the Rust implementation is differentially tested against it. Zanzibar-style engines (Chapter 24) followed Google's 2019 paper. The OpenID Foundation's AuthZEN Authorization API 1.0 (January 2026) now gives PEPs a standard way to call any of these behind a decision service (Chapter 27).

### 26.1.2 Problems being solved

- **A tested, maintained evaluator** instead of hand-written authorization logic in every service.
- **Expressiveness without unsafety** — rules over roles, attributes and relationships, with predictable semantics.
- **Deployment choice** — in-process for latency, sidecar for language independence, central for relationship data and governance.
- **Analysis and evidence** — explain decisions, test policies, prove properties.
- **Operational features** — distribution, versioning, decision logs, status reporting.

## 26.2 Foundations

### 26.2.1 Where this sits

<!-- html-figure: ch26-where -->
<!-- static-only -->
![Figure 26.0 — Where authorization engines sit in the decision and enforcement architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: Policy decision (C-15); ReBAC store (C-16); Policy administration (C-14); API gateway (C-18); Service mesh (C-21); Service; Decision log (C-38).
<!-- /static-only -->

*Figure 26.0 — Where authorization engines sit in the decision and enforcement architecture (CD-5).*

Figure 26.0 highlights the engines inside the decision architecture. The policy decision service C-15 is not one engine but a choice per placement: OPA, evaluating Rego, runs as a sidecar next to existing services and behind the API gateway C-18 and the service mesh C-21 through their external-authorization hooks; Cedar runs in-process as a library in new Java and Rust services; both are reached through the same AuthZEN-shaped interface where a service calls a PDP (Chapter 27). The relationship engine OpenFGA is the ReBAC store C-16, queried directly or as a policy information point (Chapter 24). Upstream, both rule engines load signed bundles produced by policy administration C-14 and verify them with pinned keys whose private halves are held in HSM/KMS C-26 (Chapter 25); downstream, they return decisions, reasons and obligations to enforcement points and write decision logs to C-38. What crosses into an engine is a request document — subject, action, resource, context, and for Cedar typed entities — built by the PEP from tokens (Chapters 12A, 13) and systems of record (Chapter 23). Cloud IAM engines (AWS IAM, AZ-07; Chapter 33) are the same idea for platform APIs.

### 26.2.2 Before you read

- **Chapter 25** — policy as code, combining semantics, bundles and the policy lifecycle.
- **Chapters 23–24** — attribute rules (Lab 11 used OPA) and relationship models (Lab 12 used OpenFGA).
- **Chapter 21** — PEP and PDP.

### 26.2.3 Key terms

| Term | Meaning |
|---|---|
| Rego | OPA's declarative policy language, evaluated over `input` (the request) and `data` (loaded documents) |
| Bundle | OPA's package of policies and data, optionally signed, with a manifest (revision, roots) |
| Decision log | OPA's record of each decision: input, result, bundle revision, decision identifier |
| Partial evaluation | Evaluating a policy with some inputs unknown, producing residual conditions (for example, to filter database queries) |
| Cedar entity | A typed object with attributes and parents, such as `Account::"a-100"` |
| Cedar schema | Declarations of entity types, attributes and actions used to validate policies |
| `permit` / `forbid` | Cedar policy effects; any applicable `forbid` overrides every `permit` |
| Skip-on-error | Cedar's rule that a policy whose evaluation errors is ignored and the error reported |
| Embedded / sidecar / central PDP | The engine as a library, as a local process beside the service, or as a shared network service |

*Table 26.1 — Engine terms.*

## 26.3 Mental models

### 26.3.1 A general engine versus an authorization language

Rego can express almost any decision over JSON; that generality serves admission control and configuration checks as well as authorization, and makes some mistakes easy (undefined values, unbounded iteration). Cedar expresses only authorization over principals, actions, resources and context, and in exchange gives fixed semantics, schema validation and automated analysis.

**Rule:** choose generality when you need one engine for many kinds of policy; choose a constrained language when the policy is authorization and analysability matters.

### 26.3.2 The engine is part of the reference monitor

The engine evaluates the decision that the PEP enforces; its correctness, version and configuration are as security-relevant as the policy. Engine bugs (Chapter 24's OpenFGA advisory; this chapter's investigation) and semantic surprises (Lab 13's negation pitfall, Lab 14's skip-on-error) change decisions without any policy change.

**Rule:** pin engine versions, run the same tests on upgrades as on policy changes, and keep a decision table that must pass on both old and new engines.

### 26.3.3 Move the policy to the data, or the data to the policy

An engine can only decide on what it can see. Rules are small and travel well; relationship graphs and large attribute sets do not. Embedded and sidecar engines need the data shipped to them (bundles, request context); relationship engines keep the data and answer questions about it.

**Rule:** ship rules to every enforcement point; keep large, fast-changing relationship data in a dedicated store and query it.

### 26.3.4 Latency budget decides placement

An in-process decision costs microseconds, a loopback call to a sidecar well under a millisecond, a network call to a central service milliseconds plus a dependency. Pages that make dozens of checks multiply the cost.

**Rule:** place the engine where the latency budget and the data allow — in-process or sidecar by default, central only for what cannot be local.

## 26.4 Mechanics

### 26.4.1 Open Policy Agent

OPA is a single binary (and a Go library) that evaluates queries against policies and data held in memory. It runs as a REST server (`POST /v1/data/<path>` with `{"input": …}`), as a library, or compiled to WebAssembly (`opa build -t wasm`). Its management features are central to production use: **bundles** pulled from a bundle server (optionally signed: `opa build --signing-key`, verified with `--verification-key`), **decision logs** shipped to a collector with the bundle revision, a **status** API reporting bundle activation, and **discovery** for dynamic configuration.

Lab 13 exercises signed bundles with the real engine: the bundle contains only the policy (tests excluded), a `.signatures.json` file and a manifest with revision `r-2026-11-23`; `opa run --server --verification-key` serves it; a bundle whose policy file was edited is refused with a *digest mismatch*, and a bundle signed with a different key fails JWT signature verification.

▲ **Attack point.** Signature checking proves only that *some* holder of an accepted key signed the bundle. Pin the verification key (and key identifier) per PDP, keep the signing key in KMS under dual control (C-26, AP-09), and alert when a PDP activates an older revision than it already had.

### 26.4.2 Rego

Rego v1 programs are sets of rules. A rule with `if` defines a value when its body is satisfied; `contains` defines a set incrementally; `default` gives a value when no rule fires. Expressions over undefined references are undefined rather than errors, which makes Rego forgiving to write and easy to get wrong: Lab 11 showed a negation that fails open when an attribute is missing, and Lab 13 found that `not is_boolean(input.resource.frozen)` does not fire when the attribute is absent (observed on OPA v1.22.4), so its forbid uses `object.get` with a safe default. Rego has no built-in permit/forbid combination; Lab 13 writes forbid-wins explicitly (`allow if { some_permit; not any_forbid }`). Testing is first-class: `opa test` runs `test_` rules, reports coverage (Lab 13: 12 tests, 100% coverage), and `opa check --strict` and `opa fmt` catch unused variables and style drift. OPA 1.x rejects v0 syntax unless `--v0-compatible` is used (Lab 13 test).

### 26.4.3 Cedar

A Cedar request names a principal, an action, a resource and a context; the engine also receives **entities** (typed objects with attributes and parent relationships, which `in` traverses) and evaluates every policy. The answer is **Allow** only if at least one `permit` is satisfied and no `forbid` is satisfied; otherwise **Deny**. Diagnostics name the determining policies and any errors. A **schema** declares entity types, attributes and, per action, the principal, resource and context types; the validator rejects policies that reference unknown attributes, compare incompatible types or access optional attributes without a `has` guard. **Templates** with `?principal` and `?resource` slots in the policy scope support user-created grants; linked policies follow later template changes. Listing 26.1 shows Lab 14's transfer policies.

*Listing 26.1 — Transfer and adviser permits and the overriding forbid in Cedar (excerpt of `labs/lab-14-cedar/policy/customer_api.cedar`; Cedar 4.x via cedarpy 4.12.2; teaching policy)*

```cedar
@id("owner-transfer")
permit (principal is Customer, action == Action::"transfer", resource is Account)
when {
  resource.owner == principal &&
  context has amount && context.amount <= resource.transfer_limit &&
  context has acr && ["aal2", "aal3"].contains(context.acr)
};

@id("adviser-read")
permit (principal is Employee, action == Action::"read", resource is Account)
when {
  principal.roles.contains("customer-adviser") &&
  principal.branch == resource.branch &&
  context has purpose && context.purpose == "customer-service"
};

@id("frozen-no-transfer")
forbid (principal, action == Action::"transfer", resource is Account)
when { resource.frozen };
```

Cedar's **skip-on-error** rule has a sharp edge that Lab 14 demonstrates with the real engine: an unvalidated `forbid … when { context.risk > 80 }` errors when `risk` is absent, is skipped, and the transfer is *allowed*, with the error visible only in diagnostics. The schema validator rejects that policy because `risk` is optional; the guarded form `context has risk && context.risk > 80` validates and denies when risk is high.

▲ **Attack point.** Treat validation as mandatory in CI and treat evaluation errors in diagnostics as alerts: a skipped `forbid` is a silent permit.

### 26.4.4 XACML

XACML 3.0 (OASIS Standard, January 2013; Errata 01, 2017) defines policies and policy sets with targets, rules with effects and conditions, combining algorithms, obligations and advice, and a request/response context of attribute categories (subject, resource, action, environment). Engines are mature and expressive; policies are verbose XML usually authored through a PAP user interface; the JSON Profile of XACML 3.0 and the REST Profile of XACML v3.0 (both OASIS Standards at version 1.1, 2019) reduce the integration cost. New projects rarely choose XACML, but migrations from it are common (Chapter 25's architecture challenge): the main work is translating combining algorithms and obligations faithfully and proving equivalence with decision diffs.

### 26.4.5 Zanzibar-style engines

OpenFGA and SpiceDB (Chapter 24) are engines whose policy is a relationship model and whose data is a tuple store. They answer check and reverse queries over large graphs with consistency controls. They complement rule engines rather than replace them: relationship engines are poor at arithmetic, thresholds and request context (conditions and caveats cover simple cases), and rule engines are poor at large graphs. Hybrid designs either call the relationship engine from the rule engine as a PIP, or have the PEP call both and combine. Some open-source projects package a rule engine with a Zanzibar-style directory (Topaz, from Aserto, combines OPA with a built-in Zanzibar-inspired directory).

### 26.4.6 Centralized engines, embedded authorization and decision services

Three placements, each with its own operational shape:

| Placement | How | Strength | Weakness |
|---|---|---|---|
| Embedded library | OPA Go library or Wasm; Cedar Rust library and bindings (cedarpy in Lab 14) | Microseconds; no network dependency | Every service ships and updates the engine; language bindings vary |
| Sidecar or local daemon | OPA next to each service or node; mesh or gateway calls it (ext_authz, Chapter 45) | Language-independent; local latency; central bundles | One more process per pod; bundle and data distribution |
| Central decision service | A shared PDP fleet behind an API (AuthZEN in Lab 15); managed services such as Amazon Verified Permissions | One place for policy, data and logs; relationship stores | Network latency and availability coupling; capacity planning |

*Table 26.2 — Engine placements.*

A **policy decision service** is the central placement with a product boundary: a versioned API (AuthZEN), authentication of PEPs, tenancy, decision logs, and engines behind it. Enterprise One's C-15 is such a service *and* is deployed as local replicas next to services (AP-06): same API, same bundles, local latency.

### 26.4.7 Performance and caching

Measured in this book's lab environment (illustrative, single machine): Cedar through cedarpy with pre-parsed policies, entities and schema took about 25–30 microseconds per decision in-process; OPA as a local REST server answered Lab 13's policy at about 0.5 ms median and 1.4 ms at the 99th percentile over loopback HTTP with a new connection per request. Real costs depend on policy size, data size and transport, but the orders of magnitude hold: in-process is microseconds, loopback is sub-millisecond, cross-network is milliseconds.

Caching options, from safest to riskiest: **cache inputs** (attributes and entities within their freshness limits, Chapter 23); **cache compiled policy** (pre-parsed policy sets, as Lab 14's timing used); **cache decisions** keyed by the full input (only for deterministic decisions with short TTLs, never across policy versions); **cache partial results** (relationship sub-checks, with consistency tokens, Chapter 24). Chapter 27 treats decision caching at the PEP.

### 26.4.8 Distributed policy evaluation

When policy is evaluated in hundreds of places, three properties must be engineered: **consistency** (all replicas on the same bundle revision within a bounded time; version skew alerting), **data locality** (each replica has the data its decisions need, or a fast PIP), and **evidence** (decision logs from every replica, carrying revision and decision identifiers, collected centrally). Partial evaluation adds a further pattern: evaluate the policy with the resource unknown to obtain residual conditions, translate them into a database filter, and let the data layer return only permitted rows — the answer to "list everything I may see" for rule-based policies (OPA exposes it through its Compile API).

## 26.5 End-to-end flows

### 26.5.1 One policy, two engines

Enterprise One writes the AZ-02 customer-API policy in Cedar for new services and keeps a Rego version for services already using OPA sidecars. Labs 13 and 14 hold both and a shared 14-case decision table; CI runs the table through both engines on every change, so a rule added to one language but not the other fails the build. The Rego version must spell out what Cedar gives by construction (forbid-wins, default deny); the Cedar version must guard optional attributes (`has`) or the validator refuses it.

### 26.5.2 Choosing an engine

Figure 26.1 compares the engine families against six requirements Enterprise One had to meet.

<!-- html-figure: ch26-engines -->
<!-- static-only -->
*Figure 26.1 — Engine families against six requirements: attribute rules, large relationship graphs, analysability, non-authorization policy, standard PEP interface, and in-process latency. Interactive in the HTML edition.*

| Requirement | OPA / Rego | Cedar | XACML engine | OpenFGA / SpiceDB |
|---|---|---|---|---|
| Attribute rules with thresholds and context | Strong | Strong | Strong | Limited (conditions/caveats) |
| Relationship graphs at scale | Limited (data in bundles or PIP) | Limited (entities per request) | Limited (PIP) | Strong |
| Analysability and validation | Tests, strict checks | Schema validation, formal semantics, analysis tools | Tooling varies | Model tests |
| Non-authorization policy (admission, IaC checks) | Strong | Not designed for it | Possible, rarely used | No |
| Standard PEP-to-PDP interface | Via AuthZEN service | Via AuthZEN service | XACML request/response | Via AuthZEN service |
| In-process latency | Go library, Wasm | Rust library and bindings | Mostly server-based | Server-based |
<!-- /static-only -->

### 26.5.3 One request inside the engines: a complete walkthrough

Chapter 27 owns the walkthrough of a decision across the whole architecture (flagship scenario FS-07). This section extends it inside the engines: what happens to one AZ-02 request — customer `c-1` transfers 300 EUR from account `a-100` — in Cedar (Lab 14) and in OPA (Lab 13), with the component that acts at each step.

1. **Request document.** The accounts service, the PEP, builds the request from the validated token and its own records (Chapter 27): principal `Customer::"c-1"` with `acr` `aal2`; action `transfer`; resource `Account::"a-100"` with owner `c-1`, delegates, transfer limit 5,000 EUR and `frozen: false`, read from the system of record; context with `amount: 300`.
2. **Policy loaded and verified.** The engine runs the bundle revision its replica verified at load time against the pinned key (Chapter 25, Section 25.5.3); the decision will record that revision.
3. **Cedar: entities and validation.** For Cedar, the service also passes the principal and resource as typed entities. The policy set was validated against the schema in CI, so every attribute it reads is either required or guarded with `has` (Lab 14).
4. **Cedar: evaluation.** Cedar evaluates every policy. `owner-transfer` is satisfied — owner, `context has amount`, amount within the limit, `acr` in `aal2`/`aal3`; `frozen-no-transfer` is not, because `resource.frozen` is false. At least one permit, no forbid: **Allow**. The diagnostics name `owner-transfer` as the determining policy and report no errors.
5. **OPA: evaluation.** The OPA sidecar receives the same request as `input`. Rego evaluates `some_permit` — the transfer rule's body is satisfied — and `any_forbid`, which is false because `object.get(input.resource, "frozen", true)` returns `false`; `allow` is therefore true, and the default `false` is overridden. The decision log records the bundle revision.
6. **Same answer, by construction.** The shared 14-case decision table that CI runs through both engines (Section 26.5.1; `labs/lab-13-opa-rego/tests/decision_table.json`) contains this kind of case — an owner transfer within the limit at AAL2 — and its neighbours: over the limit, AAL1, a delegate, a frozen account, a missing amount. The two engines are known to agree on all of them before either serves traffic.
7. **Return and record.** The PDP returns the decision with its reason to the PEP, which enforces it; the decision log with revision, determining policy and inputs goes to the logging pipeline C-38 (Chapter 27, Section 27.5).

**Failure branch — the forbid that was skipped.** Suppose a policy author adds a fraud rule to the Cedar set without running the validator — Lab 14's `high-risk-no-transfer`: `forbid (principal, action == Action::"transfer", resource) when { context.risk > 80 };`. For a transfer whose request carries no `risk` attribute — the risk engine timed out and the PEP left it out — Cedar raises an evaluation error on that policy and, under skip-on-error, ignores it: `owner-transfer` permits and nothing forbids, so the decision is **Allow**, with the error visible only in the diagnostics (Section 26.4.3). The same rule in Rego would be *undefined* and never fire — also a silent permit, by a different route (Section 23.3.3). Lab 14 reproduces the Cedar case with the real engine. Enterprise One's controls: schema validation is mandatory in CI and rejects the unguarded attribute; the decision service treats any evaluation error Cedar reports as a deny, so a skipped policy cannot produce a permit at the service (Lab 15; Chapter 27); evaluation errors in decision diagnostics raise alerts at SIEM/ITDR C-29; and forbid rules over optional data are written to treat absence as the forbidden case, as Lab 13's `frozen` default does.

## 26.6 Failure modes

### 26.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Engine upgrade changes semantics | Language version change (Rego v0 → v1), bug fixes | Policies fail to load or decide differently | Pin versions; decision table on old and new engine; staged upgrade |
| Skipped or undefined rules | Cedar skip-on-error; Rego undefined | Silent permit or deny | Schema validation; positive rules; alert on evaluation errors |
| Bundle not activated | Signature, size or compatibility errors | PDP keeps old policy or none | Status API monitoring; fail-closed policy for empty PDPs |
| Data too large for local engines | Relationship or attribute data growth | Memory pressure, slow starts | Move data to a store and query it; partition bundles |
| Central PDP saturation | Chatty PEPs, page-level fan-out | Latency, timeouts | Batch evaluation (AuthZEN evaluations), local replicas, caching inputs |
| Decision-log backpressure | Log collector slow | Dropped logs or slowed decisions | Asynchronous buffered logging with loss alerts |

*Table 26.3 — Operational failure modes of authorization engines.*

### 26.6.2 Common mistakes

- Choosing an engine before writing down the decisions it must make.
- Running engines on default configurations (open listen addresses, no authentication of callers, no bundle signing).
- Ignoring evaluation errors because the decision "came out deny anyway".
- Encoding large relationship graphs into bundles.
- Comparing engines on toy benchmarks rather than on the real policy and data.
- Two engines for the same decision with no shared decision table.

## 26.7 Trade-offs

### 26.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Rule engine | OPA/Rego · Cedar · XACML | Cedar for application authorization needing analysis; OPA where one engine also serves admission/IaC or policies need arbitrary JSON data; XACML for existing estates | Skills; migration |
| Relationship engine | OpenFGA · SpiceDB · none | When sharing or hierarchies exceed what request-time entities can carry | Operating a stateful store |
| Placement | Embedded · sidecar · central | Embedded for hottest paths; sidecar default; central for relationship data and low-volume decisions | Update logistics · resource use · latency |
| Managed or self-hosted | Managed (Amazon Verified Permissions) · self-hosted | Managed when the cloud boundary and pricing fit; self-hosted for portability and on-premises | Vendor coupling · operations |
| Upgrade policy | Follow latest · pinned with staged upgrades | Pinned, monthly evaluation of new versions | Lag behind fixes unless security releases are fast-tracked |

*Table 26.4 — Engine decisions.*

### 26.7.2 Comparison with alternatives

Hand-written authorization libraries are the main alternative. They avoid a new language and are fast, but every team re-implements combining, defaults and logging, and nobody can analyse the whole. Commercial authorization platforms bundle an engine, a PAP and decision logs; many now support Cedar, Rego or AuthZEN, which reduces lock-in. Cloud IAM engines (AWS IAM, Azure RBAC, Google Cloud IAM) are authorization engines for their own platforms and are not available for application policy, but their design (explicit deny wins, default deny) matches Cedar's.

### 26.7.3 When not to use it

A general-purpose authorization engine is the right choice when policy must be shared, tested and analysed across services. Each family is the wrong choice in some places:

- **Cedar for non-authorization policy.** Admission control, infrastructure-as-code checks and data validation are outside Cedar's design; use OPA there, or accept two engines (Figure 26.1).
- **Rego where analysability is the requirement.** Rego's undefined semantics and general-purpose power make "can this policy ever permit X?" hard to answer; where auditors or regulators need that answer, Cedar's schema validation and analysis tools are the better fit (Section 26.7.1).
- **Either rule engine for large relationship graphs.** Shipping a household-and-adviser graph into every request or bundle does not scale and goes stale; use a relationship engine (OpenFGA or SpiceDB) for global graphs and keep rule engines for conditions (Chapter 24).
- **A relationship engine for attribute rules.** Conditions and caveats handle per-tuple limits such as expiry; thresholds, AAL, risk and amounts belong in a rule engine (Table 24.3).
- **A new engine for one service with simple rules.** An engine brings a language, a pipeline, version upgrades and advisories to track. A tested function in the service is cheaper until a second consumer or an auditor appears (Chapter 21, Section 21.7.3).
- **Two engines for the same policy without a shared decision table.** Running Cedar and Rego versions side by side (Section 26.5.1) is safe only with a common test table that both must pass; without it the versions drift and the PEP's answer depends on which engine it calls.
- **Unvalidated Cedar policies or unmonitored evaluation errors.** Skip-on-error turns an erroring `forbid` into a silent permit (Section 26.4.3; Lab 14). If CI cannot enforce schema validation and diagnostics cannot alert on errors, do not deploy Cedar policies that contain `forbid` rules over optional attributes.

## 26.8 Production reality

### 26.8.1 Architecture at Enterprise One

- **C-15**: OPA sidecars for existing services and gateway/mesh integration (C-18, C-21 ext_authz), Cedar in-process libraries for new Java and Rust services, both fronted by the same AuthZEN-shaped API for services that call a PDP (Chapter 27). Bundles signed with a KMS-held key (C-26) and pinned verification keys.
- **C-16**: OpenFGA for AZ-03 sharing and AZ-10 delegated administration, queried as a PIP or directly.
- **Engine governance**: versions pinned in the platform's service catalogue; upgrades staged through non-production with the shared decision tables; security advisories for OPA, Cedar and OpenFGA tracked by the platform security team.

### 26.8.2 Operations, monitoring and performance

Monitor per engine: decision latency percentiles, evaluation errors (Cedar diagnostics, OPA errors), bundle revision and activation status, memory, decision-log delivery, and request mix (which policies and actions dominate). Capacity-plan central PDPs for peak page loads, not average calls, and prefer batch evaluation for list views.

## 26.9 Security

| Category | Content |
|---|---|
| Assets | Engines and their configuration, bundles and signing keys, entity and relationship data, decision logs |
| Threat actors | Attackers reaching PDP APIs; insiders altering bundles; supply-chain attackers; malicious policy loaded from untrusted paths |
| Entry points | PDP REST/gRPC APIs, bundle servers, policy file paths, engine upgrade pipeline, management APIs |
| Trust boundaries | TB-4 (service to PDP), TB-8 (policy administration), TB-9 (signing keys) |
| Attack scenarios | Unauthenticated PDP API used to read data or policies (Information disclosure); malicious bundle (Tampering); policy file path abuse (CVE-2024-8260, Section 26.10.3; Information disclosure); engine bug altering decisions (Elevation of privilege); decision flooding (Denial of service) |
| Preventive controls | PDP bound to loopback or mTLS-authenticated; signed bundles with pinned keys; policy loaded only from trusted locations; pinned and tested engine versions; rate limits |
| Detective controls | Evaluation-error alerts; bundle revision skew; PDP API access logs; advisory tracking |
| Recovery | Roll back engine or bundle; rotate keys; replay decision logs to assess impact |

*Table 26.5 — Engine threat model.*

## 26.10 Practice

### 26.10.1 Practical implementation: Labs 13 and 14

**Lab 13** (`labs/lab-13-opa-rego/`) implements AZ-02 in Rego v1 with explicit forbid-wins, 12 unit tests at 100% coverage, strict checks and formatting, a 14-case decision table, v0-syntax rejection, the negation pitfall, and signed bundles served by `opa run --server --verification-key` with tampered and foreign-key bundles refused (9 Python tests; OPA v1.22.4). **Lab 14** (`labs/lab-14-cedar/`) implements the same policy in Cedar with a schema, validates it, runs the same decision table with identical results, and demonstrates forbid-wins, determining-policy reporting and skip-on-error (9 tests; cedarpy 4.12.2). It uses the cedarpy bindings rather than the Cedar CLI. Run `make tools` once, then `make test` in each lab.

### 26.10.2 Exercises

1. Add a rule to both labs: transfers above 2,000 EUR require `acr == "aal3"`. Update the shared decision table first.
2. Compile Lab 13's policy to WebAssembly with `opa build -t wasm` and list what the PEP must provide to evaluate it.
3. Write a Cedar template for "share account ?resource with ?principal for reading" and describe how instances are audited.
4. Use OPA partial evaluation on Lab 13's read rule with `input.resource` unknown and explain the residual conditions.
5. Design the upgrade procedure from OPA v1.22 to the next minor version for 400 sidecars.

### 26.10.3 Investigation

In October 2024 Tenable disclosed CVE-2024-8260: on Windows, the OPA CLI and the Go SDK's loader before v0.68.0 would access a UNC path given as a bundle or Rego file argument (for example to `opa eval --bundle` or `opa run -s`), causing Windows to send the local user's NTLM credentials to the remote server, where they could be relayed or cracked; v0.68.0 rejects UNC paths. Analyse: why the path from which a policy engine loads policy is part of the trust boundary; how this connects to Chapter 18's NTLM relay; which deployment controls (fixed, local bundle locations; signed bundles from an HTTPS bundle server; no user-controlled engine arguments) prevent the class of problem on any platform; and how Enterprise One's engine-pinning process (Section 26.8.1) would have handled the advisory.

### 26.10.4 Architecture challenge

Enterprise One is building an internal developer platform. Product teams need application authorization (customer and workforce APIs), Kubernetes admission policy, Terraform plan checks, and fine-grained sharing for an internal document service. Choose engines and placements for each, decide whether one language can serve all, design the shared policy pipeline and decision-log schema, and define the latency and availability targets each placement must meet.

### 26.10.5 Review questions

1. What do OPA bundles, decision logs and the status API each provide?
2. Why can a Rego rule fail open, and how does Lab 13 avoid it?
3. What are Cedar's decision semantics, and what is skip-on-error?
4. Why does Cedar's schema validation matter for security, not only for correctness?
5. When is a Zanzibar-style engine needed in addition to a rule engine?
6. Compare embedded, sidecar and central placement on latency, consistency and operations.

## Key takeaways

- OPA is a general policy engine; Cedar is an analysable authorization language; Zanzibar-style engines hold relationship data; XACML lives on in existing estates.
- Engine semantics — undefined values, skip-on-error, combining — are security properties; test them.
- Sign and pin bundles; validate Cedar policies; treat evaluation errors as alerts.
- Place engines by latency budget and data size: local by default, central for relationships and governance.
- One decision table across engines and versions keeps everything honest.

## Further reading

- Open Policy Agent documentation: *Policy Language*, *Bundles*, *Decision Logs*, *Policy Testing*, *OPA 1.0*.
- J. Cutler et al., *Cedar: A New Language for Expressive, Fast, Safe, and Analyzable Authorization*, OOPSLA 2024 (arXiv 2403.04651).
- Cedar documentation: *Policy language reference*, *Schema*, *Validation*.

## Official references

- Open Policy Agent documentation [OPA-DOCS].
- Cedar documentation [CEDAR-DOCS]; AWS, *Cedar joins CNCF as a Sandbox project*, 15 December 2025 [AWS-CEDAR-CNCF-2025]; AWS, *Amazon Verified Permissions is generally available*, 13 June 2023 [AWS-AVP-GA-2023].
- OASIS, XACML Version 3.0 [OASIS-XACML-3].
- OpenID Foundation, *Authorization API 1.0* [OIDF-AUTHZEN].
- R. Pang et al., Zanzibar, USENIX ATC 2019 [Pang2019Zanzibar].
- Tenable, *CVE-2024-8260: SMB force-authentication vulnerability in OPA could lead to credential leakage*, October 2024 [TENABLE-CVE-2024-8260].
