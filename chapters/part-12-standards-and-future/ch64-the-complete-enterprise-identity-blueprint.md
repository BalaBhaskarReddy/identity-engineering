---
chapter: "64"
title: "The Complete Enterprise Identity Blueprint"
part: "XII"
status: COMPLETE
version: 1.0.3
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "Hands-on laboratory: the capstone project (Section 64.10.1) over all labs; no dedicated lab"
  - "Mechanics, protocol operation and message formats: owning chapters, referenced per row (synthesis chapter)"
enterprise_one_elements: [C-01, C-02, C-03, C-04, C-05, C-06, C-07, C-08, C-09, C-10, C-11, C-12, C-13, C-14, C-15, C-16, C-17, C-18, C-19, C-20, C-21, C-22, C-23, C-24, C-25, C-26, C-27, C-28, C-29, C-30, C-31, C-32, C-33, C-34, C-35, C-36, C-37, C-38, TB-0, TB-1, TB-2W, TB-2C, TB-3, TB-4, TB-5, TB-6, TB-7, TB-8, TB-9, TB-10, AF-01, AF-04, AF-05, AF-06, AF-09, AF-10, AF-12, AF-13, AF-15, AF-17, AF-18, AZ-01, AZ-02, AZ-06, AZ-07, AZ-09, AZ-12, AZ-13, LF-01, LF-03, LF-06, LF-09, LF-10, AP-01, AP-02, AP-03, AP-04, AP-05, AP-06, AP-07, AP-08, AP-09, AP-10, AP-11, R-01, R-02, R-03, R-04, R-05, R-06, R-07, R-08, R-09, R-10, R-11, R-12, R-13, FS-01, FS-02, FS-03, FS-04, FS-05, FS-06, FS-07, FS-08, FS-09, FS-10]
labs: []
code: []
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 64 — The Complete Enterprise Identity Blueprint

## Chapter overview

This chapter brings the book together. Enterprise One — a regulated payments and lending organisation with ten thousand employees, two million customers, five hundred partners, two hundred microservices on Kubernetes across several AWS accounts, an Active Directory forest on premises, privileged administrators, CI/CD automation and its first AI agents — has appeared in every chapter. Here its identity architecture is assembled into one blueprint: the nine canonical views as one system; every population and identity type with its plane, credential, lifecycle and authorization; the deployment model; the technology decisions and the ADR register; the security boundaries and trust relationships; the data flows; the consolidated threat model that Appendix A, §11 deferred to this chapter; the operational model; and a phased implementation roadmap.

Then the blueprint is tested the way the book has tested everything: every flagship scenario FS-01 to FS-10 is traced end to end through the final architecture, one new walkthrough crosses nearly every component at once, and the chapter ends with a capstone project and a final architecture challenge. It is synthesis. It refers to the chapters that own each mechanism rather than re-teaching them.

## Learning objectives

After studying this chapter you will be able to:

1. Explain how the nine canonical diagrams describe one architecture from nine viewpoints, and when to use each.
2. Trace any flagship scenario through the complete architecture, naming the component, artefact and check at each hop.
3. Present a complete enterprise identity architecture: populations, deployment model, technology decisions, boundaries, flows, threat model, operational model and roadmap.
4. Identify the cross-cutting failure modes that appear only when capabilities are combined.
5. Produce a phased roadmap with exit criteria tied to risks and indicators.
6. Design a complete identity architecture for a different organisation, using the book's method.

## 64.1 Why

### 64.1.1 The problem: correct parts, incoherent whole

An enterprise can implement every chapter of this book correctly and still have an incoherent identity architecture. Passkeys can be phishing-resistant while recovery is a phone call. Tokens can be sender-constrained while a leaver's agent keeps acting. Workloads can hold short-lived SVIDs while a CI pipeline holds a static cloud key. The mechanisms are local; the failures are at the joins. A blueprint is the artefact that shows the joins: which artefact crosses which boundary, who checks it, who owns it, and what happens when it fails.

### 64.1.2 What came before, and its limits

**Vendor reference architectures** show one product family in its best light and stop at the product's edge. **Slideware architectures** draw boxes and arrows with no artefacts on the arrows and no failure modes. **Project designs** describe one change in detail and the rest of the estate not at all, so each project re-discovers the joins. The book's alternative has been built up chapter by chapter: one recurring organisation, stable identifiers for components, boundaries and flows (`C-`, `TB-`, `AF-`, `AZ-`, `LF-`), nine canonical diagrams that every chapter highlights rather than redraws, and ten flagship scenarios walked end to end. This chapter is where that investment pays out.

### 64.1.3 Problems being solved

- One coherent architecture, presented in a form a successor, an auditor or a supervisor can follow.
- Evidence that the architecture works: every flagship scenario traced through the final design.
- A threat model of the whole, not of the parts.
- A roadmap from the current state to the target, with exit criteria.

## 64.2 Foundations

### 64.2.1 Where this sits

<!-- html-figure: ch64-where -->
<!-- static-only -->
![Figure 64.0 — The complete Enterprise One identity blueprint on the platform view: every capability highlighted (CD-8)](../../diagrams/canonical/CD-8.svg)

Highlighted in the interactive edition: Workforce; Customers; Partners; Workloads; Agents; API gateway (C-18); Access proxy (C-19); Service mesh (C-21); MCP gateway (C-34); Applications; Workforce IdP (C-01); Customer IdP / AS (C-03); Federation broker (C-06); M2M auth server (C-07); Token exchange (C-17); Policy admin (C-14); Policy decision (C-15); ReBAC store (C-16); AWS IAM (C-10); Risk engine (C-05); HR system (C-12); IGA / CIEM (C-11); SCIM services (C-37); PAM (C-13); Directory (AD) (C-02); SPIRE (C-22); EKS Pod Identity (C-23); Roles Anywhere (C-24); CI/CD OIDC (C-33); Device management (C-31); HSM / KMS (C-26); Private PKI (C-25); cert-manager (C-28); Secrets mgmt (C-27); Identity Center (C-09); Logging pipeline (C-38); SIEM / ITDR (C-29); Shared Signals (C-30); Agent runtime (C-35); VC issuer / verifier (C-36).
<!-- /static-only -->

*Figure 64.0 — The complete Enterprise One identity blueprint on the platform view: every capability highlighted (CD-8).*

The platform view CD-8 is the right frame for the blueprint because it shows every capability as something owned and operated, and every population as a consumer. Every component is highlighted: this chapter is about all of them. The five populations — workforce, customers, partners, workloads and agents — consume **enforcement** (C-18, C-19, C-21, C-34; Chapters 36, 38, 45, 52A), which relies on **access** (C-01, C-03, C-06, C-07, C-17; Parts II–III and Chapter 34) and **authorization** (C-14, C-15, C-16; Part IV); **governance** (C-12, C-11, C-37, C-13, C-02; Chapters 19, 41–44) keeps identities true; **workload identity** (C-22, C-23, C-24, C-33, with C-10 and C-09 on the AWS side; Part V and Chapter 58) issues machine credentials; **custody** (C-26, C-25, C-28, C-27; Chapters 31 and 35) protects keys; **detection** (C-38, C-29, C-30; Part X and Chapter 40A) watches everything; and the agent runtime C-35, device management C-31 and the credential verifier C-36 complete the estate (Chapters 52, 31A and 50). Between them cross only a few kinds of artefact: assertions and tokens, decision requests and responses, SCIM messages, certificates and SVIDs, Security Event Tokens, and log records. Section 64.4.1 shows the same architecture through the other eight canonical views.

### 64.2.2 Before you read

This chapter assumes the whole book. If you read only five chapters first, read Chapter 4 (Enterprise One), Chapter 57 (the platform), Chapter 27 (authorization architecture), Chapter 30 (service-to-service identity) and Chapter 56 (incident response).

### 64.2.3 Key terms

