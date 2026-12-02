# Appendix C — Architecture decision records

Every significant Enterprise One decision, as an architecture decision record (ADR). Each records a decision made in the chapter named in its *Decided in* field and cites the table or section where the chapter argues it; the register's state and governance are discussed in [Chapter 62](ch62.html) and summarised in [Chapter 64](ch64.html). Numbers are never reused; a superseded ADR keeps its number with its status updated.

## Register

| ADR | Title | Status | Decided in |
|---|---|---|---|
| [ADR-001](#adr-001) | Keycloak as the reference identity provider for laboratories and the CIAM reference implementation | Accepted (Chapters 4 and 57, 2026-12-02) | [4](ch04.html), [57](ch57.html) |
| [ADR-002](#adr-002) | OpenID Connect as the default federation protocol; SAML 2.0 retained for applications that cannot support OIDC | Accepted (Chapters 16 and 17, 2026-12-02) | [16](ch16.html), [17](ch17.html) |
| [ADR-003](#adr-003) | Workload identity foundation: SPIFFE/SPIRE for service identity, cloud-native federation for AWS access | Accepted (Chapter 32, 2026-11-23) | [32](ch32.html), [33](ch33.html) |
| [ADR-004](#adr-004) | Separate workforce and customer identity planes; one workforce OP, broker for partners only | Accepted (Chapter 57, 2026-11-24; independent review passed 2026-11-24) | [4](ch04.html), [57](ch57.html) |
| [ADR-005](#adr-005) | JWT or opaque access tokens per API class | Accepted (Chapter 45, recorded 2026-11-24) | [12A](ch12a.html), [45](ch45.html) |
| [ADR-006](#adr-006) | Sender-constraining mechanism: DPoP for public clients, mTLS-bound tokens for partner M2M | Accepted (Chapters 14 and 34, recorded 2026-11-24) | [14](ch14.html), [34](ch34.html) |
| [ADR-007](#adr-007) | When Enterprise One uses mTLS (and when it does not) | Accepted (Chapter 31, recorded 2026-11-24) | [31](ch31.html) |
| [ADR-008](#adr-008) | Centralized vs distributed authorization; PDP deployment topology | Accepted (Chapter 27, recorded 2026-11-24) | [27](ch27.html) |
| [ADR-009](#adr-009) | Policy engine selection per decision class (OPA, Cedar, ReBAC store) | Accepted (Chapter 26, recorded 2026-11-24) | [26](ch26.html) |
| [ADR-010](#adr-010) | Cloud identity across AWS accounts and other clouds | Accepted (Chapter 58, 2026-11-24; independent review passed 2026-11-24) | [33](ch33.html), [58](ch58.html) |
| [ADR-011](#adr-011) | Federation broker architecture for 500 partners; evaluation of OpenID Federation | Accepted (Chapters 17 and 20, recorded 2026-11-24) for the broker and national-federation membership; OpenID Federation for bilaterally onboarded partners Proposed | [17](ch17.html), [20](ch20.html) |
| [ADR-012](#adr-012) | Service mesh data plane: sidecar vs ambient | Accepted (Chapter 36, recorded 2026-11-24) | [36](ch36.html) |
| [ADR-013](#adr-013) | Secrets management: AWS Secrets Manager, Vault/OpenBao, External Secrets Operator | Accepted (Chapter 35, recorded 2026-11-24) | [35](ch35.html) |
| [ADR-014](#adr-014) | Passkey strategy: synced passkeys for customers, device-bound for workforce, attestation policy | Accepted (Chapter 8, recorded 2026-11-24) | [8](ch08.html) |
| [ADR-015](#adr-015) | How AI agents obtain delegated permissions | Accepted (Chapter 52, recorded 2026-11-24) | [28](ch28.html), [52](ch52.html) |
| [ADR-016](#adr-016) | MCP gateway as the enforcement point for agent tool access | Accepted (Chapter 52A, recorded 2026-11-24) | [52A](ch52a.html) |
| [ADR-017](#adr-017) | Continuous access evaluation via SSF/CAEP across IdPs and SaaS | Accepted (Chapter 40A, recorded 2026-11-24) | [40A](ch40a.html) |
| [ADR-018](#adr-018) | Privileged access model: JIT elevation, AAL3, break-glass | Accepted (Chapter 43, recorded 2026-11-24) | [43](ch43.html) |
| [ADR-019](#adr-019) | CIAM multi-region topology: active-active, per-Region signing keys | Accepted (Chapter 60, 2026-11-24; independent review passed 2026-11-24) | [60](ch60.html) |
| [ADR-020](#adr-020) | Post-quantum migration sequencing: transport, then trust anchors, then token signing | Accepted (Chapter 60A, 2026-11-24; independent review passed 2026-11-24) | [60A](ch60a.html) |
| [ADR-021](#adr-021) | Session architecture for SPAs: BFF as default | Accepted (Chapter 46, recorded 2026-11-24) | [46](ch46.html) |
| [ADR-022](#adr-022) | Signing-key custody and rotation for IdPs | Accepted (Chapters 35, 56 and 60, recorded 2026-11-24; Keycloak issuers' keys decided 2026-12-02: key provider, recorded exception) | [4A](ch04a.html), [35](ch35.html), [56](ch56.html), [60](ch60.html) |

## ADR-001 — Keycloak as the reference identity provider for laboratories and the CIAM reference implementation {#adr-001}

| Field | Value |
|---|---|
| Status | Accepted (Chapters [4](ch04.html) and [57](ch57.html)) |
| Date | 2026-11-12 |
| Decided in | Chapter [4](ch04.html) (labs), confirmed in Chapter [57](ch57.html) (platform) |
| Enterprise One elements | C-03, C-06, C-07, C-17 |

### Context

The book needs one identity provider that readers can run locally in containers, that implements the protocols taught (OIDC, OAuth 2.0 extensions, SAML 2.0, WebAuthn, identity brokering, token exchange), and whose configuration can be shown in full. Enterprise One additionally needs a CIAM platform for two million customers and a broker for 500 partners.

### Problem statement

Which identity provider is used (a) in laboratories and (b) as the reference implementation of the customer identity plane and partner broker?

### Requirements

1. R1 — Runs locally in containers without licences or cloud accounts.
2. R2 — Implements OIDC, OAuth 2.0 with PKCE, PAR and DPoP, SAML 2.0, WebAuthn/passkeys, identity brokering and token exchange.
3. R3 — Configuration is inspectable and reproducible as code (exportable realm configuration, operator or Terraform provider).
4. R4 — Actively maintained with a published security-fix process.
5. R5 — Does not become a product endorsement; protocol behaviour must be portable to other IdPs.
6. R6 — Suitable to illustrate production concerns (clustering, database, high availability, upgrades).

### Options considered

| Option | R1 | R2 | R3 | R4 | R5 | R6 |
|---|---|---|---|---|---|---|
| A — Keycloak (open source, CNCF incubating) | Yes | Yes (some features versioned or preview — verify per lab) | Yes (realm export, operator, Terraform provider) | Yes (frequent releases; only latest minor supported) | Neutral if protocol-first teaching | Yes |
| B — Commercial cloud IdP (workforce or CIAM SaaS) | No (account required) | Varies | Partial | Yes | Risk of vendor-specific teaching | Operated by vendor |
| C — Spring Authorization Server | Yes | Partial (authorization server only; no SAML IdP, no brokering UI) | Yes (code) | Yes | Yes | Library, not a product |
| D — Several IdPs in different chapters | Partial | Yes | Varies | Varies | Yes | Fragmented labs |

### Decision

Use **Keycloak** as the reference IdP for laboratories and for the CIAM and broker reference implementation (option A). Use **Microsoft Entra ID** as the Enterprise One workforce IdP in architecture narrative and in cloud labs where an Entra tenant is optional. Use **Spring Authorization Server** where a chapter needs to show authorization-server internals in code (Chapters [13](ch13.html)–[15](ch15.html)).

### Rationale

Keycloak alone satisfies R1–R4 and R6. R5 is met by the editorial rule that every lab teaches protocol messages first and Keycloak configuration second, and every lab chapter includes a note on how the same behaviour is configured in other IdPs.

### Security implications

Keycloak releases security fixes frequently and supports only the latest minor version; labs pin a version and the reference implementation must include an upgrade process. Some capabilities used by the book (for example OID4VCI) are marked experimental in Keycloak and must be labelled as such.

### Operational implications

The reference implementation must cover clustering, database backing, cache configuration, upgrade cadence and zero-downtime patching (Ch [60](ch60.html)).

### Cost implications

No licence cost for labs; production cost is engineering and operations effort rather than licences.

### Alternatives rejected

Option B fails R1 and risks vendor-specific teaching. Option C does not cover SAML, brokering or WebAuthn administration. Option D fragments the lab environment.

### Consequences

Positive: one reproducible lab IdP across Parts II–IX. Negative: readers on other IdPs must translate configuration; mitigated by protocol-first presentation. Follow-up: ADR-004 (separate identity planes) and ADR-019 (CIAM multi-region topology).

### References

`STANDARDS_CATALOGUE.md` §2.1–2.3; `labs/LAB_STRATEGY.md` §2.

## ADR-002 — OpenID Connect as the default federation protocol; SAML 2.0 retained where OIDC is not supported {#adr-002}

| Field | Value |
|---|---|
| Status | Accepted (Chapters [16](ch16.html) and [17](ch17.html)) |
| Date | 2026-11-12 |
| Decided in | Chapters [16](ch16.html) and [17](ch17.html) |
| Enterprise One elements | C-01, C-03, C-06, AF-01, AF-02, AF-06 |

### Context

Enterprise One has 300 internal applications, many SaaS applications, and 500 partners. Some applications and many partner IdPs support only SAML 2.0; modern applications, mobile apps and APIs use OAuth 2.0 and OpenID Connect.

### Problem statement

Which federation protocol should new integrations use by default, and what is the policy for SAML?

### Requirements

1. R1 — Support browser, native mobile and API-centric applications.
2. R2 — Align with current security best practice (sender-constrained tokens, PAR, FAPI 2.0 for high-value APIs).
3. R3 — Interoperate with partner IdPs that support only SAML.
4. R4 — Minimize attack surface from complex parsing and signature handling.
5. R5 — Support logout and session-change propagation.

### Options considered

1. **OIDC default, SAML by exception** — new integrations use OIDC; SAML is permitted for applications or partners that cannot support OIDC, terminated at the broker where possible.
2. **SAML default** — continue the historical enterprise default.
3. **Protocol-neutral** — application teams choose.

### Decision

Option 1. OIDC (with OAuth 2.0 for API access) is the default for all new integrations. SAML 2.0 remains supported for existing applications and for partner IdPs; partner SAML is terminated at the federation broker, which issues OIDC to internal applications.

### Rationale

OIDC serves R1 natively (native apps and APIs), shares the OAuth security extension ecosystem (R2), and its JOSE-based assertions avoid XML Signature canonicalization and wrapping pitfalls (R4). Brokering preserves R3. Logout is imperfect in both protocols; OIDC back-channel logout and Shared Signals (CAEP) provide the better path for R5.

### Security implications

SAML integrations retain XML signature-wrapping and key-management risks; they require hardened libraries, strict schema validation and monitoring (Ch [12](ch12.html), [54](ch54.html)). Brokering concentrates trust in the broker, which becomes a high-value target (TB-7) and must be protected accordingly.

### Operational implications

A migration backlog of SAML applications is maintained; the broker requires high availability and metadata lifecycle management.

### Cost implications

Migration effort for SAML-only internal applications; no licence change assumed.

### Alternatives rejected

Option 2 fails R1 for native and API clients and increases R4 exposure. Option 3 produces inconsistent security baselines and duplicated integration effort.

### Consequences

Follow-up decisions: ADR-011 (broker architecture), ADR-005 (token formats), ADR-021 (SPA sessions).

### References

SAML 2.0; OpenID Connect Core 1.0; RFC 9700; SP 800-63C-4 (see `STANDARDS_CATALOGUE.md`).

## ADR-003 — Workload identity foundation — SPIFFE/SPIRE for service identity, cloud-native federation for AWS access {#adr-003}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [32](ch32.html), 2026-11-23) |
| Date | 2026-11-12 |
| Decided in | Chapters [32](ch32.html) and [33](ch33.html); applied in Chapter [59](ch59.html) |
| Enterprise One elements | C-21, C-22, C-23, C-24, TB-4, TB-5, AF-09–AF-12 |

### Context

Enterprise One runs 200 microservices on several EKS clusters plus on-premises workloads. Services authenticate to each other, to AWS APIs, to on-premises systems and to partners. The architecture principle AP-04 forbids long-lived workload credentials where an attested short-lived alternative exists.

### Problem statement

What is the source of workload identity for service-to-service authentication, and how do workloads obtain AWS credentials?

### Requirements

1. R1 — Short-lived, automatically rotated credentials with no secrets in images or manifests.
2. R2 — Identity established by attestation of the runtime environment.
3. R3 — A single identity namespace across EKS clusters and on-premises workloads.
4. R4 — Interoperability: X.509 for mTLS and JWT for application-layer use.
5. R5 — Native, supported path to AWS APIs.
6. R6 — Ability to federate with partner trust domains in future.

### Options considered

1. **SPIFFE/SPIRE for service identity + EKS Pod Identity (IRSA where required) and IAM Roles Anywhere for AWS access.**
2. **Cloud-native only:** Kubernetes service account tokens and EKS Pod Identity everywhere; mesh-issued certificates (Istio CA) for mTLS.
3. **Mesh-only identity:** Istio CA identities for all service-to-service traffic; no separate identity system.

### Decision

Option 1, with one production trust domain (`prod.enterprise-one.example`) spanning production clusters and a separate non-production trust domain. Istio is configured to consume SPIRE-issued identities rather than its built-in CA. AWS access uses EKS Pod Identity on EKS and IAM Roles Anywhere for on-premises workloads, both anchored to the same organizational PKI where applicable.

### Rationale

SPIRE meets R1–R4 and R6 across heterogeneous platforms (EKS and on-premises), which option 2 does not (R3). Option 3 ties identity to the mesh and leaves non-mesh workloads without identity. AWS-native mechanisms satisfy R5 better than generic federation and avoid managing an OIDC trust per workload.

### Security implications

SPIRE server and its upstream CA become critical trust anchors (TB-9); compromise allows workload impersonation across the trust domain. Mitigations: HA SPIRE with an HSM/KMS-backed upstream authority, restricted registration API, audit of registration entries, short SVID TTLs. A single trust domain across production clusters widens blast radius relative to per-cluster domains; this trade-off is re-evaluated in Chapter 32.

### Operational implications

SPIRE requires HA deployment, datastore operations, registration-entry automation from deployment pipelines, and monitoring of SVID issuance and rotation failures. Two identity systems (SPIFFE IDs and AWS IAM roles) must be mapped consistently.

### Cost implications

Operational effort for SPIRE; no licence cost. AWS Private CA cost if used as upstream authority.

### Alternatives rejected

Option 2: cannot give on-premises workloads the same identity namespace; ties identity to Kubernetes. Option 3: identity limited to meshed workloads; mesh CA not designed as an enterprise identity authority.

### Consequences

Follow-up: ADR-012 (mesh data plane), ADR-010 (cross-account identity), ADR-007 (mTLS policy). Chapter [32](ch32.html) decides single vs per-cluster trust domains with nested SPIRE servers.

### References

SPIFFE standards; SPIRE documentation; IETF WIMSE architecture draft (work in progress); AWS EKS Pod Identity and IAM Roles Anywhere documentation.

### Decision record (Chapter [32](ch32.html), 2026-11-23)

One production trust domain (`prod.enterprise-one.example`) with a root SPIRE server pair in the platform cluster, chained to the services issuing CA (key in KMS/HSM), and nested SPIRE servers in `prod-a` and `prod-b`; `k8s_psat` node attestation on EKS and `tpm_devid` on-premises; `nonprod.enterprise-one.example` separate and never federated into production; partner trust domains federated one-way with `https_spiffe` and explicit authorization of foreign SPIFFE IDs. AWS access: EKS Pod Identity by default, IRSA where required, IAM Roles Anywhere on-premises (Chapter [33](ch33.html)).

## ADR-004 — Separate workforce and customer identity planes; one workforce OP, broker for partners only {#adr-004}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [57](ch57.html), 2026-11-24; independent review passed 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [57](ch57.html) (applied in 4, 17, 60) |
| Enterprise One elements | C-01, C-03, C-06, TB-2W, TB-2C, TB-7, AP-02 |

### Context

Enterprise One serves 10,000 employees, 2,000,000 customers and 500 partner organisations. AP-02 requires separate administrative, failure and breach domains per population. Appendix A, §12 left open whether the workforce IdP is a single OP or sits behind the federation broker.

### Problem statement

How many identity planes, and where does the federation broker sit?

### Options considered

1. One IdP for all populations. 2. Separate workforce (C-01) and customer (C-03) planes; workforce applications trust C-01 directly; the broker C-06 serves only partner users and partner IdPs. 3. Separate planes with the broker in front of every application, including workforce.

### Decision

Option 2. C-01 (bought, Entra ID) is the single OP for workforce applications; C-03 (Keycloak on EKS) for customers; C-06 (Keycloak realm) for partner federation only. No shared administrators, signing keys or logs between planes.

### Rationale

A single plane couples a customer-facing breach with the workforce (and the reverse). A broker in front of every workforce application adds a hop and a second session layer for 10,000 users without adding control: C-01 already enforces conditional access. For partners the broker isolates 500 external IdPs from internal applications (Halyard, Chapters [53](ch53.html)–[56](ch56.html), showed the value of a single cut point).

### Consequences

Two administrative teams and two incident playbooks; partner and subsidiary IdPs reach applications only through C-06; subsidiaries migrate onto C-01 (Chapter [60](ch60.html)).

## ADR-005 — JWT or opaque access tokens per API class {#adr-005}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [45](ch45.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [45](ch45.html) (Table 45.5; Section 45.4.4); correction from Chapter [12A](ch12a.html) (Section 12A.7.3) |
| Enterprise One elements | C-03, C-07, C-17, C-18, AF-04, AF-13, AZ-01, AZ-02, AZ-11, AP-05 |

### Context

Enterprise One exposes about 100 external APIs (Appendix A, §5) to its mobile app, web banking, partners and agents. Appendix A, §12 left "JWT versus opaque access tokens per API class" open. Chapter [12A](ch12a.html)'s correction applies: JWTs are not automatically better than opaque tokens; the right format depends on volume, revocation needs and who can read the claims.

### Decision

Table 45.5, per API class:

- **Customer reads via the app:** JWT, DPoP-bound, five-minute lifetime, validated locally.
- **Customer payments:** JWT with RAR, DPoP-bound, introspected at C-03 on execute.
- **Partner APIs (AF-13):** opaque, mTLS-bound, introspected.
- **Internal service-to-service:** transaction tokens from C-17 (Chapter [30](ch30.html)), not user access tokens.
- **Agent tool calls:** exchanged, audience-bound JWTs carrying the delegation chain in `act` (ADR-015).

Introspection results are cached for at most 30 seconds and never beyond `exp` (Section 45.4.4).

### Rationale

Customer reads reach about 8,000 requests per second at peak (illustrative), so local validation is what scales. Payments add an online revocation check where it matters, at the moment of execution. Partners must not see claims, and a terminated contract must end access in seconds, not at `exp` (Section 45.7.3).

### Alternatives rejected

- **JWT everywhere:** partner revocation waits for `exp`, and claims leak to partners.
- **Opaque everywhere:** the authorization server is on the path of every customer read.
- **OAuth access tokens for every internal hop:** adds an AS dependency without adding information; SVIDs and transaction tokens are used instead (Section 45.7.3).

### Consequences

C-03 and C-07 run introspection endpoints sized for payment executions and partner traffic. For customer reads, revocation lag is bounded by the five-minute lifetime. C-18 keeps one validation configuration per issuer and API class (Section 45.8.1). Chapter [34](ch34.html)'s partner walkthrough (Section 34.5.3) follows this decision: opaque, mTLS-bound tokens introspected at the gateway. This ADR records Table 45.5, which closes the Appendix A, §12 item.

## ADR-006 — Sender-constraining mechanism: DPoP for public clients, mTLS-bound tokens for partner M2M {#adr-006}

| Field | Value |
|---|---|
| Status | Accepted (Chapters [14](ch14.html) and [34](ch34.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [14](ch14.html) (Table 14.5; Section 14.8.1) and Chapter [34](ch34.html) (Table 34.6; Section 34.8.1); applied in 20 (Table 20.4), 45 (Table 45.5) and 46 (Section 46.8.1) |
| Enterprise One elements | C-03, C-07, C-18, TB-3, TB-7, AF-04, AF-13, AP-05 |

### Context

AP-05 requires sender-constrained tokens for high-value APIs and for all partner M2M access. Whoever holds a bearer token can use it until it expires. Two binding mechanisms are available: DPoP (RFC 9449), where the client signs a proof per request, and certificate-bound tokens over mutual TLS (RFC 8705).

### Decision

- **Public clients:** the customer mobile app (AF-04) uses DPoP with a non-exportable key, in the Secure Enclave or StrongBox where available. Access tokens last five minutes, and refresh tokens are DPoP-bound and rotated (Sections 14.8.1 and 46.8.1).
- **Partner M2M (AF-13, C-07, TB-7):** tokens are mTLS-bound (`cnf` `x5t#S256`) where mTLS reaches the gateway, and DPoP-bound otherwise (Table 34.6). Clients authenticate with `tls_client_auth` or `private_key_jwt`. Tokens last five minutes.
- **Enforcement:** C-18 checks the binding of every token that carries `cnf`, and payments APIs refuse unbound tokens altogether (Section 14.8.1).
- **Bearer tokens** are used only for low-value, short-lived or internal low-risk tokens (Tables 14.5 and 34.6).

### Rationale

DPoP needs no PKI, so it suits public clients that cannot hold certificates. mTLS reuses partners' PKI and binds at the transport layer, which suits server-to-server partners and FAPI 2.0 (Table 20.4). In both walkthroughs (Sections 14.5.3 and 34.5.3), a copied token replayed from elsewhere fails the binding check.

### Alternatives rejected

- **mTLS for the mobile app:** puts client certificates on customer devices.
- **DPoP for all partners:** discards their existing PKI and adds per-request signing.
- **Bearer tokens for partners:** contradicts AP-05.

### Consequences

C-18 keeps a DPoP `jti` replay cache and checks `htu` and `ath`. mTLS must reach the gateway end to end, because a load balancer that terminates it breaks bound tokens (Table 34.5). The partner CA trust store stays separate from the internal one (Section 34.8.1). Sender-constraining confines on-device malware to the device but does not stop it, so step-up and risk scoring remain (Section 14.5.3, failure branch 2). Web banking keeps tokens out of the browser altogether (ADR-021).

## ADR-007 — When Enterprise One uses mTLS (and when it does not) {#adr-007}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [31](ch31.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [31](ch31.html) (Table 31.5; Sections 31.7.3 and 31.8.1); applied in 34 (Section 34.8.1) and 36 (Section 36.8.1) |
| Enterprise One elements | C-18, C-21, C-22, C-24, C-25, C-26, C-28, TB-3, TB-4, TB-7, AF-11, AF-12, AF-13 |

### Context

Mutual TLS authenticates both peers with certificates. It is often mistaken for authorization. Chapter [31](ch31.html)'s correction is that a successful handshake proves only that the peer holds a key certified by a trusted CA: it says nothing about what the peer may do. Enterprise One runs a private PKI (C-25) with an offline root in the on-premises HSM pair (C-26).

### Decision

Enterprise One uses mTLS in these places:

- **East-west service calls (AF-12):** terminated at the mesh (C-21) with X.509-SVIDs from SPIRE (C-22, ADR-003), STRICT mesh-wide (Table 31.5; Section 36.8.1).
- **Partner systems (AF-13, TB-7):** terminated at the gateway C-18 (Table 31.5). Partner certificates come from each partner's own issuing CA and sit in a partner trust store that is separate from the internal one. Tokens are bound to the certificate (ADR-006).
- **Devices:** TPM-backed certificates from a device issuing CA that issues for client authentication only (Section 31.8.1).
- **On-premises workloads calling AWS (AF-11):** IAM Roles Anywhere with its own trust anchor (C-24).

Enterprise One does not use mTLS in these cases (Section 31.7.3):

- **As authorization.** The decision is made on the certificate's SAN or SPIFFE ID by explicit policy in the mesh, the service or the PDP.
- **For people in browsers.** People use passkeys (ADR-014).
- **With public Web PKI roots** for internal client authentication.
- **Where a platform token suffices,** such as workload federation into a cloud provider (Chapter [33](ch33.html)).

Certificate parameters (Table 31.5): a two-tier hierarchy. Leaf lifetimes are hours for SVIDs, 30 days for services and one year for TPM-backed devices with CRLs. Keys are ECDSA P-256 today.

### Rationale

Short-lived certificates remove most of the dependence on revocation. Every hop that terminates TLS loses the peer's identity, so termination happens at the mesh for east-west traffic and at the gateway for partners.

### Alternatives rejected

- **Pre-shared keys or bearer tokens between services:** they do not scale to thousands of peers and do not prove possession across a handshake (Section 31.7.2).
- **Raw public keys (RFC 7250):** used only between peers provisioned together; elsewhere they mean building a separate key distribution (Sections 31.7.2 and 31.7.3).

### Consequences

The gateway forwards the verified client identity over the mesh (Section 34.5.3). Certificate expiry (R-12) depends on automation: cert-manager (C-28), SPIRE and ACME. Internal mTLS adopts hybrid key agreement in ADR-020 wave 1.

## ADR-008 — Centralized vs distributed authorization; PDP deployment topology {#adr-008}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [27](ch27.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [27](ch27.html) (Sections 27.4.3, 27.4.7 and 27.8.1; Tables 27.2 and 27.4); placements from Chapter [26](ch26.html) (Table 26.2) |
| Enterprise One elements | C-14, C-15, C-16, C-18, C-19, C-21, C-29, C-38, AZ-01, AZ-02, AZ-06, AP-06, AP-07, AP-08 |

### Context

AP-06 sets the principle of central policy with distributed enforcement. This ADR records how Enterprise One applies it: where policy is authored, where it is evaluated, how enforcement points (PEPs) call decision points (PDPs), and what happens when no decision is available.

### Decision

- **Authoring is central.** The PAP (C-14) publishes signed bundles. Each PDP verifies bundle signatures against pinned keys, rejects older revisions (anti-rollback) and reports the revision it runs (Section 27.4.3).
- **Evaluation is distributed.** C-15 runs as replicas, either sidecars or node-local daemons, all with the same AuthZEN API. C-16 serves relationships as a policy information point (Section 27.8.1). The hottest paths embed the engine as a library with the same bundles (Section 27.7.3).
- **Enforcement is layered** (Figure 27.1). C-18 handles coarse admission (AZ-01), C-19 fronts workforce applications, the mesh C-21 decides workload to workload (AZ-06), and services make object-level decisions with the PDP (AZ-02).
- **Interface:** AuthZEN for PDP calls over the network, library calls for in-process engines (Table 27.4).
- **Fail modes:** the default is local fallback to the last good bundle, with a maximum bundle age of 24 hours. After that, payment and privileged routes fail closed. Writes and payments always fail closed, and customer views degrade to reads (Tables 27.2 and 27.4; AP-07).
- **Caching:** inputs are cached by default. Decisions are cached only for low-risk reads, with short lifetimes.
- **Evidence:** every PEP and PDP sends decision records to C-38 and on to C-29 (AP-08).

### Rationale

Each decision is made where the facts are (Section 27.7.2). The gateway has no knowledge of objects, which is the classic cause of BOLA. A central PDP fleet on every call would couple latency and availability to one service.

### Alternatives rejected

- **Authorization embedded in each service:** loses consistency and evidence.
- **Gateway-only authorization:** cannot make object-level decisions.
- **The mesh as the user-to-object PEP.**
- **A network PDP call on every high-volume read** (Section 27.7.3).

### Consequences

Bundle distribution and bundle age must be monitored. All layers must canonicalise paths and identifiers in the same way and propagate the same subject (Section 27.4.7). Each PIP grant widens the PDP's blast radius, so PDP service identities get read-only, field-limited access. Engine choice per decision class is ADR-009.

## ADR-009 — Policy engine selection per decision class (OPA, Cedar, ReBAC store) {#adr-009}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [26](ch26.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [26](ch26.html) (Table 26.4; Sections 26.7.3 and 26.8.1); applied in 27 (Section 27.8.1) |
| Enterprise One elements | C-14, C-15, C-16, C-18, C-21, C-26, AZ-02, AZ-03, AZ-10, AP-06 |

### Context

Under ADR-008, decisions are evaluated by C-15 replicas and by C-16. No single engine is best for every decision class. Rule engines handle conditions and relationship engines handle graphs, and among rule engines, analysability and generality pull in different directions.

### Decision

- **Cedar** for application authorization that needs analysis, such as AZ-02 in new Java and Rust services. It runs as in-process libraries. Cedar is the primary engine (Section 27.8.1).
- **OPA/Rego** as sidecars for existing services and for gateway and mesh integration through `ext_authz` (C-18, C-21). OPA is also used where one engine serves admission control or infrastructure-as-code checks, or where policies need arbitrary JSON data.
- **OpenFGA (C-16)** for relationship decisions: AZ-03 sharing and AZ-10 partner delegated administration, queried as a policy information point or directly. Thresholds, AAL, risk and amounts stay in a rule engine.
- **One interface:** both rule engines sit behind the same AuthZEN-shaped API. Bundles are signed with a KMS-held key (C-26) and verified against pinned keys.
- **Operation:** Enterprise One runs the engines itself (Section 26.8.1). Versions are pinned and new releases evaluated monthly. Upgrades are staged through non-production against shared decision tables, and security releases are fast-tracked (Table 26.4).

### Rationale

Cedar's schema validation and analysis tools can answer "can this policy ever permit X?", which auditors of payment policy ask. Rego's general-purpose power makes that question hard to answer (Section 26.7.3). Shipping a household-and-adviser graph into every bundle does not scale and goes stale, so global graphs belong in a relationship store.

### Alternatives rejected

- **One rule engine for everything:** Cedar is outside its design for admission control, and Rego cannot answer the analysis question.
- **Hand-written authorization libraries:** every team re-implements combining, defaults and logging (Section 26.7.2).
- **A rule engine for large relationship graphs**, or a relationship engine for attribute rules.

### Consequences

Running two rule engines is safe only with a common decision table that both must pass. Cedar's skip-on-error behaviour can turn an erroring `forbid` into a silent permit. CI must therefore enforce schema validation, and diagnostics must alert on evaluation errors, before any `forbid` over optional attributes is deployed (Section 26.7.3; Lab 14). The platform security team tracks advisories for OPA, Cedar and OpenFGA.

## ADR-010 — Cloud identity across AWS accounts and other clouds {#adr-010}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [58](ch58.html), 2026-11-24; independent review passed 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [58](ch58.html) (with 33) |
| Enterprise One elements | C-01, C-09, C-10, C-23, C-24, C-33, TB-5, AF-07, AF-10, AF-11, AF-14, AZ-07 |

### Context

Enterprise One runs multiple AWS accounts under AWS Organizations and uses Azure and Google Cloud for specific workloads (analytics export, a SaaS integration).

### Decision

Humans reach every cloud through C-01: AWS through IAM Identity Center (C-09), Azure natively in the Entra tenant, Google Cloud through Workforce Identity Federation trusting C-01. Workloads never hold cloud keys: EKS Pod Identity (IRSA only where required), IAM Roles Anywhere on premises, CI OIDC federation with exact subject conditions, and for cross-cloud access Entra federated identity credentials and Google Workload Identity Federation trusting the workload's Kubernetes or AWS identity. Organisation guardrails: SCPs and RCPs in AWS; policy-based key-creation bans in Azure and Google Cloud. Privileged cloud roles only through C-13 (AF-07).

### Rationale

One human identity and one lifecycle (FS-01, FS-08) for every cloud; no static keys to leak (AP-04; Snowflake 2024 and CircleCI 2023 show what leaked static credentials cost).

### Consequences

Each cloud's federation conditions must be exact (Lab 42 RA-20…RA-23); a C-01 outage affects human access to all clouds, so break-glass accounts exist per cloud (Chapter [60](ch60.html)).

## ADR-011 — Federation broker architecture for 500 partners; evaluation of OpenID Federation {#adr-011}

| Field | Value |
|---|---|
| Status | Accepted (Chapters [17](ch17.html) and [20](ch20.html), recorded 2026-11-24) for the broker architecture and membership of the national financial federation; OpenID Federation for the bilaterally onboarded partners Proposed — see Consequences |
| Date | 2026-11-24 |
| Decided in | Chapter [17](ch17.html) (Table 17.5; Sections 17.7.3 and 17.8.1) and Chapter [20](ch20.html) (Table 20.4; Sections 20.7.3 and 20.8.1); broker scope fixed by ADR-004 |
| Enterprise One elements | C-01, C-06, C-26, C-37, TB-7, AF-06, AZ-10, LF-08, AP-02, R-05 |

### Context

Users at 500 partner organisations sign in to Enterprise One's partner portals. Bilateral federation between every partner IdP and every application grows as n × m relationships. ADR-004 places the broker C-06 in front of partners only. Appendix A, §12 lists "OpenID Federation for partner trust at scale vs bilateral metadata" as open.

### Decision (accepted)

1. **Hub and spoke.** The Keycloak broker realm C-06 is the only entry point for partner identities. It translates every partner protocol to OIDC for internal applications. Each partner's configuration is kept as code: verified domains, metadata URL and signature checks, attribute release, role allowlist, `acr` cap, IdP-initiated policy and contacts. The target is FAL2 (Section 17.8.1).
2. **Accounts.** SCIM is used where deprovisioning must be immediate, and JIT provisioning only for low-risk portals. Accounts are linked by (issuer, subject), only by the user and with dual authentication. Sign-in is SP-initiated, with IdP-initiated sign-in per partner on request. Partner assurance is capped per partner, with local step-up for high-value actions (Table 17.5).
3. **Strategic SaaS** federates bilaterally with C-01 rather than through the broker (Section 17.7.3).
4. **Ecosystem membership.** Enterprise One joins a national financial federation as a leaf under its banking association's intermediate. C-06 resolves trust chains and caches them until they expire. New deployments use OpenID Federation 1.1. Trust marks are certification signals, not authorization. Federation entity keys are distinct from token-signing keys and are held in C-26 (Table 20.4; Section 20.8.1).

### Rationale

The broker keeps 500 external IdPs away from internal applications and gives Enterprise One a single cut point. Disabling a partner IdP at C-06 is the fastest containment lever (Chapter [56](ch56.html)).

### Alternatives rejected

- **Guest accounts in the workforce directory:** puts partners in the workforce breach domain (AP-02).
- **Local accounts per partner user:** duplicates credentials.
- **A broker in front of a handful of strategic SaaS applications** (Section 17.7.3).
- **Multilateral federation without an operator Enterprise One trusts.**

### Consequences

The broker is tier 0, with hardened administration, its own key custody and change control (Section 17.3.3), and a broker outage takes down every federated application, so Table 17.4 makes an active-active broker the mitigation. **Open (Proposed):** Chapter [20](ch20.html) recommends OpenID Federation for dynamic, multi-party ecosystems with an operator, and bilateral metadata for a handful of partners (Section 20.7.3). Neither chapter decides which side of that line Enterprise One's 500 bilaterally onboarded partners fall on. Appendix A, §12 and Table 64.5 keep the question open. Until it is decided, those partners keep per-partner metadata at C-06.

## ADR-012 — Service mesh data plane: sidecar vs ambient {#adr-012}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [36](ch36.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [36](ch36.html) (Table 36.3; Sections 36.7.3 and 36.8.1) |
| Enterprise One elements | C-15, C-20, C-21, C-22, TB-4, AF-12, AZ-06, AP-07 |

### Context

The mesh C-21 is Istio on every production cluster. In sidecar mode, an Envoy proxy in each pod enforces both layer-4 and layer-7 policy. In ambient mode, a per-node ztunnel carries mTLS and layer-4 authorization, and optional waypoint proxies per namespace or service enforce layer-7 policy. Appendix A, §12 left the choice of data plane open.

### Decision

The data plane depends on the policy each namespace needs (Table 36.3):

- **Ambient** for the channels and analytics namespaces, and in general for new namespaces whose policy is mostly layer 4.
- **Sidecar** for payments, and wherever per-pod layer-7 policy and mature tooling matter.

Table 36.3 dates the split to 2027.

Both modes share the rest of the design (Section 36.8.1):

- STRICT mTLS mesh-wide, with `allow-nothing` in every namespace.
- ALLOW policies generated from the service catalogue.
- Identities from SPIRE via SDS in trust domain `prod.enterprise-one.example` (ADR-003).
- CUSTOM `ext_authz` to the PDP C-15 for the few policies that need business context, failing closed for payments.

### Rationale

Ambient mode saves a proxy per pod where layer-4 identity rules are enough. Where most services need method, path or claim rules, every service needs a waypoint. The saving then shrinks, and the design gains a failure mode: layer-7 rules silently go unenforced on a service without a waypoint (Section 36.7.3). Payments need layer-7 rules throughout, so they keep sidecars.

### Alternatives rejected

- **Sidecars everywhere:** pays the per-pod resource cost even where layer-4 policy is enough.
- **Ambient everywhere:** payments would need a waypoint for every service.

### Consequences

The mesh runs both modes. CI flags layer-7 rules on ambient services that have no waypoint (Table 36.2), and admission policy requires either sidecar injection or ambient enrolment. Ambient components are tracked closely for advisories: ISTIO-SECURITY-2026-009 fixed ambient-mode bypasses in Istio 1.30.8 and 1.31.4 (Section 36.10.3). Object-level authorization stays in the services under either mode (ADR-008).

## ADR-013 — Secrets management: AWS Secrets Manager, Vault/OpenBao, External Secrets Operator {#adr-013}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [35](ch35.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [35](ch35.html) (Table 35.4; Sections 35.7.3 and 35.8.1); project decision D5 (`PROGRESS.md` §3) |
| Enterprise One elements | C-23, C-26, C-27, C-28, C-33, TB-9, AP-04, AP-09, R-06 |

### Context

AP-04 removes long-lived workload credentials wherever a platform-attested alternative exists (ADR-003, ADR-010). What remains still needs a store: database credentials, partner keys and legacy secrets. Project decision D5 (2026-11-12) made AWS Secrets Manager primary in AWS, with Vault in labs and a note on OpenBao compatibility.

### Decision

- **Eliminate first.** A store is for what cannot be federated (Section 35.7.3).
- **AWS workloads:** AWS Secrets Manager (C-27), with rotation functions for RDS and partner keys.
- **On premises and in labs:** OpenBao, for dynamic credentials.
- **Kubernetes distribution:** high-value credentials, such as payment and signing credentials, are read directly or through a CSI driver using workload identity. The External Secrets Operator (ESO) is used only for low-risk convenience secrets. Access is by workload identity only.
- **Static or dynamic:** dynamic credentials wherever the target supports user creation. Otherwise, rotated static credentials, with alternating users or dual secrets for anything whose consumers cache it.
- **Rotation:** on a schedule, and also on owner change, leak or incident.
- **CI/CD (C-33):** OIDC federation, environment-scoped secrets, pinned actions, and no secrets for pull requests from forks.
- **Inventory:** every secret has an entry in the NHI inventory with owner, consumers, rotation method and last rotation.

Key custody (KMS by default, HSM for offline roots and regulatory needs; Table 35.4) is recorded in ADR-022.

### Rationale

ESO copies secrets into Kubernetes Secrets, which widens exposure to etcd, to every principal that can `get` or `list` Secrets in the namespace, and to the node. Encrypted files in Git turn rotation into a commit and a redeploy. Rotating on a schedule before consumers can survive it causes outages, and outages end rotation programmes (Section 35.7.3).

### Alternatives rejected

- **SOPS or sealed secrets for credentials.**
- **ESO for high-value secrets.**
- **Single-user rotation for credentials whose consumers cache them.**
- **A dedicated HSM for every key.**

### Consequences

Two stores must be operated and audited. Consumers must re-read a secret when authentication fails. This ADR records Chapter [35](ch35.html)'s text, which differs from D5 in one respect: D5 named Vault for labs, while Chapter [35](ch35.html) names OpenBao for on-premises use and labs. Lab 25 implements the rotation logic in Python, because the authoring environment has no cluster (`labs/LAB_STRATEGY.md`).

## ADR-014 — Passkey strategy: synced passkeys for customers, device-bound for workforce, attestation policy {#adr-014}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [8](ch08.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [8](ch08.html) (Table 8.5; Sections 8.4.5 and 8.8.1); Appendix A, §5 |
| Enterprise One elements | C-01, C-03, C-05, C-08, TB-2W, TB-2C, TB-8, AF-04, AF-05, AZ-13, AP-03 |

### Context

AP-03 makes phishing-resistant authentication the default for the workforce, mandatory for privileged access, and offered to customers. Appendix A, §5 sets the targets: device-bound passkeys for employees, hardware security keys and AAL3 for privileged roles, and synced passkeys preferred for 2,000,000 customers.

### Decision

Section 8.8.1:

- **Customers (C-03, TB-2C):**
  - Keycloak's WebAuthn Passwordless Authenticator, with RP ID `enterprise-one.example`, `attestation: none` and user verification required.
  - Synced passkeys are accepted at AAL2.
  - Country brand sites use related origin requests rather than separate RP IDs.
  - Password plus OTP remains as a fallback during migration, with conditional mediation offering passkeys first.
  - Payment step-up asks for a passkey assertion with user verification (AF-05).
- **Workforce (C-01, TB-2W):** device-bound passkeys in the platform authenticator of managed devices for all staff. They replace push approval as the default.
- **Privileged administration (TB-8) and payment approval at or above 25,000 EUR (AZ-13; illustrative threshold):** device-bound, FIPS-validated security keys. Their `enterprise` or `direct` attestation is checked against an allow-list of AAGUIDs. Every administrator holds two keys.
- **Attestation policy:** `none` for consumers. Attestation is requested only where policy depends on the authenticator model, that is, for managed keys (Table 8.5).
- **Monitoring (C-05, C-08):** registrations, deletions, changes to the backup flags (BE/BS) and counter warnings are logged, and a registration immediately after account recovery raises an alert.

### Rationale

Synced passkeys typically return no attestation. Requiring it for customers would exclude users without improving phishing resistance (Section 8.4.5). On the workforce side, device-bound keys keep the credential on devices Enterprise One manages. Privileged and high-value approvals need hardware whose model can be verified.

### Alternatives rejected

- **Attestation for every user.**
- **Removing customer passwords immediately:** passwords are kept until passkey coverage is high, and the fallback is protected by step-up.
- **Hand-written relying-party code:** a maintained library is always used in production (Table 8.5).

### Consequences

The customer fallback stays phishable, which is credential debt (Table 62.3). Synced passkeys inherit the security of the sync provider. Hardware keys need logistics, and the AAGUID allow-list needs upkeep. Table 8.5's general guidance lists synced passkeys for "general staff". Enterprise One's choice of device-bound passkeys for all staff comes from Section 8.8.1 and Appendix A, §5.

## ADR-015 — How AI agents obtain delegated permissions {#adr-015}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [52](ch52.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [52](ch52.html) (Tables 52.2 and 52.4; Sections 52.7.2, 52.7.3 and 52.8.1); Chapter [28](ch28.html) (Section 28.5.3, flagship scenario FS-10; Section 28.8.1) |
| Enterprise One elements | C-03, C-11, C-15, C-17, C-22, C-34, C-35, TB-10, AF-15, AF-16, AZ-08, AZ-09, AZ-13, LF-10, AP-11, R-10, E1-A7 |

### Context

Enterprise One runs internal assistants for employees and a customer-facing support agent (E1-A7). AP-11 says agents are principals, never proxies of unlimited user power. The question is which subject an agent's token names, and how far the agent's authority reaches.

### Decision

- **Acting for a person:** delegation with an actor. The token's subject is the user and `act` names the agent. The agent's authority is the intersection of the user's rights, the user's consent, the agent's ceiling and policy (Table 52.2). C-17 performs the RFC 8693 token exchange and keeps consent records per user and per agent (Section 52.8.1).
- **System tasks with no human principal:** the agent acts on its own narrow, documented authority, with no invented "system user" as subject.
- **Impersonation:** never.
- **Agent identity:** SPIFFE IDs under `/agent/`, issued as SVIDs only after attestation that includes the image digest (C-22). No API keys and no client secrets.
- **Tokens:** per call or per task, five minutes at most. Delegation chains are limited to two actors, that is, one sub-agent (Table 52.4).
- **Human approval:** required for high-risk and irreversible actions.
- **Non-delegable decisions:** payment approval (AZ-13), privileged elevation (AZ-08) and access certification stay with humans, and the APIs enforce this as well.
- **Registry:** C-35, governed by C-11, records owner, purpose, ceiling, risk tier, image and model versions, and review dates. An agent is suspended when its owner leaves (LF-10).
- **Customer-facing agent (AF-16):** consent and step-up per FS-10 (Chapter [28](ch28.html)).

### Rationale

A service account loses three things: the delegating human, the scope of the task and accountability (Section 52.7.2). Impersonation makes the agent's actions indistinguishable from the person's and gives the agent the person's full power.

### Alternatives rejected

- **Agent as a service account.**
- **Impersonation.**
- **Per-agent OAuth clients with long-lived secrets:** secrets in an agent's environment are one prompt away from disclosure.
- **Unbounded multi-agent chains.**

### Consequences

Every task adds token exchange load at C-17, and a consent store has to be run. Approvals bring a risk of approval fatigue. Enforcement happens at the MCP gateway (ADR-016) and also at the APIs for money and data, which leaves two policies to keep aligned (Table 52.4).

## ADR-016 — MCP gateway as the enforcement point for agent tool access {#adr-016}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [52A](ch52a.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [52A](ch52a.html) (Table 52A.3; Sections 52A.7.3 and 52A.8.1); enforcement point in Chapter [52](ch52.html) (Table 52.4) |
| Enterprise One elements | C-01, C-11, C-15, C-17, C-34, C-35, C-38, TB-10, AF-17, AZ-09, AP-11, R-10 |

### Context

Agents reach tools through the Model Context Protocol (MCP): internal servers, vendors' servers, and partner agents over agent-to-agent (A2A) protocols. Without one enforcement point, each agent host would make its own decisions about which tools exist, which token goes downstream and what is logged. ADR-015 fixes how agents obtain authority; this ADR fixes where that authority is enforced.

### Decision

- **Topology:** the MCP gateway C-34 is the only path from agent hosts (C-35) to MCP servers, for all enterprise traffic (Table 52A.3). The agent sandbox (TB-10) allows egress only to C-34 and the model endpoint (Section 52.8.1).
- **Gateway functions (Section 52A.8.1):**
  - acts as an OAuth resource server with RFC 9728 metadata;
  - defends against DNS rebinding;
  - pins the protocol version;
  - admits tools only after human review, with hash pinning and run-time filtering;
  - takes AZ-09 decisions from C-15;
  - exchanges a token at C-17 for every downstream call (token passthrough is forbidden);
  - logs every decision to C-38.
- **Client registration:** first-party assistants are pre-registered at C-01. Third-party clients use Client ID Metadata Documents (CIMD) with a domain allow-list. Dynamic client registration is used only for legacy servers.
- **External servers used by the workforce:** enterprise-managed authorization through ID-JAGs from C-01, with group-based policy governed by C-11. Customers give per-user consent instead.
- **Partner agents (A2A):** registered per partner and per contract, with sender-constrained tokens. Signed Agent Cards are checked against the partner registry.
- **Local MCP servers:** not allowed on managed endpoints, except for an approved developer set with local authentication and Host and Origin checks.

### Rationale

One gateway gives a single place for tool admission, per-call policy, token exchange and evidence. The APIs still check money and data themselves (Table 52.4), so the gateway is not the only line of defence.

### Alternatives rejected

- **Direct client-to-server connections.**
- **Token passthrough.**
- **Per-user consent for workforce use of vendor servers:** access would no longer follow IGA or be revoked centrally.
- **STDIO servers from unreviewed packages on employee machines.**
- **MCP for an internal tool used by one service:** the service calls the API directly with workload identity and transaction tokens (Section 52A.7.3).

### Consequences

The gateway adds latency and an operations burden, and token exchange adds load at C-17. Tools must be reviewed before admission. Policy at C-34 and checks at the APIs must be kept aligned.

## ADR-017 — Continuous access evaluation via SSF/CAEP across IdPs and SaaS {#adr-017}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [40A](ch40a.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [40A](ch40a.html) (Table 40A.4; Sections 40A.7.3 and 40A.8.1); applied in 28 (Section 28.8.1) and 56 (Section 56.4.3) |
| Enterprise One elements | C-01, C-03, C-05, C-11, C-18, C-19, C-26, C-29, C-30, C-31, AZ-12, LF-03, AP-08 |

### Context

Sessions and tokens outlive the conditions under which they were issued. Examples are a leaver, a non-compliant device, a raised risk level or a revoked share. AZ-12 requires sessions to be re-evaluated continuously. AP-08 requires relevant identity events to be shared through the Shared Signals Framework (SSF).

### Decision

- **Topology:** the hub C-30 runs inside the enterprise, highly available in two Regions. It fans events out and translates subjects. Point-to-point streams are used only where a single vendor is involved.
- **Transmitters into the hub:** C-01, C-03, C-11, C-31, C-05 and C-29.
- **Receivers:** C-19, C-18, the customer BFFs, eight SaaS tenants and two partner applications (counts illustrative; Section 40A.8.1).
- **Streams:** one per receiver. External receivers use `default_subjects: NONE`. C-11 adds a subject when it provisions the identity to the receiver and removes it at deprovisioning.
- **Delivery and subjects:** push where the receiver can expose an endpoint, poll behind strict firewalls. Subjects are `iss_sub` internally, the vendor's account key externally, and complex subjects for device and session events (Table 40A.4).
- **Management API:** OAuth with asymmetric client authentication.
- **Events:**
  - CAEP `session-revoked`, `credential-change`, `device-compliance-change`, `risk-level-change` and `assurance-level-change`.
  - RISC `account-disabled`, `account-enabled`, `account-purged`, and `credential-compromise` for customers.
  - Leavers get both CAEP and RISC events.
  - The stream also carries an Enterprise One-defined key-revoked event, which is not a CAEP event type (Section 56.4.3; Appendix A, §13).
- **Keys:** the hub signs with keys in KMS (C-26), rotated with overlap, and publishes its JWKS.

### Rationale

SSF is the cross-vendor transport for security events. Proprietary webhooks need different formats and security for each vendor, and vendor continuous access evaluation works only inside one ecosystem (Section 40A.7.2).

### Alternatives rejected

- **Proprietary webhooks or a single vendor's continuous access evaluation.**
- **SSF for provisioning:** SCIM covers it (Chapter [19](ch19.html)).
- **SSF for high-volume telemetry:** that belongs in C-38 and C-29.

### Consequences

SSF is not guaranteed delivery, so bounded session and token lifetimes remain the backstop (Section 40A.7.3). A receiver that cannot act on an event gets shorter lifetimes or a PEP in front of it. The hub is a critical component and a key holder. Events about people are personal data, so a subject is added only where there is a basis for sharing it. Each stream is verified every 15 minutes.

## ADR-018 — Privileged access model: JIT elevation, AAL3, break-glass {#adr-018}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [43](ch43.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [43](ch43.html) (Table 43.4; Sections 43.4.8, 43.7.3 and 43.8.1); applied in 8 (Section 8.8.1) and 60 (Section 60.4.10) |
| Enterprise One elements | C-01, C-09, C-10, C-13, C-26, C-29, TB-8, AF-07, AZ-08, AP-03, R-08 |

### Context

About 300 privileged administrators (E1-A6) control the directory, the IdPs, AWS, clusters, databases, PAM, IGA and KMS. Standing privilege turns every administrator compromise into a control-plane compromise (R-08). Appendix A, §5 sets AAL3 and hardware security keys for privileged roles.

### Decision

- **Zero standing privilege** for human control-plane administrators. Every human privileged role is held as an eligibility (Section 43.8.1).
- **Activation:**
  - AAL3 from privileged access workstations (PAWs), with FIPS-validated security keys (ADR-014).
  - Control-plane roles need approval. Operational roles are self-activated with an alert.
  - Maximum durations are 2–8 hours by role (illustrative).
- **Credentials:** injected where protocols allow, and ephemeral certificates (such as SSH certificates) where supported.
- **Cloud:**
  - Native just-in-time mechanisms, orchestrated and logged by C-13. AWS permission sets are assigned through groups that C-13 toggles (C-09).
  - Session durations are no longer than the activation maximum, and a deny-policy action allows early revocation.
  - AWS root users are sealed (break-glass only).
- **Sessions:** every control-plane and production-data session is recorded, to append-only storage and signed with a KMS key. Routine roles get command allow-lists, and full shells need dual approval (Table 43.4).
- **Break-glass accounts (Section 43.4.8):**
  - Two per control plane (IdP tenant and AWS organisation), independent of the systems they recover.
  - Hardware keys and credentials sealed in two safes held by different custodians.
  - Any sign-in raises a critical alert, and every use is reviewed within 24 hours.
  - Credentials are rotated and resealed after use.
- **Emergency activation** inside C-13, for when PAM works but no approver is reachable: a one-hour grant without approval, with a critical alert and a review within 24 hours.
- **Resilience:** C-13 runs in two Regions. Because PAM is itself tier 0, break-glass stays independent of it.

### Rationale

Just-in-time eligibility removes the standing target. AAL3 on PAWs removes phishable elevation. Native cloud mechanisms keep the tooling and audit of each cloud intact (Section 43.7.3).

### Alternatives rejected

- **Standing privilege.**
- **Showing passwords to administrators.**
- **A PAM proxy in front of cloud control planes:** it breaks tooling and duplicates native audit.
- **Approval for every on-call activation:** it trains people to use break-glass.
- **Single-holder break-glass custody.**

### Consequences

Control-plane work depends on approvers being available. Recording raises storage and privacy obligations. Break-glass access is tested quarterly (Sections 43.4.8, 43.8.1 and 60.4.10; Table 60.5).

## ADR-019 — CIAM multi-region topology {#adr-019}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [60](ch60.html), 2026-11-24; independent review passed 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [60](ch60.html) |
| Enterprise One elements | C-03, C-04, C-26, E1-A2, LF-09 |

### Context

C-03 serves 2,000,000 customers in two AWS Regions (E1-A2); Appendix A, §12 left active-active vs active-passive open. Peak ~60 authentications/s sustained, ~250/s burst (§1.3, illustrative).

### Options considered

1. Active-passive, signing keys only in Region A. 2. Active-passive, a published signing key per Region, asynchronous session replication. 3. Active-active with replicated sessions and capacity for a re-authentication storm.

### Decision

Option 3 for the token and session tier, with a published, Region-local signing key per Region (both in the JWKS), asynchronous replication of the credential store with conflict rules, and capacity sized for a 30-minute re-authentication of daily active users (Lab 45 capacity test).

### Rationale

Option 1 cannot issue tokens after failover (Lab 45). Option 2 loses in-flight sessions and depends on a correct failover decision under pressure. Payments availability obligations (E1-A1) justify the cost of option 3.

### Consequences

Two keys trusted by every relying party; key compromise in one Region requires removing only that key; data residency of the credential store must allow replication; cost roughly doubles the C-03 tier.

## ADR-020 — Post-quantum migration sequencing {#adr-020}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [60A](ch60a.html), 2026-11-24; independent review passed 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [60A](ch60a.html) |
| Enterprise One elements | C-18, C-21, C-25, C-26, C-01, C-03, C-07, C-22, AP-10 |

### Context

FIPS 203/204/205 are final (August 2024); hybrid ML-KEM key agreement for TLS 1.3 is RFC 10024 (August 2026); ML-DSA certificate identifiers RFC 9881, composite ML-DSA RFC 10073, ML-DSA for JOSE/COSE RFC 9964. FN-DSA (FIPS 206) had no public draft at research date. NIST IR 8547 deprecates quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035.

### Decision

Wave 1 (now): hybrid X25519MLKEM768 key agreement on TB-0 edge TLS and internal mTLS where libraries allow, hybrid-required on internal paths. Wave 2: long-lived trust anchors (offline root, code signing) move to ML-DSA or composite certificates once HSM firmware supports them. Wave 3: short-lived token and assertion signing (C-01, C-03, C-07, SAML) when relying-party libraries accept ML-DSA; until then classical with crypto-agile configuration. FN-DSA not used before FIPS 206 is final.

### Rationale

Harvest-now-decrypt-later threatens confidentiality of recorded traffic today; signatures are only at risk while the signed object is trusted, so short-lived tokens are last (Lab 41 classification).

### Consequences

Inventory maintained (AP-10); handshake and certificate sizes grow (Lab 41: ~11.9 kB chain); JWTs grow to ~4.5 kB with ML-DSA-65, which affects headers and cookies; HSM procurement gate.

## ADR-021 — Session architecture for SPAs: BFF as default {#adr-021}

| Field | Value |
|---|---|
| Status | Accepted (Chapter [46](ch46.html), recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter [46](ch46.html) (Table 46.5; Sections 46.7.3 and 46.8.1); applied in 14 (Section 14.8.1) |
| Enterprise One elements | C-01, C-03, C-06, C-30, TB-2C, AF-04, AF-06 |

### Context

A single-page application (SPA) that holds tokens in the browser exposes them to any script that runs in the page. RFC 10017 describes three architectures for browser-based apps: a backend-for-frontend (BFF), a token-mediating backend, and a browser-based public client. Web banking handles personal data and payments.

### Decision

- **Default:** a BFF for business, sensitive or personal-data SPAs. The browser-based public client (code with PKCE, short-lived access tokens, rotated refresh tokens) is kept for low-risk public SPAs with no personal data (Table 46.5; Section 46.7.3).
- **Web banking (Section 46.8.1):**
  - An SPA plus a BFF in each Region, on the application's own origin.
  - The BFF is a confidential client of C-03, using Private Key JWT and PAR, and tokens never reach the browser (Section 14.8.1).
  - The session store is replicated across zones.
  - Cookies use the `__Host-` prefix, with Device Bound Session Credentials (DBSC) where browsers support it.
  - A strict Content Security Policy (CSP) allows no third-party script on authenticated pages.
  - Logout revokes tokens and performs RP-initiated logout.
- **Partner web portals:** the BFF pattern via the federation broker C-06 (Chapter [48](ch48.html)).
- **Scope:** server-rendered applications are already confidential clients and get no BFF. The mobile app stays a public client with DPoP (ADR-006).

### Rationale

DPoP in a browser prevents a stolen token from being replayed elsewhere. It does not prevent misuse from inside the page, so when the concern is cross-site scripting (XSS), the tokens must stay out of the browser (Section 46.7.3). Customer BFFs are also Shared Signals receivers (Section 40A.8.1; ADR-017).

### Alternatives rejected

- **A browser-based public client for sensitive applications.**
- **A token-mediating backend:** it keeps the refresh token but still hands access tokens to the browser (Section 46.4.3).
- **DPoP in the browser as the XSS defence.**

### Consequences

Each BFF is a stateful server and adds a hop. The cookie session needs CSRF defences at the BFF, and its CSRF refusals are monitored by origin (Section 46.8.2). A BFF that returns the access token to the SPA "for convenience" is a common mistake: it turns the BFF into a token-mediating backend (Section 46.6.2).

## ADR-022 — Signing-key custody and rotation for IdPs {#adr-022}

| Field | Value |
|---|---|
| Status | Accepted (Chapters [35](ch35.html), [56](ch56.html) and [60](ch60.html), recorded 2026-11-24; custody of the Keycloak issuers' keys decided 2026-12-02) |
| Date | 2026-11-24 |
| Decided in | Chapter [35](ch35.html) (Table 35.4; Section 35.8.1), Chapter [56](ch56.html) (Section 56.4.3; Table 56.5), Chapter [60](ch60.html) (Sections 60.4.2, 60.4.5 and 60.4.6; Table 60.5); key inventory in Chapter [4A](ch04a.html) (Table 4A.6) |
| Enterprise One elements | C-01, C-03, C-07, C-25, C-26, C-30, TB-9, LF-09, R-04, AP-09, AP-10 |

### Context

AP-09 makes key custody a separate trust boundary (TB-9): signing keys and CA keys live in HSM/KMS, with dual control for roots. Compromise of an IdP's signing key (R-04) produces valid tokens for anyone until relying parties stop trusting that key. Enterprise One has three kinds of issuer key:

- vendor-held keys: C-01, Entra ID;
- self-operated Keycloak issuers: C-03 and C-07;
- PKI keys: C-25.

### Decision (accepted)

- **Custody tiers:** KMS by default, HSM for offline roots and regulatory needs (Table 35.4). The offline root sits in the HSM pair under dual control. Key administrators are separate from key users, and key usage is logged to the SIEM (Section 35.8.1).
- **Keycloak issuers (C-03, C-07):** their signing keys stay in Keycloak's key providers, an accepted exception to signing in custody (Table 4A.6, Section 4A.8.1). Keycloak has no built-in HSM or KMS key provider; HSM vendors supply key-provider plugins, and adopting one would close the exception. Compensating controls: administrative separation, database encryption under C-26 keys and signing-log reconciliation (Chapter [57](ch57.html)).
- **Placement:** each Region has its own published signing key for C-03, generated by that Region's key provider and excluded from cross-Region replication; no shared key is used (Table 60.5; ADR-019).
- **Scheduled rotation (LF-09)** follows publish, wait, sign, wait, retire (Section 60.4.6):
  - Relying parties cache JWKS for at most one hour.
  - Enterprise One waits 24 hours before signing with a new key, and removes the old key after the longest token lifetime plus a margin of 24 hours.
  - JWT keys rotate every 90 days (illustrative). SAML certificates rotate annually, with the next certificate published in metadata 30 days ahead.
- **Emergency rotation (Section 56.4.3; Table 56.5):**
  - The new key is activated and the compromised key unpublished in the same change, with no overlap.
  - An Enterprise One-defined key-revoked event goes to subscribed relying parties over SSF (ADR-017).
  - The relying-party inventory is worked through for those that cache key sets.
- **Vendor-held keys (C-01):** the vendor rolls them. Enterprise One's relying parties pin the issuer, refresh keys from metadata and alert on new `kid`s (Table 4A.6).
- **Inventory:** every key has an entry with owner, purpose, algorithm, location, schedule, consumers and emergency procedure (Section 60.4.5; AP-10). This inventory is the basis of ADR-020's waves.

### Rationale

Region-local keys let a compromise in one Region be contained by unpublishing one key (Section 60.4.2). Publishing before signing avoids rejections by relying parties whose caches are stale (Lab 45).

### Consequences

Every relying party trusts two C-03 keys. Rotation must be automated and the next-key state monitored. Post-quantum token signing follows ADR-020 wave 3.

**Reopening condition:** adopt an HSM key-provider plugin, and move the Keycloak issuers' keys into C-26, when a supported plugin covers the Keycloak version in use and the ES256 and RS256 algorithms the relying parties need.
