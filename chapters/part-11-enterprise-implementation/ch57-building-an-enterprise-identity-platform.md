---
chapter: "57"
title: "Building an Enterprise Identity Platform"
part: "XI"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "Hands-on laboratory: exercises over Labs 01-51 (synthesis chapter; no dedicated lab)"
  - "Mechanics of each capability: owning chapters (cross-referenced per capability in Table 57.2)"
enterprise_one_elements: [C-01, C-02, C-03, C-05, C-06, C-07, C-11, C-12, C-13, C-14, C-15, C-16, C-17, C-18, C-19, C-21, C-22, C-23, C-25, C-26, C-27, C-29, C-30, C-34, C-37, C-38, TB-2W, TB-2C, TB-7, AF-01, AF-04, AF-06, AF-13, AZ-01, AZ-02, LF-06, LF-07, AP-01, AP-02, AP-06, AP-08]
labs: []
code: []
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 57 — Building an Enterprise Identity Platform

## Chapter overview

Fifty-six chapters have described identity one capability at a time: how passkeys work, how OAuth tokens are bound, how a policy engine decides, how SPIRE attests a workload, how a forged assertion is detected. An enterprise does not buy or build fifty-six things. It runs one identity platform, operated by a small number of teams, consumed by hundreds of applications, and judged by whether a new application gets correct identity on its first day and whether a leaver loses access everywhere within minutes.

This chapter assembles Enterprise One's platform from the capabilities of Parts II–X. It treats the platform as a product with consumers, defines its capability map on canonical diagram CD-8, decides which capabilities Enterprise One buys, builds or adopts from its cloud provider and why, sets the selection criteria for the identity providers, records the architectural decisions as ADRs, and shows the platform working end to end: every flagship scenario of the book mapped onto the capabilities it crosses, and one new API onboarded onto all of them.

## Learning objectives

After studying this chapter you will be able to:

1. Describe an enterprise identity platform as a set of capabilities with owners, consumers and interfaces, on CD-8.
2. Make and defend build, buy and adopt decisions per capability, with explicit lock-in and exit costs.
3. Write selection criteria for workforce and customer identity providers that test what matters.
4. Explain how authentication, federation, authorization, directory, lifecycle and audit capabilities connect, by which token, event or record.
5. Design the "paved road" by which applications consume the platform, and the controls for applications that do not.
6. Record platform decisions as ADRs that a successor can challenge.

## 57.1 Why

### 57.1.1 The problem: identity assembled application by application

Without a platform, every application team solves identity itself. One embeds a login form against the directory; another adds an OAuth library with its own token lifetimes; a third keeps an API key in a configuration file; a fourth federates to a partner directly. Each decision is locally reasonable. Together they produce what the earlier parts of this book were written to prevent: passwords in places passkeys cannot reach, tokens without audience, authorization logic duplicated and divergent, leavers who keep access to the applications nobody connected to the lifecycle, logs in eleven formats, and an attack surface nobody can draw.

### 57.1.2 What came before, and its limits

**The directory as the platform.** For two decades the enterprise identity "platform" was Active Directory plus whatever authenticated against it. *Limit:* it covered the corporate network and Windows; it did not reach SaaS, customers, partners, cloud workloads or agents.

**The single-vendor suite.** Identity and access management suites promised one product for everything. *Limit:* no product covers workforce, customers, partners, workloads, privileged access, governance and detection equally well; suites became several products under one brand, with the integration left to the customer.

**Identity as an application feature.** Application frameworks made authentication easy to add. *Limit:* easy to add means easy to add inconsistently; governance and detection were never features of the application.

A platform answers these limits by being a set of shared capabilities with defined interfaces — protocols, events and APIs — that applications consume rather than re-implement, run by teams accountable for them.

### 57.1.3 Problems being solved

1. One answer per question: who is this, may they, what happened — the same for every application.
2. Day-one correctness: a new application receives identity, policy, enforcement and telemetry through a paved road.
3. Lifecycle completeness: joiners, movers and leavers propagate everywhere (FS-01, FS-08).
4. Replaceability: any capability can be swapped without rewriting consumers, because consumers depend on standards, not products.
5. Accountability: each capability has an owner, objectives and evidence.

## 57.2 Foundations

### 57.2.1 Where this sits

<!-- html-figure: ch57-where -->
<!-- static-only -->
![Figure 57.0 — The enterprise identity platform assembled: every capability layer of Enterprise One (CD-8)](../../diagrams/canonical/CD-8.svg)