| Term | Meaning in this chapter |
|---|---|
| Blueprint | The complete, current description of an identity architecture: views, populations, deployment, decisions, boundaries, flows, threats, operations and roadmap. |
| View | One canonical diagram (CD-1 … CD-9): the same architecture from one concern. |
| Join | A place where two capabilities meet and an artefact crosses; where most cross-cutting failures occur. |
| Flagship scenario | One of the ten end-to-end scenarios FS-01 … FS-10 owned by earlier chapters. |
| Residual risk | Risk remaining after the blueprint's controls, accepted by a named owner (Chapter 62). |
| Exit criterion | The measurable condition that ends a roadmap phase. |

*Table 64.1 — Blueprint terms.*

## 64.3 Mental models

### 64.3.1 One architecture, nine views

The nine canonical diagrams are not nine architectures. They are one architecture seen for nine concerns: the ecosystem, the human lifecycle, authentication, federation, authorization, machine identity, Zero Trust, the platform and the attack surface. A component appears in several views with the same identifier.

**Rule:** use the view that answers the question, and never draw a tenth architecture.
### 64.3.2 Flows, not boxes, prove an architecture

A diagram of components proves nothing about whether a leaver loses access in fifteen minutes. A walked flow does: each hop names the artefact, the check and the owner, and a failure branch shows what happens when one hop fails.

**Rule:** accept an architecture only when its flagship flows have been walked through it, failures included.
### 64.3.3 Boundaries are where trust is checked

Trust boundaries (TB-0 … TB-10) are not lines on a diagram; they are the places where an artefact must be verified before it is believed. A boundary without a check is a boundary only in the drawing.

**Rule:** for every boundary, name what crosses it and who verifies it.
### 64.3.4 Every decision has an owner and a record

An architecture is the sum of its decisions. Those recorded in ADRs can be challenged and changed deliberately; those not recorded are changed by accident (Chapter 62).

**Rule:** if a successor cannot find why it is this way, it is not yet part of the blueprint.
### 64.3.5 The blueprint is a product, not a document

Like the platform it describes (Chapter 57), the blueprint has an owner, versions and consumers, and is wrong the day after it stops being maintained.

**Rule:** version the blueprint with the architecture, and change both together.
## 64.4 Mechanics: the blueprint

### 64.4.1 The nine views assembled

Each canonical diagram answers one question about the same architecture. They are shown here together for the first time; hover, tap or tab to any component in the HTML edition to see its role and connections.

**CD-1 — the ecosystem.** Which components exist, which populations they serve and where the trust boundaries lie. Use it to orient anyone new to the architecture and to place any change (Chapters 1, 4).

<!-- html-figure: canon-cd1 -->
<!-- static-only -->
![CD-1 — Enterprise identity ecosystem](../../diagrams/canonical/CD-1.svg)
<!-- /static-only -->

*Canonical diagram CD-1 — Enterprise identity ecosystem.*

**CD-2 — the human lifecycle.** How a workforce identity is created, changed and removed, from the HR record through IGA, directories, the IdP and provisioning to revocation and audit. Use it for any joiner, mover or leaver question (FS-01, FS-08; Chapters 19, 41, 42).

<!-- html-figure: canon-cd2 -->
<!-- static-only -->
![CD-2 — Human identity lifecycle](../../diagrams/canonical/CD-2.svg)
<!-- /static-only -->

*Canonical diagram CD-2 — Human identity lifecycle.*

**CD-3 — authentication.** From a person and an authenticator, through client and verifier, to a session and tokens. Use it for sign-in, step-up, sessions and token theft (FS-02, FS-04, FS-09; Part II).

<!-- html-figure: canon-cd3 -->
<!-- static-only -->
![CD-3 — Authentication architecture](../../diagrams/canonical/CD-3.svg)
<!-- /static-only -->

*Canonical diagram CD-3 — Authentication architecture.*

**CD-4 — federation.** Who trusts whose assertions — workforce, partner and customer federation and wallet credentials — and the keys, metadata and trust lists that trust rests on (FS-03; Part III, Chapters 48–50).

<!-- html-figure: canon-cd4 -->
<!-- static-only -->
![CD-4 — Federation trust architecture](../../diagrams/canonical/CD-4.svg)
<!-- /static-only -->

*Canonical diagram CD-4 — Federation trust architecture.*

**CD-5 — authorization.** Central policy, distributed enforcement: token services, PEPs, the PDP, PIPs, policy administration and decision logs (FS-04, FS-07, FS-10; Part IV, Chapters 45, 52A).

<!-- html-figure: canon-cd5 -->
<!-- static-only -->
![CD-5 — Authorization decision and enforcement architecture](../../diagrams/canonical/CD-5.svg)
<!-- /static-only -->

*Canonical diagram CD-5 — Authorization decision and enforcement architecture.*

**CD-6 — machine identity.** How devices, workloads, pipelines, on-premises servers and partner systems obtain credentials without long-lived secrets, including other clouds (FS-05, FS-06; Part V, Chapters 58–59).

<!-- html-figure: canon-cd6 -->
<!-- static-only -->
![CD-6 — Machine identity architecture](../../diagrams/canonical/CD-6.svg)
<!-- /static-only -->

*Canonical diagram CD-6 — Machine identity architecture.*

**CD-7 — Zero Trust.** NIST SP 800-207's logical components mapped to Enterprise One, with the perimeter controls that remain (FS-08's continuous side; Part VI).

<!-- html-figure: canon-cd7 -->
<!-- static-only -->
![CD-7 — Zero Trust reference architecture](../../diagrams/canonical/CD-7.svg)
<!-- /static-only -->

*Canonical diagram CD-7 — Zero Trust reference architecture.*

**CD-8 — the platform.** The capabilities as owned products (Figure 64.0; Chapter 57).

<!-- html-figure: canon-cd8 -->
<!-- static-only -->
![CD-8 — Enterprise identity platform](../../diagrams/canonical/CD-8.svg)
<!-- /static-only -->

*Canonical diagram CD-8 — Enterprise identity platform.*

**CD-9 — the attack surface.** Fourteen identity attack entry points and the components they target (Section 64.4.8; Part X).

<!-- html-figure: canon-cd9 -->
<!-- static-only -->
![CD-9 — Identity attack surface](../../diagrams/canonical/CD-9.svg)
<!-- /static-only -->

*Canonical diagram CD-9 — Identity attack surface.*

### 64.4.2 Populations and identities

Enterprise One's architecture covers thirteen kinds of identity and seven cross-cutting capabilities. Table 64.2 gives each identity kind its plane, credential, lifecycle and authorization; Table 64.3 gives each capability its components and owning chapters.

