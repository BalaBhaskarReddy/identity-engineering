# Appendix A — Enterprise One reference architecture

The complete enterprise architecture used throughout the book: the organization, its principles, components, identity categories, trust boundaries, the authentication, authorization and lifecycle flow catalogues, deployment, risks and the record of how the architecture was refined chapter by chapter. Chapters refer to its identifiers (C-, AP-, AF-, AZ-, LF-, TB-, R-); the nine canonical views are in [Appendix B](canonical.html). Values such as counts, account numbers and names are illustrative.


Enterprise One is the fictional but realistic organization used throughout the book. This appendix is the baseline; chapters refine it, and every refinement is recorded in §13. Chapter [64](ch64.html) assembles the complete architecture.

A conceptual diagram of the organisation is the starting point. It is **conceptual, not prescriptive**: this document separates *logical roles* from *deployable services*, adds trust boundaries, and names the identity flows that later chapters specify in detail.

---

## 1. Organization profile

### 1.1 Given

| Attribute | Value |
|---|---|
| Employees | 10,000 |
| External customers | 2,000,000 |
| Business partners (organizations) | 500 |
| Internal applications | 300 |
| Externally exposed APIs | 100 |
| Microservices | 200 |
| Cloud | Multiple AWS accounts; multiple Amazon EKS clusters |
| On-premises | Hybrid infrastructure; Active Directory |
| Identity | Cloud identity; centralized identity governance; privileged administrators |
| Automation | CI/CD automation; third-party integrations |
| AI | AI agents accessing enterprise services |

### 1.2 Assumptions

| # | Assumption | Why it is needed |
|---|---|---|
| E1-A1 | **Accepted (decision D2, 2026-11-12):** Enterprise One is a regulated financial-services organization offering retail payments and lending, with card data in scope of PCI DSS and with obligations under strong-customer-authentication and operational-resilience regulation. | Makes FAPI 2.0 (Ch [20](ch20.html)), SCA and step-up (Ch [7](ch07.html)), audit evidence (Ch [42](ch42.html), [55](ch55.html)) and regulatory mapping (Ch [61](ch61.html)) concrete. If not approved, Enterprise One becomes a generic multinational and these chapters use a payments partner as the regulated example. |
| E1-A2 | Two AWS Regions are used: **Region A** (primary) and **Region B** (secondary/DR). Labs take the Region as a variable. | Multi-region identity (Ch [47](ch47.html), [60](ch60.html)). |
| E1-A3 | Two on-premises data centres host the AD forest, legacy applications, mainframe-adjacent systems and an HSM pair. Connectivity to AWS is via dedicated links with an encrypted VPN backup. | Hybrid identity (Ch [18](ch18.html), [44](ch44.html)); key custody (Ch [35](ch35.html)). |
| E1-A4 | A cloud HR system is the authoritative source for workforce identities. | Joiner-mover-leaver (Ch [41](ch41.html)). |
| E1-A5 | Workforce endpoints: about 11,000 managed laptops and 6,000 managed mobile devices, enrolled in a UEM platform. | Device identity (Ch [31A](ch31a.html)), device posture (Ch [40](ch40.html)). |
| E1-A6 | About 300 privileged administrators across directory, cloud, platform, database, network and security functions. | PAM sizing (Ch [43](ch43.html)). |
| E1-A7 | AI agents: (a) internal employee assistants calling enterprise tools; (b) a customer-facing support agent that can act on a customer's account with consent; (c) partner-operated agents calling Enterprise One APIs. | Agent identity cases (Ch [52](ch52.html), [52A](ch52a.html)). |

### 1.3 Planning-capacity assumptions (illustrative, for Chapter [60](ch60.html))

| Metric | Assumption |
|---|---|
| Customer daily active users | ~20% of customers (~400,000/day) |
| Peak customer authentications | ~60 per second (sustained peak hour), ~250 per second burst |
| Peak external API requests | ~8,000 per second across 100 APIs |
| Workforce authentications | ~40,000 per day (including SSO renewals) |
| Workload credentials | 200 services × replicas (~2,000 pods in production); X.509-SVIDs rotated well before expiry (SPIRE rotates at half-life by default) |
| Machine-to-machine token issuance | ~300 per second peak |

---

## 2. Architecture principles

| ID | Principle | Consequence |
|---|---|---|
| AP-01 | **Identity is the control plane.** Every access path, human or non-human, is authenticated and authorized explicitly. | No network-location-based trust (Part VI). |
| AP-02 | **Separate identity planes for separate populations.** Workforce, customer and partner identities are managed in separate administrative domains with separate failure and breach domains. | CIAM is not the workforce IdP; partners federate through a broker. |
| AP-03 | **Phishing-resistant authentication by default** for the workforce and mandatory for privileged access; passkeys offered to customers with risk-based step-up. | WebAuthn/passkeys (Ch [8](ch08.html)); AAL targets (§5). |
| AP-04 | **No long-lived credentials for workloads** where a platform-attested, short-lived alternative exists. | SPIFFE/SPIRE, EKS Pod Identity, IAM Roles Anywhere, workload federation for CI/CD (Part V). |
| AP-05 | **Sender-constrained tokens** for high-value APIs and all partner M2M access. | DPoP or mTLS-bound tokens (Ch [14](ch14.html)). |
| AP-06 | **Central policy, distributed enforcement.** Policies are authored and governed centrally and evaluated close to the resource. | PDP replicas/sidecars with policy bundles (Ch [26](ch26.html)–[27](ch27.html)). |
| AP-07 | **Explicit fail modes.** Every enforcement point documents fail-open or fail-closed behaviour; privileged and payment paths fail closed. | Ch [27](ch27.html), Ch 60. |
| AP-08 | **Everything emits identity telemetry** in a common schema to the SIEM/ITDR platform, and shares relevant events via SSF. | Ch [40A](ch40a.html), 55. |
| AP-09 | **Key custody is a separate trust boundary.** Signing keys and CA keys live in HSM/KMS with dual control for roots. | Ch [31](ch31.html), [35](ch35.html), 56. |
| AP-10 | **Crypto-agile by design.** Algorithms are configuration, not code; an inventory of keys and algorithms is maintained. | Ch [4A](ch04a.html), [60](ch60.html)A. |
| AP-11 | **Agents are principals, never proxies of unlimited user power.** An agent acts with its own identity plus a bounded, auditable delegation from a human or organization. | Ch [52](ch52.html), [52](ch52.html)A. |