Highlighted in the interactive edition: Workforce; Customers; Partners; Workloads; Agents; API gateway (C-18); Access proxy (C-19); Service mesh (C-21); MCP gateway (C-34); Workforce IdP (C-01); Customer IdP / AS (C-03); Federation broker (C-06); M2M auth server (C-07); Token exchange (C-17); Policy admin (C-14); Policy decision (C-15); ReBAC store (C-16); Risk engine (C-05); HR system (C-12); IGA / CIEM (C-11); SCIM services (C-37); PAM (C-13); Directory (AD) (C-02); SPIRE (C-22); EKS Pod Identity (C-23); HSM / KMS (C-26); Private PKI (C-25); Secrets mgmt (C-27); Logging pipeline (C-38); SIEM / ITDR (C-29); Shared Signals (C-30).
<!-- /static-only -->

*Figure 57.0 — The enterprise identity platform assembled: every capability layer of Enterprise One (CD-8).*

Canonical diagram CD-8 draws Enterprise One's identity platform as layers serving five populations — workforce, customers, partners, workloads and agents. **Enforcement** sits at the edges of use: the API gateway C-18 (AZ-01; Chapter 45), the identity-aware proxy C-19 (Chapter 38), the mesh C-21 (AZ-06; Chapter 36) and the MCP gateway C-34 (AZ-09; Chapter 52A). **Access** issues identity: the workforce IdP C-01 (AF-01; Chapter 16), the customer AS/OP C-03 (AF-04; Chapters 13–16), the federation broker C-06 (AF-06; Chapter 17), the M2M authorization server C-07 (AF-13; Chapter 34) and token exchange C-17 (Chapter 15). **Authorization** decides: C-14 administers policy, C-15 decides, C-16 holds relationships (Part IV). **Governance** keeps identities true: HR C-12 feeds IGA C-11, which provisions through SCIM C-37 (LF-01…LF-03; Chapters 19, 41, 42); PAM C-13 governs privilege (Chapter 43); the directory C-02 serves legacy (Chapter 44). **Workload identity** issues machine credentials: SPIRE C-22 and EKS Pod Identity C-23 (Part V). **Custody** holds keys and secrets: C-26, C-25, C-27 (Chapter 35). **Detection** watches everything: C-38, C-29 and C-30 (Part X). What crosses between layers is always one of a small set of artefacts — an assertion or token, a decision request and response, a SCIM message, a certificate, a Shared Signals event, or a log record — and those artefacts are the platform's interfaces.

### 57.2.2 Before you read

This chapter applies the whole book. The most relevant are Chapter 4 (Enterprise One), Chapter 17 (federation), Chapter 27 (authorization architecture), Chapter 41 (lifecycle), Chapter 45 (APIs) and Chapters 53–56 (detection and response).

### 57.2.3 Key terms

| Term | Meaning |
|---|---|
| Identity platform | The shared identity capabilities an enterprise runs, with owners, interfaces and objectives. |
| Capability | A function the platform provides (for example "customer authentication"), independent of the product that implements it. |
| Paved road | The default, supported way for an application to consume the platform; faster than any alternative. |
| Consumer | An application, workload, pipeline or agent that uses platform capabilities. |
| Interface | The standard artefact through which a capability is consumed: OIDC, SAML, OAuth tokens, AuthZEN, SCIM, SPIFFE, SSF, OCSF. |
| Exit cost | The work required to replace the product behind a capability. |
| ADR | Architecture decision record (Appendix C). |

*Table 57.1 — Platform terms.*

## 57.3 Mental models

### 57.3.1 Capabilities, not products

A capability is a promise to consumers ("this API's callers are authenticated with tokens bound to their client"); a product is how the promise is kept this year. Applications that depend on the capability's standard interface (OIDC, OAuth, AuthZEN, SCIM) survive a product change; applications that depend on a product's SDK quirks do not.

**Rule:** consumers integrate with standards; products sit behind them.
### 57.3.2 The platform is a product with customers

Application teams choose the easiest path. If the platform's path is slower than embedding a login library, teams will embed the library. The platform therefore competes on developer experience: self-service registration, templates, documentation, test environments, fast support.

**Rule:** make the secure path the fastest path, and measure how often teams leave it.
### 57.3.3 Every edge carries one kind of artefact

Each connection on CD-8 carries a defined artefact: assertions and tokens from access to consumers, decision requests and responses between enforcement and authorization, SCIM messages from governance to applications, certificates from custody to workloads, SETs between IdPs and receivers, log records into detection. When a team asks for a new connection, the first question is which artefact crosses it.

**Rule:** define every platform interface by the artefact that crosses it, and refuse integrations that cannot name it.
### 57.3.4 Separate what must fail separately