| Identity | Plane and issuer | Credential (assurance) | Lifecycle | Authorization | Chapters |
|---|---|---|---|---|---|
| Workforce (10,000 employees; contractors as sponsored workforce identities) | Workforce, C-01 (Entra ID) with C-02 for legacy | Device-bound passkeys on managed devices (AAL2) | HR-driven JML: C-12 → C-11 → C-01/C-02 → C-37 (LF-01…LF-03) | RBAC from governed groups (AZ-04); ABAC for classified data (AZ-05) | 8, 16, 19, 41, 44 |
| External customers (2,000,000) | Customer, C-03 (Keycloak, active-active, ADR-019) | Synced passkeys preferred; password + OTP fallback; step-up for payments (AAL1/AAL2) | Self-registration with proofing; recovery by re-proofing (LF-04, LF-05) | AZ-02 at C-15; sharing via C-16 (AZ-03); payments AZ-11 | 6–8, 11, 13–16 |
| Business partners (users of 500 organisations) | Partner IdPs via the broker C-06 (TB-7) | Partner credentials, federation assurance level 2 (FAL2) target | Partner onboarding and offboarding (LF-08); SCIM where offered | Tenant-scoped delegated administration (AZ-10) | 17, 48 |
| Administrators (~300) | Workforce C-01 + PAM C-13 (TB-8) | Hardware security keys (AAL3) | Eligibility governed in C-11; JIT elevation | Approval workflow and JIT policy (AZ-08) | 43, 44 |
| Privileged accounts (directory, cloud, cluster, database) | C-02, C-10/C-09, clusters, vaulted in C-13 | Vaulted or ephemeral credentials, never standing | Rotated on check-in; break-glass sealed (Chapter 60) | AZ-08; session recording | 43, 60 |
| Application identities (OAuth/SAML clients) | C-01, C-03, C-07 | Private Key JWT or mTLS client authentication; SAML metadata keys | App registry (LF-07) | Client-level scopes and audiences (AZ-01) | 13, 14, 29 |
| Machine identities (on-premises servers, devices) | Private PKI C-25; UEM C-31 | Machine and TPM-backed device certificates | Device enrollment and retirement (LF-11) | Network access control (NAC) (AF-08); Roles Anywhere (AF-11) | 31, 31A, 33 |
| Cloud workloads | AWS IAM/STS C-10 | STS session credentials via Pod Identity, IRSA, Roles Anywhere; federated tokens to other clouds (ADR-010) | Infrastructure as code from the catalogue (LF-06) | IAM policies, service control policies (SCPs), resource control policies (RCPs), session tags (AZ-07) | 33, 58 |
| Kubernetes workloads | SPIRE C-22 (one production trust domain, ADR-003); C-23 | X.509-SVIDs and JWT-SVIDs, short-lived | Service catalogue → registration entry (LF-06) | Mesh policy by SPIFFE ID (AZ-06) | 32, 59 |
| APIs (100 external) | Resource servers registered at C-03/C-07 | Resource identifiers; protected resource metadata | API catalogue; paved-road onboarding | AZ-01 at C-18; AZ-02 at C-15 | 45, 57 |
| Microservices (200) | SPIRE C-22 | SVIDs plus Txn-Tokens from C-17 for request context | LF-06 | AZ-06 at C-21; AZ-02 for business rules | 30 |
| Service mesh | Istio C-21 with SPIRE as CA | Proxies' SVIDs | Mesh configuration from the catalogue | AuthorizationPolicy per service (AZ-06); fail closed | 36 |
| AI agents (enterprise, customer-facing, partner-operated) | Agent runtime C-35 with SVIDs; delegation via C-17; partner agents via C-07 | Own SPIFFE Verifiable Identity Document (SVID) plus delegated, audience-bound tokens (AP-11) | Agent registry with owner and retirement date (LF-10) | AZ-09 at C-34; high-risk actions need human approval | 28, 52, 52A |

*Table 64.2 — Every identity kind in the blueprint.*

| Capability | Components | Owning chapters |
|---|---|---|
| Identity federation | C-01 (single workforce OP), C-06 (partners only, ADR-004), C-09 and cloud federation (ADR-010), C-36 for wallets | 12, 16, 17, 20, 48, 50, 58 |
| Authentication | C-01, C-03, C-08, C-05, sessions and tokens | 5–11, 14 |
| Authorization | C-14, C-15 (AuthZEN), C-16, PEPs C-18/C-19/C-21/C-34, C-17 | 21–28, 45 |
| Zero Trust | CD-7 mapping: PEPs, C-15 as policy engine, C-05 and C-30 as signal sources, device posture from C-31 | 37–40A |
| Identity governance | C-12, C-11, C-37, C-13, and the governance model of Chapter 62 | 41–44, 62 |
| Security monitoring | C-38 (Open Cybersecurity Schema Framework (OCSF) over OpenTelemetry), C-29, C-30 | 53, 55 |
| Incident response | Playbooks per credential and component; recovery order | 56, 60 |

*Table 64.3 — Cross-cutting capabilities and their components.*

### 64.4.3 Deployment model

| Layer | Deployment | Record |
|---|---|---|
| AWS organisation | Management, security (tooling, log archive), identity, infrastructure, workloads and sandbox organisational units; SCPs and RCPs at the root | Appendix A, §10.1; Chapter 58 |
| Regions | Region A primary and Region B; C-03 active-active with Region-local published signing keys and asynchronous session replication | ADR-019; Chapter 60 |
| Clusters | `platform`, `prod-a`, `prod-b` in trust domain `prod.enterprise-one.example` with nested SPIRE servers; `nonprod` in its own trust domain, never trusted by production | ADR-003; Chapters 32, 59 |
| SaaS | Workforce IdP C-01 (Entra ID); IGA C-11, PAM C-13 and SIEM C-29 bought against product-neutral criteria; detections as code | ADR-004; Table 57.3 |
| On premises | AD forest with tiered administration; HSM pair holding the offline root CA; legacy applications behind C-19 | Appendix A, §10.3; Chapters 31, 44 |
| Other clouds | Federated workload access to Azure and Google Cloud without stored keys | ADR-010; Chapter 58 |

*Table 64.4 — Deployment model.*

### 64.4.4 Technology decisions and the ADR register

Every significant choice in the blueprint has either an ADR or a decision table in the chapter that owns it. Table 64.5 is the register as of December 2026, with the place where each decision currently lives.

| ADR | Decision | Status | Where the decision lives now |
|---|---|---|---|
| ADR-001 | Keycloak as reference IdP for labs and CIAM | **Accepted** (Chapters 4, 57); C-03 built on Keycloak per Table 57.3 | Appendix C; Table 57.3 |
| ADR-002 | OIDC default; SAML retained by exception | **Accepted** (Chapters 16, 17) | Appendix C |
| ADR-003 | SPIFFE/SPIRE for service identity; cloud-native federation for AWS | **Accepted** (Chapter 32) | Appendix C |
| ADR-004 | Separate workforce and customer planes; one workforce OP; broker for partners only | **Accepted** (Chapter 57) | Appendix C |
| ADR-005 | JWT or opaque per API class | **Accepted** (Chapter 45) | Appendix C; Table 45.5 |
| ADR-006 | DPoP for public clients, mTLS-bound tokens for partner M2M | **Accepted** (Chapters 14, 34); principle AP-05 | Appendix C; Tables 14.5, 34.6 |
| ADR-007 | When to use mTLS | **Accepted** (Chapter 31) | Appendix C; Table 31.5 |
| ADR-008 | Central vs distributed authorization; PDP topology | **Accepted** (Chapter 27); principle AP-06 | Appendix C; Table 27.4 |
| ADR-009 | Policy engine per decision class | **Accepted** (Chapter 26) | Appendix C; Table 26.4 |
| ADR-010 | Cloud identity across accounts and clouds | **Accepted** (Chapter 58) | Appendix C |
| ADR-011 | Broker architecture for 500 partners; OpenID Federation evaluation | **Accepted** in part (Chapters 17, 20): broker and national-federation membership; OpenID Federation for bilaterally onboarded partners still Proposed | Appendix C; Tables 17.5, 20.4 |
| ADR-012 | Sidecar vs ambient mesh | **Accepted** (Chapter 36) | Appendix C; Table 36.3 |
| ADR-013 | Secrets management | **Accepted** (Chapter 35); decision D5 | Appendix C; Table 35.4 |
| ADR-014 | Passkeys: synced for customers, device-bound for workforce | **Accepted** (Chapter 8); Appendix A, §5 | Appendix C; Section 8.8.1 |
| ADR-015 | How agents obtain delegated permissions | **Accepted** (Chapter 52) | Appendix C; Table 52.4 |
| ADR-016 | Model Context Protocol (MCP) gateway as the agent tool PEP | **Accepted** (Chapter 52A) | Appendix C; Table 52A.3 |
| ADR-017 | Continuous access evaluation via Shared Signals Framework (SSF)/Continuous Access Evaluation Profile (CAEP) | **Accepted** (Chapter 40A) | Appendix C; Table 40A.4 |
| ADR-018 | Privileged access: JIT, AAL3, break-glass | **Accepted** (Chapter 43) | Appendix C; Table 43.4 |
| ADR-019 | CIAM multi-Region: active-active, per-Region keys | **Accepted** (Chapter 60) | Appendix C |
| ADR-020 | Post-quantum sequencing: transport, trust anchors, token signing | **Accepted** (Chapter 60A) | Appendix C |
| ADR-021 | BFF as default for SPAs | **Accepted** (Chapter 46) | Appendix C; Table 46.5 |
| ADR-022 | Signing-key custody and rotation | **Accepted** (Chapters 35, 56, 60): custody tiers, placement, rotation; the Keycloak issuers' keys stay in Keycloak's key providers as a recorded exception (Table 4A.6) | Appendix C; Tables 4A.6, 60.5 |