---

## 3. Logical architecture

### 3.1 Refined logical view

Figure A.1 refines that conceptual diagram. Nodes are **logical roles**; §4 maps them to deployable services. Subgraphs are trust boundaries (§6).

For an overview, read canonical diagram [CD-1 in Appendix B](canonical.html#cd-1-enterprise-identity-ecosystem) first: it draws this architecture in the book's figure style. Figure A.1 is the detailed baseline with every logical role; hover over, tap or tab to a box to trace its connections.

```mermaid
flowchart TB
    subgraph EXT["External principals"]
        EMP["Employees and contractors"]
        CUST["Customers"]
        PART["Partner users and partner systems"]
        PAGT["Partner-operated AI agents"]
    end

    subgraph TB0["TB-0 Internet edge"]
        EDGE["CDN, WAF and DDoS protection"]
        APIGW["API gateway - PEP coarse"]
        IAP["Identity-aware access proxy - workforce"]
    end

    subgraph TB2W["TB-2W Workforce identity plane"]
        WIDP["Workforce IdP and OP"]
        WMFA["Phishing-resistant MFA and passkeys"]
        DIR["Directory: AD and cloud directory"]
        IGA["Identity governance - IGA and CIEM"]
    end

    subgraph TB2C["TB-2C Customer identity plane"]
        CIAM["Customer IdP, OP and AS"]
        CMFA["Passkeys, OTP and risk engine"]
        CSTORE["Customer identity store"]
    end

    subgraph TB7["TB-7 Partner federation"]
        BROKER["Federation broker"]
        M2MAS["M2M authorization server"]
    end

    subgraph TB8["TB-8 Privileged administration plane"]
        PAM["PAM: vault, JIT elevation, session recording"]
        BG["Break-glass procedure"]
    end

    subgraph AUTHZ["Authorization platform"]
        PAP["Policy administration and policy repo"]
        PDP["Policy decision service - PDP"]
        REBAC["Relationship store - ReBAC"]
        TXS["Token exchange and transaction token service"]
    end

    subgraph TB4["TB-4 Runtime trust domains - EKS and mesh"]
        MESH["Service mesh data plane - PEP fine"]
        SVC["Microservices"]
        SPIRE["SPIRE server and agents"]
        AGT["Enterprise AI agents and MCP gateway"]
    end

    subgraph TB6["TB-6 On-premises"]
        LEGACY["Legacy applications - Kerberos, LDAP, SAML"]
        ONPREMWL["On-premises workloads"]
    end

    subgraph TB9["TB-9 Key custody"]
        HSM["HSM and cloud KMS"]
        PKI["Private PKI - root and issuing CAs"]
        SECRETS["Secrets management"]
    end

    subgraph SECOPS["Security operations"]
        SIEM["SIEM and ITDR"]
        SSF["Shared Signals transmitter and receiver"]
    end

    AWSIAM["AWS IAM, STS and IAM Identity Center - per-account TB-5"]

    EMP --> IAP
    EMP --> WIDP
    CUST --> EDGE --> CIAM
    PART --> BROKER
    PAGT --> M2MAS
    BROKER --> WIDP
    BROKER --> CIAM
    WIDP --> WMFA
    WIDP --> DIR
    IGA --> DIR
    IGA --> WIDP
    CIAM --> CMFA
    CIAM --> CSTORE
    EDGE --> APIGW
    APIGW --> PDP
    APIGW --> SVC
    IAP --> LEGACY
    IAP --> SVC
    MESH --> SVC
    MESH --> PDP
    PDP --> PAP
    PDP --> REBAC
    SVC --> TXS
    AGT --> TXS
    AGT --> MESH
    SPIRE --> MESH
    PKI --> SPIRE
    HSM --> PKI
    SECRETS --> SVC
    ONPREMWL --> AWSIAM
    SVC --> AWSIAM
    WIDP --> AWSIAM
    PAM --> AWSIAM
    PAM --> DIR
    WIDP --> SIEM
    CIAM --> SIEM
    PDP --> SIEM
    PAM --> SIEM
    SSF --> WIDP
    SSF --> CIAM
    SIEM --> SSF
```
<!-- html-figure: appa-mmd-1 -->

*Figure A.1 — Enterprise One logical architecture (baseline). Nodes are logical roles; subgraphs are trust boundaries. Not all edges are shown; the flow catalogues in §7 and §8 are authoritative.*

### 3.2 Changes from the conceptual diagram, and why

| Change | Rationale |
|---|---|
| Single "Identity Provider" split into **workforce IdP** and **customer IdP (CIAM)** | AP-02: separate breach domains, different assurance, scale and privacy requirements. |
| **Federation broker** connects partners to *both* planes | Partners include partner employees (workforce-like access to B2B portals) and partner systems; brokering isolates 500 heterogeneous IdPs from internal applications (Ch [17](ch17.html)). |
| **M2M authorization server** added | Partner systems and partner agents use client credentials with strong client authentication, not user federation (Ch [34](ch34.html)). |
| PEP shown in **two places**: API gateway (coarse) and service mesh/service (fine) | Gateways cannot see resource-level context; fine-grained decisions happen near the data (Ch [27](ch27.html), [45](ch45.html)). |
| **Token exchange and transaction token service** added | Identity propagation through call chains and for agents (Ch [15](ch15.html), [30](ch30.html), [52](ch52.html)). |
| **SPIRE** issues workload identities; **PKI** is upstream of SPIRE | The conceptual "Machines → PKI" edge is refined: workloads obtain SVIDs by attestation, not by requesting certificates directly (Ch [32](ch32.html)). |
| **AWS IAM/STS** shown as a per-account trust boundary | AWS authorization is evaluated by AWS in each account; Enterprise One federates into it (Ch [33](ch33.html), [58](ch58.html)). |
| **Shared Signals** added to security operations | Session revocation and risk events flow between IdPs, SaaS and ITDR (Ch [40A](ch40a.html)). |
| **Identity-aware access proxy** added for workforce access to legacy and internal web apps | Zero Trust access without VPN-based network trust (Ch [39](ch39.html)). |

---

## 4. Component inventory

Logical role → reference deployable service. The **reference choice** is what the book's labs and reference implementation use; it is not a product recommendation, and alternatives are evaluated in the owning chapter. "L/D" indicates whether the component is a **L**ogical role only, a separately **D**eployable service, or both.

| ID | Component | L/D | Logical role(s) | Reference choice (labs/reference impl.) | Realistic alternatives | Zone | Owner chapter |
|---|---|---|---|---|---|---|---|
| C-01 | Workforce IdP / OP | D | IdP, OP, SAML IdP | Microsoft Entra ID (workforce); Keycloak in local labs | Okta, Ping, Google Workspace | TB-2W | 16, 17, 44 |
| C-02 | On-premises directory | D | Directory, KDC | Active Directory (Samba AD DC in labs) | — | TB-6 | 18, 44 |
| C-03 | Customer IdP / OP / AS (CIAM) | D | IdP, OP, AS | Keycloak on EKS | Commercial CIAM services | TB-2C | 13–16 |
| C-04 | Customer identity store | D | Credential store, profile store | PostgreSQL (Keycloak backing store) | Managed CIAM store | TB-2C | 6, 60 |
| C-05 | Risk engine | D/L | PIP for authentication | Rules + signals service (lab), IdP built-in risk | Vendor fraud platforms | TB-2C | 7, 40 |
| C-06 | Federation broker | D | RP to partner IdPs, IdP to internal apps | Keycloak broker realm | Entra External ID, commercial brokers | TB-7 | 17 |
| C-07 | M2M authorization server | D/L | AS for client credentials | Keycloak (dedicated realm) | Cloud provider AS | TB-7 | 34 |
| C-08 | MFA and passkey services | L | Authenticator verification | IdP-native WebAuthn and OTP | — | TB-2W / TB-2C | 7, 8 |
| C-09 | AWS IAM Identity Center | D | Federation into AWS accounts | AWS IAM Identity Center federated from C-01 | Direct SAML/OIDC federation per account | TB-5 | 33, 58 |
| C-10 | AWS IAM / STS | D | AS-like credential issuer; PDP for AWS APIs | AWS IAM, STS | — | TB-5 | 33 |
| C-11 | IGA platform | D | Governance, certification, CIEM | Modelled in labs (SCIM + workflow); product-neutral | Commercial IGA | TB-2W | 41, 42 |
| C-12 | HR system | D | Authoritative source | Simulated HRIS (labs) | — | External SaaS | 41 |
| C-13 | PAM platform | D | Vault, JIT elevation, session recording | Lab: Vault + JIT workflow; product-neutral | Commercial PAM | TB-8 | 43 |
| C-14 | Policy administration | D | PAP | Git repository + CI policy pipeline | Vendor PAP | AUTHZ | 25 |
| C-15 | Policy decision service | D | PDP (AuthZEN interface) | OPA (Rego) and Cedar | Commercial PDPs | AUTHZ | 26, 27 |
| C-16 | Relationship store | D | ReBAC PDP/PIP | OpenFGA | SpiceDB | AUTHZ | 24 |
| C-17 | Token exchange / Txn-Token service | D | AS (token exchange), TTS | Keycloak token exchange; custom TTS (lab) | — | AUTHZ | 15, 30 |
| C-18 | API gateway | D | PEP (coarse), token validation | Envoy-based gateway | AWS API Gateway, commercial gateways | TB-0 | 45 |
| C-19 | Identity-aware access proxy | D | PEP for workforce web access; SSH/TCP gateway for managed devices to unprivileged accounts (§13) | Envoy + OIDC filter / oauth2-proxy (labs) | Commercial ZTNA | TB-0 | 38, 39 |
| C-20 | EKS clusters | D | Runtime platform | Amazon EKS (prod A, prod B, non-prod, platform) | — | TB-4 | 59 |
| C-21 | Service mesh | D | PEP (fine), mTLS | Istio (sidecar and ambient evaluated) | Linkerd, Cilium | TB-4 | 36 |
| C-22 | SPIRE | D | Workload identity issuer | SPIRE server (HA) + agents | Istio CA, cloud-native only | TB-4 | 32 |
| C-23 | EKS Pod Identity / IRSA | D | Workload → AWS federation | EKS Pod Identity (IRSA where required) | — | TB-4/TB-5 | 33 |
| C-24 | IAM Roles Anywhere | D | On-prem workload → AWS | IAM Roles Anywhere with private CA trust anchor | — | TB-6/TB-5 | 33 |
| C-25 | Private PKI | D | Root CA (offline), issuing CAs | Offline root in HSM; AWS Private CA and/or step-ca for issuing (labs) | Vault PKI | TB-9 | 31 |
| C-26 | HSM / KMS | D | Key custody | On-prem HSM pair; AWS KMS (and CloudHSM where required) | — | TB-9 | 35 |
| C-27 | Secrets management | D | Secret store, dynamic secrets | AWS Secrets Manager; Vault in labs; External Secrets Operator | OpenBao | TB-9 | 35 |
| C-28 | cert-manager | D | Certificate automation in clusters | cert-manager | — | TB-4 | 31, 59 |
| C-29 | SIEM / ITDR | D | Detection, correlation | Product-neutral; labs use OpenTelemetry → open-source search/analytics stack | Commercial SIEM | SECOPS | 53, 55 |
| C-30 | Shared Signals hub | D | SSF transmitter/receiver | Lab implementation | IdP-native SSF | SECOPS | 40A |
| C-31 | UEM / device management | D | Device identity issuance, posture | Product-neutral | — | Devices | 31A |
| C-32 | Network access control | D | 802.1X authenticator / RADIUS | RADIUS server (labs) | — | TB-6 | 31A |
| C-33 | CI/CD platform | D | Workload IdP for pipelines (OIDC tokens) | GitHub Actions-style OIDC tokens federated to AWS | GitLab, Jenkins with OIDC | TB-5 | 29 |
| C-34 | MCP gateway | D | PEP for agent tool calls; RS for MCP | Lab implementation | — | TB-10 | 52A |
| C-35 | Agent runtime | D | Agent principals | Lab agents (Python) | — | TB-10 | 52 |
| C-36 | Verifiable credential issuer / verifier | D | Issuer, verifier | Lab (OpenID4VCI / OpenID4VP) | — | TB-2C | 50 |
| C-37 | SCIM services | D | Provisioning endpoints | SCIM 2.0 services (labs) | — | TB-2W | 19 |
| C-38 | Logging pipeline | D | Telemetry collection | OpenTelemetry Collector; CloudTrail | — | SECOPS | 55 |

---

## 5. Identity categories

| Category | Population | Authoritative source | Primary credential(s) | Assurance target | Identity plane / issuer | Chapters |
|---|---|---|---|---|---|---|
| Employees | 10,000 | HR system (C-12) | Device-bound passkeys on managed devices; hardware security keys for privileged roles | AAL2 baseline; AAL3 for privileged | Workforce (C-01, C-02) | 5, 8, 41, 44 |
| Contractors | Subset of workforce (assume 1,500) | Vendor management + sponsor | Passkeys; time-bound accounts | AAL2 | Workforce | 41, 42 |
| Customers | 2,000,000 | Self-registration with proofing for regulated products | Passkeys (synced) preferred; password + OTP fallback; step-up for payments | AAL1 browsing; AAL2 for payments and profile changes; IAL per product | Customer (C-03) | 6–8, 11, 20 |
| Partner users | Employees of 500 partners | Partner IdPs | Partner IdP credentials (federated); local fallback accounts discouraged | FAL2 target for sensitive portals | Broker (C-06) | 17, 48 |
| Privileged administrators | ~300 | HR + IGA role assignment | Hardware security keys; PAM JIT elevation | AAL3 | Workforce + PAM (C-13) | 43 |
| Applications (OAuth/SAML clients) | 300 internal apps + external clients | Application registry (CMDB) with owners | Private Key JWT or mTLS client authentication; SAML metadata keys | — | Workforce IdP and CIAM | 13, 14, 29 |
| External APIs (resource servers) | 100 | API catalogue | Resource server identifiers; protected resource metadata | — | CIAM/M2M AS | 45 |
| Microservices | 200 | Service catalogue + deployment manifests | X.509-SVIDs and JWT-SVIDs (SPIRE) | Attestation-based | SPIRE (C-22) | 30, 32, 36 |
| Cloud workloads (AWS access) | All EKS and non-EKS compute | Infrastructure as code | STS session credentials via EKS Pod Identity, IRSA, instance roles, IAM Roles Anywhere | — | AWS (C-10) | 33 |
| On-premises servers and workloads | Assume ~2,000 | CMDB | Machine certificates from private PKI; Kerberos service principals for legacy | — | PKI, AD | 18, 31 |
| Devices | ~17,000 managed | UEM | TPM-/secure-enclave-backed device certificates | Attested | UEM + PKI | 31A |
| CI/CD identities | Pipelines per repository | Source control | Platform-issued OIDC tokens federated to AWS (no stored cloud keys) | — | CI platform (C-33) | 29, 35 |
| Third-party integrations | Several hundred clients | Partner onboarding | Client credentials with Private Key JWT or mTLS; sender-constrained tokens | — | M2M AS (C-07) | 34 |
| Enterprise AI agents | Tens of agent types, many instances | Agent registry | Workload identity (SVID) + delegated tokens via token exchange | Delegation bounded by policy | SPIRE + C-17 | 52, 52A |
| Customer-facing agent | 1 service, many sessions | Agent registry | Workload identity + customer-consented delegated token | Customer step-up for sensitive actions | CIAM + C-17 | 52 |
| Partner-operated agents | Per partner | Partner onboarding | Client credentials (partner organization identity) + agent identifier claims | — | M2M AS | 52A |
| Verifiable credentials (holder-held) | Optional customer onboarding path | Issuers (government, banks) | Wallet-held credentials (SD-JWT VC, mdoc) | Per HAIP | Verifier (C-36) | 50 |

---

## 6. Trust boundaries

| ID | Boundary | What crosses it | Primary controls | Chapters |
|---|---|---|---|---|
| TB-0 | Internet ↔ Enterprise One edge | Browser and app traffic, API calls, federation redirects | TLS 1.3, WAF, DDoS protection, token validation at gateway, rate limiting | 31, 45 |
| TB-1 | Edge ↔ identity endpoints | Authorization requests, token requests, WebAuthn ceremonies | PAR, PKCE, strict redirect URI matching, client authentication, bot defence | 13, 14 |
| TB-2W / TB-2C | Workforce identity plane / customer identity plane | Nothing directly; only via broker for specific partner cases | Separate tenants, admins, keys and logs; no shared credentials | 4, 57 |
| TB-3 | Identity plane ↔ runtime plane | Tokens and assertions issued to clients and resource servers | Audience restriction, sender-constraining, short lifetimes, signing-key management | 12A, 14, 45 |
| TB-4 | Runtime trust domains (per environment: `prod.enterprise-one.example`, `nonprod.enterprise-one.example`) | Service-to-service calls | mTLS with SVIDs, mesh authorization policies, transaction tokens | 30, 32, 36 |
| TB-5 | AWS account boundaries | Cross-account role assumption, federation into accounts | IAM trust policies with conditions, SCPs, permission boundaries, IAM Identity Center | 33, 58 |
| TB-6 | On-premises ↔ cloud | Directory synchronization, Kerberos-backed apps, on-prem workloads calling AWS | Private connectivity, sync service hardening, IAM Roles Anywhere with private CA | 18, 33, 44 |
| TB-7 | Partner organizations ↔ Enterprise One | Federated assertions, partner M2M calls, partner agent calls | Federation metadata management, OpenID Federation for scaled trust (optional), mTLS/Private Key JWT, sender-constrained tokens | 17, 20, 34 |
| TB-8 | Privileged administration plane | Administrative sessions to directories, cloud control planes, clusters | Hardware-key AAL3, JIT elevation, session recording, privileged access workstations | 43 |
| TB-9 | Key custody | Signing requests, CA issuance, KMS operations | HSM/KMS, dual control for roots, separated key administrators, key usage logging | 31, 35 |
| TB-10 | AI agent sandbox ↔ tools and data | Tool invocations, MCP requests, delegated tokens | MCP gateway PEP, token audience binding, capability-scoped tokens, human approval for high-risk actions | 52, 52A |

```mermaid
flowchart LR
    subgraph TB0z["TB-0 Internet"]
        U["Users, partners, agents"]
    end
    subgraph TB1z["TB-1 Identity endpoints"]
        IDP["IdPs and authorization servers"]
    end
    subgraph TB3z["TB-3 Runtime plane"]
        GW["Gateway PEP"]
        subgraph TB4z["TB-4 Trust domain prod.enterprise-one.example"]
            S1["Service A"]
            S2["Service B"]
        end
    end
    subgraph TB5z["TB-5 AWS accounts"]
        AWS["AWS APIs"]
    end
    subgraph TB9z["TB-9 Key custody"]
        K["HSM and KMS"]
    end
    U -- "authenticate" --> IDP
    IDP -- "tokens" --> U
    U -- "token" --> GW
    GW -- "mTLS + txn token" --> S1
    S1 -- "mTLS SVID" --> S2
    S2 -- "STS credentials" --> AWS
    IDP -. "sign" .-> K
```
<!-- html-figure: appa-mmd-2 -->

*Figure A.2 — Simplified view of the principal trust boundaries on a single request path.*

---

## 7. Authentication flow catalogue (baseline)

Each flow is specified at message level in its owning chapter. Assurance targets refer to NIST SP 800-63-4 levels.

| ID | Flow | Principal → verifier | Protocol(s) | Credential / proof | Assurance | Owner ch. |
|---|---|---|---|---|---|---|
| AF-01 | Workforce browser SSO to modern apps | Employee → C-01 | OIDC authorization code + PKCE | Device-bound passkey | AAL2 | 16, 17 |
| AF-02 | Workforce SSO to SAML applications | Employee → C-01 | SAML 2.0 Web Browser SSO (SP-initiated) | Device-bound passkey at IdP | AAL2 | 12 |
| AF-03 | Workforce access to Kerberos/LDAP legacy apps | Employee → C-02 | Kerberos (with modernization path via IAP) | Windows sign-in / smart card / passkey | AAL2 | 18, 39 |
| AF-04 | Customer web and app sign-in | Customer → C-03 | OIDC code + PKCE; PAR; DPoP-bound tokens for the mobile app | Synced passkey; password + OTP fallback | AAL1/AAL2 | 8, 14, 16, 46 |
| AF-05 | Customer step-up for payment authorization | Customer → C-03 | RFC 9470 challenge; RAR for transaction details; CIBA for decoupled approval | Passkey user verification | AAL2 + transaction binding | 7, 15, 20 |
| AF-06 | Partner user federated sign-in | Partner user → partner IdP → C-06 → app | SAML or OIDC upstream; OIDC downstream | Partner credential | FAL2 target | 17, 48 |
| AF-07 | Privileged administrator elevation | Admin → C-01 → C-13 | OIDC + PAM JIT; AWS via IAM Identity Center | Hardware security key | AAL3 | 43 |
| AF-08 | Device network access | Device → C-32 | IEEE 802.1X / EAP-TLS | TPM-backed device certificate | Attested | 31A |
| AF-09 | Workload identity issuance | Workload → C-22 | SPIFFE Workload API; node and workload attestation | Platform attestation | — | 32 |
| AF-10 | EKS workload → AWS APIs | Pod → C-10 | EKS Pod Identity (or IRSA: projected token → STS AssumeRoleWithWebIdentity) | Projected service account token | — | 33 |
| AF-11 | On-prem workload → AWS APIs | Server → C-10 | IAM Roles Anywhere (X.509 → temporary credentials) | Private-PKI certificate | — | 33 |
| AF-12 | Service-to-service call | Service A → Service B | mTLS with X.509-SVIDs; JWT-SVID or Txn-Token for request context | SVID | — | 30, 36 |
| AF-13 | Partner system → Enterprise One API | Partner client → C-07 → API | OAuth client credentials; Private Key JWT or mTLS client auth; mTLS- or DPoP-bound access token | Client key | — | 34, 45 |
| AF-14 | CI/CD pipeline → AWS | Pipeline → C-10 | OIDC token from CI platform → STS AssumeRoleWithWebIdentity | CI-issued OIDC token | — | 29, 33 |
| AF-15 | Enterprise agent acting for an employee | Agent → C-17 → tool/API | Agent SVID + token exchange (subject = employee, actor = agent) | SVID + employee's delegated token | Bounded delegation | 52 |
| AF-16 | Customer-facing agent acting for a customer | Agent → C-03/C-17 → API | Customer consent (OAuth) + token exchange; step-up for sensitive actions | Customer-delegated token | AAL2 for sensitive actions | 52 |
| AF-17 | MCP client → MCP server | Agent host → C-34 | MCP authorization (OAuth 2.1 profile, RFC 9728 discovery, resource indicators) | Audience-bound access token | — | 52A |
| AF-18 | Customer onboarding with a wallet credential | Customer wallet → C-36 | OpenID4VP with SD-JWT VC or mdoc (HAIP) | Holder key binding | Per HAIP / IAL target | 50 |

### 7.1 Representative sequence — AF-04 customer mobile sign-in with DPoP

```mermaid
sequenceDiagram
    autonumber
    participant App as Mobile app (public client)
    participant Browser as System browser
    participant AS as CIAM AS/OP (C-03)
    participant API as Payments API (RS)
    Note over App: Generate PKCE verifier and DPoP key pair (non-exportable)
    App->>AS: POST /par (client_id, redirect_uri, scope, code_challenge, dpop_jkt)
    AS-->>App: 201 request_uri, expires_in
    App->>Browser: Open /authorize?client_id=...&request_uri=...
    Browser->>AS: GET /authorize
    AS->>Browser: WebAuthn get() challenge (RP ID enterprise-one.example)
    Browser-->>AS: Assertion (signed challenge, authenticator data)
    Note over AS: Verify signature, origin, RP ID hash, UV flag, sign count policy
    AS-->>Browser: 302 to app redirect_uri with code, state, iss
    Browser-->>App: code, state, iss
    Note over App: Validate state and iss (RFC 9207)
    App->>AS: POST /token (code, code_verifier) + DPoP proof header
    Note over AS: Verify PKCE, DPoP proof signature, htm, htu, iat, jti
    AS-->>App: access_token (cnf.jkt), refresh_token (DPoP-bound), id_token
    App->>API: GET /accounts + Authorization DPoP token + DPoP proof (ath)
    Note over API: Validate token signature, iss, aud, exp, scope, cnf.jkt matches proof key
    API-->>App: 200 accounts
    App->>API: Replayed proof (same jti)
    API-->>App: 401 invalid_dpop_proof
```
<!-- html-figure: appa-mmd-3 -->

*Figure A.3 — Baseline for AF-04 (specified fully in Chapters [8](ch08.html), [14](ch14.html) and [46](ch46.html)). Message details are indicative until the owning chapters are completed.*

### 7.2 Representative sequence — AF-09/AF-10 workload identity to AWS

```mermaid
sequenceDiagram
    autonumber
    participant Pod as Workload pod
    participant Agent as SPIRE Agent (node)
    participant Server as SPIRE Server
    participant EKS as EKS Pod Identity agent
    participant STS as EKS Auth API and IAM
    Note over Agent,Server: Node attestation (platform evidence) at agent start
    Agent->>Server: Attest node, request authorized entries
    Server-->>Agent: Agent SVID + registration entries for this node
    Pod->>Agent: Workload API FetchX509SVID (Unix domain socket)
    Note over Agent: Workload attestation via kernel and Kubernetes selectors
    Agent-->>Pod: X.509-SVID spiffe://prod.enterprise-one.example/ns/payments/sa/ledger + trust bundle
    Pod->>EKS: Credential request with projected service account token (SDK credential provider)
    EKS->>STS: AssumeRoleForPodIdentity (token, cluster)
    Note over STS: Validate token, look up pod identity association, assume mapped role
    STS-->>EKS: Temporary credentials (session tagged with cluster, namespace, service account)
    EKS-->>Pod: Temporary credentials
    Note over Pod,STS: SVID authenticates service-to-service calls, STS credentials authorize AWS API calls
```
<!-- html-figure: appa-mmd-4 -->

*Figure A.4 — Workload identity is established once by attestation and then used for two different purposes: authentication to peers (SVID) and authorization to AWS (STS credentials). Specified in Chapters [32](ch32.html) and 33.*

### 7.3 Representative sequence — AF-15 agent acting for an employee

```mermaid
sequenceDiagram
    autonumber
    participant Emp as Employee (browser)
    participant Agent as Enterprise agent
    participant AS as Token exchange service (C-17)
    participant PDP as PDP (C-15)
    participant Tool as Expense API (RS)
    Emp->>Agent: Request task, with employee access token (aud=agent)
    Agent->>AS: POST /token grant_type=token-exchange subject_token=employee token actor_token=agent JWT-SVID resource=expense-api scope=expenses.submit
    AS->>PDP: May agent act for employee on expense-api with expenses.submit?
    PDP-->>AS: Permit, constraints max_amount and ttl
    AS-->>Agent: Access token sub=employee, act.sub=agent SPIFFE ID, aud=expense-api, short exp
    Agent->>Tool: POST /expenses with delegated token
    Note over Tool: Validate aud, act claim, scope, constraints, then enforce per-resource policy
    Tool-->>Agent: 201 Created
    Agent->>Tool: Attempt expenses.approve with same token
    Tool-->>Agent: 403 insufficient_scope
```
<!-- html-figure: appa-mmd-5 -->

*Figure A.5 — Agents never receive the employee's original token for downstream use; they obtain a narrowed, audience-bound token in which both principals are visible. Specified in Chapters [15](ch15.html) and 52.*

---

## 8. Authorization flow catalogue (baseline)

| ID | Decision | PEP | PDP / policy model | Inputs | Fail mode | Owner ch. |
|---|---|---|---|---|---|---|
| AZ-01 | Coarse API admission (token valid, audience, scope, client) | API gateway (C-18) | Gateway policy | Token claims, client identity | Closed | 45 |
| AZ-02 | Fine-grained business authorization for customer APIs | Service / sidecar | C-15 (OPA/Cedar) via AuthZEN | Subject, resource, action, context, account ownership | Closed for writes; configurable for reads | 26, 27 |
| AZ-03 | Document and account sharing (customer delegates access to a family member or adviser) | Service | C-16 ReBAC | Relationship tuples | Closed | 24, 28 |
| AZ-04 | Workforce application entitlements | Application / IdP | RBAC from IGA-governed groups | Group membership, role assignments | Closed | 22, 42 |
| AZ-05 | Data classification-based access | Service / data layer | ABAC | Subject clearance, data classification, purpose | Closed | 23 |
| AZ-06 | Service-to-service authorization | Mesh (C-21) | Mesh authorization policies (SPIFFE ID based) + Txn-Token context | Peer SPIFFE ID, method, path, txn context | Closed | 30, 36 |
| AZ-07 | AWS API authorization | AWS | IAM policies, SCPs, permission boundaries, session tags | Role session, tags, resource policies | AWS-evaluated | 33, 58 |
| AZ-08 | Privileged elevation | PAM (C-13) | Approval workflow + JIT policy | Request, approver, ticket, time window | Closed | 43 |
| AZ-09 | Agent tool invocation | MCP gateway (C-34) | C-15 + capability scopes | Agent identity, delegated subject, tool, parameters, risk | Closed; human approval for high-risk | 52, 52A |
| AZ-10 | Partner delegated administration | Partner portal | Tenant-scoped RBAC/ReBAC | Partner tenant, admin role | Closed | 48 |
| AZ-11 | Payment authorization (transaction-bound) | Payments service | RAR-based policy + step-up result | `authorization_details`, AAL, risk | Closed | 15, 20 |
| AZ-12 | Continuous session re-evaluation | IdPs, apps | CAEP events + risk policy | Session revoked, credential change, device compliance | Revoke on signal | 40, 40A |
| AZ-13 | Workforce payment approval (operations console) | Payments service behind C-19 | C-15 policy: approver role, separation of duties, AAL3 at or above 25,000 EUR (illustrative threshold); approval never delegable to agents | Approver roles, initiator and amount from the payment record, AAL, actor | Closed | 2, 22, 27 |

---

## 9. Identity lifecycle flow catalogue (baseline)

| ID | Lifecycle flow | Trigger | Systems | Owner ch. |
|---|---|---|---|---|
| LF-01 | Employee joiner | HR hire event | HR → IGA → directory/IdP → SCIM to apps | 41 |
| LF-02 | Employee mover | HR role change | HR → IGA (recertify, remove old entitlements) | 41, 42 |
| LF-03 | Employee leaver | HR termination | HR → IGA → disable, revoke sessions (CAEP), revoke tokens, recover devices | 41, 40A |
| LF-04 | Customer registration and proofing | Self-service | CIAM → proofing service → passkey enrollment | 11 |
| LF-05 | Customer account recovery | User request | CIAM recovery flow with risk checks | 11 |
| LF-06 | Workload onboarding | New service deployment | Service catalogue → SPIRE registration entry → mesh policy → IAM role | 29, 32 |
| LF-07 | Client application registration | App onboarding | App registry → IdP client → key registration (JWKS) | 13, 29 |
| LF-08 | Partner onboarding and offboarding | Contract | Broker federation trust, M2M client, SCIM, termination | 17, 48 |
| LF-09 | Signing-key rotation | Schedule / compromise | KMS/HSM → IdP → JWKS publication → RP cache expiry | 12A, 60 |
| LF-10 | Agent registration and retirement | Agent release | Agent registry → workload identity → delegation policy | 52 |
| LF-11 | Device enrollment and retirement | Device provisioning | UEM → device certificate → NAC | 31A |

---

## 10. Deployment assumptions

### 10.1 AWS organization layout

| Organizational unit | Accounts (illustrative) | Purpose |
|---|---|---|
| Root / management | Management | AWS Organizations, SCPs; no workloads |
| Security | Security tooling, Log archive | Delegated administration for security services; immutable log storage |
| Identity | Identity | Keycloak CIAM and broker on dedicated EKS cluster; IAM Identity Center delegated administration |
| Infrastructure | Network, Shared services | Transit networking, private connectivity, DNS; private CA, shared registries |
| Workloads | Payments-prod, Lending-prod, Channels-prod, Payments-nonprod, … | Business workloads on EKS prod A/B and non-prod |
| Sandbox | Per-team sandboxes | Labs and experimentation (book labs run here) |

### 10.2 Clusters and trust domains

| Cluster | Region | SPIFFE trust domain | Notes |
|---|---|---|---|
| `platform` | A | `prod.enterprise-one.example` | Identity and shared platform services |
| `prod-a` | A | `prod.enterprise-one.example` | Production workloads |
| `prod-b` | B | `prod.enterprise-one.example` | Production workloads (active-active or warm standby decided in Ch [60](ch60.html)) |
| `nonprod` | A | `nonprod.enterprise-one.example` | Separate trust domain; never trusted by production |

One trust domain spanning production clusters with nested SPIRE servers is the baseline; the alternative (per-cluster trust domains with federation) is evaluated in Chapter [32](ch32.html) (ADR-003).

### 10.3 On-premises

Single AD forest with a workforce domain; tiered administration (Ch [44](ch44.html)); directory synchronization to the workforce cloud directory; legacy Kerberos and SAML applications reached through the identity-aware proxy; on-prem HSM pair holding the offline root CA key (TB-9).

### 10.4 Technology baseline

Reference choices are listed in §4. Version pins for laboratories are in the companion repository's `labs/requirements.txt`. Architecture decisions are recorded in Appendix C.

---

## 11. Initial identity risk register (baseline)

The complete threat model is produced in Chapter [64](ch64.html) (Table 64.8, 2026-11-24). The baseline risks below drive early chapter emphasis.

| ID | Risk | Affected | Primary mitigations (owning chapters) |
|---|---|---|---|
| R-01 | Adversary-in-the-middle phishing of workforce credentials and session cookies | AF-01, AF-02 | Passkeys (8), token/session binding (10, 14), ITDR (53) |
| R-02 | Customer account takeover via credential stuffing or recovery abuse | AF-04, LF-05 | Passkeys, breached-password screening (6), recovery design (11), risk engine (7) |
| R-03 | Token theft and replay against APIs | AF-04, AF-13 | DPoP/mTLS (14), short lifetimes, audience binding (45) |
| R-04 | IdP signing-key compromise | All federated flows | HSM/KMS custody (35), rotation and emergency revocation (56, 60) |
| R-05 | Federation trust abuse (Golden SAML, rogue partner IdP) | AF-02, AF-06 | Key custody, broker validation, monitoring (12, 17, 54) |
| R-06 | Long-lived workload or CI secrets leaked | AF-10, AF-14 | Workload identity federation (29, 33), secret scanning (35) |
| R-07 | Lateral movement between services | AF-12 | mTLS + mesh authorization (36), transaction tokens (30) |
| R-08 | Privileged access misuse or compromise | AF-07 | PAM JIT, AAL3, session recording (43) |
| R-09 | Broken object-level authorization in APIs | AZ-02 | Central PDP with resource context (27, 45) |
| R-10 | AI agent privilege escalation or confused deputy | AF-15–AF-17, AZ-09 | Token exchange with actor claims, capability scoping, MCP gateway (52, 52A) |
| R-11 | Incomplete deprovisioning of leavers, partners and workloads | LF-03, LF-08, LF-06 | JML automation (41), CAEP (40A), NHI inventory (29) |
| R-12 | Certificate expiry outages as public validity shrinks | TB-0, TB-4 | Automation, ARI, monitoring (31, 35, 60) |
| R-13 | Governance decay: decisions, ownership and exceptions unrecorded (added in Chapter [64](ch64.html)) | All; ADR register, LF-06, LF-10 | ARB triggers, ADRs, debt register, KPIs with counter-metrics (62, 64) |

---

## 12. Design questions and where they were decided

| Item | Decided in |
|---|---|
| Active-active vs active-passive for CIAM across Regions | 60 — decided 2026-11-24: active-active with Region-local published signing keys (ADR-019) |
| Single vs per-cluster SPIFFE trust domains (ADR-003) | 32 — decided: one production trust domain (`prod.enterprise-one.example`) with nested SPIRE servers; non-production in its own trust domain, never trusted by production (ADR-003, accepted 2026-11-23) |
| Sidecar vs ambient mesh data plane | 36 — decided in Table 36.3: ambient for channels and analytics, sidecar for payments (ADR-012, recorded 2026-11-24) |
| OpenID Federation for partner trust at scale vs bilateral metadata | 20 |
| JWT vs opaque access tokens per API class | 12A, 45 — decided 2026-11-23 (Table 45.5) |
| Workforce IdP as single OP vs broker in front of it | 17, 57 — decided 2026-11-24: single OP; broker for partners only (ADR-004) |
| Product selection for IGA, PAM, SIEM (product-neutral evaluation criteria) | 42, 43, 55, 57 — decided 2026-11-24: buy against product-neutral criteria; detections built as code (Table 57.3) |

---

## 13. Refinement log

| Date | Chapter | Change | IDs affected |
|---|---|---|---|
| 2026-11-12 | Phase 1 | Baseline created | All |
| 2026-11-23 | 38, 39 | C-19 also provides an SSH/TCP gateway for managed devices (SP 800-207 device-agent/gateway model) in front of the on-premises reporting enclave; session credentials are short-lived SSH user certificates from an enclave SSH CA whose key is held in KMS | C-19, C-26, TB-6 |
| 2026-11-23 | 38, 43 (independent review) | Boundary stated: C-19's SSH gateway serves unprivileged operations accounts only; root and administrative sessions to the same hosts go through C-13's session gateway (AF-07, AZ-08). Inventory row C-19 and the CD-1 description of C-19 updated to match | C-19, C-13 |
| 2026-11-23 | 45 | JWT vs opaque per API class decided (Table 45.5): JWT DPoP-bound for customer reads; JWT + RAR + introspection on execute for payments; opaque mTLS-bound for partner APIs; Txn-Tokens internally; exchanged audience-bound JWTs for agents | §12, AZ-01, AZ-02 |
| 2026-11-23 | 49, 50 | Canonical diagram CD-4 gains the wallet branch: external issuers (EXTISS), customer wallet (WALLET), VC issuer/verifier C-36 and trust lists (TLIST), with edges issue, present (OpenID4VP), issuer keys and verified claims to C-03 (AF-18). Trust lists are governance, not a DID method (Ch [49](ch49.html) belief correction) | CD-4, C-36, AF-18 |
| 2026-11-24 | 53–56 | Scenario element for Part X: **Halden Payments**, a fictional subsidiary acquired in 2026, federates its AD FS (with a push-MFA adapter) into C-06 as a partner IdP (AF-06, TB-7) until its workforce migrates to C-01 (Chapter [60](ch60.html)). Halden users hold partner roles (AZ-10). Requirement added: subsidiaries and partners with privileged roles connect issuer logs to C-38 on day one and share them for issuance correlation | C-06, C-38, TB-7, AF-06, AZ-10 |
| 2026-11-24 | 56 | Relying parties of C-01, C-03 and C-07 cache JWKS for at most one hour, refetch on unknown `kid` (rate-limited), and high-value relying parties subscribe to an Enterprise One-defined key-revoked event on the SSF stream (not a CAEP event type); emergency rotation unpublishes the compromised key with no overlap | C-01, C-03, C-07, C-30, LF-09 |
| 2026-11-24 | 58 | Canonical diagram CD-6 gains node OCLOUD ("Other clouds": Azure, Google Cloud) with edge ledger → OCLOUD "federated token": Entra federated identity credentials and Google Workload Identity Federation accept Enterprise One workloads' Kubernetes or AWS identity; no stored keys (ADR-010). Appendix text updated | CD-6, OCLOUD, AP-04 |
| 2026-11-24 | 57, 60 | §12 items decided: single workforce OP with broker for partners only (ADR-004); IGA/PAM/SIEM bought against product-neutral criteria (Table 57.3); C-03 active-active with Region-local published signing keys and asynchronous session replication (ADR-019) | C-01, C-03, C-06, C-11, C-13, C-29 |
| 2026-11-24 | 61–64 | Part XII: risk R-13 (governance decay) added to §11; consolidated threat model in Chapter [64](ch64.html), Table 64.8. Chapter [61](ch61.html) records, from Chapter [11](ch11.html), that customers are onboarded in the EU, India and the US. No new component, boundary or flow; no canonical diagram changed (where() variants ch61–ch64 only) | §11, R-13 |
| 2026-11-24 | 8, 14, 17, 20, 26, 27, 31, 34, 35, 36, 40A, 43, 45, 46, 52, 52A, 56, 60 (ADRs) | The fifteen Planned ADRs written as records of decisions already made in these chapters: ADR-005…009, 011…018, 021 and 022 (Appendix C). §12 item "sidecar vs ambient" marked decided (ADR-012). Still open: OpenID Federation for the bilaterally onboarded partners (ADR-011's Proposed part, §12) and the custody of the Keycloak issuers' (C-03, C-07) signing keys, on which Chapter [4A](ch04a.html) and Chapters [34](ch34.html), [35](ch35.html), [56](ch56.html) and [60](ch60.html) disagree (ADR-022's Proposed part). No component, boundary, flow or canonical diagram changed | §12, C-03, C-06, C-07, C-21, C-26 |