Workforce, customer and partner identities have different attackers, regulators and availability needs. A shared administrative plane couples their breaches; a shared signing key couples their compromises. AP-02 separates them deliberately, at the price of running more than one IdP.

**Rule:** share interfaces and practices across planes, never administrators, keys or failure domains.
### 57.3.5 Build where you are different, buy where you are not

Enterprise One is not different from other firms in how employees sign in; it is different in its payment flows, its partner model and its agents. Buying commodity capabilities and building differentiating ones is the oldest rule of platform engineering, and it applies to identity.

**Rule:** buy commodity identity, build where Enterprise One's model is unusual, and never build cryptographic custody.
## 57.4 Mechanics

### 57.4.1 The capability map

| Layer | Capability | Component(s) | Interface to consumers | Owner chapter |
|---|---|---|---|---|
| Access | Workforce authentication and SSO | C-01, C-08 | OIDC, SAML; passkeys | 8, 16, 17 |
| | Customer authentication and authorization | C-03, C-04, C-05 | OIDC, OAuth 2.0 (PAR, DPoP, RAR) | 13–16, 20 |
| | Partner federation | C-06 | SAML/OIDC upstream, OIDC downstream | 17, 48 |
| | Machine-to-machine tokens | C-07 | OAuth client credentials, mTLS-bound | 34 |
| | Token exchange and transaction tokens | C-17 | RFC 8693; Txn-Tokens | 15, 30 |
| Authorization | Policy administration, decision, relationships | C-14, C-15, C-16 | AuthZEN; Rego/Cedar bundles; OpenFGA API | 21–28 |
| Enforcement | Gateway, proxy, mesh, agent gateway | C-18, C-19, C-21, C-34 | Token validation; decision calls | 36, 38, 45, 52A |
| Governance | Lifecycle, certification, CIEM | C-12, C-11, C-37 | SCIM 2.0; events | 19, 41, 42 |
| | Privileged access | C-13, C-09 | Just-in-time elevation; session recording | 43 |
| | Directory and legacy | C-02 | Kerberos, LDAP | 18, 44 |
| Workload identity | Service identity, cloud federation | C-22, C-23, C-24, C-33 | SPIFFE SVIDs; cloud STS | 29–33, 58, 59 |
| Custody | Keys, PKI, secrets | C-26, C-25, C-27, C-28 | KMS/HSM APIs; ACME/EST; secret stores | 31, 35 |
| Detection | Telemetry, detection, signals | C-38, C-29, C-30 | OCSF; SSF/CAEP/RISC | 40A, 53–56 |
| Emerging | Verifiable credentials; agents | C-36; C-35 | OpenID4VCI/VP; MCP authorization | 50, 52, 52A |

*Table 57.2 — Enterprise One's identity platform capabilities.*

### 57.4.2 Build, buy or adopt

| Capability | Decision | Why | Exit cost |
|---|---|---|---|
| Workforce IdP (C-01) | **Buy** (Microsoft Entra ID, the reference choice) | Commodity; integrates with SaaS and Microsoft 365; conditional access, device signals and backup authentication come with it | High: every SaaS federation and conditional-access policy; mitigated by OIDC/SAML-only integration |
| Customer IdP (C-03) | **Build** on Keycloak (ADR-001) | FAPI 2.0, DPoP, RAR and payment step-up shaped by Enterprise One's regulation; data residency; 2,000,000 users priced per user would be costly | Medium: standard protocols; credential store migration is the hard part |
| Federation broker (C-06) | **Build** on Keycloak | Partner model specific to Enterprise One; isolates 500 external IdPs | Low–medium |
| Policy decision (C-15, C-16) | **Build** on OPA/Cedar and OpenFGA (open source) | Decisions encode the business; AuthZEN keeps the interface standard | Low: AuthZEN interface |
| Workload identity (C-22, C-23) | **Adopt and build**: SPIRE (open source) plus EKS Pod Identity (ADR-003) | No product spans SPIFFE and clouds; cloud-native path for AWS | Low: SPIFFE is a standard |
| Privileged access (C-13) | **Buy** (product-neutral criteria) | Session recording, vaulting and approvals are mature commodities | Medium |
| Governance (C-11) | **Buy** (product-neutral criteria) | Certification workflows, connectors and evidence are commodity; SCIM keeps provisioning standard | Medium–high |
| SIEM (C-29) | **Buy**, detections **built** as code | Storage and search are commodity; identity detections are Enterprise One-specific (Chapter 53) | Medium: OCSF eases it |
| Custody (C-26, C-25) | **Buy** HSMs; **adopt** AWS KMS | Never build cryptographic custody | High, by design |
| MCP gateway (C-34) | **Build** | Market immature; decisions specific to Enterprise One's agents | Low |