*Table 64.5 — The ADR register: twenty-one accepted, one accepted in part.*

Five of the accepted ADRs form the spine of the blueprint. ADR-004 fixes the planes: populations with different attackers and regulators do not share an identity provider, administrators or signing keys. ADR-003 fixes machine identity: one production trust domain, SVIDs for services, cloud-native federation for AWS. ADR-010 extends that federation across accounts and to other clouds with no stored keys. ADR-019 makes the customer identity provider survive a Region loss by publishing a signing key in each Region before it is needed. ADR-020 orders the post-quantum migration so that recorded traffic is protected first and short-lived signatures last. Read together, they answer the four questions on which everything else depends: who issues identity to whom, how machines prove who they are, how identity survives failure, and how its cryptography ages. The other seventeen document the decisions built on that spine; fifteen of them were backfilled in November 2026 from decision tables in design documents. One leaves a part open — OpenID Federation for the bilaterally onboarded partners (ADR-011) — and that part, with the backfilled ADRs' missing reopening conditions, is the blueprint's remaining decision debt (Chapter 62).

### 64.4.5 Security boundaries and trust relationships

| Boundary | What crosses it | Who verifies, and how | Chapters |
|---|---|---|---|
| TB-0 Internet ↔ edge | Browser and app traffic, API calls, federation redirects | C-18 and C-19: TLS 1.3, token validation (audience, binding), rate limits; web application firewall (WAF) and distributed denial-of-service (DDoS) protection remain (Zero Trust does not remove the perimeter) | 37, 45 |
| TB-1 Edge ↔ identity endpoints | Authorization and token requests, WebAuthn ceremonies | C-03/C-01: PAR, PKCE, exact redirect URIs, client authentication, bot defence | 13, 14 |
| TB-2W / TB-2C Workforce ↔ customer planes | Nothing directly | Separate tenants, administrators, keys and logs (ADR-004) | 4, 57 |
| TB-3 Identity ↔ runtime planes | Tokens and assertions | Every RS and PEP: signature, issuer, audience, expiry, sender constraint | 12A, 14, 45 |
| TB-4 Runtime trust domains | Service-to-service calls | Mesh proxies: mTLS with SVIDs; AuthorizationPolicy; Txn-Token verification | 30, 32, 36 |
| TB-5 AWS accounts | Role assumption, federation into accounts | AWS IAM: trust-policy conditions, SCPs, RCPs, permission boundaries | 33, 58 |
| TB-6 On premises ↔ cloud | Directory sync, Kerberos-backed apps, on-prem workloads to AWS | Hardened sync; C-19 in front of Kerberos apps; Roles Anywhere with private-CA trust anchor | 18, 33, 44 |
| TB-7 Partners ↔ Enterprise One | Federated assertions, partner M2M, partner agent calls | C-06 (metadata, signature, mapping allowlist, assurance caps); C-07 (Private Key JWT or mTLS; bound tokens) | 17, 20, 34, 48 |
| TB-8 Privileged plane | Administrative sessions | C-13: AAL3, JIT, recording, privileged access workstations | 43 |
| TB-9 Key custody | Signing and issuance requests | C-26/C-25: HSM/KMS, dual control for roots, separated key administrators, usage logging | 31, 35 |
| TB-10 Agent sandbox ↔ tools | Tool invocations, delegated tokens | C-34: audience, capability scope, AZ-09 decision, human approval for high-risk actions | 52, 52A |

*Table 64.6 — Boundaries, what crosses them and who checks.*

The trust relationships that matter most are few and deliberate: relying parties trust C-01, C-03 and C-07 signing keys published through JSON Web Key Sets (JWKS) with a one-hour cache and refetch on unknown `kid` (Chapter 56); C-06 trusts each partner IdP's metadata individually; every service in the production trust domain trusts the SPIRE bundle; AWS trusts C-23 through EKS Pod Identity and C-33's OIDC tokens through IAM identity providers; other clouds trust Enterprise One workloads through federated credentials (ADR-010). None of these is implicit; each has an owner in Chapter 62's responsible, accountable, consulted, informed (RACI).

### 64.4.6 Data flows

The book catalogued eighteen authentication flows (AF-01 … AF-18), thirteen authorization flows (AZ-01 … AZ-13) and eleven lifecycle flows (LF-01 … LF-11) in Appendix A §§7–9. Table 64.7 places them on the canonical views; the flagship scenarios of Section 64.5.1 walk the most important of them.

| Flows | Canonical view | What they carry |
|---|---|---|
| AF-01, AF-02, AF-04, AF-05 | CD-3 | Authenticator ceremonies → sessions → ID and access tokens; step-up challenges |
| AF-03, AF-06, AF-18; AF-02 to SaaS | CD-4 | Kerberos tickets via C-19; SAML/OIDC assertions through C-06; wallet presentations to C-36 |
| AF-07 | CD-8 (TB-8) | Hardware-key AAL3 sign-in → JIT elevation |
| AF-08 … AF-14 | CD-6 | Device certificates; SVIDs; STS credentials; client-credentials tokens; CI OIDC tokens |
| AF-15 … AF-17 | CD-5 | Exchanged delegated tokens (subject and actor); MCP access tokens |
| AZ-01 … AZ-11, AZ-13 | CD-5 (AZ-07 on CD-6) | AuthZEN requests and decisions; mesh policy; IAM evaluation; approval workflows |
| AZ-12 | CD-7 | CAEP and Risk Incident Sharing and Coordination (RISC) events → session re-evaluation |
| LF-01 … LF-05 | CD-2 | HR events → IGA decisions → SCIM operations; proofing and recovery |
| LF-06, LF-07, LF-09, LF-10, LF-11 | CD-6, CD-8 | Catalogue entries → registration entries, clients, keys, agents, devices |
| LF-08 | CD-4 | Partner trust establishment and termination |

*Table 64.7 — The flow catalogue on the canonical views.*

### 64.4.7 Operational model

The operational model combines Chapter 57's teams, Chapter 60's operations and Chapter 62's governance. Four platform teams — Access; Authorization and enforcement; Workload identity and custody; Identity governance and detection — each own capabilities, objectives and an on-call rotation. Objectives (illustrative, as in Section 57.8.2) include customer authentication availability of 99.95% monthly (workforce sign-in at the SaaS provider's commitment), customer token endpoint p99 under 300 ms at 250 requests per second, and leaver revocation within 15 minutes. Signing keys rotate on schedule with publish-before-sign and retire-after-expiry (LF-09; Section 60.4.6); break-glass accounts are sealed, tested and independent of the systems they recover (Section 60.4.10); disaster recovery is exercised per ADR-019. Security operations own detection content and identity incident response with Chapter 56's playbooks. The identity steering group, the architecture review board (ARB), the policy council and the access governance forum run the cadences of Section 62.8.1. Operations maturity stands at level 3 overall and level 4 for C-03 (Table 60.3).

### 64.4.8 The consolidated threat model

Appendix A, §11 recorded twelve baseline risks and deferred the complete threat model to this chapter. Table 64.8 consolidates it: each risk with the CD-9 attack entry points it covers, the blueprint's preventive controls, detection and recovery, and the residual risk as Enterprise One rates it in November 2026 (ratings are the organisation's judgement, illustrative for the reader). One risk is added by Part XII: R-13, governance decay.

| Risk | CD-9 entry points | Preventive controls (owning chapters) | Detection (Chapter 53) and recovery (Chapter 56) | Residual |
|---|---|---|---|---|
| R-01 AiTM phishing of workforce credentials and sessions | AT-01, AT-02 | Device-bound passkeys (AP-03); token and session binding (Ch 8, 10, 14) | Impossible-travel and token-replay rules; session revocation (AZ-12) | Low; medium for Halden users until migration |
| R-02 Customer account takeover via stuffing or recovery | AT-03, AT-04 | Passkeys; breached-password screening; recovery by re-proofing; injection-tested proofing (Ch 6, 8, 11, 63) | Recovery-abuse and new-payee correlation; recovery reversal | Medium (recovery and proofing under synthetic media) |
| R-03 Token theft and replay against APIs | AT-08 | DPoP and mTLS binding (AP-05); short lifetimes; audience (Ch 14, 45) | Unbound-token and proof-failure rules; family revocation (FS-09) | Low |
| R-04 IdP signing-key compromise | AT-07 | HSM/KMS custody (AP-09); rotation; per-Region keys (Ch 35, 60) | Key-usage anomalies; emergency rotation without overlap and key-revoked event (Ch 56) | Low likelihood, severe impact |
| R-05 Federation trust abuse (Golden SAML, rogue partner IdP) | AT-07, AT-10 | Broker validation, mapping allowlists, assurance caps (Ch 12, 17, 48) | Assertion anomalies; partner trust suspension | Medium (500 partners) |
| R-06 Leaked workload or CI secrets | AT-11 | Workload identity federation; no static keys (AP-04; Ch 29, 33, 35) | Secret scanning; credential-use anomalies; rotation | Medium until static secrets reach zero |
| R-07 Lateral movement between services | AT-12 | mTLS with SVIDs; mesh authorization; Txn-Tokens (Ch 30, 36) | Unexpected-caller denials; workload quarantine | Low |
| R-08 Privileged access misuse or compromise | AT-05, AT-06 | PAM JIT, AAL3, recording, tiering (Ch 43, 44) | Privileged-action rules; DCSync and Kerberoasting detections; break-glass | Medium until standing privilege reaches zero |
| R-09 Broken object-level authorization | — (application flaw) | Central PDP with resource context; BOLA tests (Ch 27, 45) | High-risk denial patterns (ITDR-07) | Low for paved-road APIs; medium for side roads |
| R-10 Agent privilege escalation or confused deputy | AT-14 | Token exchange with actor; capability scopes; C-34; human approval (AP-11; Ch 28, 52, 52A) | Agent misuse rules; delegation withdrawal | Medium (new capability) |
| R-11 Incomplete deprovisioning | AT-11 (orphans) | HR-driven JML; CAEP; non-human identity (NHI) and agent owners (Ch 19, 40A, 41, 62) | Orphan key risk indicator (KRI); reconciliation | Low for workforce; medium for NHIs |
| R-12 Certificate expiry outages | — (availability) | Automation, ARI, monitoring (Ch 31, 35, 60) | Expiry monitoring | Low |
| R-13 Governance decay: decisions, ownership and exceptions unrecorded | AT-13 (policy tampering exploits unreviewed change) | ARB triggers, ADRs, debt register, KPIs with counter-metrics (Ch 62) | Changes without ADR; decision-debt KRI | Medium (fifteen ADRs backfilled without reopening conditions; open part of ADR-011) |

*Table 64.8 — The consolidated threat model of Enterprise One's identity architecture.*

The table's lesson is in its residual column. The highest residual risks are not where the cryptography is weakest; they are where people, partners and new capabilities meet the architecture — recovery, partner federation, agents, standing privilege and governance. That is consistent with every incident the book has examined, from Scattered Spider's help-desk resets to Storm-0558's old signing key.

## 64.5 End-to-end flows

### 64.5.1 The ten flagship scenarios through the final architecture

Figure 64.1 traces each flagship scenario across the blueprint's capability layers. Choose a scenario and step through it: each step names the component that acts and, in the message line, the artefact that crosses. The owner chapter's walkthrough has the full detail and the failure branches; Table 64.9 gives the same traces in text.

<!-- html-figure: ch64-explorer -->
<!-- static-only -->
*Figure 64.1 — The blueprint explorer: the ten flagship scenarios traced across the capability layers of the final architecture. Interactive in the HTML edition.*
<!-- /static-only -->

| Scenario (owner walkthrough) | Trace through the final architecture: component → artefact → check | Failure branch walked in the owner chapter |
|---|---|---|
| FS-01 Joiner (19.5.3; ext. 41.5.1) | C-12 hire event → C-11 identity and birthright decision → C-01 and C-02 accounts (sign-in blocked) → C-01 SCIM `POST /Users` to SaaS (C-37 for internal applications) → in-person proofing at identity assurance level 2 (IAL2) → passkey enrolled at C-08 → first sign-in through C-19 → records to C-38/C-29 | Day-one workaround (hand-made local account with a power-user role) |
| FS-02 Passkey sign-in (8.5.3; ext. 16.5.3) | Site → C-03 authorization request → WebAuthn options with challenge → browser enforces RP ID → authenticator signs with user verification → C-08 verifies signature, counter, flags → C-05 scores → AAL2 session → code → tokens → records | Phishing page (origin mismatch); takeover through the platform account |
| FS-03 SaaS via federation (17.5.3; ext. 48.5.3) | C-11 grants the entitlement → C-01's SCIM connector provisions the account → SaaS home-realm discovery → C-01 checks registration and conditional access → passkey or session → signed SAML assertion (audience, recipient) → SaaS validates → leaver removes access | SSO side doors (local passwords, API tokens) |
| FS-04 Mobile app calls an API (14.5.3; ext. 45, 46.5.4) | App key in keystore → PAR to C-03 → system browser authorization → code to the claimed link → token request with DPoP proof → bound token → `POST /payments` with proof → C-18 validates token and proof (AZ-01) → payments service introspects and asks C-15 (AZ-02) → records | Stolen access token (proof fails); on-device malware |
| FS-05 Service to service (30.5.3; ext. 31, 32, 36) | Node attestation at C-22 → workload attestation, SVID (AF-09) → C-18 admits user token → C-17 issues Txn-Token → mTLS hop with SVIDs, mesh policy (AZ-06) → service verifies Txn-Token, asks C-15 → second hop with the same Txn-Token → records | Compromised service with a valid identity |
| FS-06 Kubernetes workload to an external service (33.5.3; ext. 58.5.2, 59.5.2) | Catalogue → IaC role and Pod Identity association (C-23) → projected token → `AssumeRoleForPodIdentity` → STS session with tags → signed S3 call, IAM and KMS evaluation (AZ-07) → CloudTrail → C-38 → expiry, no revocation needed | Another workload on the same node |
| FS-07 Authorization engine decides (27.5.3; ext. 26.5.3, 45) | Bound token → C-18 coarse admission → PEP maps route to action → AuthZEN request to C-15 → PEP authenticated → enrichment from PIPs → Cedar evaluates signed bundle → OPA shadow → decision record → PEP enforces | PDP unreachable (fail closed for writes); a response that is not a decision |
| FS-08 Leaver (19.5.4; ext. 41.5.1, 40A.5.3) | C-12 termination → C-11 disables C-01, C-02 → C-01 revokes sessions and tokens, CAEP `session-revoked` and RISC `account-disabled` via C-30 → SCIM `active: false` everywhere → delegations, grants and credentials revoked → device certificate revoked → reconciliation and evidence | The application nobody connected |
| FS-09 Stolen refresh token (10.5.3; ext. 53, 56) | Passkey sign-in → DPoP-bound token family → malware copies RT → off-device use refused (no key) → on-device use → legitimate app presents used RT → reuse detected, family revoked → CAEP via C-30 → C-29 correlates and responds | Dormant victim (reuse detected late) |
| FS-10 Agent acts for a user (28.5.3; ext. 52.5.3, 52A.5.3) | Agent SVID from C-22 → user request with RAR details → human approval with step-up at C-03 → exchange at C-17 (subject = user, actor = agent) → tool call through C-34 (AZ-09) → payments API: C-18 and AZ-11 → records → token expires in minutes | Prompt injection (refused by C-34 and policy); withdrawing the delegation |