*Table 57.3 — Sourcing decisions. This resolves Appendix A, §12's open item on product selection for IGA, PAM and SIEM: buy, against product-neutral criteria (Section 57.4.3).*

Figure 57.1 compares the three sourcing options for each capability.

<!-- html-figure: ch57-buildbuy -->
<!-- static-only -->
*Figure 57.1 — Build, buy or adopt cloud-native: Enterprise One's capability decisions. Interactive in the HTML edition.*

| Capability | Buy | Build on open source | Adopt cloud-native |
|---|---|---|---|
| Workforce SSO and MFA | Chosen | Unjustified | AWS-only |
| Customer identity | Possible | Chosen (Keycloak) | Region-locked |
| Federation broker | Possible | Chosen | Not for 500 partners |
| Policy decision | Few products | Chosen | Possible |
| Workload identity | No product spans | Chosen (SPIRE) | Chosen with SPIRE |
| Privileged access | Chosen | Hard | Cloud-only |
| Governance | Chosen | Hard | No HR lifecycle |
| Detection | Chosen (SIEM) | Detections as code | Cloud logs only |
| Key custody | Chosen (HSMs) | Never | Chosen (KMS) |
| Agent gateway | Immature | Chosen | Emerging |
<!-- /static-only -->

### 57.4.3 Identity provider selection

Selection criteria for C-01 and C-03 test what Enterprise One actually needs, with evidence, not checklists:

| Criterion | Test (evidence required) | Why it matters at Enterprise One |
|---|---|---|
| Phishing-resistant authentication | Passkeys (device-bound and synced), attestation policy, recovery flows; demonstration with Enterprise One's devices | AP-03; Chapters 8, 11 |
| Protocol conformance | OpenID certification for the profiles needed (OIDC, FAPI 2.0 for C-03); SAML interoperability | Chapters 16, 20 |
| Token features | DPoP, PAR, RAR, token exchange, JWT access tokens (RFC 9068), introspection | Chapters 14, 15, 45 |
| Signals | SSF transmitter and receiver (CAEP, RISC); continuous access evaluation | Chapters 40, 40A |
| Telemetry | Export of sign-in, token, audit and administrative events in near real time, with retention control | Chapter 55 |
| Key custody | HSM-backed signing keys; rotation without downtime; key-revoked handling | Chapters 35, 56 |
| Resilience | Multi-Region; documented behaviour during outages (for example Microsoft Entra's backup authentication system) | Chapter 60 |
| Administration | Granular administrative roles, PAM integration, configuration as code, audit of admin actions | Chapters 43, 55 |
| Exit | Export of users, credentials (where possible), clients and configuration in documented formats | Section 57.4.2 |
| Assurance | SOC 2 Type II report, PCI DSS attestation where in scope, regulator-acceptable outsourcing terms (DORA) | Chapter 55, 61 |

*Table 57.4 — Identity provider selection criteria.*

### 57.4.4 Authentication architecture

Workforce: passkeys on managed devices (AAL2), hardware security keys for administrators (AAL3), conditional access using device compliance from C-31 (Chapters 8, 40). Customers: synced passkeys with password-plus-OTP fallback, risk-based step-up through C-05, and transaction-bound step-up for payments (AF-05). Partners: their IdPs' authentication, with step-up at Enterprise One for sensitive roles (Halyard's lesson, Chapter 56). Machines: no passwords at all — SVIDs, cloud federation, private-key client authentication.

### 57.4.5 Federation architecture and the broker