*Table 64.9 — The flagship scenarios through the final architecture (the static form of Figure 64.1).*

Read the table by column rather than by row and the architecture's coherence becomes visible. The **artefacts** are always the same few: passkey assertions, OAuth tokens bound to keys, SAML or OIDC assertions, SVIDs, Txn-Tokens, AuthZEN decisions, SCIM operations, Security Event Tokens and log records. The **checks** are always made by the receiver, never assumed from the sender. Every scenario ends in **records** in C-38, and every failure branch is either stopped by a check at a boundary or bounded by a lifetime and caught by a detection.

### 64.5.2 Jon leaves while his assistant is working: a complete walkthrough

The flagship scenarios were walked one at a time. This walkthrough crosses several at once — the leaver (FS-08), the agent under delegation (FS-10) and token lifetimes (FS-09's family logic) — through nearly every capability layer. It continues Chapter 52's scenario: Jon, an accounts-payable clerk, uses `ap-assistant` (owned by Priya in treasury operations) to prepare supplier payment runs, and reaches an external ticketing MCP server through enterprise-managed authorization (Chapter 52A). Times are illustrative.

1. **Work in progress (C-35, C-17, C-34).** At 16:55 the assistant is drafting this week's supplier batch for Jon. It holds a five-minute token for the invoices API, obtained at C-17 by exchanging Jon's token with its own actor token (`sub` Jon, `act` the agent), and calls `draft_payment_batch` through C-34, which checks capability, scope and batch limit (AZ-09). At 16:58 it also obtained, through an Identity Assertion JWT Authorization Grant (ID-JAG) issued by C-01, an access token from the ticketing vendor's authorization server for the vendor's MCP server.
2. **Termination (C-12 → C-11).** At 17:00 HR records Jon's dismissal, effective immediately. C-11 starts the leaver workflow (FS-08, Section 19.5.4).
3. **Disable at the source (C-11 → C-01, C-02).** C-11 disables Jon's accounts in C-01 and C-02. New sign-ins fail; C-01 will no longer issue ID-JAGs or tokens for him (Section 52A.5.3, revocation step).
4. **End what exists (C-01 → C-30).** C-01 revokes Jon's refresh tokens and sign-in sessions and transmits CAEP `session-revoked` and RISC `account-disabled` for him through the Shared Signals hub C-30 (Chapter 40A). Receivers include the workforce portal, the access proxy C-19, the token exchange service C-17 and the MCP gateway C-34; Enterprise One's own delegation-revocation event — a privately defined event type, because CAEP 1.0 has none for withdrawn grants (Section 28.5.3) — reaches C-17 and C-34 for every delegation in which Jon is the subject.
5. **The agent's next exchange fails (assistant → C-17).** At 17:01 the assistant's invoices token nears expiry and it asks C-17 for a new one. C-17, which checks the subject's status and the delegation record on every exchange for an agent (Chapter 28), refuses it. The agent cannot obtain new authority for Jon.
6. **The in-flight tool call is denied (assistant → C-34 → C-15).** The assistant's next `draft_payment_batch` call arrives at C-34 with the still-unexpired five-minute token. C-34 validates the token and asks C-15 for the AZ-09 decision; the delegation's status in the policy information point is "withdrawn", so the decision is deny. The draft batch created earlier remains a *draft* — drafting is not paying — and the payments service records it as owned by Jon.
7. **Ownership (C-11).** The leaver workflow reassigns Jon's owned objects — the draft batch and his open approvals queue — to his manager, as Chapter 62's ownership rule requires. The assistant itself is not touched: it is a principal with its own SVID and its own owner, Priya (AP-11), and it continues to serve other users.
8. **Deprovision everywhere (C-01 → C-37 → SaaS; C-09).** C-01 sends SCIM `PATCH` with `active: false` to every SCIM-capable application and to IAM Identity Center; C-31 retires his laptop and revokes its device certificate (Section 19.5.4).
9. **Correlation and measurement (C-38 → C-29).** C-29 joins the termination, the revocation events, the refused exchange and the denied tool call into one case. The key performance indicator (KPI) "leaver revocation time" (Table 62.5) records eleven minutes for Jon: the time until the last receiver acknowledged and the last governed application deprovisioned.
10. **Final state.** No sign-in path for Jon; no session; no way for the agent to obtain or use authority on his behalf inside Enterprise One; the draft batch owned by his manager; the agent serving others under its owner; every step on record.

**Failure branch — the vendor that does not hear.** The ticketing vendor's authorization server is not a Shared Signals receiver. The access token it issued at 16:58 on the strength of the ID-JAG remains valid until it expires, and the vendor's MCP server will accept it if the assistant presents it. C-34 cannot stop a call that does not pass through it, and C-01's refusal to issue new ID-JAGs stops only *new* tokens. Two controls bound the exposure: the maximum token lifetime that Enterprise One required in the vendor's registration, and the assistant's own runtime check, which stops acting for a user once its delegation is revoked (the agent runtime C-35 consumes the same revocation event). The residual window equals the vendor's token lifetime. The blueprint's response is contractual and architectural, not heroic: SSF receiver support is written into the contracts of vendors that accept ID-JAGs (Table 63.3: required in contracts), and until the vendor complies its token lifetime is capped at five minutes. The lesson matches Chapter 19's "application nobody connected": revocation is only as complete as the set of parties that hear it.

## 64.6 Failure modes

### 64.6.1 Cross-cutting failure modes

These failures appear only when capabilities are combined; each chapter's own failure modes remain in force.

| Failure | Where the join is | Effect | Blueprint control |
|---|---|---|---|
| Revocation that does not reach every party | IdP ↔ SaaS, external AS, agent runtimes | Leavers and compromised users keep access until expiry | SSF receivers required by contract; short lifetimes; reconciliation (Sections 19.5.4, 64.5.2) |
| Strong sign-in, weak recovery | Authentication ↔ proofing and help desk | Takeover through recovery (R-02) | Recovery at sign-in assurance; verifiable evidence routes (Chapters 11, 63) |
| Shared fate across planes | Workforce ↔ customer; on-prem ↔ cloud | One compromise or outage spans populations | Separate planes, administrators and keys (ADR-004); tiering (Chapter 44) |
| Single custody point | IdPs ↔ HSM/KMS | Key loss or compromise stops or subverts all issuance | Per-Region keys (ADR-019); dual control; emergency rotation drills |
| Silent telemetry | Components ↔ C-38 | Detections and evidence blind without alarm | Source-silence alerts (Chapter 55) |
| Policy drift between engines | C-15 primary ↔ shadow; gateway ↔ service | Inconsistent decisions; exploitable gaps | Shadow evaluation; shared decision tables (Chapters 26–27) |
| Paved-road bypass | Teams ↔ platform | Unknown APIs, secrets, agents (side roads) | Onboarding speed; attack-surface scans; ARB exceptions with expiry (Chapters 57, 62) |
| Decision debt | Architecture ↔ governance | Decisions reversed or re-argued; auditors cannot find rationale | ADRs for significant decisions; roadmap phase 0 |

*Table 64.10 — Cross-cutting failure modes of the blueprint.*

### 64.6.2 Common mistakes

- Presenting a component diagram as an architecture without walking flows through it.
- Treating the blueprint as a one-time deliverable rather than a maintained product.
- Copying Enterprise One's product choices without its regulation, scale and partner model.
- Planning the roadmap by technology ("deploy SPIRE") rather than by risk and exit criteria ("no static workload secrets in production").

## 64.7 Trade-offs

### 64.7.1 The blueprint's major decisions

| Decision | Options | Enterprise One's choice | Choose differently when | Cost accepted |
|---|---|---|---|---|
| Identity planes | One; separate per population | Separate workforce and customer planes; broker for partners (ADR-004) | One population dominates and risks are equal | Two admin teams; duplicated capability |
| Workforce authentication | MFA; phishing-resistant | Device-bound passkeys; AAL3 keys for administrators | — | Hardware logistics; recovery design |
| Authorization | In applications; central PDP | Central policy, distributed enforcement through AuthZEN (AP-06) | Few applications with simple rules | PDP latency and availability engineering |
| Machine identity | Secrets; workload identity | SPIFFE plus cloud federation (ADR-003, ADR-010) | A small estate on one cloud: cloud-native only | SPIRE operations |
| Agents | Service accounts; delegated principals | Principals with delegation through exchange and a tool gateway (AP-11) | — | Gateway and policy work; human approvals |
| Continuous evaluation | Token expiry only; SSF/CAEP | SSF/CAEP where receivers exist; short lifetimes elsewhere | Small SaaS estate with no receivers | Contract leverage; event pipeline |
| Resilience | Active-passive; active-active | Active-active C-03 with per-Region keys (ADR-019) | Lower availability objectives | Replication complexity |
| Cryptographic agility | Migrate when forced; plan now | Waves per ADR-020 | — | Inventory and testing effort |

*Table 64.11 — The blueprint's major decisions.*

### 64.7.2 Comparison with alternatives

A **single-vendor suite** blueprint would put workforce, customer, partner and much of authorization in one vendor's products. It would reduce integration work and concentrate risk — one vendor's compromise or outage touches every population — and push a regulated firm with five hundred partners into customisation anyway (Section 57.7.2). A **cloud-native-only** blueprint would use one cloud provider's identity services for workloads, customers and authorization; it is simpler on one cloud and fails Enterprise One's on-premises, multi-cloud and partner requirements. Enterprise One's blueprint is best-of-breed with standard interfaces, which is viable only because it funds platform engineering.

### 64.7.3 When not to use it

- **This blueprint for a small organisation.** A 200-person firm should buy one SaaS IdP with built-in MFA and SCIM, use its cloud provider's workload identity, and adopt the book's principles — phishing-resistant authentication, no static secrets, explicit fail modes — without the platform teams, planes and ARB. The blueprint's structure is overhead without scale.
- **Enterprise One's product choices without its constraints.** Keycloak for CIAM, Entra ID for the workforce and SPIRE for workloads follow from Enterprise One's regulation, scale and skills. Use the selection criteria of Chapter 57 against your own constraints instead.
- **A big-bang implementation.** Rolling out the whole blueprint at once maximises change risk and minimises learning. Phase by risk with exit criteria (Section 64.8).
- **The blueprint as a finished document.** A blueprint not updated with the architecture is worse than none, because it is trusted. Version it with the ADR register and the canonical diagrams.
- **Agent capabilities from the blueprint copied to payment execution.** The blueprint lets an agent execute a payment only with per-transaction human approval bound to its parameters (FS-10); organisations that copy the agent pattern must keep that approval for high-risk actions (AZ-09, AZ-13).

## 64.8 Production reality: the implementation roadmap

### 64.8.1 Phases and exit criteria

The roadmap runs from Enterprise One's November 2026 state (Chapter 62's self-assessment) to its end-2028 target, then onward for post-quantum migration. Each phase is defined by the risks it reduces and ends on measurable exit criteria, not on a date alone. Dates are illustrative.

| Phase | Window | Work | Risks reduced | Exit criteria |
|---|---|---|---|---|
| 0 Record and govern | Q1 2027 | Reopening conditions added to the fifteen backfilled ADRs; the open part of ADR-011 decided; debt register populated; KPI baselines (Chapter 62) | R-13 | Decision debt 0; every KPI with owner and counter-metric |
| 1 Workforce closure | 2027 | Halden migration to C-01 and defederation (Chapter 60); remaining Kerberos-only applications retired behind C-19 (Chapter 44); standing privilege to zero except break-glass (Chapter 43); SAML-to-OIDC waves (ADR-002) | R-01, R-05, R-08 | Phishing-resistant workforce sign-ins ≥ 99%; standing privileged accounts 0 |
| 2 Customers and regulation | 2027 | European Digital Identity (EUDI) wallet verifier in production by December 2027 (Chapters 11, 50); Payment Services Regulation (PSR) readiness behind configuration (Chapter 61); recovery hardening and injection-tested proofing (Chapters 11, 63); hybrid key agreement at the edge (ADR-020 wave 1) | R-02, R-03 | Wallet acceptance live; recovery-fraud rate within target; edge hybrid for capable clients |
| 3 Machines and authorization coverage | 2027–2028 | Remaining static workload secrets replaced (Chapters 33, 35); PDP coverage for internal applications (Chapter 27); detection coverage for all fourteen CD-9 entry points (Chapter 53); mesh and internal mTLS hybrid-required (completing ADR-020 wave 1) | R-06, R-07, R-09 | Long-lived workload secrets 0 where an alternative exists; 14 of 14 entry points detected |
| 4 Agents at scale | 2028 | Agent gateway coverage for every internal tool (Chapter 52A); agent governance to level 3 (Chapter 62); ID-JAG adoption per its indicators (Chapter 63); SSF receivers required of agent-facing vendors | R-10, R-11 | All agent delegations bounded; D7 at level 3 |
| 5 Cryptographic transition | 2028–2035 | ADR-020 waves 2 and 3: parallel post-quantum trust anchors, token signing migration as relying parties allow, classical retirement by NIST IR 8547's disallowance (Chapter 60A) | R-04 (long-term) | Inventory items migrated per wave; no quantum-vulnerable trust anchor after 2035 |

*Table 64.12 — The implementation roadmap.*

<!-- html-figure: ch64-roadmap -->
<!-- static-only -->
*Figure 64.2 — The roadmap by maturity dimension: what each phase completes. Interactive in the HTML edition (choose a phase).*

| Dimension (Table 62.4) | Phase 0 | Phase 1 | Phase 2 | Phase 3 | Phase 4 | Phase 5 |
|---|---|---|---|---|---|---|
| D1 Authentication | — | Workforce ≥ 99% phishing-resistant | Recovery hardened; wallets | — | — | Post-quantum (PQ) passkeys when available |
| D2 Federation | — | Halden defederated; SAML waves | Wallet verifier | — | — | PQ token signing |
| D3 Authorization | ADRs 008, 009 | — | — | PDP coverage for internal apps | Agent policies | — |
| D4 Lifecycle and governance | Ownership rules | — | — | — | Agent lifecycle | — |
| D5 Privileged access | ADR-018 | Zero standing privilege | — | — | — | — |
| D6 Machine identity | ADR-007, 013 | — | — | No static workload secrets | — | PQ trust anchors |
| D7 Agent identity | ADR-015, 016 | — | — | — | Level 3 | — |
| D8 Detection and response | — | — | — | 14 of 14 entry points | Agent misuse rules | — |
| D9 Operations | ADR-022 | — | — | — | — | Rotation to PQ keys |
| D10 Architecture governance | Decision debt 0 | — | — | — | — | — |
<!-- /static-only -->

### 64.8.2 What makes the roadmap credible

Three things. Each phase reduces named risks from Table 64.8, so the steering group can trade phases against risk appetite. Each exit criterion is a KPI from Chapter 62 computed from telemetry, so completion is observed, not declared. And the first phase is governance: writing the decisions down before changing more of the architecture means that every later phase changes recorded decisions rather than tacit ones.

### 64.8.3 Funding and capacity