Workforce applications trust C-01 directly; C-06 exists only for partners and subsidiaries in transition (ADR-004, resolving Appendix A, §12's "single OP vs broker"). Customers never federate through C-06 except for the specific delegated-access cases of Chapter 48. SaaS applications federate with C-01 by OIDC where they can and SAML where they cannot (ADR-002). Partner IdPs are pinned at C-06, their roles narrowed (AZ-10), and their logs connected to C-38 (Chapter 53).

### 57.4.6 Authorization architecture

Enforcement points never embed policy. C-18 performs coarse admission (AZ-01); services call C-15 through AuthZEN for business decisions (AZ-02); relationship questions go to C-16 (AZ-03); the mesh enforces SPIFFE-based service policy (AZ-06); C-34 decides agent tool calls (AZ-09). Policies live in C-14 as code with tests, deployed as signed bundles (Chapter 25). This is AP-06: central policy, distributed enforcement.

### 57.4.7 Directory integration

Active Directory (C-02) remains authoritative for Kerberos-dependent applications and Windows devices; it is fed by C-11, not edited by hand, and synchronised to C-01 for hybrid sign-in. Its tiering, service-account hygiene and `krbtgt` procedures follow Chapter 44 and Chapter 56. The modernisation path — applications moved behind C-19 with OIDC — shrinks it over time (Chapter 60).

### 57.4.8 Identity lifecycle

The HR system C-12 is authoritative for the workforce (E1-A4). C-11 turns HR events into identities and birthright access, provisions applications through SCIM C-37, runs certifications and detects drift; leavers trigger disablement, session revocation through C-30 and token revocation (FS-08). Non-human identities have owners in the service catalogue (LF-06), and agents in the agent registry (LF-10).

### 57.4.9 Audit and compliance

Every capability emits its decisions to C-38 in OCSF (Chapter 55). Evidence for PCI DSS, SOC 2, SOX and DORA is generated by versioned queries over the sealed store, not by screenshots. The platform team owns the evidence for its capabilities; application teams own evidence for their own authorization decisions, which they emit through the same pipeline.

### 57.4.10 Enterprise integration patterns

| Pattern | Use | Artefact | Anti-pattern it replaces |
|---|---|---|---|
| OIDC relying party via platform library or BFF | Web applications | ID token, session cookie | Login forms against the directory |
| OAuth resource server behind C-18 | APIs | Access token (JWT or opaque per Table 45.5) | API keys in configuration |
| AuthZEN call to C-15 | Business authorization | Decision request/response | `if role == "admin"` in code |
| SCIM endpoint | Provisioning into applications | SCIM resources | Nightly CSV imports |
| SSF receiver | Session revocation | SET (CAEP) | Waiting for session expiry |
| SPIFFE Workload API | Service identity | X.509-SVID, JWT-SVID | Shared service passwords |
| Cloud workload federation | Cloud access | Federated token → STS credentials | Long-lived cloud keys |
| Identity-aware proxy | Legacy web applications | Signed identity headers over mTLS | VPN access to everything |
| MCP authorization | Agent tools | Audience-bound token | Agent with a service account |

*Table 57.5 — Integration patterns on the paved road.*

### 57.4.11 Reference ADRs

Platform decisions are recorded so that a successor can challenge them. This chapter accepts ADR-004 (separate planes; one workforce OP; broker for partners only). Related decisions: ADR-001 (Keycloak for CIAM), ADR-002 (OIDC default, SAML retained), ADR-003 (SPIFFE plus cloud-native federation), ADR-010 (cloud identity, Chapter 58), ADR-019 (CIAM multi-Region, Chapter 60), ADR-020 (post-quantum sequencing, Chapter 60A). Each ADR names the requirement it serves, the options rejected and the consequences accepted.

## 57.5 End-to-end flows

### 57.5.1 The flagship scenarios on the platform

Every flagship scenario of the book crosses several capability layers. Table 57.6 is the synthesis: which layers each crosses, which chapter owns its walkthrough, and what would break if one layer were missing.

| Scenario | Owner | Layers crossed (CD-8) | If one layer were missing |
|---|---|---|---|
| FS-01 Joiner | Ch 19 (ext. 41) | Governance → access → enforcement → detection | Without C-11, access is granted by ticket and never certified |
| FS-02 Passkey sign-in | Ch 8 | Access | Without passkeys, Halyard's spray and fatigue work |
| FS-03 SaaS via federation | Ch 17 | Access → enforcement (SaaS) | Without C-01 as single OP, each SaaS has its own MFA |
| FS-04 Mobile app calls API | Ch 14 (ext. 45, 46) | Access → enforcement → authorization | Without C-15, BOLA (Chapter 45) |
| FS-05 Service to service | Ch 30 | Workload → enforcement → authorization | Without SPIRE, shared secrets |
| FS-06 Kubernetes workload to external service | Ch 33 (ext. 59) | Workload → custody → cloud | Without Pod Identity, static keys |
| FS-07 Authorization engine decides | Ch 27 | Authorization → enforcement → detection | Without C-14, untested policy |
| FS-08 Leaver | Ch 19 (ext. 41, 40A) | Governance → access → detection (SSF) | Without C-30, sessions outlive the leaver |
| FS-09 Stolen refresh token | Ch 10 (ext. 53, 56) | Access → detection → response | Without rotation, replay is silent |
| FS-10 Agent acts for a user | Ch 28 (ext. 52, 52A, 54) | Agents → access (exchange) → enforcement (C-34) | Without C-34, prompt injection moves money |

*Table 57.6 — Flagship scenarios mapped to platform layers.*

### 57.5.2 Onboarding an API

Figure 57.2 is interactive in the HTML edition: the paved road and the side road.

<!-- html-figure: ch57-onboarding -->
<!-- static-only -->
*Figure 57.2 — Onboarding an API onto the identity platform: the paved road and the side road. Interactive in the HTML edition.*

| Step | Paved road | Side road |
|---|---|---|
| 1 | Register in catalogue | API key in a config file |
| 2 | Resource indicator, scopes, partner clients created | Exposed through a cloud load balancer, not C-18 |
| 3 | Policy package from template, tested | Found by an attack-surface scan |
| 4 | Gateway route, fail closed | Onboard or shut down within 30 days |
| 5 | Log stream and detections enabled | — |
| 6 | First call in staging: 401 → token → 200 | — |
<!-- /static-only -->

### 57.5.3 A settlement API for partners, across the whole platform: a complete walkthrough

The payments team builds `settlement-api`, which lets partner merchants' systems read settlement reports and lets Halden's finance administrators (after migration, Chapter 60) approve payout-account changes. The walkthrough follows it from registration to its first production decision.

1. **Registration (catalogue, LF-06/LF-07).** The team registers `settlement-api` in the service catalogue: owner, data classification (confidential, PCI DSS out of scope), consumers (partner systems, partner administrators, the support agent), and the risk of each operation (`read_settlement` low, `update_payout_account` high).
2. **Workload identity (C-22, C-23).** The deployment pipeline creates the Kubernetes service account `settlement-api` in namespace `payments`; SPIRE issues `spiffe://prod.enterprise-one.example/ns/payments/sa/settlement-api` (Chapter 59); a Pod Identity association grants an IAM role for its DynamoDB table (Chapter 58).
3. **Resource registration (C-07, C-03, C-06).** The pipeline registers the resource identifier `https://api.enterprise-one.example/settlement` at C-07 (partner systems, mTLS-bound tokens, AF-13), at C-06 (partner administrators through the portal's BFF, AF-06) and at C-17 for agent token exchange (AF-15). Scopes: `settlement:read`, `payout:update`.
4. **Policy (C-14 → C-15).** From the template, the team writes Cedar policies: partners read only their own merchants' settlements (AZ-10 tenant scope); `payout:update` requires role `partner-finance-admin`, AAL2 at Enterprise One within five minutes, and a four-eyes approval; agents may never call `update_payout_account` without a fresh human approval bound to the parameters (AZ-09). Tests run in CI against fixtures; the bundle is signed and published (Chapter 25).
5. **Enforcement (C-18, C-21, C-34).** C-18 gets a route with audience, scope and rate-limit rules, failing closed; the mesh policy admits only the gateway and the support agent's tool gateway as callers; C-34 lists the tool with its risk class.
6. **Governance (C-11).** Entitlements `settlement-reader` and `payout-approver` are created in C-11 with owners; partner administrators' role assignments come from the partner's delegated administration (Chapter 48), certified quarterly.
7. **Telemetry (C-38, C-29).** The service emits decision logs (subject, action, resource, decision, policy revision) in OCSF; Chapter 53's ITDR-07 rule covers its high-risk denials; Chapter 55's evidence query for privileged actions includes `payout:update`.
8. **First production call.** A partner's system calls `GET /settlement/2026-11` with an mTLS-bound token from C-07. C-18 validates the token and the certificate binding (AZ-01); the service validates the transaction token from C-17 and asks C-15 (AZ-02 via AuthZEN): partner `merchant-77` owns these settlements → permit. Decision and request are logged with one correlation identifier.
9. **Final state.** One API, consuming nine platform capabilities through standard artefacts, with no identity code of its own beyond calling the PDP, onboarded in two days.

**Failure branch — the side road.** A different team ships a reporting endpoint for the same data behind a cloud load balancer, authenticated by a shared API key in the partner's configuration. It has no audience, no policy, no decision logs and no owner in C-11. Chapter 53's detections cannot see it; Chapter 55's evidence does not include it. Enterprise One's external attack-surface scan finds the host three weeks later; the platform team's rule is "onboard or shut down within 30 days", and the endpoint is moved onto the paved road. The lesson is in the economics: the side road was chosen because the paved road then took two weeks, not two days.

## 57.6 Failure modes

### 57.6.1 Platform failure modes

| Failure | Symptom | Consequence | Mitigation |
|---|---|---|---|
| Paved road too slow | Teams embed libraries, keep API keys | Shadow identity | Self-service; measure time-to-onboard; templates |
| Platform as gatekeeper | Every change needs a ticket to the identity team | Bottleneck; workarounds | Policy and configuration as code with review by owners |
| Capability without owner | Nobody answers for the broker or the agent gateway | Drift; incidents unowned | Named owner per capability, objectives, on-call |
| Product coupling | Applications use vendor SDK features beyond standards | Exit impossible | Standards-only integration; conformance tests |
| Plane coupling | Shared admin accounts across workforce and CIAM | One breach becomes two | ADR-004; separate admin identities and keys |
| Telemetry gap | New capability not connected to C-38 | Undetectable abuse | "Not production-ready until logged" rule |

*Table 57.7 — How identity platforms fail.*

### 57.6.2 Common mistakes

- **Buying a suite and declaring the platform done.** The suite still needs ownership, integration and a paved road.
- **Building the commodity.** A home-grown workforce IdP for 10,000 people is a liability, not a differentiator.
- **Skipping governance because authentication works.** FS-08 fails without C-11, however good the IdP.
- **One platform team for everything.** Capabilities need different skills: cryptographic custody is not policy engineering.

## 57.7 Trade-offs

### 57.7.1 Decisions

| Decision | Options | Enterprise One's choice | Cost accepted |
|---|---|---|---|
| Number of identity planes | One; two; three | Two IdPs (workforce, customer) plus a partner broker (ADR-004) | Two admin teams; duplicate capability in places |
| Broker placement | In front of everything; partners only | Partners only | Workforce apps depend on C-01 directly |
| Policy location | In applications; central PDP | Central PDP with distributed enforcement (AP-06) | Latency and availability engineering (Chapter 27) |
| Sourcing | Suite; best-of-breed; build | Mixed per Table 57.3 | Integration work owned by the platform team |
| Team model | Central team; federated; platform + embedded | Platform teams per layer with embedded identity engineers in large product areas | Coordination |

*Table 57.8 — Platform decisions.*

### 57.7.2 Comparison with alternatives

A single-vendor suite reduces integration work and concentrates risk: one vendor's outage or compromise touches every population. Best-of-breed with standard interfaces spreads risk and increases integration work; it is viable only with strong platform engineering. Enterprise One chooses the latter because its regulation and partner model would push a suite into customisation anyway, and because Part X showed the value of independent failure domains.

### 57.7.3 When not to use it

- **A full platform for a small organisation.** A 200-person firm should buy one SaaS IdP, use its built-in MFA and SCIM, and stop. Capability layers with separate owners are overhead without scale.
- **Building on open source without operational capacity.** Keycloak, SPIRE and OPA are excellent and are also software you operate at 03:00. Without an on-call team, buy managed equivalents.
- **Separate planes when one population dominates and the risks are equal.** A firm with only employees does not need a CIAM plane; one IdP with good administration is better.
- **A broker for a handful of partners — where partner identities may enter the workforce plane.** With five partners, federating them into the workforce IdP's B2B features costs less than a broker realm, and an organisation that accepts partner identities in its workforce plane can stop there. Enterprise One does not: AP-02 keeps partners out of the workforce plane (Chapter 17), so it runs the broker at any number of partners; the broker earns its cost at hundreds.
- **Platform mandates without a paved road.** Forbidding alternatives before the platform is faster than them produces shadow identity, not compliance.

## 57.8 Production reality

### 57.8.1 Teams and ownership

Enterprise One runs four platform teams: **Access** (C-01, C-03, C-06, C-07, C-17), **Authorization and enforcement** (C-14–C-16, C-18, C-19, C-34), **Workload identity and custody** (C-22–C-28), and **Identity governance and detection** (C-11–C-13, C-37, C-29, C-30, C-38), each with an owner, service-level objectives and an on-call rotation. Security engineering owns detection content; the platform teams own the telemetry.

### 57.8.2 Objectives

Examples (illustrative): customer authentication availability 99.95% monthly, with workforce sign-in at the SaaS provider's commitment (Section 60.4.1); customer token endpoint p99 latency under 300 ms at 250 requests per second; leaver revocation complete within 15 minutes (FS-08); new API onboarding under three working days; percentage of applications on the paved road; percentage of identity components reporting to C-38 in the last hour.

### 57.8.3 Roadmap

Halden's migration to C-01 (Chapter 60); hybrid post-quantum key agreement at the edge (Chapter 60A); agent gateway coverage for every internal tool (Chapter 52A); retirement of the remaining Kerberos-only applications behind C-19 (Chapter 44).

## 57.9 Security

| Category | Content |
|---|---|
| Assets | Every IdP's signing keys and admin planes; policy repository; provisioning connectors; telemetry |
| Threat actors | External attackers targeting the platform for leverage; malicious insiders in platform teams; compromised vendors |
| Entry points | Admin consoles and APIs; CI pipelines that deploy policy and configuration; vendor support channels; partner IdPs |
| Trust boundaries | TB-2W/TB-2C separation; TB-7 partners; TB-8 privileged plane; TB-9 custody |
| Attack scenarios | Platform admin compromise grants everything (Elevation of privilege); policy pipeline tampering (Tampering; AT-13); vendor support compromise (Spoofing; Okta 2023); plane coupling turns one breach into two |
| Preventive controls | PAM for all platform administration; signed policy bundles; separate admin identities per plane; vendor support access governed and logged |
| Detective controls | Configuration drift detection; admin-action alerts; Chapter 53 detections |
| Recovery | Configuration as code for rebuild; Chapter 56 playbooks per capability |

*Table 57.9 — Threat model of the identity platform.*

## 57.10 Practice

### 57.10.1 Practical implementation: exercises over the labs

This chapter has no dedicated lab; the platform is the labs combined. Run, in order: Lab 05 (customer AS), Lab 16 (gateway and PDP), Lab 21 (SPIRE model), Lab 46 (SCIM lifecycle), Lab 39 (SSF), Lab 44 and Lab 35 (telemetry and detection). For each, write down which artefact it consumes from the previous lab and which it emits to the next.

### 57.10.2 Exercises

1. Draw the settlement API walkthrough (Section 57.5.3) on CD-8 and label each edge with its artefact.
2. Write the selection scorecard for C-11 (IGA) using Table 57.4's style: ten criteria, each with a test and the chapter that motivates it.
3. Enterprise One considers moving C-03 from Keycloak to a commercial CIAM service. Write the exit plan: what is exported, what cannot be (password hashes in a given algorithm, passkey credentials bound to the RP ID), and what customers experience.
4. Define three objectives for the agent gateway C-34 and the measurements behind them.

### 57.10.3 Investigation: a test tenant outside the platform

Return to Microsoft's account of the Midnight Blizzard intrusion (Chapter 53, Section 53.10.3): the entry point was "a legacy, non-production test tenant account" without MFA, and a legacy test OAuth application that had elevated access to the corporate environment. Questions: (a) Which platform capabilities of Table 57.2 should have covered a test tenant, and which ownership rule (Section 57.8.1) would have assigned it? (b) Write the platform rule that governs non-production tenants and applications with access to production. (c) How would the paved road discourage a "legacy test" application from holding production permissions?

### 57.10.4 Architecture challenge

Enterprise One acquires a 3,000-person insurer with its own Okta tenant, a CIAM product for 500,000 policyholders and no PAM. Design the integration plan on CD-8: what connects on day one (telemetry, partner federation through C-06), what migrates in year one (workforce to C-01; Chapter 60), what stays separate (policyholders — or not?), and which ADRs you would write. State the residual risks of each phase.

### 57.10.5 Review questions

1. Why should consumers integrate with standards rather than products, and what does that buy at exit?
2. What crosses each layer boundary of CD-8?
3. Which capabilities does Enterprise One build, and what makes them different from the ones it buys?
4. Why does the broker serve partners only?
5. What is the paved road, and how do you know it is working?
6. Name three flagship scenarios and the layers each crosses.

## Key takeaways

- An identity platform is a set of capabilities with owners and standard interfaces, not a product.
- Make the secure path the fastest path; measure departures from it.
- Separate planes for populations with different attackers and regulators; share practices, not keys or administrators.
- Buy commodity identity, build where the business is different, never build custody.
- Every flagship scenario crosses several layers; a missing layer breaks it predictably.
- Record decisions as ADRs so they can be challenged.

## Further reading

- Appendix C — ADR-001 to ADR-004, ADR-010, ADR-019, ADR-020.
- Chapters 4 and 17 — Enterprise One and the federation broker.
- OpenID Foundation certification programme — conformance evidence for IdP selection.
- AuthZEN Authorization API (OpenID) — the decision interface that keeps authorization replaceable (Chapter 27).

## Official references

- OpenID Connect Core 1.0; OAuth 2.0 (RFC 6749) and RFC 9700; SCIM 2.0 (RFC 7643, RFC 7644); SSF, CAEP, RISC 1.0 (OpenID Final) — cited as in Chapters 13–19 and 40A.
- Microsoft Learn, "Microsoft Entra backup authentication system" — https://learn.microsoft.com/entra/architecture/backup-authentication-system (accessed 2026-11-24).
- Microsoft Threat Intelligence, Midnight Blizzard guidance (25 January 2024) — as in Chapter 53.