The roadmap runs inside the four platform teams' capacity, with the fixed share for pilots of Section 63.8.2 and project funding for the Halden migration, the wallet verifier and the post-quantum hardware refresh. The paved-road objective of Chapter 57 — new API onboarding in under three working days — is protected throughout; a roadmap that slows the paved road creates side roads (Section 64.6.1).

## 64.9 Security

| Category | Content |
|---|---|
| Assets | Signing keys of C-01, C-03, C-07 and the SPIRE CA; trust anchors in C-25/C-26; identity data in C-04 and C-11; policy bundles; delegations; telemetry and evidence |
| Threat actors | Phishing and AiTM crews; fraud groups using synthetic media; help-desk social engineers; state actors targeting signing keys and federation; malicious insiders; compromised partners and vendors; prompt-injection authors |
| Entry points | The fourteen CD-9 entry points AT-01 … AT-14 (Table 64.8) |
| Trust boundaries | TB-0 … TB-10 (Table 64.6) |
| Attack scenarios | AiTM session theft (Spoofing); recovery fraud (Spoofing); token replay (Spoofing); signing-key theft (Spoofing, Elevation of privilege); rogue partner IdP (Spoofing); leaked NHI secret (Spoofing); lateral movement (Elevation of privilege); privileged compromise (Elevation of privilege); BOLA (Information disclosure); agent confused deputy (Elevation of privilege); orphaned identities (Elevation of privilege); policy tampering (Tampering); telemetry silence (Repudiation) |
| Preventive controls | AP-01 … AP-11 realised as in Tables 64.2, 64.6 and 64.8 |
| Detective controls | Chapter 53's identity threat detection and response (ITDR) rules over OCSF telemetry; Shared Signals; KPIs and KRIs (Chapter 62) |
| Recovery | Chapter 56's playbooks; recovery order: custody, identity providers, federation, workloads, sessions; break-glass (Section 60.4.10) |

*Table 64.13 — Threat model of the complete blueprint (summary of Table 64.8).*

## 64.10 Practice

### 64.10.1 Capstone project

**Brief.** Design a complete enterprise identity architecture for an organisation other than Enterprise One: your own employer, or the profile below. The design must cover every item of the book's specification — human workforce identities, external customers, business partners, administrators, privileged accounts, application identities, machine identities, cloud workloads, Kubernetes workloads, APIs, microservices, service mesh, AI agents, identity federation, authentication, authorization, Zero Trust, identity governance, security monitoring and incident response — and provide the complete architecture, deployment model, technology decisions, security boundaries, data flows, trust relationships, threat model, operational model and implementation roadmap.

**Profile (if you have no organisation of your own).** A health insurer with 4,000 employees, 1.5 million members, 12,000 contracted clinics as partners, claims processing on two public clouds, a mainframe with its own directory, regulated health data, and a member-facing assistant that can look up claims and file appeals for a member.

**Deliverables.**

1. Population and identity table in the form of Table 64.2, with your plane and issuer choices justified.
2. Your organisation's identifiers for components, boundaries and flows, and highlight variants of the nine canonical diagrams (or your own nine views, if your architecture differs in kind).
3. Deployment model (Table 64.4 form) and at least six ADRs in the template of Appendix C, including one for identity planes, one for machine identity and one for agents.
4. Boundary table (Table 64.6 form) naming what crosses each boundary and who verifies it.
5. The ten flagship scenarios walked through *your* architecture as numbered walkthroughs, each with a failure branch.
6. A consolidated threat model (Table 64.8 form) mapped to the fourteen CD-9 entry points, with residual ratings and owners.
7. An operational model: teams, objectives, rotation, break-glass, drills, governance cadences and RACI (Table 62.2 form).
8. A phased roadmap with exit criteria tied to risks and KPIs (Table 64.12 form).
9. A regulatory mapping for your jurisdiction and sector (Table 61.5 form).
10. A self-assessment against Table 62.4 with evidence, and the "when not to use it" list for your own blueprint.

**Assessment rubric.**

| Criterion | Excellent | Adequate | Insufficient |
|---|---|---|---|
| Coherence | Every flow crosses components by identifier with artefacts named per hop | Most flows named; some hops vague | Boxes without artefacts |
| Failure thinking | Every flagship flow has a realistic failure branch with bounded impact | Some branches | None |
| Decisions | ADRs with requirements, rejected options and reopening conditions | Decisions stated without alternatives | Decisions implicit |
| Threat model | All entry points mapped; residual risks owned | Most mapped | Generic list |
| Honesty | "When not to use it" and residual risks explicit; illustrative values labelled | Partial | Unconditional claims |
| Feasibility | Roadmap by risk with measurable exits | Roadmap by technology | No roadmap |
| Standards and regulation | Statuses dated and sourced; obligations mapped to controls | Partly dated | Undated or wrong |

*Table 64.14 — Capstone assessment rubric.*

### 64.10.2 Final architecture challenge

It is 2029. The PSR applies; EU customers increasingly onboard with wallets; Enterprise One has opened an open-finance API through which licensed third parties' agents act for customers who consented, initiating payments within limits; and ADR-020's wave 3 is migrating C-03's token signing to ML-DSA while some relying parties cannot yet verify it. Design the changes to the blueprint: the new population (third-party agents acting for customers) and its plane and credentials; the consent and delegation model, including how a customer revokes it everywhere; the authorization of agent-initiated payments under strong customer authentication (SCA), including what must still be bound to a human; how tokens are signed during the migration and how relying parties that cannot verify ML-DSA are served; new boundaries and what crosses them; the threat-model delta mapped to CD-9; and the ADRs you would write. State what you would refuse to allow in 2029, and the indicators that would change that.

### 64.10.3 Investigation: two intrusions against the final blueprint

Take two intrusions the book has analysed. The first is real: the help-desk social engineering described in CISA's Scattered Spider advisory AA23-320A (Chapters 1, 11, 54), in which password and MFA resets were obtained by telephone. The second is the book's synthetic Halyard incident against Halden Payments (Part X). For each step of each intrusion: (a) place it on CD-9 by entry point; (b) name the blueprint control in Table 64.8 that prevents it, the detection that sees it and the playbook that recovers from it; (c) identify any step that the final blueprint still does not prevent, and say whether its residual is accepted, by whom, and until when.

### 64.10.4 Review questions

1. Why are the nine canonical diagrams one architecture rather than nine?
2. Which five ADRs form the spine of the blueprint, and which question does each answer?
3. Name three artefacts that cross TB-3, TB-4 and TB-7, and who verifies each.
4. Why is the highest residual risk in Table 64.8 not where the cryptography is weakest?
5. In Section 64.5.2, why does the agent keep running when Jon leaves, and what stops it acting for him?
6. Why does the roadmap start with governance?
7. When should an organisation *not* adopt this blueprint?

## Key takeaways

- An identity architecture is coherent when its joins are designed: every boundary names what crosses it and who checks it.
- Nine canonical views describe one architecture; flows walked through it, failures included, prove it.
- Five accepted ADRs fix the spine — planes, machine identity, cross-cloud federation, resilience and cryptographic sequencing; seventeen more document the decisions built on it, and the open part of ADR-011, with the reopening conditions the backfilled ADRs lack, is the first debt to pay.
- The highest residual risks sit where people, partners and new capabilities meet the architecture: recovery, federation, agents, privilege and governance.
- A roadmap is phased by risk and ends on measured exit criteria; the blueprint is a product that changes with the architecture.

## Further reading

- Appendix A — the identifiers, flows and refinement log behind every table of this chapter.
- Appendix C — the ADR index and all 22 ADRs.
- The canonical diagrams page of the HTML edition (`appendices/canonical-diagrams.md`).
- Chapters 57, 60 and 62 — the platform, its operations and its governance.

## Official references

- Standards and regulations are cited with their status in Chapter 61 (Figure 61.1, Tables 61.3 and 61.4) and in the owning chapters referenced per row.
- CISA/FBI, *Scattered Spider*, AA23-320A (November 2023, updated July 2025) — as cited in Chapter 1.
