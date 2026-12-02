# IDENTITY ENGINEERING — Phase 1 Blueprint (combined reading copy)

Generated 2026-11-12 from the project files for convenient reading. The individual files in the project remain the source of truth.

Contents: 1. Execution summary · 2. Book plan (Deliverables A and E) · 3. Table of contents · 4. Dependencies and topic ownership · 5. Standards catalogue (Deliverable B) · 6. Enterprise One reference architecture (Deliverable C) · 7. Laboratory strategy (Deliverable D) · 8. Progress and open decisions


---

# 1. Phase 1 execution summary

**What was done.** The full authoring instruction was reviewed; the current status of every major standard the book depends on was checked against primary sources (33 verification entries in `RESEARCH_REGISTER.md`); and the five Phase 1 deliverables were produced as persistent project files.

**Key findings that change the book.**

- Since mid-2026 several standards the instruction lists as "in progress" have moved: WebAuthn Level 3 is a W3C Recommendation (25 Aug 2026); SD-JWT is RFC 9901; OAuth 2.0 for Browser-Based Applications is RFC 10017 (BCP 212); TLS 1.3 was re-published as RFC 9846; hybrid post-quantum key agreement for TLS 1.3 is RFC 10024; OpenID Federation 1.0 and 1.1, OpenID4VCI, OpenID4VP, HAIP, SSF/CAEP/RISC and the AuthZEN Authorization API are OpenID Final; NIST SP 800-63-4 is final; MCP published its 2026-07-28 revision with major authorization changes.
- Still drafts: OAuth 2.1 (revision -15 observed), SD-JWT VC, Transaction Tokens, Client ID Metadata Documents, WIMSE. Token Status List and Identity Chaining are approved and in the RFC Editor queue without numbers yet. FIPS 206 (FN-DSA) is still a draft.

**Structure.** All 64 baseline chapters are kept. Six chapters are added — 4A Cryptographic Foundations, 12A JWT and JOSE, 31A Device Identity and Attestation, 40A Shared Signals (SSF/CAEP/RISC), 52A Agent Protocol Security (MCP), 60A Post-Quantum Migration — for 70 chapters. About 20 sections are added to existing chapters; four baseline TOC defects are corrected; every overlapping topic has one owning chapter.

**Laboratories.** 51 labs: the 35 required plus 16 added so that every Part and every new chapter has hands-on work. Local-first (containers and kind), with three AWS labs that are costed and torn down.

**Decisions needed before Chapter 1** (defaults apply if not answered — see `PROGRESS.md` §3): D1 approve the six new chapters; D2 make Enterprise One a regulated financial-services firm; D3 a durable home for the project files; D4–D7 language, secrets manager, IaC tool and chapter length defaults.



---

## BOOK PLAN — Identity Engineering

**Document:** Phase 1 book blueprint (Deliverable A) and book production plan (Deliverable E)
**Status:** PROPOSED — awaiting author approval
**Version:** 0.1.0 · **Date:** 2026-11-12
**Related files:** `TABLE_OF_CONTENTS.md` (full section-level TOC), `CROSS_REFERENCES.md` (dependency graph and topic ownership), `STANDARDS_CATALOGUE.md` (Deliverable B), `reference-architecture/ENTERPRISE_ONE.md` (Deliverable C), `labs/LAB_STRATEGY.md` (Deliverable D)

---

### Part A — Final book blueprint

#### A.1 Title and subtitle

**Title:** IDENTITY ENGINEERING
**Subtitle:** The Complete Guide to Modern Authentication, Authorization, Digital Identity, Federation and Zero Trust

The title and subtitle are retained unchanged. Research in Phase 1 did not identify a reason to change them: the subtitle's five nouns map cleanly onto Parts II, IV, I/IX, III and VI respectively, and the machine-identity and operations material (Parts V, X, XI) is covered by "Engineering" in the main title.

#### A.2 Scope statement

The book covers the complete engineering lifecycle — design, implementation, security analysis, operation and evolution — of identity systems for human and non-human principals in an enterprise that spans on-premises infrastructure, multiple AWS accounts, Kubernetes, public APIs, business partners, consumers and AI agents.

Explicitly **in scope**: protocols and their message-level behaviour; cryptographic foundations as they apply to identity; authorization models and engines; workload and device identity; governance, privileged access and identity operations; threat detection and incident response; decentralized and wallet-based identity; AI agent identity; standards and regulation as they constrain architecture.

Explicitly **out of scope** (referenced, not taught): general network security beyond identity-aware enforcement; general application security beyond authentication, session and authorization concerns; physical access control; blockchain consensus mechanisms (only as far as DID methods depend on them); legal advice on regulatory interpretation.

#### A.3 Structural decisions

1. **The 64-chapter baseline is preserved.** No listed chapter is removed or merged. Where the baseline lists the same topic in several chapters, each topic is given one *owning* chapter that teaches it in full; other chapters apply it and cross-reference the owner (see `CROSS_REFERENCES.md` §2).
2. **Six supplementary chapters are added** (rationale in §A.5). During authoring they carry letter suffixes (4A, 12A, 31A, 40A, 52A, 60A) so that the baseline numbering 1–64 used in the authoring instruction stays stable for cross-referencing. Final sequential renumbering (1–70) happens in Phase 6; the mapping table is in `TABLE_OF_CONTENTS.md` §3.
3. **Twelve parts are retained** with their baseline names.
4. **Enterprise One** is the single continuous case study. Every chapter that introduces an architecture element states where it sits in Enterprise One and which reference-architecture identifiers (components `C-xx`, trust boundaries `TB-x`, flows `AF-xx`/`AZ-xx`/`LF-xx`) it adds or refines.
5. **Standards status is first-class.** Every normative claim carries the status of its source (RFC / BCP / OpenID Final / W3C Recommendation / Internet-Draft / vendor feature), using the status vocabulary in `EDITORIAL_GUIDELINES.md` §6.

#### A.4 Final table of contents (summary)

The section-level TOC, including all baseline sections and every added section (marked **[+]**), is in `TABLE_OF_CONTENTS.md`. Summary:

| Part | Chapters |
|---|---|
| I — Foundations of Digital Identity | 1, 2, 3, 4, **4A** |
| II — Modern Authentication Engineering | 5, 6, 7, 8, 9, 10, 11 |
| III — Federation and Authentication Protocols | 12, **12A**, 13, 14, 15, 16, 17, 18, 19, 20 |
| IV — Authorization Engineering | 21, 22, 23, 24, 25, 26, 27, 28 |
| V — Machine and Workload Identity | 29, 30, 31, **31A**, 32, 33, 34, 35, 36 |
| VI — Zero Trust Architecture | 37, 38, 39, 40, **40A** |
| VII — Enterprise Identity Management | 41, 42, 43, 44 |
| VIII — Application, API and Distributed Identity | 45, 46, 47, 48 |
| IX — Decentralized and Emerging Identity | 49, 50, 51, 52, **52A** |
| X — Identity Threat Modelling and Security Operations | 53, 54, 55, 56 |
| XI — Enterprise Implementation and Reference Architectures | 57, 58, 59, 60, **60A** |
| XII — Standards, Governance and the Future | 61, 62, 63, 64 |

**Total: 70 chapters** (64 baseline + 6 supplementary), plus front matter, 16 back-matter items and appendices listed in §E.5.

#### A.5 Missing topics identified, and how each is handled

Research against the current standards landscape (see `RESEARCH_REGISTER.md` §2) identified the following gaps in the baseline. Each is resolved either by a new chapter (when the topic has its own protocol family, threat model and lab) or by a new section in an existing chapter.

##### A.5.1 New chapters

| New chapter | Why the baseline needs it | Placement rationale |
|---|---|---|
| **4A — Cryptographic Foundations for Identity Engineering** | The prerequisites assume "basic cryptography", but Chapters 6, 8, 12A, 14, 31, 32, 49–51 and 63 all depend on precise understanding of hash functions, MACs, digital signatures, key agreement, KEMs, KDFs, AEAD, randomness, key storage and cryptographic agility. Without a shared chapter, each protocol chapter would re-teach these, violating the "do not pad with repetitive content" rule. | End of Part I, before any protocol chapter. Establishes notation used throughout. |
| **12A — Tokens and Assertions: JWT and the JOSE Family** | JWT/JWS/JWE/JWK/JWA (RFC 7515–7519), JWT BCP (RFC 8725), JWT access-token profile (RFC 9068), JWK thumbprints and PoP key semantics (RFC 7638, 7800) underpin OAuth, OIDC, DPoP, SD-JWT, SPIFFE JWT-SVIDs, SETs and transaction tokens. The baseline distributes them across Chapters 13, 16 and 45 and the comparison "JWT versus opaque tokens" has no owner. | Between SAML (XML-based assertions) and OAuth, so the reader compares the two assertion families directly. |
| **31A — Device Identity, Attestation and Network Access** | Section 3.3 of the authoring instruction requires "workload identity versus device identity" to be distinguished, but no chapter owns device identity. Device certificates, TPM-based attestation, the IETF RATS architecture (RFC 9334), MDM/UEM-issued identities, IEEE 802.1X/EAP-TLS and device posture for Zero Trust have no home. | After PKI (Chapter 31), on which it depends; before SPIFFE, which reuses the attestation concepts for workloads. |
| **40A — Shared Signals: SSF, CAEP and RISC** | The OpenID Shared Signals Framework 1.0, CAEP 1.0 and RISC 1.0 became OpenID Final Specifications in August 2025, building on Security Event Tokens (RFC 8417) and SET delivery (RFC 8935/8936). They are now the standard mechanism for continuous access evaluation across organizational boundaries and deserve full protocol treatment rather than a mention in Chapter 40. | Directly after Chapter 40 (continuous authentication and authorization), which motivates it. |
| **52A — Agent Protocol Security: MCP, Agent-to-Agent Trust and Enterprise-Managed Authorization** | The Model Context Protocol published its 2026-07-28 revision, the largest since launch, with substantial changes to its OAuth-based authorization model (protected resource metadata discovery, Client ID Metadata Documents replacing Dynamic Client Registration as the preferred registration path, issuer validation) and a stateless core. Chapter 52 must teach agent identity concepts; protocol-level security of MCP and agent-to-agent protocols is large enough to need its own chapter and lab. | Directly after Chapter 52. |
| **60A — Post-Quantum Migration for Identity Infrastructure** | Post-quantum cryptography is no longer only "future" material (Chapter 63). FIPS 203/204/205 are final (August 2024); hybrid ML-KEM key agreement for TLS 1.3 is now a Proposed Standard (RFC 10024, August 2026); ML-DSA and ML-KEM algorithm identifiers for X.509 are published (RFC 9881, RFC 9935). Identity platforms must plan inventory, hybrid deployment, certificate hierarchy migration and token-signing migration now. | In Part XI (operations), because the subject is migration engineering; Chapter 63 retains the forward-looking discussion. |

##### A.5.2 New sections in existing chapters

| Topic | Added to | Reason |
|---|---|---|
| OpenID AuthZEN Authorization API 1.0 (Final, 2026) — a standard PEP-to-PDP interface | Ch 26 and Ch 27 | First interoperable standard for the PEP/PDP boundary since XACML. |
| GNAP — Grant Negotiation and Authorization Protocol (RFC 9635) | Ch 15 (comparison) and Ch 28 | Published IETF alternative to OAuth 2.0 for delegation; needed for a complete "alternatives" analysis. |
| UMA 2.0 (Kantara) — user-managed access | Ch 28 | Relevant to consent and resource-owner-controlled sharing. |
| OAuth 2.0 Protected Resource Metadata (RFC 9728) | Ch 15, Ch 45 | Resource-server discovery; required by the MCP authorization model. |
| OAuth 2.0 for Browser-Based Applications (RFC 10017, BCP 212, August 2026) | Ch 46 (owner), Ch 10 | Now the published best current practice for SPAs and BFF. |
| OAuth Client ID Metadata Documents (Internet-Draft) | Ch 15, Ch 52A | Emerging registration model; must be labelled as a draft. |
| Attestation-based client authentication (Internet-Draft) | Ch 15, Ch 50 | Used by wallet ecosystems (HAIP). |
| Identity and Authorization Chaining Across Domains (Internet-Draft, in RFC Editor queue at research date) | Ch 15, Ch 47 | Standard pattern for cross-domain token propagation built on RFC 8693 + RFC 7523. |
| Transaction Tokens (Internet-Draft) | Ch 30, Ch 47 | Call-chain context propagation inside a trust domain. |
| IETF WIMSE (Workload Identity in Multi-System Environments) architecture and workload identifier (Internet-Drafts) | Ch 29, Ch 30, Ch 32 | Standards-track generalization of SPIFFE-style identifiers and service-to-service credentials. |
| OpenID4VC High Assurance Interoperability Profile (HAIP) 1.0 (Final, December 2025); ISO/IEC 18013-5 mdoc; W3C Digital Credentials API; EU Digital Identity Wallet and eIDAS 2.0 | Ch 50, Ch 61 | Required to describe real wallet ecosystems. |
| Token Status List (IETF, IESG-approved) and W3C Bitstring Status List | Ch 50 | Credential revocation and status. |
| CA/Browser Forum Ballot SC-081v3 (public TLS certificate validity reducing to 200 days from 15 March 2026, 100 days from 15 March 2027, 47 days from 15 March 2029) and ACME Renewal Information | Ch 31, Ch 60 | Directly drives certificate automation requirements. |
| CI/CD workload identity and keyless signing (OIDC-federated CI identities, Sigstore, SLSA provenance) | Ch 29, Ch 35, Ch 54 | Supply-chain attacks against workloads need concrete defensive identity controls. |
| CIEM (Cloud Infrastructure Entitlement Management) versus CSPM | Ch 42, Ch 58 | Listed in the authoring instruction's additional subjects; no owner in the baseline. |
| Identity system testing: OpenID conformance suites, FIDO conformance, protocol fuzzing, negative testing | Ch 60, Appendix F | Quality of implementation is a production concern. |
| Usability, accessibility and inclusion in authentication | Ch 5, Ch 11 | NIST SP 800-63-4 introduces explicit equity and usability considerations. |
| Financial-services regulation relevant to strong customer authentication and operational resilience (PSD2 SCA RTS, DORA, NIS2, and other jurisdictions as researched) | Ch 61 | Regulatory compliance mapping for regulated Enterprise One scenarios. |

##### A.5.3 Corrections to the baseline TOC

- **Chapter 32** lists "Workload attestation" twice. The second occurrence is replaced by **"Attestation plugin model and selector design"**, which is a distinct topic.
- **Chapter 14** lists "Client authentication" and Chapter 13 also lists it. Chapter 13 owns the client authentication *framework* (confidential vs public clients, `client_secret_basic`); Chapter 14 owns the *strong* methods (Private Key JWT, mTLS). Chapter 34 applies both to M2M.
- **Chapter 14 "Token binding concepts"** is retained but explicitly framed historically: the IETF Token Binding protocol (RFC 8471–8473) saw minimal browser deployment, and modern sender-constraining uses DPoP or mTLS. The section explains why, as a lesson in protocol adoption.
- **Chapter 16 "Hybrid and implicit flow history"** is retained; the implicit grant is presented as deprecated by RFC 9700 and omitted from OAuth 2.1 drafts.

#### A.6 Overlapping subjects and resolution

Overlaps are resolved by assigning each concept a single owning chapter. The complete matrix is in `CROSS_REFERENCES.md` §2. The most significant overlaps:

| Concept | Owner | Applied in | Resolution |
|---|---|---|---|
| Client credentials grant | 13 (protocol) | 34 (M2M operations), 45 | 13 teaches the grant; 34 teaches deployment, rotation and workload federation. |
| PAR (RFC 9126) | 14 | 15, 20 | 15's "Pushed authorization requests" becomes a cross-reference plus PAR's use with RAR. |
| Token exchange (RFC 8693) | 15 | 34, 45, 47, 52 | Later chapters apply the owner's message-level treatment. |
| Logout and Single Logout | 10 (concepts), 12 (SAML SLO), 16 (OIDC logout specs) | 46 | 10 explains why distributed logout is hard; protocol chapters specify mechanics. |
| Policy Enforcement / Decision Points | 27 (authorization reference model) | 38 (NIST SP 800-207 PE/PA/PEP) | 38 maps NIST ZTA terminology onto the 27 model; explains where they differ. |
| Separation of duties | 22 (model) | 42 (governance) | Static/dynamic SoD semantics in 22; SoD rule management and violations in 42. |
| Just-in-Time access | 28 (authorization semantics) | 43 (PAM operations) | — |
| SPIFFE/SPIRE | 32 | 36, 59 | — |
| IRSA and EKS Pod Identity | 33 | 59 | 59 is the reference implementation, not a re-explanation. |
| Certificate lifecycle and rotation | 31 | 35, 36, 60, 60A | — |
| Credential stuffing, password spraying | 6 (defensive design) | 54 (attack technique), 53 (detection) | — |
| Session hijacking | 10 | 54 | — |
| Active Directory | 18 (protocols: Kerberos, NTLM, LDAP) | 44 (directory design and modernization) | — |
| Continuous access evaluation | 40 (concepts), 40A (SSF/CAEP protocols) | 28, 47 | — |
| Identity proofing | 11 | 61 (NIST SP 800-63A-4 mapping) | — |
| Identity telemetry and logs | 55 (log sources, schema, retention) | 53 (detection), 56 (forensics) | — |
| Device posture | 31A (device identity), 40 (risk signals) | 7, 39 | — |

#### A.7 Chapter objectives and dependencies

Each chapter has one primary learning objective (what the reader can *do* after the chapter) and its hard prerequisites. Soft prerequisites and forward references are in `CROSS_REFERENCES.md`. "Depth" indicates whether the chapter receives the full 30-section template (**Full**) or the applicable subset (**Focused**) per §12 of the authoring instruction.

| Ch | Title | Primary objective | Hard prerequisites | Depth |
|---|---|---|---|---|
| 1 | Introduction to Digital Identity | Explain how identity became the security control plane and place every later chapter in that model. | — | Focused |
| 2 | Identity, Authentication, Authorization and Accountability | Distinguish identification, authentication, authorization, enforcement and accountability precisely and apply the distinctions to a design review. | 1 | Full |
| 3 | Types of Digital Identity | Classify any principal in an enterprise into an identity type and state its lifecycle, credential and assurance characteristics. | 2 | Focused |
| 4 | Identity Architecture and Ecosystem | Identify every logical role (IdP, RP, AS, RS, PDP, PEP, directory, broker, trust authority) in an architecture and the trust relationships between them. | 2, 3 | Full |
| 4A | Cryptographic Foundations for Identity Engineering | Select and reason about cryptographic primitives, key types and key-management practices used by identity protocols, and recognize misuse. | Prerequisite knowledge only | Full |
| 5 | Authentication Fundamentals | Design an authentication architecture with defined factors, assurance levels (AAL), boundaries and failure handling. | 2, 4A | Full |
| 6 | Passwords and Passwordless Authentication | Implement compliant password storage (Argon2id/bcrypt/scrypt/PBKDF2), defend against credential stuffing and spraying, and plan a passwordless transition. | 4A, 5 | Full |
| 7 | Multi-Factor and Adaptive Authentication | Implement OTP (HOTP/TOTP) and push MFA with number matching, and design risk-based step-up. | 5, 6 | Full |
| 8 | FIDO2, WebAuthn, CTAP and Passkeys | Implement WebAuthn registration and authentication ceremonies at message level, including RP ID, origin validation, attestation policy and passkey recovery. | 4A, 5, 7 | Full |
| 9 | Biometrics and Hardware-Backed Authentication | Evaluate biometric modalities and hardware key stores (TPM, Secure Enclave, HSM, TEE) and their security properties. | 4A, 8 | Full |
| 10 | Sessions, Cookies and Authentication State | Design secure session management for monoliths and distributed systems, including cookie attributes, renewal, revocation and logout semantics. | 5 | Full |
| 11 | Identity Proofing, Enrollment and Recovery | Design proofing and recovery flows that meet a target IAL without becoming the weakest path to account takeover. | 5, 8 | Full |
| 12 | SAML 2.0 | Implement and validate SAML SP- and IdP-initiated SSO with correct XML signature handling and defend against signature-wrapping and related attacks. | 4, 4A | Full |
| 12A | Tokens and Assertions: JWT and the JOSE Family | Construct, sign, encrypt and validate JWTs correctly and choose between JWT and opaque tokens. | 4A | Full |
| 13 | OAuth 2.0 Architecture and Fundamentals | Explain every OAuth role, grant, token and endpoint and implement the authorization code and client credentials grants correctly. | 4, 12A | Full |
| 14 | Modern OAuth 2.0 Security | Apply RFC 9700 and sender-constraining (DPoP, mTLS), PKCE, PAR, JAR, JARM and strong client authentication to harden an OAuth deployment. | 13 | Full |
| 15 | Advanced OAuth Capabilities | Implement token exchange, resource indicators, RAR, introspection, revocation, dynamic registration and cross-domain chaining. | 13, 14 | Full |
| 16 | OpenID Connect | Implement an OIDC RP and validate ID tokens, nonce, discovery and JWKS, and implement front- and back-channel logout. | 13, 12A | Full |
| 17 | Enterprise Federation and Single Sign-On | Design multi-IdP federation with brokering, home realm discovery, B2B trust and federation lifecycle management. | 12, 16 | Full |
| 18 | Legacy and Network Authentication Protocols | Explain Kerberos, NTLM, LDAP, RADIUS and TACACS+ at protocol level and plan legacy modernization. | 4A, 5 | Full |
| 19 | SCIM and Identity Provisioning | Implement a SCIM 2.0 service provider and client, including PATCH, filters and secure deprovisioning. | 4 | Full |
| 20 | Advanced Federation and Financial-Grade Identity | Deploy OpenID Federation trust chains and FAPI 2.0 and CIBA for high-assurance ecosystems. | 14, 16, 17 | Full |
| 21 | Authorization Fundamentals | Model subjects, resources, actions, policies and context and separate decision from enforcement. | 2 | Full |
| 22 | Role-Based Access Control | Design an RBAC model with hierarchies and SoD constraints and recognize role explosion. | 21 | Full |
| 23 | Attribute-Based Access Control | Design an ABAC policy model with governed attribute sources. | 21 | Full |
| 24 | Relationship-Based Access Control | Model authorization as a relationship graph (Zanzibar-style tuples) and reason about consistency and scale. | 21 | Full |
| 25 | Policy-Based Authorization | Govern policy as code across its lifecycle: authoring, testing, versioning, distribution and conflict resolution. | 22, 23 | Full |
| 26 | Modern Authorization Engines | Implement policies in OPA/Rego, Cedar, a Zanzibar-style engine and compare with XACML. | 22–25 | Full |
| 27 | Authorization Architecture and Enforcement | Place PEP/PDP/PAP/PIP components, choose caching and fail-mode strategies, and make decisions observable. | 21, 26 | Full |
| 28 | Advanced Authorization and Delegation | Implement delegation, consent, JIT and time-bound permissions and continuous authorization with auditable decisions. | 15, 27 | Full |
| 29 | Non-Human Identity Engineering | Inventory, own and govern non-human identities across their lifecycle. | 3, 4 | Full |
| 30 | Service-to-Service Authentication and Authorization | Design east-west trust between services with mutual authentication and token propagation. | 13, 29 | Full |
| 31 | PKI, X.509 and Mutual TLS | Operate a private PKI and mutual TLS correctly, including path validation, revocation and automated renewal. | 4A | Full |
| 31A | Device Identity, Attestation and Network Access | Issue, attest and use device identities for network access and Zero Trust device posture. | 9, 31 | Full |
| 32 | SPIFFE and SPIRE | Deploy SPIRE with node and workload attestation, issue X.509- and JWT-SVIDs and federate trust domains. | 31, 30 | Full |
| 33 | Cloud Workload Identity | Implement short-lived cloud credentials using AWS STS, IRSA, EKS Pod Identity, IAM Roles Anywhere, Azure Workload Identity and Google WIF. | 13, 16, 31 | Full |
| 34 | Machine-to-Machine OAuth | Deploy M2M OAuth with Private Key JWT or mTLS client authentication and workload-federated client credentials. | 14, 33 | Full |
| 35 | Secrets and Credential Lifecycle Management | Eliminate long-lived secrets where possible and operate vaults, KMS and dynamic secrets where not. | 4A, 31, 33 | Full |
| 36 | Service Mesh Identity and Security | Configure Istio/Envoy identity, strict mTLS and authorization policies, including multi-cluster trust. | 31, 32 | Full |
| 37 | Zero Trust Principles | Articulate Zero Trust tenets and evaluate architectures against them. | 2, 4 | Focused |
| 38 | NIST Zero Trust and BeyondCorp | Map an enterprise onto the NIST SP 800-207 logical model and deployment variants. | 27, 37 | Full |
| 39 | Zero Trust Networking and Microsegmentation | Implement identity-aware access proxies and microsegmentation. | 36, 38 | Full |
| 40 | Continuous Authentication and Authorization | Design session re-evaluation driven by risk signals. | 7, 28, 38 | Full |
| 40A | Shared Signals: SSF, CAEP and RISC | Implement an SSF transmitter and receiver exchanging CAEP and RISC events. | 12A, 40 | Full |
| 41 | Identity Lifecycle Management | Automate joiner-mover-leaver processes from an authoritative HR source. | 19 | Full |
| 42 | Identity Governance and Administration | Operate access certification, entitlement governance, SoD and CIEM. | 22, 41 | Full |
| 43 | Privileged Access Management | Design PAM with vaulting, JIT/JEA, session recording and break-glass. | 28, 35, 42 | Full |
| 44 | Directory Services and Enterprise Identity | Design a hybrid directory estate (AD, Entra ID, LDAP) and its modernization path. | 18, 19 | Full |
| 45 | API Authentication and Authorization | Secure an API estate at the gateway and service with token validation, audience and scope enforcement and fine-grained authorization. | 14, 15, 27 | Full |
| 46 | Browser, Mobile, SPA and BFF Security | Choose and implement the correct client architecture per RFC 10017 and RFC 8252. | 10, 14, 16 | Full |
| 47 | Distributed Systems and Multi-Cloud Identity | Propagate identity and revocation across services, regions, accounts and clouds. | 30, 33, 45 | Full |
| 48 | Multi-Tenant Identity and B2B Security | Design tenant isolation in identity and authorization for a multi-tenant SaaS. | 17, 27, 45 | Full |
| 49 | Decentralized Identity and DID | Explain DID Core, DID methods and resolution, and evaluate DID trust models. | 4A, 12A | Full |
| 50 | Verifiable Credentials and Digital Identity Wallets | Implement VC issuance (OpenID4VCI) and presentation (OpenID4VP) with SD-JWT VC and status lists. | 15, 49 | Full |
| 51 | Privacy-Preserving Identity | Apply data minimization, selective disclosure and unlinkability techniques and reason about their limits. | 50 | Full |
| 52 | AI Agent Identity and Autonomous Authorization | Design identity, delegated authority, capability boundaries and auditability for AI agents. | 15, 28, 29 | Full |
| 52A | Agent Protocol Security: MCP, Agent-to-Agent Trust and Enterprise-Managed Authorization | Secure MCP clients and servers and agent-to-agent interactions at protocol level. | 15, 52 | Full |
| 53 | Identity Threat Detection and Response | Build ITDR detections over identity telemetry. | 55 (soft), 54 (soft) | Full |
| 54 | Identity Attacks and Exploitation Techniques | Explain, reproduce safely in a lab, and defend against major identity attack techniques. | Parts II–V | Full |
| 55 | Identity Security Monitoring and Audit | Define identity log sources, schemas, retention and audit evidence. | Parts II–V | Full |
| 56 | Identity Incident Response and Recovery | Execute response playbooks for credential, key, certificate and IdP compromise. | 53, 55 | Full |
| 57 | Building an Enterprise Identity Platform | Assemble an enterprise identity platform from the book's components. | Parts I–VIII | Full |
| 58 | Cloud Identity Architecture | Architect AWS, Azure and Google Cloud identity for multi-account estates. | 33, 47 | Full |
| 59 | Kubernetes and Cloud-Native Identity Reference Architecture | Deploy the complete cloud-native identity stack with Terraform. | 32, 33, 35, 36 | Full |
| 60 | Identity Platform Operations, Migration and Resilience | Operate identity infrastructure at scale and execute migrations. | 57 | Full |
| 60A | Post-Quantum Migration for Identity Infrastructure | Plan and execute a crypto-agile post-quantum migration of identity infrastructure. | 4A, 31, 60 | Full |
| 61 | Identity Standards and Regulatory Frameworks | Map identity controls to standards and regulations. | All protocol chapters | Focused |
| 62 | Enterprise Identity Governance and Architecture Maturity | Assess identity maturity and run an identity architecture review practice. | 42, 57 | Focused |
| 63 | Future of Authentication and Authorization | Evaluate emerging trust models and standards critically. | All | Focused |
| 64 | The Complete Enterprise Identity Blueprint | Produce a complete, coherent enterprise identity architecture with ADRs, threat model and roadmap. | All | Full |

#### A.8 Recommended reorganizations (proposed, not applied)

These are recommendations for the author's decision. None is applied in this blueprint.

1. **Move Chapter 21 (Authorization Fundamentals) earlier?** — *Not recommended.* Although OAuth (Part III) uses the word "authorization", OAuth is a delegation framework rather than an access-control model. Keeping Part IV after Part III lets Chapter 21 explicitly contrast "OAuth authorization" with access-control decisions, which is one of the required distinctions.
2. **Split Chapter 54 into two chapters (credential attacks; federation/token/workload attacks)?** — *Deferred.* Decide after Chapter 54 research; it lists 17 attack classes, each needing a safe lab demonstration.
3. **Merge "Cloud Identity Architecture" (58) material into 33?** — *Not permitted* by the instruction and not recommended: 33 is mechanism-level, 58 is estate-level architecture.

---

### Part E — Book production plan

#### E.1 Writing sequence

Chapters are written in dependency order. The order below respects every hard prerequisite in §A.7 and front-loads the chapters whose terminology and Enterprise One components are reused most.

| Wave | Chapters | Rationale |
|---|---|---|
| 1 — Foundations | 1, 2, 3, 4, 4A | Establishes terminology, glossary core, Enterprise One component and trust-boundary identifiers, cryptographic notation. |
| 2 — Authentication | 5, 6, 7, 8, 9, 10, 11 | Lab environment (Keycloak) first built in Chapter 6's lab and reused thereafter. |
| 3 — Assertions and federation | 12A, 12, 13, 14, 15, 16, 17, 18, 19, 20 | 12A is written before 12 so that SAML can be compared with JOSE; it is still numbered after 12 in the book. |
| 4 — Authorization | 21–28 | Policy decision service from Lab 15 is reused by Parts VI, VIII and IX. |
| 5 — Machine identity | 29, 30, 31, 31A, 32, 33, 34, 35, 36 | Local PKI (Lab 20) and SPIRE (Lab 21) become shared lab infrastructure. |
| 6 — Zero Trust | 37, 38, 39, 40, 40A | — |
| 7 — Enterprise IAM | 41, 42, 43, 44 | — |
| 8 — Application and distributed | 45, 46, 47, 48 | — |
| 9 — Emerging | 49, 50, 51, 52, 52A | Highest standards volatility; research is repeated immediately before drafting. |
| 10 — Security operations | 55, 54, 53, 56 | 55 (log sources) is written before 53 (detections that consume them). Book order is unchanged. |
| 11 — Implementation | 57, 58, 59, 60, 60A | Consolidates earlier labs into the reference implementation. |
| 12 — Standards and future | 61, 62, 63, 64 | 61 is a consolidation of the standards catalogue; 64 is written last. |

Part integration reviews (Phase 5) run at the end of each wave.

#### E.2 Research sequence (per chapter)

Research is performed immediately before each chapter is drafted, not in bulk, because standards status changes (Phase 1 research found at least eight relevant publications between July and November 2026 alone).

1. **Status refresh** — re-verify every standard mapped to the chapter in `STANDARDS_CATALOGUE.md` against its official source (IETF Datatracker / RFC Editor, openid.net/specs, W3C TR history pages, NIST CSRC, vendor documentation). Record date checked.
2. **Primary-source reading** — read the normative text of each owned specification (not summaries). Record section numbers relied upon.
3. **Errata and security research** — check RFC errata, published CVEs for reference implementations, and peer-reviewed formal analyses (for example, the formal analyses of OAuth, OpenID Connect and FAPI 2.0 by the University of Stuttgart group).
4. **Implementation verification** — confirm product behaviour and configuration field names against current vendor documentation for the pinned lab versions (`labs/LAB_STRATEGY.md` §2).
5. **Record** — update `RESEARCH_REGISTER.md` (what was checked, when, outcome) and `BIBLIOGRAPHY.md`.

Research source priority follows §11 of the authoring instruction. Secondary sources (blogs, vendor marketing) are never cited as the basis for a normative or status claim.

#### E.3 Chapter authoring workflow

For each chapter (Phase 3 of the instruction):

```text
NOT STARTED → RESEARCHING → DRAFTING → TECHNICAL REVIEW → (REVISION REQUIRED ↔ TECHNICAL REVIEW) → COMPLETE
```

1. Review prerequisites and the owning/applying topics in `CROSS_REFERENCES.md`.
2. Research (§E.2).
3. Technical outline against the 30-section template (record which sections are inapplicable and why).
4. Diagrams (Mermaid source in `diagrams/chNN-*.mmd`, embedded in the chapter).
5. Draft prose.
6. Implementation examples (source in `code/`, `terraform/`, `kubernetes/`; chapters embed excerpts with file references).
7. Security analysis (threat model table per `EDITORIAL_GUIDELINES.md` §9).
8. Laboratory (in `labs/lab-NN-*/`).
9. References.
10. Accuracy self-review against `QUALITY_CHECKLIST.md`.
11. Update `CROSS_REFERENCES.md`, `GLOSSARY.md`, `ACRONYMS.md`, `STANDARDS_CATALOGUE.md`, reference architecture.
12. Independent technical review (§E.4).
13. Update `PROGRESS.md`.

Large chapters (most Full-depth protocol chapters) are drafted in sections across several working sessions; the chapter file is versioned and earlier drafts are moved to `archive/` rather than overwritten.

#### E.4 Technical review methodology

Each chapter receives an **independent** review: the reviewer has not participated in drafting, reads only the chapter, its referenced specifications and the quality checklist, and reports findings in a structured review record (`chapters/<part>/chNN-review.md`). Reviews are performed from the six perspectives in Phase 4 of the instruction. Each perspective has a focused question set:

| Perspective | Primary questions |
|---|---|
| Identity Architect | Are roles, trust relationships and boundaries correct? Are the required concept distinctions (§3.3 of the instruction) preserved? Is the Enterprise One placement consistent? |
| Security Architect | Is the threat model complete (assets, actors, entry points, boundaries, scenarios, preventive/detective/recovery controls)? Are any examples insecure if copied? |
| Cryptography Engineer | Are algorithm choices, key sizes, nonce/IV handling, KDF parameters, signature validation steps and trust-anchor handling correct? Is authentication-by-key-possession distinguished from authorization? |
| Software Engineer | Does the code compile/run? Are error paths handled? Is anything incomplete presented as production-ready? |
| Cloud Architect | Are cloud service behaviours, IAM policy semantics, quotas and regional constraints correct for the pinned versions? |
| Production Operations Engineer | Are monitoring, failure modes, rotation, revocation, capacity and recovery covered? |

Findings are classified **Blocking** (technical error, insecure example, wrong standard reference, missing trust boundary), **Major** (incomplete flow, missing failure scenario, outdated recommendation) or **Minor** (clarity, terminology). A chapter cannot be COMPLETE with open Blocking or Major findings.

Labs are additionally validated by executing them from a clean environment (§D of `labs/LAB_STRATEGY.md`).

#### E.5 Publication format

**Source format:** CommonMark-compatible Markdown with GitHub-flavoured tables, fenced code blocks and Mermaid diagrams, one file per chapter (`chapters/<part>/chNN-<slug>.md`), UTF-8, LF line endings.

**Build:** Pandoc-based pipeline in `publication/` producing:

- **PDF** (print and screen) via Pandoc → LaTeX, with Mermaid diagrams pre-rendered to SVG/PDF by Mermaid CLI.
- **EPUB 3** for e-readers.
- **HTML** static site with search, for the online companion.

Code, Terraform and Kubernetes manifests are kept as separately testable files and pulled into the book by include directives, so that the printed listing is always the tested listing.

**Front and back matter** (Phase 6 of the instruction): title page; copyright and publication placeholders; preface; how to use this book; prerequisites; table of contents; 70 chapters; glossary; acronym index; standards index; RFC index; architecture diagram index; laboratory index; bibliography; subject index; Appendix A — complete Enterprise One architecture. Additional appendices proposed: **B** — Lab environment setup reference; **C** — Message format quick reference (OAuth/OIDC/SAML/WebAuthn parameters); **D** — Standards status timeline; **E** — ADR collection; **F** — Identity system testing and conformance.

#### E.6 Quality gates

Quality gates are defined in `QUALITY_CHECKLIST.md`. They implement the ten gates in §18 of the instruction, with a concrete pass criterion for each.

#### E.7 Progress tracking

`PROGRESS.md` holds the status of every chapter (status vocabulary from §18 of the instruction), its review record, its lab status and the date of last standards refresh. It is updated after every chapter state change. Project-level milestones:

| Milestone | Exit criterion |
|---|---|
| M0 — Phase 1 approved | Author approves this blueprint (or approves with changes). |
| M1 — Lab foundation | Local lab base (`labs/LAB_STRATEGY.md` §3) builds and passes smoke tests. |
| M2…M13 — Part complete | All chapters in the wave COMPLETE and Part integration review done. |
| M14 — Publication | Phase 6 artefacts built and checked. |

#### E.8 Durability of the project files

The authoring instruction requires that completed work does not live only in conversation history. The working copy of this project lives in the authoring workspace and is delivered as an archive after every working session. A durable home must be chosen by the author before Phase 3 begins — for example, a Git repository the author owns, or a folder on the author's computer connected to the authoring environment. See the open decisions in `PROGRESS.md` §3.

#### E.9 Scale estimate

For planning only. A Full-depth protocol chapter with diagrams, message examples, threat model and a complete lab is expected to be 12,000–25,000 words plus code; a Focused chapter 5,000–9,000 words. With 64 Full and 6 Focused chapters the main text is expected to be in the order of 0.9–1.4 million words, plus the code and infrastructure repository. Each Full chapter is expected to require several working sessions (research, drafting in sections, lab build and execution, independent review, revision).


---

## TABLE OF CONTENTS — Identity Engineering

**Status:** PROPOSED (Phase 1) · **Version:** 0.1.0 · **Date:** 2026-11-12

Conventions:

- Baseline sections from the authoring instruction are listed unchanged, except where noted under "Corrections".
- **[+]** marks a section added in Phase 1. **[NEW CHAPTER]** marks a supplementary chapter.
- Sections are listed compactly, separated by " · ". Every chapter additionally follows the 30-section chapter template (`EDITORIAL_GUIDELINES.md` §3); the lists below are the *subject* sections.
- Chapter numbers are authoring numbers. Final publication numbers are in §3.

---

### 1. Front matter

Title page · Copyright and publication information · Preface · How to use this book · Prerequisites · Notation and conventions **[+]** · Table of contents

---

### 2. Chapters

#### PART I — FOUNDATIONS OF DIGITAL IDENTITY

**Chapter 1: Introduction to Digital Identity**
Evolution of digital identity · Identity in traditional computing · Identity in distributed computing · Identity in cloud-native environments · Identity as a security control plane · Modern identity architecture · Future of digital identity · Introducing Enterprise One **[+]** · How this book is organized **[+]**

**Chapter 2: Identity, Authentication, Authorization and Accountability**
Digital identity · Identification · Authentication · Authorization · Accounting and auditing · Access control · Trust establishment · Identity assurance · Non-repudiation · Identity lifecycle · Authentication versus identity proofing **[+]** · Authorization versus access enforcement **[+]** · Assurance versus confidence: AAL, IAL, FAL **[+]**

**Chapter 3: Types of Digital Identity**
Workforce identity · Consumer identity · Partner identity · Privileged identity · Application identity · Service identity · Machine identity · Device identity · Workload identity · API identity · AI agent identity · Decentralized identity · A taxonomy of principals and their lifecycles **[+]**

**Chapter 4: Identity Architecture and Ecosystem**
Identity Providers · Service Providers · Relying Parties · Authorization Servers · Resource Servers · Federation brokers · Identity directories · Credential stores · Policy engines · Trust authorities · Identity architecture patterns · Centralized and decentralized identity · Logical roles versus deployable services **[+]** · Trust relationships and how failures propagate **[+]**

**Chapter 4A: Cryptographic Foundations for Identity Engineering [NEW CHAPTER]**
Security goals: confidentiality, integrity, authenticity, non-repudiation · Randomness and entropy · Cryptographic hash functions (SHA-2, SHA-3) · Message authentication codes (HMAC) · Symmetric encryption and AEAD (AES-GCM, ChaCha20-Poly1305) · Key derivation (HKDF; password-based KDFs introduced, detailed in Ch 6) · Asymmetric cryptography: RSA, ECDSA, EdDSA · Key agreement (ECDH, X25519) and key encapsulation (ML-KEM) · Digital signatures and what they do and do not prove · Public-key validation and trust anchors · Key generation, storage and hardware protection · Key rotation and revocation · Algorithm identifiers and negotiation · Cryptographic agility · Post-quantum threat model (introduction; migration in Ch 60A) · Common misuse patterns in identity systems

#### PART II — MODERN AUTHENTICATION ENGINEERING

**Chapter 5: Authentication Fundamentals**
Authentication factors · Knowledge, possession and inherence · Authentication assurance levels · Authentication protocols · Credential lifecycle · Authentication boundaries · Authentication errors and failure handling · Phishing resistance as a property **[+]** · Usability, accessibility and inclusion **[+]** · Authenticator types under NIST SP 800-63B-4 **[+]**

**Chapter 6: Passwords and Passwordless Authentication**
Password storage · Password hashing · Salting · Argon2id · bcrypt · scrypt · PBKDF2 **[+]** · Password policy · Credential stuffing · Password spraying · Breached-password screening **[+]** · Passwordless architecture · Password managers · Credential recovery

**Chapter 7: Multi-Factor and Adaptive Authentication**
MFA architecture · OTP · TOTP and HOTP · SMS authentication limitations · Push authentication · Number matching · Risk-based authentication · Adaptive authentication · Device posture · Behavioral signals · Authentication assurance · Step-up authentication · OAuth Step-Up Authentication Challenge (RFC 9470) **[+]**

**Chapter 8: FIDO2, WebAuthn, CTAP and Passkeys**
FIDO Alliance architecture · WebAuthn · CTAP · Authenticator architecture · Public-key credentials · Registration ceremony · Authentication ceremony · Challenge-response · Origin binding · RP ID · Related origin requests **[+]** · Attestation · FIDO Metadata Service **[+]** · Discoverable credentials · Synced passkeys · Device-bound credentials · Passkey lifecycle · Credential exchange between providers **[+]** · Passkey security and recovery · WebAuthn Level 3 changes **[+]**

**Chapter 9: Biometrics and Hardware-Backed Authentication**
Fingerprint authentication · Facial recognition · Iris recognition · Biometric templates · Liveness detection · Presentation and injection attacks **[+]** · False acceptance and rejection · TPM · Secure Enclave · HSM · Hardware security keys · Trusted execution environments · Secure key storage

**Chapter 10: Sessions, Cookies and Authentication State**
Session-based authentication · Stateless authentication · Cookies · Cookie attributes · SameSite · HttpOnly · Secure cookies · Cookie prefixes (`__Host-`, `__Secure-`) **[+]** · Session fixation · Session hijacking · Session renewal · Session revocation · Logout · Single Logout · Concurrent sessions · Distributed session management · Backend-for-Frontend patterns · Device-bound session credentials (emerging) **[+]**

**Chapter 11: Identity Proofing, Enrollment and Recovery**
Identity proofing · Remote identity verification · Digital onboarding · Identity assurance · Document verification · Identity binding · Account recovery · Credential recovery · Recovery codes · Recovery attacks · Account takeover prevention · Fraud detection · Synthetic identity and deepfake threats **[+]** · Equity and alternative proofing paths **[+]**

#### PART III — FEDERATION AND AUTHENTICATION PROTOCOLS

**Chapter 12: SAML 2.0**
SAML architecture · Assertions · Authentication statements · Attribute statements · Authorization decision statements · Protocol messages · Bindings · Profiles · Metadata · XML signatures · XML encryption · SP-initiated SSO · IdP-initiated SSO · Single Logout · SAML security vulnerabilities · Enterprise implementation · SAML versus WS-Federation **[+]**

**Chapter 12A: Tokens and Assertions: JWT and the JOSE Family [NEW CHAPTER]**
Why tokens: bearer artifacts and self-contained claims · JSON Web Signature (JWS) · JSON Web Encryption (JWE) · JSON Web Key (JWK) and JWK Sets · JSON Web Algorithms (JWA) · JSON Web Token (JWT) claims · Explicit typing (`typ`) and cross-JWT confusion · JWT validation algorithm, step by step · JWT Best Current Practices (RFC 8725) · JWT access tokens (RFC 9068) · Proof-of-possession key semantics (`cnf`, RFC 7800) and JWK thumbprints (RFC 7638) · CBOR/COSE/CWT (overview) · JWT versus opaque tokens · Signed versus encrypted tokens · JWT attack catalogue (algorithm confusion, `none`, key injection, `kid` injection) · Libraries and safe defaults

**Chapter 13: OAuth 2.0 Architecture and Fundamentals**
Historical background · OAuth architecture · Roles · Authorization grants · Authorization code flow · Client credentials flow · Device authorization grant · Refresh token grant · Scopes · Resources · Access tokens · Refresh tokens · Client registration · Client authentication · Authorization server · Resource server · Token lifecycle · OAuth is delegation, not authentication **[+]** · Authorization server metadata (RFC 8414) **[+]**

**Chapter 14: Modern OAuth 2.0 Security**
PKCE · PAR · JAR · JARM · DPoP · mTLS-bound access tokens · Private Key JWT · Client authentication · Token binding concepts (historical; see Corrections) · Redirect URI security · Authorization response validation · Issuer identification (RFC 9207) **[+]** · OAuth Security BCP · OAuth 2.1 developments and standardization status · Modern OAuth deployment patterns

**Chapter 15: Advanced OAuth Capabilities**
Token exchange · RFC 8693 · Resource indicators · Rich Authorization Requests · RFC 9396 · Token introspection · JWT introspection responses (RFC 9701) **[+]** · Token revocation · Dynamic client registration · Client ID Metadata Documents (draft) **[+]** · Pushed authorization requests (cross-reference to Ch 14) · Client assertions · Attestation-based client authentication (draft) **[+]** · Sender-constrained tokens · Delegation · On-behalf-of flows · Cross-domain authorization · Identity and authorization chaining across domains **[+]** · Protected resource metadata (RFC 9728) **[+]** · GNAP (RFC 9635) as an alternative **[+]**

**Chapter 16: OpenID Connect**
OIDC architecture · Discovery · JWKS · ID tokens · Access tokens · UserInfo · Claims · Standard claims · Authentication requests · Nonce · State · Authorization code flow · Hybrid and implicit flow history · RP and OP · Dynamic registration · Session management · Front-channel and back-channel logout · RP-initiated logout **[+]** · OIDC security considerations · Identity assurance claims (OpenID Connect for Identity Assurance) **[+]**

**Chapter 17: Enterprise Federation and Single Sign-On**
Federation architecture · Trust establishment · Cross-domain authentication · IdP-initiated versus SP-initiated SSO · Identity brokering · Federation gateways · Home realm discovery · Multiple identity providers · B2B federation · Federation lifecycle · Federation trust management · Federation versus SSO **[+]**

**Chapter 18: Legacy and Network Authentication Protocols**
Kerberos · Ticket Granting Tickets · Service tickets · KDC · Active Directory · LDAP · LDAPS · RADIUS · TACACS+ · NTLM and its security limitations · Legacy authentication modernization · Hybrid identity environments · Kerberos armoring (FAST) and PKINIT **[+]**

**Chapter 19: SCIM and Identity Provisioning**
SCIM architecture · SCIM 2.0 · Users and Groups resources · Schemas · Filters · Bulk operations · PATCH · Provisioning · Deprovisioning · Identity synchronization · Provisioning security · SCIM integration patterns

**Chapter 20: Advanced Federation and Financial-Grade Identity**
OpenID Federation · Federation trust chains · Trust marks · OpenID Federation 1.0 versus 1.1 **[+]** · FAPI 2.0 · FAPI 2.0 Message Signing **[+]** · Financial-grade API security · CIBA · Decoupled authentication · High-assurance federation · Trust anchors · Federation metadata management

#### PART IV — AUTHORIZATION ENGINEERING

**Chapter 21: Authorization Fundamentals**
Authorization architecture · Subjects · Objects · Resources · Actions · Permissions · Policies · Context · Decision and enforcement · Authorization lifecycle · Centralized and distributed authorization · OAuth scopes versus access-control decisions **[+]** · ACLs and capability-based security **[+]**

**Chapter 22: Role-Based Access Control**
RBAC fundamentals · Roles · Permissions · Users and groups · Role hierarchies · Constraints · Separation of duties · Static and dynamic RBAC · Enterprise RBAC · RBAC limitations

**Chapter 23: Attribute-Based Access Control**
ABAC architecture · Subject attributes · Resource attributes · Action attributes · Environmental attributes · Policy evaluation · Context-aware authorization · Attribute authorities · Attribute quality · ABAC implementation

**Chapter 24: Relationship-Based Access Control**
ReBAC · Relationship graphs · Object relationships · Hierarchical authorization · Graph-based permission evaluation · Zanzibar architecture · Tuple-based authorization · Consistency models · Scaling relationship-based access control

**Chapter 25: Policy-Based Authorization**
Policy models · Policy languages · Policy administration · Policy evaluation · Policy versioning · Policy distribution · Policy lifecycle · Dynamic policies · Policy conflicts · Policy governance · Policy testing and verification **[+]**

**Chapter 26: Modern Authorization Engines**
Open Policy Agent · Rego · AWS Cedar · XACML · Zanzibar-style engines · Centralized policy engines · Embedded authorization · Policy decision services · OpenID AuthZEN Authorization API **[+]** · Performance and caching · Distributed policy evaluation

**Chapter 27: Authorization Architecture and Enforcement**
Policy Enforcement Point · Policy Decision Point · Policy Administration Point · Policy Information Point · Policy retrieval · Context enrichment · Decision caching · Fail-open versus fail-closed · Distributed enforcement · Authorization observability · Standardizing the PEP–PDP interface (AuthZEN) **[+]**

**Chapter 28: Advanced Authorization and Delegation**
Fine-grained authorization · Delegated permissions · Consent · User-Managed Access (UMA 2.0) **[+]** · Just-in-Time authorization · Time-bound permissions · Dynamic authorization · Attribute propagation · Permission revocation · Continuous authorization · Authorization decision auditability · GNAP delegation model **[+]**

#### PART V — MACHINE AND WORKLOAD IDENTITY

**Chapter 29: Non-Human Identity Engineering**
Non-human identity lifecycle · Application identities · Service accounts · Machine identities · API clients · Automation identities · CI/CD identities · OIDC-federated CI identities and keyless signing **[+]** · Workload identities · Identity ownership · Identity inventory · Machine identity governance · Non-human identity risks · IETF WIMSE architecture overview **[+]**

**Chapter 30: Service-to-Service Authentication and Authorization**
Service-to-service trust · Service identity · Mutual authentication · Credential distribution · Service authorization · Token propagation · Transaction tokens (draft) **[+]** · Delegated service access · Service identity federation · East-west traffic security · Microservice trust boundaries · WIMSE service-to-service protocol (draft) **[+]**

**Chapter 31: PKI, X.509 and Mutual TLS**
Public Key Infrastructure · Certificate authorities · Root and intermediate CAs · X.509 certificates · Certificate chains · Certificate signing requests · Certificate validation · Certificate revocation · CRL · OCSP · Certificate Transparency **[+]** · TLS handshake (TLS 1.3, RFC 9846) · Mutual TLS · Client certificate authentication · Certificate-bound tokens · Certificate lifecycle management · Automated renewal · ACME and ACME Renewal Information **[+]** · Public certificate validity reductions (CA/B Forum SC-081v3) **[+]**

**Chapter 31A: Device Identity, Attestation and Network Access [NEW CHAPTER]**
Device identity versus workload identity versus user identity · Device certificates and enrollment (SCEP, EST, ACME device attestation) · TPM 2.0 endorsement and attestation keys · Remote attestation: IETF RATS architecture (RFC 9334) and Entity Attestation Tokens · Platform attestation on mobile operating systems · MDM/UEM-issued identities and compliance · IEEE 802.1X and EAP-TLS network access · RADIUS in network access control · Device posture signals for Zero Trust · Device identity lifecycle: enrollment, renewal, loss, decommissioning · Threat model: device cloning, attestation replay, enrollment abuse

**Chapter 32: SPIFFE and SPIRE**
SPIFFE architecture · SPIRE architecture · Trust domains · Node attestation · Workload attestation · Attestation plugin model and selector design (replaces duplicate entry; see Corrections) · SPIFFE IDs · X.509-SVID · JWT-SVID · Workload API · Trust bundles · Federation · Credential rotation · Production deployment · SPIFFE and the WIMSE workload identifier **[+]**

**Chapter 33: Cloud Workload Identity**
Cloud-native identity · AWS IAM · IAM roles · STS · AssumeRole · OIDC federation · IAM Roles for Service Accounts · EKS Pod Identity · IAM Roles Anywhere **[+]** · Kubernetes service accounts · Projected service account tokens **[+]** · Azure Workload Identity · Google Cloud Workload Identity Federation · Cross-account identity · Cross-cloud identity · Credential isolation · Short-lived credentials

**Chapter 34: Machine-to-Machine OAuth**
Client credentials flow · OAuth confidential clients · Client secrets · Private Key JWT · mTLS client authentication · Workload OAuth · Workload identity federation for OAuth clients **[+]** · Token exchange · Client registration · Credential rotation · Service authorization · M2M security patterns

**Chapter 35: Secrets and Credential Lifecycle Management**
Secrets management architecture · Vaults · Secret distribution · Credential issuance · Dynamic secrets · Credential rotation · Certificate rotation · Key rotation · Secret revocation · HSM integration · Cloud KMS · CI/CD secrets · Kubernetes secrets · External Secrets Operator · Secrets leakage prevention · Machine identity inventory · Secret scanning and incident handling **[+]**

**Chapter 36: Service Mesh Identity and Security**
Service mesh architecture · Istio · Envoy · Control plane and data plane · Sidecar and ambient data planes **[+]** · Workload identity · mTLS · Peer authentication · Request authentication · Authorization policies · Trust domain migration · Certificate rotation · Zero Trust service communication · Multi-cluster identity

#### PART VI — ZERO TRUST ARCHITECTURE

**Chapter 37: Zero Trust Principles**
Traditional perimeter security · Evolution of Zero Trust · Never trust, always verify · Identity-centric security · Explicit trust · Least privilege · Continuous verification · Zero Trust components · Zero Trust maturity

**Chapter 38: NIST Zero Trust and BeyondCorp**
NIST SP 800-207 · NIST SP 800-207A (cloud-native) **[+]** · BeyondCorp · Policy Engine · Policy Administrator · Policy Enforcement Point · Policy Decision Process · Enterprise resources · Identity systems · Device security · Network architecture · Zero Trust deployment models · Mapping NIST ZTA terms to the PEP/PDP model of Chapter 27 **[+]**

**Chapter 39: Zero Trust Networking and Microsegmentation**
Network segmentation · Microsegmentation · Software-defined perimeter · Identity-aware proxies · Secure access service edge · ZTNA · East-west security · North-south security · Cloud network identity · Workload isolation · Network policy enforcement

**Chapter 40: Continuous Authentication and Authorization**
Continuous access evaluation · Contextual identity · Risk-based access · Device posture · Location and behavioral context · Session re-evaluation · Dynamic authorization · Identity risk signals · Continuous trust assessment · Policy enforcement · Revocation and reauthentication · Vendor CAE implementations versus open standards **[+]**

**Chapter 40A: Shared Signals: SSF, CAEP and RISC [NEW CHAPTER]**
Why identity events must cross boundaries · Security Event Tokens (RFC 8417) · Subject identifiers (RFC 9493) · SET delivery: push (RFC 8935) and poll (RFC 8936) · Shared Signals Framework 1.0: transmitters, receivers, streams, configuration and verification · CAEP 1.0 event types (session revoked, credential change, assurance level change, device compliance change, token claims change) · RISC 1.0 event types · Receiver policy: informational versus enforced events · Security of event streams · Integration with IdPs, SaaS, ITDR and SIEM · Enterprise One event topology

#### PART VII — ENTERPRISE IDENTITY MANAGEMENT

**Chapter 41: Identity Lifecycle Management**
Joiner, mover, leaver · Identity provisioning · HR-driven identity · Attribute synchronization · Account creation · Account suspension · Deprovisioning · Access reviews · Entitlement management · Identity lifecycle automation

**Chapter 42: Identity Governance and Administration**
IGA architecture · Access certification · Entitlement governance · Role mining · Access requests · Approval workflows · Separation of duties · Policy compliance · Audit evidence · Governance automation · CIEM and CIEM versus CSPM **[+]** · Non-human identities in governance **[+]**

**Chapter 43: Privileged Access Management**
PAM architecture · Privileged accounts · Privileged sessions · Credential vaulting · Just-in-Time access · Just-Enough Administration · Session recording · Break-glass accounts · Privileged identity lifecycle · Administrative access monitoring · Privileged access for cloud control planes **[+]**

**Chapter 44: Directory Services and Enterprise Identity**
Active Directory · Entra ID · LDAP directories · Directory synchronization · Identity federation · Hybrid identity · Enterprise directory design · Group management · Directory security · Identity source of truth · Enterprise identity modernization · Tiered administration model **[+]**

#### PART VIII — APPLICATION, API AND DISTRIBUTED IDENTITY

**Chapter 45: API Authentication and Authorization**
API security architecture · API Gateway identity · OAuth-protected APIs · JWT validation · Opaque token introspection · API scopes · Audience validation · mTLS · Token exchange · API authorization · API security policies · API key limitations · Rate limiting · API security monitoring · Protected resource metadata for APIs **[+]** · OWASP API Security Top 10 mapping **[+]**

**Chapter 46: Browser, Mobile, SPA and BFF Security**
Traditional web applications · Single Page Applications · Native mobile applications · Desktop applications · Backend-for-Frontend · Public and confidential clients · Secure token storage · Browser session security · Mobile device security · Deep linking · Redirect URI security · Mobile app authentication · App attestation **[+]** · Application logout · OAuth 2.0 for Browser-Based Applications (RFC 10017) **[+]** · OAuth 2.0 for Native Apps (RFC 8252) **[+]**

**Chapter 47: Distributed Systems and Multi-Cloud Identity**
Distributed identity architecture · Identity propagation · Token propagation · Cross-service authorization · Multi-cloud identity · Multi-region identity · Cross-account trust · Distributed policy engines · Identity caching · Revocation propagation · Resilience · Identity consistency · Distributed tracing and audit correlation · Cross-domain chaining and transaction tokens in practice **[+]**

**Chapter 48: Multi-Tenant Identity and B2B Security**
Multi-tenant identity architecture · Tenant isolation · Tenant-specific identity providers · Tenant-specific authorization · B2B federation · Cross-organization trust · Delegated administration · Tenant onboarding · Tenant lifecycle · Data isolation · Multi-tenant authorization · Enterprise partner access

#### PART IX — DECENTRALIZED AND EMERGING IDENTITY

**Chapter 49: Decentralized Identity and DID**
Centralized versus decentralized identity · Decentralized Identifiers · W3C DID Core · DID v1.1 and Controlled Identifiers **[+]** · DID methods · DID documents · DID resolution · Key management · Trust models · DID security and privacy · Practical use cases

**Chapter 50: Verifiable Credentials and Digital Identity Wallets**
Verifiable Credentials Data Model · Issuer · Holder · Verifier · Credential issuance · Credential presentation · Credential verification · Selective disclosure · Digital identity wallets · Revocation and status · Token Status List and Bitstring Status List **[+]** · Credential lifecycle · OpenID4VCI · OpenID4VP · DCQL **[+]** · SD-JWT · SD-JWT VC · ISO/IEC 18013-5 mdoc **[+]** · OpenID4VC High Assurance Interoperability Profile (HAIP) **[+]** · W3C Digital Credentials API **[+]** · Wallet and key attestation **[+]** · EU Digital Identity Wallet ecosystem **[+]** · Privacy considerations

**Chapter 51: Privacy-Preserving Identity**
Data minimization · Selective disclosure · Zero-knowledge proofs · Anonymous credentials · Unlinkability · Privacy-preserving authentication · Attribute disclosure · Identity correlation · Privacy-enhancing technologies · GDPR considerations · Privacy versus fraud prevention · Age assurance **[+]**

**Chapter 52: AI Agent Identity and Autonomous Authorization**
Identity of AI agents · Agent registration · Agent authentication · Agent authorization · Delegated human authority · Agent-to-agent trust · Machine credentials · Agent identity lifecycle · Tool invocation authorization · Capability-based permissions · Agent privilege boundaries · Short-lived credentials · Human approval and escalation · Agent activity auditing · MCP and identity security (overview; detail in Ch 52A) · Autonomous workload identity · Risks of confused deputy and privilege escalation · Prompt injection as an authorization problem **[+]**

**Chapter 52A: Agent Protocol Security: MCP, Agent-to-Agent Trust and Enterprise-Managed Authorization [NEW CHAPTER]**
MCP architecture: hosts, clients, servers, transports · MCP specification versioning and the 2026-07-28 revision · MCP authorization: OAuth 2.1 profile, protected resource metadata discovery, resource indicators, issuer validation · Client registration: Client ID Metadata Documents, pre-registration, dynamic registration (deprecated path) · Token audience binding and the token pass-through anti-pattern · Enterprise-managed authorization for MCP · Agent-to-agent protocols and their trust models · Tool and server supply-chain risk · Threat model: confused deputy, tool poisoning, cross-server token misuse, consent phishing · Enterprise One MCP gateway pattern

#### PART X — IDENTITY THREAT MODELLING AND SECURITY OPERATIONS

**Chapter 53: Identity Threat Detection and Response**
Identity Threat Detection and Response · Identity attack surfaces · Identity telemetry · Authentication anomaly detection · Privilege escalation detection · Credential compromise detection · Token misuse detection · Behavioral analytics · Identity threat intelligence · SIEM integration · Incident response · Consuming shared signals for detection **[+]**

**Chapter 54: Identity Attacks and Exploitation Techniques**
Credential stuffing · Password spraying · Phishing · Adversary-in-the-middle phishing **[+]** · MFA fatigue · Session hijacking · Token theft · Replay attacks · Golden SAML · Kerberoasting · Pass-the-ticket · Pass-the-hash · OAuth redirect attacks · Consent phishing **[+]** · JWT attacks · Certificate compromise · Confused deputy attacks · Privilege escalation · Supply-chain attacks against workloads · Mapping to MITRE ATT&CK **[+]**
*(Defensive perspective with safe laboratory demonstrations only.)*

**Chapter 55: Identity Security Monitoring and Audit**
Authentication logs · Authorization logs · Federation logs · Token issuance logs · Certificate logs · Privileged access logs · Identity lifecycle events · SIEM integration · Security dashboards · Detection engineering · Alert correlation · Audit evidence · Retention and privacy · Incident forensics · Common identity event schema for Enterprise One **[+]**

**Chapter 56: Identity Incident Response and Recovery**
Identity incident classification · Credential compromise · Account takeover · Signing-key compromise · Certificate compromise · Identity provider compromise · Emergency revocation · Token invalidation · Session termination · Trust relationship recovery · Disaster recovery · Forensic investigation · Lessons learned

#### PART XI — ENTERPRISE IMPLEMENTATION AND REFERENCE ARCHITECTURES

**Chapter 57: Building an Enterprise Identity Platform**
Identity platform architecture · Identity provider selection · Authentication architecture · Federation architecture · Authorization architecture · Identity broker · Directory integration · Identity lifecycle · Audit and compliance · Enterprise integration patterns

**Chapter 58: Cloud Identity Architecture**
AWS identity architecture · Microsoft Azure identity architecture · Google Cloud identity architecture · Multi-account and multi-subscription identity · Cloud federation · Cloud IAM · Workload identity · Cross-cloud trust · Cloud authorization · Cloud security monitoring · CIEM in multi-cloud estates **[+]**

**Chapter 59: Kubernetes and Cloud-Native Identity Reference Architecture**
Kubernetes identity model · Service account security · Workload identity · EKS identity architecture · IRSA · EKS Pod Identity · SPIFFE/SPIRE · Istio · Envoy · External Secrets · Certificate management · mTLS · Policy enforcement · Admission control as identity policy **[+]** · Terraform implementation · Production operations

**Chapter 60: Identity Platform Operations, Migration and Resilience**
Identity platform availability · High availability · Multi-region architecture · Disaster recovery · Backup and restore · Key management · Certificate lifecycle · Signing-key rotation · Token revocation · Performance · Scalability · Capacity planning · Migration strategies · Legacy modernization · Vendor migration · Operational maturity · Cost optimization · Testing identity systems: conformance, negative and fuzz testing **[+]**

**Chapter 60A: Post-Quantum Migration for Identity Infrastructure [NEW CHAPTER]**
Harvest-now-decrypt-later versus forge-later: which identity assets are at risk · NIST PQC standards (FIPS 203, 204, 205; FIPS 206 status) · Hybrid key agreement in TLS 1.3 (RFC 10024) · PQC in X.509 (ML-DSA, ML-KEM identifiers; composite signatures status) · PQC in JOSE/COSE (status) · Impact on certificate chains, handshake sizes and token sizes · Cryptographic inventory for identity systems · Migration sequencing: transport first, then PKI, then token signing · HSM and KMS readiness · Interoperability and fallback detection · Enterprise One PQC roadmap

#### PART XII — STANDARDS, GOVERNANCE AND THE FUTURE

**Chapter 61: Identity Standards and Regulatory Frameworks**
NIST SP 800-63 · NIST SP 800-207 · ISO 27001 · ISO 27002 · ISO 29115 · ISO/IEC 24760 **[+]** · SOC 2 · PCI DSS · GDPR · eIDAS 2.0 **[+]** · Financial-services regulation: PSD2 SCA, DORA, NIS2 and others as researched **[+]** · OWASP ASVS · OWASP API Security Top 10 · FIDO standards · W3C standards · IETF standards · OASIS standards · OpenID Foundation standards · CNCF security specifications · Regulatory compliance mapping

**Chapter 62: Enterprise Identity Governance and Architecture Maturity**
Identity architecture maturity · Identity governance models · Identity ownership · Control frameworks · Risk management · Access governance · Non-human identity governance · Identity KPIs · Audit readiness · Architecture review · Enterprise maturity assessment

**Chapter 63: Future of Authentication and Authorization**
Passwordless future · Passkey adoption · Continuous identity · Decentralized identity · AI agent identity · Autonomous authorization · Privacy-preserving authentication · Post-quantum cryptography · Cryptographic agility · Emerging trust models · Future federation standards · Identity infrastructure evolution

**Chapter 64: The Complete Enterprise Identity Blueprint**
Complete architecture covering: human workforce identities · external customers · business partners · administrators · privileged accounts · application identities · machine identities · cloud workloads · Kubernetes workloads · APIs · microservices · service mesh · AI agents · identity federation · authentication · authorization · Zero Trust · identity governance · security monitoring · incident response.
Deliverables: complete architecture · deployment model · technology decisions · security boundaries · data flows · trust relationships · threat model · operational model · implementation roadmap.

---

### 3. Authoring-to-publication chapter number mapping

| Authoring | Publication | | Authoring | Publication | | Authoring | Publication |
|---|---|---|---|---|---|---|---|
| 1–4 | 1–4 | | 31A | 34 | | 52 | 56 |
| 4A | 5 | | 32–36 | 35–39 | | 52A | 57 |
| 5–12 | 6–13 | | 37–40 | 40–43 | | 53–60 | 58–65 |
| 12A | 14 | | 40A | 44 | | 60A | 66 |
| 13–31 | 15–33 | | 41–51 | 45–55 | | 61–64 | 67–70 |

---

### 4. Back matter

Glossary · Acronym index · Standards index · RFC index · Architecture diagram index · Laboratory index · Bibliography · Subject index

**Appendices:** A — Complete Enterprise One architecture · B — Laboratory environment reference **[+]** · C — Protocol message quick reference **[+]** · D — Standards status timeline **[+]** · E — Architecture Decision Records **[+]** · F — Identity system testing and conformance **[+]**

---

### 5. Corrections to the baseline TOC

1. Chapter 32: duplicate "Workload attestation" replaced with "Attestation plugin model and selector design".
2. Chapter 14 "Token binding concepts": retained, framed historically (IETF Token Binding, RFC 8471–8473, did not achieve broad browser deployment; modern sender-constraining uses DPoP or mTLS).
3. Chapter 15 "Pushed authorization requests": owned by Chapter 14; Chapter 15 cross-references and covers PAR + RAR combination only.
4. Chapter 13/14 "Client authentication": Chapter 13 owns the framework; Chapter 14 owns strong methods.


---

## CROSS REFERENCES — Chapter dependencies and topic ownership

**Status:** PROPOSED (Phase 1) · **Version:** 0.1.0 · **Date:** 2026-11-12

This file is the single source of truth for (1) which chapters depend on which, (2) which chapter *owns* each concept, and (3) the cross-references each chapter must contain. It is updated whenever a chapter is completed (step 11 of the authoring workflow in `BOOK_PLAN.md` §E.3).

---

### 1. Dependency graph

#### 1.1 Part-level dependencies

```mermaid
flowchart LR
    P1["Part I<br/>Foundations<br/>Ch 1-4, 4A"]
    P2["Part II<br/>Authentication<br/>Ch 5-11"]
    P3["Part III<br/>Federation and protocols<br/>Ch 12-20, 12A"]
    P4["Part IV<br/>Authorization<br/>Ch 21-28"]
    P5["Part V<br/>Machine identity<br/>Ch 29-36, 31A"]
    P6["Part VI<br/>Zero Trust<br/>Ch 37-40, 40A"]
    P7["Part VII<br/>Enterprise IAM<br/>Ch 41-44"]
    P8["Part VIII<br/>Application and distributed<br/>Ch 45-48"]
    P9["Part IX<br/>Emerging identity<br/>Ch 49-52, 52A"]
    P10["Part X<br/>Security operations<br/>Ch 53-56"]
    P11["Part XI<br/>Implementation<br/>Ch 57-60, 60A"]
    P12["Part XII<br/>Standards and future<br/>Ch 61-64"]

    P1 --> P2 --> P3
    P1 --> P4
    P3 --> P4
    P3 --> P5
    P4 --> P6
    P5 --> P6
    P3 --> P7
    P4 --> P7
    P3 --> P8
    P4 --> P8
    P5 --> P8
    P3 --> P9
    P4 --> P9
    P5 --> P9
    P2 --> P10
    P3 --> P10
    P5 --> P10
    P6 --> P11
    P7 --> P11
    P8 --> P11
    P10 --> P11
    P11 --> P12
    P9 --> P12
```

#### 1.2 Critical chapter chains

These chains carry the most forward references; a change in an upstream chapter requires review of every downstream chapter in the chain.

```mermaid
flowchart LR
    C4A["4A Crypto"] --> C12A["12A JOSE/JWT"] --> C13["13 OAuth"] --> C14["14 OAuth security"] --> C15["15 Advanced OAuth"]
    C12A --> C16["16 OIDC"]
    C13 --> C16
    C15 --> C28["28 Delegation"]
    C15 --> C34["34 M2M OAuth"]
    C15 --> C45["45 API security"]
    C15 --> C50["50 VCs and wallets"]
    C15 --> C52["52 Agent identity"] --> C52A["52A MCP and A2A"]
    C4A --> C31["31 PKI and mTLS"] --> C31A["31A Device identity"]
    C31 --> C32["32 SPIFFE/SPIRE"] --> C36["36 Service mesh"] --> C39["39 ZT networking"]
    C31 --> C33["33 Cloud workload identity"] --> C34
    C33 --> C59["59 K8s reference arch"]
    C32 --> C59
    C36 --> C59
    C21["21 AuthZ fundamentals"] --> C26["26 Engines"] --> C27["27 Enforcement"] --> C28
    C27 --> C38["38 NIST ZTA"] --> C40["40 Continuous"] --> C40A["40A Shared Signals"]
    C55["55 Monitoring"] --> C53["53 ITDR"] --> C56["56 IR"]
```

#### 1.3 Chapter prerequisite table

Hard prerequisites (must be read first) are in `BOOK_PLAN.md` §A.7. Soft prerequisites (helpful) and forward references (concepts introduced briefly then completed later) are listed here.

| Ch | Soft prerequisites | Forward references it must contain |
|---|---|---|
| 1 | — | 2, 3, 4, 37, 64 |
| 2 | — | 5, 11, 21, 27, 55 |
| 3 | — | 29, 31A, 33, 52 |
| 4 | — | 13, 16, 17, 27, 38 |
| 4A | — | 6, 12A, 31, 60A, 63 |
| 5 | 3 | 7, 8, 11, 61 |
| 6 | — | 8, 11, 53, 54 |
| 7 | 10 | 8, 40, 54 |
| 8 | 9 | 11, 46, 63 |
| 9 | — | 31A, 35 |
| 10 | 12A | 16, 46, 54 |
| 11 | 7 | 51, 61 |
| 12 | 12A | 17, 54, 56 |
| 12A | 12 | 13, 16, 40A, 50 |
| 13 | 10 | 14, 15, 34, 45 |
| 14 | 31 | 20, 34, 46 |
| 15 | 16 | 28, 34, 47, 52, 52A |
| 16 | 10 | 17, 20, 46 |
| 17 | 18 | 20, 44, 48 |
| 18 | 31 | 44, 54 |
| 19 | 22 | 41, 42 |
| 20 | 31 | 50, 61 |
| 21 | 13 | 22–28, 38 |
| 22 | — | 42 |
| 23 | 16 | 25, 26 |
| 24 | — | 26, 48 |
| 25 | 24 | 26, 27 |
| 26 | — | 27, 45, 59 |
| 27 | — | 38, 39, 45 |
| 28 | 22 | 40, 43, 52 |
| 29 | 19 | 33, 35, 42, 52 |
| 30 | 31 | 32, 36, 47 |
| 31 | 18 | 31A, 32, 35, 36, 60A |
| 31A | 40 | 38, 40 |
| 32 | 33 | 36, 59 |
| 33 | 32 | 47, 58, 59 |
| 34 | 31 | 45, 47 |
| 35 | 43 | 59 |
| 36 | 27 | 39, 59 |
| 37 | — | 38, 39, 40 |
| 38 | 31A | 39, 40 |
| 39 | 31A | 59 |
| 40 | 31A | 40A, 53 |
| 40A | 55 | 53 |
| 41 | 22 | 42, 43 |
| 42 | 29 | 43, 62 |
| 43 | 44 | 53, 56 |
| 44 | 17 | 57 |
| 45 | 26 | 47, 48 |
| 46 | 8 | — |
| 47 | 40A | 58 |
| 48 | 24 | 57 |
| 49 | 31 | 50 |
| 50 | 16, 20 | 51 |
| 51 | 4A | 63 |
| 52 | 30, 40 | 52A |
| 52A | 45 | 54 |
| 53 | 40A | 56 |
| 54 | — | 53, 56 |
| 55 | — | 53 |
| 56 | 60 | — |
| 57 | — | 64 |
| 58 | 42 | 64 |
| 59 | 26 | 64 |
| 60 | 56 | 60A |
| 60A | — | 63 |
| 61 | — | — |
| 62 | — | 64 |
| 63 | — | — |
| 64 | — | — |

---

### 2. Topic ownership matrix

The **owner** teaches the topic in full (all required sections from §3.1 and §6 of the authoring instruction). **Appliers** use it, add only context-specific material, and cross-reference the owner with the form "see Section NN.M".

| Topic | Owner | Appliers |
|---|---|---|
| Identification vs authentication vs authorization vs enforcement vs accountability | 2 | all |
| Identity types taxonomy | 3 | 29, 31A, 52 |
| Logical roles (IdP, RP, AS, RS, broker, PDP, PEP) | 4 | 13, 16, 17, 27, 38 |
| Hash, MAC, AEAD, signature, KDF, key agreement, KEM primitives | 4A | 6, 8, 12A, 31, 49, 51, 60A |
| Cryptographic agility | 4A | 60A, 63 |
| Authentication factors and AAL | 5 | 7, 8, 61 |
| Password hashing (Argon2id, bcrypt, scrypt, PBKDF2) | 6 | 18 |
| Credential stuffing and password spraying — defences | 6 | 53, 54 |
| HOTP/TOTP | 7 | 43 |
| Push MFA, number matching, MFA fatigue — defences | 7 | 54 |
| Step-up authentication (including RFC 9470) | 7 | 14, 40, 45 |
| WebAuthn/CTAP ceremonies, attestation, passkeys | 8 | 11, 46 |
| TPM, Secure Enclave, HSM, TEE | 9 | 31A, 35, 60A |
| Biometrics | 9 | 11 |
| Sessions, cookies, SameSite, session hijacking, logout concepts | 10 | 12, 16, 46, 54 |
| Identity proofing (IAL), recovery | 11 | 61 |
| SAML assertions, bindings, XML DSig, Golden SAML defences | 12 | 17, 54, 56 |
| JWS/JWE/JWK/JWA/JWT; JWT vs opaque; JWT attacks | 12A | 13, 16, 32, 40A, 45, 50, 54 |
| OAuth roles, grants, tokens, endpoints | 13 | all Part III–IX |
| Client authentication framework | 13 | 14, 34 |
| Client credentials grant (protocol) | 13 | 34 |
| Device authorization grant | 13 | 46 |
| PKCE, PAR, JAR, JARM, DPoP, mTLS-bound tokens, Private Key JWT, RFC 9700 | 14 | 20, 34, 45, 46 |
| OAuth 2.1 status | 14 | 52A |
| Token exchange (RFC 8693), resource indicators, RAR | 15 | 28, 34, 45, 47, 52 |
| Introspection, revocation, dynamic registration, CIMD | 15 | 45, 52A |
| Cross-domain identity chaining | 15 | 47 |
| Protected resource metadata (RFC 9728) | 15 | 45, 52A |
| GNAP | 15 | 28 |
| OIDC: ID token, nonce, discovery, JWKS, UserInfo, logout specifications | 16 | 17, 20, 46 |
| Federation vs SSO; brokering; home realm discovery | 17 | 44, 48 |
| Kerberos, NTLM, LDAP, RADIUS, TACACS+ | 18 | 31A, 44, 54 |
| SCIM 2.0 | 19 | 41, 48 |
| OpenID Federation; FAPI 2.0; CIBA | 20 | 50 |
| Subject/resource/action/context model; decision vs enforcement | 21 | 22–28, 38 |
| ACLs and capabilities | 21 | 24, 52 |
| RBAC, role hierarchies, SoD semantics | 22 | 42 |
| ABAC and attribute governance | 23 | 25, 40 |
| ReBAC and Zanzibar | 24 | 26, 48 |
| Policy lifecycle, testing and governance | 25 | 26, 62 |
| OPA/Rego, Cedar, XACML, Zanzibar-style engines | 26 | 27, 45, 59 |
| AuthZEN Authorization API | 26 | 27 |
| PEP/PDP/PAP/PIP placement, caching, fail modes | 27 | 38, 39, 45 |
| Consent, UMA, JIT and time-bound authorization, continuous authorization | 28 | 40, 43, 52 |
| Non-human identity lifecycle and inventory | 29 | 35, 42, 62 |
| CI/CD identity and keyless signing | 29 | 35, 54 |
| WIMSE architecture | 29 | 30, 32 |
| Service-to-service trust; transaction tokens | 30 | 36, 47 |
| X.509, path validation, CRL/OCSP, CT, ACME, mTLS | 31 | 31A, 32, 35, 36, 60, 60A |
| Device identity, RATS, 802.1X/EAP-TLS | 31A | 38, 39, 40 |
| SPIFFE IDs, SVIDs, SPIRE attestation, federation | 32 | 36, 59 |
| AWS STS/IRSA/EKS Pod Identity/Roles Anywhere; Azure WI; Google WIF | 33 | 47, 58, 59 |
| M2M OAuth operations | 34 | 45 |
| Vaults, dynamic secrets, KMS, ESO, secret leakage | 35 | 43, 59 |
| Istio/Envoy identity and authorization | 36 | 39, 59 |
| Zero Trust tenets and maturity | 37 | 38–40, 62 |
| NIST SP 800-207 logical components and deployment models | 38 | 39, 40 |
| Identity-aware proxies, ZTNA, microsegmentation | 39 | 59 |
| Risk signals and session re-evaluation | 40 | 40A, 53 |
| SET, SSF, CAEP, RISC | 40A | 47, 53 |
| Joiner-mover-leaver | 41 | 42, 44 |
| Access certification, entitlement governance, CIEM | 42 | 58, 62 |
| PAM, vaulting, JEA, break-glass | 43 | 56 |
| AD, Entra ID, hybrid directory design | 44 | 57 |
| API gateway identity, audience/scope enforcement | 45 | 47, 48 |
| SPA/BFF/native client architectures | 46 | — |
| Identity and revocation propagation across services and clouds | 47 | 58 |
| Tenant isolation | 48 | 57 |
| DID Core, DID methods, resolution | 49 | 50 |
| VC Data Model, OpenID4VCI/VP, SD-JWT, SD-JWT VC, mdoc, HAIP, status lists | 50 | 51 |
| ZKPs, anonymous credentials, unlinkability | 51 | 63 |
| Agent identity, delegated human authority, capability boundaries | 52 | 52A, 64 |
| MCP authorization, A2A trust | 52A | 64 |
| ITDR detections | 53 | 56 |
| Attack techniques and safe demonstrations | 54 | 53 |
| Log sources, event schema, retention | 55 | 53, 56 |
| Identity incident playbooks | 56 | 60 |
| Identity platform assembly | 57 | 64 |
| Multi-cloud identity estate | 58 | 64 |
| Cloud-native reference implementation (Terraform) | 59 | 64 |
| HA, DR, migration, signing-key rotation operations | 60 | 64 |
| PQC migration | 60A | 63 |
| Standards and regulatory mapping | 61 | 62 |
| Maturity assessment, KPIs | 62 | 64 |

---

### 3. Cross-reference log

Populated during Phase 3. One row per cross-reference inserted, so that renumbering in Phase 6 can be verified mechanically.

| From (chapter.section) | To (chapter.section) | Type (owner / forward / see-also) | Added | Verified |
|---|---|---|---|---|
| — | — | — | — | — |


---

## STANDARDS CATALOGUE — Identity Engineering

**Deliverable B · Status:** BASELINE (Phase 1) · **Version:** 0.1.0 · **Research date:** 2026-11-12

This catalogue records every major specification the book depends on: identifier, title, issuing body, status, publication date, official URL, chapter mapping and dependencies. It is the reference for the status labels used in chapters (`EDITORIAL_GUIDELINES.md` §6).

---

### 1. How to read this catalogue

**Verification marker (column "V")**

| Marker | Meaning | Required action before a chapter cites it |
|---|---|---|
| **✔** | Status and date verified on 2026-11-12 against the official source or a primary record of it (RFC Editor, IETF Datatracker, openid.net, W3C, NIST CSRC, vendor release page). | Re-check status only if the chapter is drafted more than 90 days after the check date. |
| **◐** | Baseline entry from established knowledge of a long-published, stable specification; not re-fetched in this session. | Verify title, date, status and URL against the official source during chapter research. |
| **⚠** | Volatile: Internet-Draft, draft standard, specification under active revision, or a status that could not be confirmed from a primary source. | Re-verify immediately before use; cite as work in progress where applicable. |

**Status labels** are those of `EDITORIAL_GUIDELINES.md` §6. "PS" = Proposed Standard; "Info" = Informational; "BCP n" = Best Current Practice number n.

**Chapter column** uses authoring chapter numbers. **Bold** marks the owning chapter.

---

### 2. Catalogue

#### 2.1 OAuth 2.0 family (IETF)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 6749 | The OAuth 2.0 Authorization Framework | PS | Oct 2012 | https://www.rfc-editor.org/rfc/rfc6749 | **13**, 14, 15 | ◐ |
| RFC 6750 | The OAuth 2.0 Authorization Framework: Bearer Token Usage | PS | Oct 2012 | https://www.rfc-editor.org/rfc/rfc6750 | **13**, 45 | ◐ |
| RFC 6819 | OAuth 2.0 Threat Model and Security Considerations | Info | Jan 2013 | https://www.rfc-editor.org/rfc/rfc6819 | **14** | ◐ |
| RFC 7009 | OAuth 2.0 Token Revocation | PS | Aug 2013 | https://www.rfc-editor.org/rfc/rfc7009 | **15**, 56 | ◐ |
| RFC 7521 | Assertion Framework for OAuth 2.0 Client Authentication and Authorization Grants | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7521 | **14**, 34 | ◐ |
| RFC 7522 | SAML 2.0 Profile for OAuth 2.0 Client Authentication and Authorization Grants | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7522 | 15, 17 | ◐ |
| RFC 7523 | JWT Profile for OAuth 2.0 Client Authentication and Authorization Grants | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7523 | **14**, 15, 34 | ◐ |
| RFC 7591 | OAuth 2.0 Dynamic Client Registration Protocol | PS | Jul 2015 | https://www.rfc-editor.org/rfc/rfc7591 | **15**, 52A | ◐ |
| RFC 7592 | OAuth 2.0 Dynamic Client Registration Management Protocol | Experimental | Jul 2015 | https://www.rfc-editor.org/rfc/rfc7592 | 15 | ◐ |
| RFC 7636 | Proof Key for Code Exchange by OAuth Public Clients (PKCE) | PS | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7636 | **14**, 46 | ◐ |
| RFC 7662 | OAuth 2.0 Token Introspection | PS | Oct 2015 | https://www.rfc-editor.org/rfc/rfc7662 | **15**, 45 | ◐ |
| RFC 8252 | OAuth 2.0 for Native Apps | BCP 212 | Oct 2017 | https://www.rfc-editor.org/rfc/rfc8252 | **46** | ✔ (BCP 212 membership) |
| RFC 8414 | OAuth 2.0 Authorization Server Metadata | PS | Jun 2018 | https://www.rfc-editor.org/rfc/rfc8414 | **13**, 16 | ◐ |
| RFC 8628 | OAuth 2.0 Device Authorization Grant | PS | Aug 2019 | https://www.rfc-editor.org/rfc/rfc8628 | **13**, 46 | ◐ |
| RFC 8693 | OAuth 2.0 Token Exchange | PS | Jan 2020 | https://www.rfc-editor.org/rfc/rfc8693 | **15**, 30, 34, 47, 52 | ◐ |
| RFC 8705 | OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens | PS | Feb 2020 | https://www.rfc-editor.org/rfc/rfc8705 | **14**, 31, 34 | ◐ |
| RFC 8707 | Resource Indicators for OAuth 2.0 | PS | Feb 2020 | https://www.rfc-editor.org/rfc/rfc8707 | **15**, 45, 52A | ◐ |
| RFC 9068 | JSON Web Token (JWT) Profile for OAuth 2.0 Access Tokens | PS | Oct 2021 | https://www.rfc-editor.org/rfc/rfc9068 | **12A**, 45 | ◐ |
| RFC 9101 | The OAuth 2.0 Authorization Framework: JWT-Secured Authorization Request (JAR) | PS | Aug 2021 | https://www.rfc-editor.org/rfc/rfc9101 | **14**, 20 | ◐ |
| RFC 9126 | OAuth 2.0 Pushed Authorization Requests (PAR) | PS | Sep 2021 | https://www.rfc-editor.org/rfc/rfc9126 | **14**, 15, 20 | ◐ |
| RFC 9207 | OAuth 2.0 Authorization Server Issuer Identification | PS | Mar 2022 | https://www.rfc-editor.org/rfc/rfc9207 | **14**, 52A | ◐ |
| RFC 9396 | OAuth 2.0 Rich Authorization Requests (RAR) | PS | May 2023 | https://www.rfc-editor.org/rfc/rfc9396 | **15**, 20, 28 | ◐ |
| RFC 9449 | OAuth 2.0 Demonstrating Proof of Possession (DPoP) | PS | Sep 2023 | https://www.rfc-editor.org/rfc/rfc9449 | **14**, 46 | ◐ |
| RFC 9470 | OAuth 2.0 Step Up Authentication Challenge Protocol | PS | Sep 2023 | https://www.rfc-editor.org/rfc/rfc9470 | **7**, 45 | ◐ |
| RFC 9635 | Grant Negotiation and Authorization Protocol (GNAP) | PS | Oct 2024 | https://www.rfc-editor.org/rfc/rfc9635 | **15**, 28 | ◐ |
| RFC 9700 | Best Current Practice for OAuth 2.0 Security | BCP 240 | Jan 2025 | https://www.rfc-editor.org/rfc/rfc9700 | **14**, all OAuth chapters | ✔ (number) ◐ (BCP no.) |
| RFC 9701 | JSON Web Token (JWT) Response for OAuth Token Introspection | PS | Jan 2025 | https://www.rfc-editor.org/rfc/rfc9701 | **15** | ◐ |
| RFC 9728 | OAuth 2.0 Protected Resource Metadata | PS | Apr 2025 | https://www.rfc-editor.org/rfc/rfc9728 | **15**, 45, 52A | ✔ (cited by implementations) ◐ (date) |
| RFC 10017 | OAuth 2.0 for Browser-Based Applications | BCP 212 | Aug 2026 | https://www.rfc-editor.org/rfc/rfc10017 | **46**, 10 | ✔ |
| draft-ietf-oauth-v2-1 | The OAuth 2.1 Authorization Framework | Internet-Draft (WG); revision -15 dated 2026-03-02 was the latest observed on Datatracker | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/ | **14**, 13, 52A | ⚠ |
| draft-ietf-oauth-identity-chaining | OAuth Identity and Authorization Chaining Across Domains | IESG-approved; in RFC Editor queue (revision -17, 2026-07-19 observed) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-identity-chaining/ | **15**, 47 | ⚠ |
| draft-ietf-oauth-transaction-tokens | Transaction Tokens | Internet-Draft (WG); revision -10 (Jul 2026); reported in WG Last Call mid-2026 | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-transaction-tokens/ | **30**, 47 | ⚠ |
| draft-ietf-oauth-client-id-metadata-document | OAuth Client ID Metadata Document | Internet-Draft (WG); revision -03 (Nov 2026) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-client-id-metadata-document/ | **15**, 52A | ⚠ |
| draft-ietf-oauth-attestation-based-client-auth | OAuth 2.0 Attestation-Based Client Authentication | Internet-Draft (WG) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-attestation-based-client-auth/ | **15**, 50 | ⚠ |
| draft-ietf-oauth-rfc7523bis | Updates to OAuth 2.0 JWT Client Authentication and Assertion-Based Authorization Grants | Internet-Draft (WG) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-rfc7523bis/ | **14**, 34 | ⚠ |
| RFC 8471–8473 | Token Binding Protocol; TLS extension; Token Binding over HTTP | PS (minimal deployment; historical context only) | Oct 2018 | https://www.rfc-editor.org/rfc/rfc8471 | 14 | ◐ |

#### 2.2 JOSE, JWT and token formats (IETF)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 7515 | JSON Web Signature (JWS) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7515 | **12A** | ◐ |
| RFC 7516 | JSON Web Encryption (JWE) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7516 | **12A** | ◐ |
| RFC 7517 | JSON Web Key (JWK) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7517 | **12A**, 16 | ◐ |
| RFC 7518 | JSON Web Algorithms (JWA) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7518 | **12A** | ◐ |
| RFC 7519 | JSON Web Token (JWT) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7519 | **12A** | ◐ |
| RFC 7638 | JSON Web Key (JWK) Thumbprint | PS | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7638 | **12A**, 14 | ◐ |
| RFC 7800 | Proof-of-Possession Key Semantics for JSON Web Tokens | PS | Apr 2016 | https://www.rfc-editor.org/rfc/rfc7800 | **12A**, 50 | ◐ |
| RFC 8176 | Authentication Method Reference Values | PS | Jun 2017 | https://www.rfc-editor.org/rfc/rfc8176 | **16**, 7 | ◐ |
| RFC 8725 | JSON Web Token Best Current Practices | BCP 225 | Feb 2020 | https://www.rfc-editor.org/rfc/rfc8725 | **12A** | ◐ |
| RFC 8392 | CBOR Web Token (CWT) | PS | May 2018 | https://www.rfc-editor.org/rfc/rfc8392 | 12A, 50 | ◐ |
| RFC 9052 | CBOR Object Signing and Encryption (COSE): Structures and Process | Internet Standard | Aug 2022 | https://www.rfc-editor.org/rfc/rfc9052 | 12A, 8, 50 | ◐ |
| RFC 9901 | Selective Disclosure for JSON Web Tokens (SD-JWT) | PS | Nov 2025 | https://www.rfc-editor.org/rfc/rfc9901 | **50**, 51 | ✔ |
| draft-ietf-oauth-sd-jwt-vc | SD-JWT-based Verifiable Digital Credentials (SD-JWT VC) | Internet-Draft (WG); revision -26 (Nov 2026); media type `application/dc+sd-jwt` | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/ | **50** | ⚠ |
| draft-ietf-oauth-status-list | Token Status List (TSL) | IESG-approved as Proposed Standard; in RFC Editor queue (revision -21 observed) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-status-list/ | **50** | ⚠ |

#### 2.3 OpenID Foundation specifications

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| OIDC Core | OpenID Connect Core 1.0 incorporating errata set 2 | OpenID Final | Dec 2023 (errata 2) | https://openid.net/specs/openid-connect-core-1_0.html | **16** | ◐ |
| OIDC Discovery | OpenID Connect Discovery 1.0 | OpenID Final | 2014 (errata updates) | https://openid.net/specs/openid-connect-discovery-1_0.html | **16** | ◐ |
| OIDC Registration | OpenID Connect Dynamic Client Registration 1.0 | OpenID Final | 2014 (errata updates) | https://openid.net/specs/openid-connect-registration-1_0.html | **16** | ◐ |
| OIDC Session | OpenID Connect Session Management 1.0 | OpenID Final | Sep 2022 | https://openid.net/specs/openid-connect-session-1_0.html | **16**, 10 | ◐ |
| OIDC Front-Channel Logout | OpenID Connect Front-Channel Logout 1.0 | OpenID Final | Sep 2022 | https://openid.net/specs/openid-connect-frontchannel-1_0.html | **16** | ◐ |
| OIDC Back-Channel Logout | OpenID Connect Back-Channel Logout 1.0 | OpenID Final | Sep 2022 | https://openid.net/specs/openid-connect-backchannel-1_0.html | **16** | ◐ |
| OIDC RP-Initiated Logout | OpenID Connect RP-Initiated Logout 1.0 | OpenID Final | Sep 2022 | https://openid.net/specs/openid-connect-rpinitiated-1_0.html | **16** | ◐ |
| ISO/IEC 26131:2024 et seq. | OpenID Connect specifications published as ISO/IEC standards | ISO/IEC published | 2024 | https://www.iso.org/ | 16, 61 | ◐ |
| OIDC4IDA | OpenID Connect for Identity Assurance 1.0 (and Claims Registration, Schema) | Proposed OpenID Final (public review observed); confirm final status | — | https://openid.net/wg/ekyc-ida/ | **16**, 11 | ⚠ |
| CIBA Core | OpenID Connect Client-Initiated Backchannel Authentication Flow — Core 1.0 | OpenID Final | Sep 2021 | https://openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html | **20** | ◐ |
| FAPI 1.0 | Financial-grade API Security Profile 1.0 — Part 1: Baseline; Part 2: Advanced | OpenID Final | Mar 2021 | https://openid.net/wg/fapi/specifications/ | 20 | ✔ |
| FAPI 2.0 SP | FAPI 2.0 Security Profile | OpenID Final | Feb 2025 | https://openid.net/specs/fapi-security-profile-2_0-final.html | **20**, 14 | ✔ |
| FAPI 2.0 AM | FAPI 2.0 Attacker Model | OpenID Final | Feb 2025 | https://openid.net/specs/fapi-attacker-model-2_0-final.html | **20** | ✔ |
| FAPI 2.0 MS | FAPI 2.0 Message Signing | OpenID Final | 2025 (approval announced after Jul 2025 review) | https://openid.net/wg/fapi/specifications/ | **20** | ✔ (Final) ◐ (month) |
| JARM | JWT Secured Authorization Response Mode for OAuth 2.0 | OpenID Final | Nov 2022 | https://openid.net/specs/oauth-v2-jarm.html | **14** | ◐ |
| OIDFed 1.0 | OpenID Federation 1.0 | OpenID Final | Feb 2026 (vote 3–17 Feb 2026) | https://openid.net/specs/openid-federation-1_0-final.html | **20** | ✔ |
| OIDFed 1.1 | OpenID Federation 1.1 (core trust framework, split from protocol-specific profiles) | OpenID Final | 2026 | https://openid.net/specs/openid-federation-1_1-final.html | **20** | ✔ |
| OIDFed-Connect 1.1 | OpenID Federation for OpenID Connect 1.1 | OpenID Final | 2026 | https://openid.net/specs/openid-federation-connect-1_1-final.html | **20** | ✔ |
| OID4VCI | OpenID for Verifiable Credential Issuance 1.0 | OpenID Final | Sep 2025 | https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0-final.html | **50** | ✔ |
| OID4VP | OpenID for Verifiable Presentations 1.0 | OpenID Final | Jul 2025 | https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html | **50** | ✔ |
| HAIP | OpenID4VC High Assurance Interoperability Profile 1.0 | OpenID Final | Dec 2025 | https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html | **50** | ✔ |
| SIOPv2 | Self-Issued OpenID Provider v2 | OpenID WG Draft | — | https://openid.net/specs/openid-connect-self-issued-v2-1_0.html | 50 | ⚠ |
| SSF | OpenID Shared Signals Framework Specification 1.0 | OpenID Final | Aug 2025 | https://openid.net/specs/openid-sharedsignals-framework-1_0-final.html | **40A** | ✔ |
| CAEP | OpenID Continuous Access Evaluation Profile 1.0 | OpenID Final | Aug 2025 | https://openid.net/specs/openid-caep-1_0-final.html | **40A**, 40 | ✔ |
| RISC | OpenID RISC Profile Specification 1.0 | OpenID Final | Aug 2025 | https://openid.net/specs/openid-risc-1_0-final.html | **40A** | ✔ |
| AuthZEN API | Authorization API 1.0 (OpenID AuthZEN WG) | OpenID Final | Jan 2026 (vote 23 Dec 2025 – 6 Jan 2026) | https://openid.net/specs/authorization-api-1_0.html | **26**, 27 | ✔ |
| IPSIE | Interoperability Profiling for Secure Identity in the Enterprise | OpenID WG in progress | — | https://openid.net/wg/ipsie/ | 57, 61 | ⚠ |

#### 2.4 Security events (IETF)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 8417 | Security Event Token (SET) | PS | Jul 2018 | https://www.rfc-editor.org/rfc/rfc8417 | **40A** | ◐ |
| RFC 8935 | Push-Based Security Event Token (SET) Delivery Using HTTP | PS | Nov 2020 | https://www.rfc-editor.org/rfc/rfc8935 | **40A** | ◐ |
| RFC 8936 | Poll-Based Security Event Token (SET) Delivery Using HTTP | PS | Nov 2020 | https://www.rfc-editor.org/rfc/rfc8936 | **40A** | ◐ |
| RFC 9493 | Subject Identifiers for Security Event Tokens | PS | Dec 2023 | https://www.rfc-editor.org/rfc/rfc9493 | **40A** | ◐ |

#### 2.5 SAML, WS-* and OASIS

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| SAML 2.0 | Security Assertion Markup Language (SAML) V2.0 (Core, Bindings, Profiles, Metadata, Authentication Context, Conformance) | OASIS Standard | Mar 2005 (approved errata later) | https://docs.oasis-open.org/security/saml/v2.0/ | **12**, 17 | ◐ |
| XMLDSig | XML Signature Syntax and Processing (Second Edition) | W3C Recommendation | Jun 2008 | https://www.w3.org/TR/xmldsig-core/ | **12** | ◐ |
| XMLEnc | XML Encryption Syntax and Processing Version 1.1 | W3C Recommendation | Apr 2013 | https://www.w3.org/TR/xmlenc-core1/ | **12** | ◐ |
| WS-Federation 1.2 | Web Services Federation Language Version 1.2 | OASIS Standard | May 2009 | https://docs.oasis-open.org/wsfed/federation/v1.2/ | 12, 17 | ◐ |
| XACML 3.0 | eXtensible Access Control Markup Language Version 3.0 | OASIS Standard (with errata) | Jan 2013 | https://docs.oasis-open.org/xacml/3.0/ | **26**, 27 | ◐ |
| KMIP | Key Management Interoperability Protocol (current version) | OASIS Standard | — | https://www.oasis-open.org/committees/kmip/ | 35 | ◐ |

#### 2.6 Authentication: FIDO, W3C, OTP and passwords

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| WebAuthn L3 | Web Authentication: An API for accessing Public Key Credentials — Level 3 | W3C Recommendation (REC-webauthn-3-20260825) | 25 Aug 2026 | https://www.w3.org/TR/webauthn-3/ | **8** | ✔ |
| WebAuthn L2 | Web Authentication Level 2 | W3C Recommendation (superseded by L3) | 8 Apr 2021 | https://www.w3.org/TR/webauthn-2/ | 8 | ✔ |
| WebAuthn L4 | Web Authentication Level 4 | Chartered work (WG charter 2026–2028); no FPWD at research date | — | https://www.w3.org/2026/09/wg-webauthn-charter.html | 8, 63 | ✔ |
| CTAP 2.1 | Client to Authenticator Protocol (CTAP) v2.1 | FIDO Proposed Standard | Jun 2021 | https://fidoalliance.org/specifications/ | **8** | ◐ |
| CTAP 2.2 | Client to Authenticator Protocol (CTAP) v2.2 | Confirm status and date | — | https://fidoalliance.org/specifications/ | **8** | ⚠ |
| FIDO MDS | FIDO Metadata Service and Metadata Statement Format (v3.x) | FIDO specification | — | https://fidoalliance.org/metadata/ | **8** | ◐ |
| FIDO CXP/CXF | Credential Exchange Protocol and Format (passkey portability between providers) | FIDO draft — confirm status | — | https://fidoalliance.org/specifications/ | **8** | ⚠ |
| RFC 4226 | HOTP: An HMAC-Based One-Time Password Algorithm | Info | Dec 2005 | https://www.rfc-editor.org/rfc/rfc4226 | **7** | ◐ |
| RFC 6238 | TOTP: Time-Based One-Time Password Algorithm | Info | May 2011 | https://www.rfc-editor.org/rfc/rfc6238 | **7** | ◐ |
| RFC 9106 | Argon2 Memory-Hard Function for Password Hashing and Proof-of-Work Applications | Info | Sep 2021 | https://www.rfc-editor.org/rfc/rfc9106 | **6** | ◐ |
| RFC 7914 | The scrypt Password-Based Key Derivation Function | Info | Aug 2016 | https://www.rfc-editor.org/rfc/rfc7914 | **6** | ◐ |
| RFC 8018 | PKCS #5: Password-Based Cryptography Specification Version 2.1 (PBKDF2) | Info | Jan 2017 | https://www.rfc-editor.org/rfc/rfc8018 | **6** | ◐ |
| RFC 6265 | HTTP State Management Mechanism (cookies); RFC 6265bis in progress | PS (bis: Internet-Draft) | Apr 2011 | https://www.rfc-editor.org/rfc/rfc6265 | **10** | ◐ / ⚠ (bis) |
| W3C DC API | Digital Credentials API | W3C Working Draft — confirm maturity | — | https://www.w3.org/TR/digital-credentials/ | **50** | ⚠ |

#### 2.7 Directories, provisioning and legacy network authentication

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 7642 | SCIM: Definitions, Overview, Concepts, and Requirements | Info | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7642 | **19** | ◐ |
| RFC 7643 | SCIM: Core Schema | PS | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7643 | **19** | ◐ |
| RFC 7644 | SCIM: Protocol | PS | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7644 | **19** | ◐ |
| RFC 4120 | The Kerberos Network Authentication Service (V5) | PS | Jul 2005 | https://www.rfc-editor.org/rfc/rfc4120 | **18** | ◐ |
| RFC 4556 | Public Key Cryptography for Initial Authentication in Kerberos (PKINIT) | PS | Jun 2006 | https://www.rfc-editor.org/rfc/rfc4556 | **18** | ◐ |
| RFC 6113 | A Generalized Framework for Kerberos Pre-Authentication (FAST) | PS | Apr 2011 | https://www.rfc-editor.org/rfc/rfc6113 | **18** | ◐ |
| RFC 4511 | LDAP: The Protocol | PS | Jun 2006 | https://www.rfc-editor.org/rfc/rfc4511 | **18**, 44 | ◐ |
| RFC 4513 | LDAP: Authentication Methods and Security Mechanisms | PS | Jun 2006 | https://www.rfc-editor.org/rfc/rfc4513 | **18** | ◐ |
| RFC 2865 | Remote Authentication Dial In User Service (RADIUS) | Draft Standard | Jun 2000 | https://www.rfc-editor.org/rfc/rfc2865 | **18**, 31A | ◐ |
| RFC 6614 | Transport Layer Security (TLS) Encryption for RADIUS | Experimental (successor work in IETF RADEXT) | May 2012 | https://www.rfc-editor.org/rfc/rfc6614 | 18 | ◐ / ⚠ (successor) |
| RFC 8907 | The Terminal Access Controller Access-Control System Plus (TACACS+) Protocol | Info | Sep 2020 | https://www.rfc-editor.org/rfc/rfc8907 | **18** | ◐ |
| TACACS+ over TLS | TACACS+ TLS 1.3 transport (IETF OPSAWG) | Confirm RFC number and status | — | https://datatracker.ietf.org/wg/opsawg/documents/ | 18 | ⚠ |
| MS-NLMP | [MS-NLMP]: NT LAN Manager (NTLM) Authentication Protocol | Microsoft Open Specification (vendor) | — | https://learn.microsoft.com/openspecs/windows_protocols/ms-nlmp/ | **18** | ◐ |
| MS-KILE | [MS-KILE]: Kerberos Protocol Extensions | Microsoft Open Specification (vendor) | — | https://learn.microsoft.com/openspecs/windows_protocols/ms-kile/ | 18, 54 | ◐ |

#### 2.8 PKI, TLS and cryptography (IETF)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 5280 | Internet X.509 PKI Certificate and CRL Profile | PS | May 2008 | https://www.rfc-editor.org/rfc/rfc5280 | **31** | ◐ |
| RFC 6960 | X.509 Internet PKI Online Certificate Status Protocol (OCSP) | PS | Jun 2013 | https://www.rfc-editor.org/rfc/rfc6960 | **31** | ◐ |
| RFC 9162 | Certificate Transparency Version 2.0 | Experimental | Dec 2021 | https://www.rfc-editor.org/rfc/rfc9162 | **31** | ◐ |
| RFC 8555 | Automatic Certificate Management Environment (ACME) | PS | Mar 2019 | https://www.rfc-editor.org/rfc/rfc8555 | **31**, 35 | ◐ |
| ACME ARI | ACME Renewal Information (published as an RFC in 2025 — confirm number) | PS | 2025 | https://datatracker.ietf.org/doc/draft-ietf-acme-ari/ | **31** | ⚠ |
| RFC 7030 | Enrollment over Secure Transport (EST) | PS | Oct 2013 | https://www.rfc-editor.org/rfc/rfc7030 | **31A** | ◐ |
| RFC 8894 | Simple Certificate Enrolment Protocol (SCEP) | Info | Sep 2020 | https://www.rfc-editor.org/rfc/rfc8894 | **31A** | ◐ |
| RFC 9846 | The Transport Layer Security (TLS) Protocol Version 1.3 (obsoletes RFC 8446 and RFC 5246) | PS | Jul 2026 | https://www.rfc-editor.org/rfc/rfc9846 | **31**, 14, 60A | ✔ |
| RFC 8446 | The Transport Layer Security (TLS) Protocol Version 1.3 | Obsoleted by RFC 9846 | Aug 2018 | https://www.rfc-editor.org/rfc/rfc8446 | 31 (history) | ✔ (obsoleted) |
| RFC 9325 | Recommendations for Secure Use of TLS and DTLS | BCP 195 | Nov 2022 | https://www.rfc-editor.org/rfc/rfc9325 | **31**, 20 | ◐ |
| RFC 9525 | Service Identity in TLS | PS | Nov 2023 | https://www.rfc-editor.org/rfc/rfc9525 | **31** | ◐ |
| RFC 5869 | HMAC-based Extract-and-Expand Key Derivation Function (HKDF) | Info | May 2010 | https://www.rfc-editor.org/rfc/rfc5869 | **4A** | ◐ |
| RFC 8032 | Edwards-Curve Digital Signature Algorithm (EdDSA) | Info | Jan 2017 | https://www.rfc-editor.org/rfc/rfc8032 | **4A** | ◐ |
| RFC 7748 | Elliptic Curves for Security (X25519, X448) | Info | Jan 2016 | https://www.rfc-editor.org/rfc/rfc7748 | **4A** | ◐ |
| RFC 9794 | Terminology for Post-Quantum Traditional Hybrid Schemes | Info | 2025 | https://www.rfc-editor.org/rfc/rfc9794 | **60A** | ✔ (cited by RFC 10024) ◐ (date) |
| RFC 9954 | Hybrid key exchange in TLS 1.3 (framework) | Info | Jul 2026 | https://www.rfc-editor.org/rfc/rfc9954 | **60A** | ✔ (existence, cited by RFC 10024) ◐ (title) |
| RFC 10024 | Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3 (X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024) | PS | Aug 2026 | https://www.rfc-editor.org/rfc/rfc10024 | **60A**, 31 | ✔ |
| RFC 9881 | Internet X.509 PKI — Algorithm Identifiers for ML-DSA | PS | Oct 2025 | https://www.rfc-editor.org/rfc/rfc9881 | **60A**, 31 | ✔ |
| RFC 9935 | Internet X.509 PKI — Algorithm Identifiers for ML-KEM | PS | Confirm date | https://www.rfc-editor.org/rfc/rfc9935 | **60A** | ✔ (number) ⚠ (date) |
| draft-ietf-lamps-pq-composite-sigs | Composite ML-DSA for use in X.509 PKI | Internet-Draft (WG); reported in WGLC Mar 2026 | — | https://datatracker.ietf.org/doc/draft-ietf-lamps-pq-composite-sigs/ | **60A** | ⚠ |
| draft-ietf-tls-mldsa | ML-DSA in TLS 1.3 | Internet-Draft (WG); reported in WGLC May 2026 | — | https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/ | **60A** | ⚠ |
| draft-ietf-cose-falcon | FN-DSA for JOSE and COSE | Internet-Draft (WG) | — | https://datatracker.ietf.org/doc/draft-ietf-cose-falcon/ | 60A | ⚠ |
| RFC 9334 | Remote ATtestation procedureS (RATS) Architecture | Info | Jan 2023 | https://www.rfc-editor.org/rfc/rfc9334 | **31A**, 32 | ◐ |
| EAT | The Entity Attestation Token (EAT) (published as an RFC — confirm number) | PS | — | https://datatracker.ietf.org/doc/draft-ietf-rats-eat/ | **31A** | ⚠ |
| CA/B SC-081v3 | Ballot SC-081v3: schedule of reducing TLS certificate validity and data reuse periods (200 days from 15 Mar 2026; 100 days from 15 Mar 2027; 47 days from 15 Mar 2029) | CA/Browser Forum Baseline Requirements ballot (passed 11 Apr 2025) | Apr 2025 | https://cabforum.org/ | **31**, 35, 60 | ✔ |

#### 2.9 NIST publications

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| SP 800-63-4 | Digital Identity Guidelines (base volume; Digital Identity Risk Management) | NIST Final | 31 Jul 2025 | https://csrc.nist.gov/pubs/sp/800/63/4/final | **5**, 11, 61 | ✔ |
| SP 800-63A-4 | Identity Proofing and Enrollment | NIST Final | 31 Jul 2025 | https://csrc.nist.gov/pubs/sp/800/63/A/4/final | **11** | ✔ |
| SP 800-63B-4 | Authentication and Authenticator Management | NIST Final | 31 Jul 2025 | https://pages.nist.gov/800-63-4/sp800-63b.html | **5**, 6, 7, 8 | ✔ |
| SP 800-63C-4 | Federation and Assertions | NIST Final | 31 Jul 2025 | https://pages.nist.gov/800-63-4/sp800-63c.html | **17**, 20 | ✔ |
| SP 800-207 | Zero Trust Architecture | NIST Final | Aug 2020 | https://csrc.nist.gov/pubs/sp/800/207/final | **38** | ◐ |
| SP 800-207A | A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Location Environments | NIST Final | Sep 2023 | https://csrc.nist.gov/pubs/sp/800/207/a/final | **38**, 36 | ◐ |
| SP 800-162 | Guide to Attribute Based Access Control (ABAC) Definition and Considerations | NIST Final (updated) | Jan 2014 (updates 2019) | https://csrc.nist.gov/pubs/sp/800/162/upd2/final | **23** | ◐ |
| SP 800-205 | Attribute Considerations for Access Control Systems | NIST Final | Jun 2019 | https://csrc.nist.gov/pubs/sp/800/205/final | 23 | ◐ |
| SP 800-57 Pt1 Rev5 | Recommendation for Key Management: Part 1 — General | NIST Final | May 2020 | https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final | **4A**, 35 | ◐ |
| FIPS 186-5 | Digital Signature Standard (DSS) | NIST Final | Feb 2023 | https://csrc.nist.gov/pubs/fips/186-5/final | **4A** | ◐ |
| FIPS 140-3 | Security Requirements for Cryptographic Modules | NIST Final | Mar 2019 | https://csrc.nist.gov/pubs/fips/140-3/final | 9, 35 | ◐ |
| FIPS 203 | Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM) | NIST Final | 13 Aug 2024 | https://csrc.nist.gov/pubs/fips/203/final | **60A**, 4A | ✔ |
| FIPS 204 | Module-Lattice-Based Digital Signature Standard (ML-DSA) | NIST Final | 13 Aug 2024 | https://csrc.nist.gov/pubs/fips/204/final | **60A** | ✔ |
| FIPS 205 | Stateless Hash-Based Digital Signature Standard (SLH-DSA) | NIST Final | 13 Aug 2024 | https://csrc.nist.gov/pubs/fips/205/final | **60A** | ✔ |
| FIPS 206 | FFT over NTRU-Lattice-Based Digital Signature Algorithm (FN-DSA) | NIST Draft (final expected late 2026 / early 2027 per secondary sources) | — | https://csrc.nist.gov/projects/post-quantum-cryptography | **60A** | ⚠ |
| SP 800-227 | Recommendations for Key-Encapsulation Mechanisms | Confirm status (cited by RFC 10024) | — | https://csrc.nist.gov/pubs/sp/800/227/final | 60A | ⚠ |
| IR 8547 | Transition to Post-Quantum Cryptography Standards | NIST Draft (initial public draft) — confirm | Nov 2024 (ipd) | https://csrc.nist.gov/pubs/ir/8547/ipd | **60A** | ⚠ |
| CSF 2.0 | Cybersecurity Framework 2.0 | NIST Final | Feb 2024 | https://www.nist.gov/cyberframework | 61, 62 | ◐ |
| SP 800-53 Rev5 | Security and Privacy Controls for Information Systems and Organizations | NIST Final (current release to confirm) | Sep 2020 | https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final | 61, 62 | ◐ |

#### 2.10 Workload identity (CNCF, IETF WIMSE, cloud providers)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| SPIFFE | SPIFFE standards: SPIFFE ID, X509-SVID, JWT-SVID, Workload Endpoint, Workload API, Trust Domain and Bundle, Federation | CNCF graduated project specifications (no version numbering; cite commit/date) | — | https://github.com/spiffe/spiffe/tree/main/standards | **32**, 36, 59 | ◐ |
| draft-ietf-wimse-arch | Workload Identity in a Multi System Environment (WIMSE) Architecture | Internet-Draft (WG); revision -08 (Jul 2026); intended Informational | — | https://datatracker.ietf.org/doc/draft-ietf-wimse-arch/ | **29**, 30, 32 | ⚠ |
| draft-ietf-wimse-identifier | Workload Identifier | Internet-Draft (WG); revision -03 (Jul 2026); intended Standards Track | — | https://datatracker.ietf.org/doc/draft-ietf-wimse-identifier/ | **32**, 29 | ⚠ |
| draft-ietf-wimse-s2s-protocol | WIMSE Workload-to-Workload Authentication | Internet-Draft (WG) | — | https://datatracker.ietf.org/doc/draft-ietf-wimse-s2s-protocol/ | **30** | ⚠ |
| Kubernetes SA tokens | Kubernetes service accounts and projected service account tokens (bound, audience-scoped, time-limited) | Vendor/project documentation (Kubernetes 1.37 current at research date) | — | https://kubernetes.io/docs/concepts/security/service-accounts/ | **33**, 59 | ✔ (version) ◐ (content) |
| AWS STS / IRSA / EKS Pod Identity / IAM Roles Anywhere | AWS workload credential mechanisms | Vendor feature | — | https://docs.aws.amazon.com/IAM/latest/UserGuide/ | **33**, 58, 59 | ◐ |
| Azure Workload ID | Microsoft Entra Workload ID; workload identity federation; managed identities | Vendor feature | — | https://learn.microsoft.com/entra/workload-id/ | **33**, 58 | ◐ |
| Google WIF | Google Cloud Workload Identity Federation | Vendor feature | — | https://cloud.google.com/iam/docs/workload-identity-federation | **33**, 58 | ◐ |

#### 2.11 Decentralized identity and verifiable credentials

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| DID 1.0 | Decentralized Identifiers (DIDs) v1.0 | W3C Recommendation | 19 Jul 2022 | https://www.w3.org/TR/did-1.0/ | **49** | ✔ |
| DID 1.1 | Decentralized Identifiers (DIDs) v1.1 | W3C Candidate Recommendation Snapshot | 5 Mar 2026 | https://www.w3.org/TR/did-1.1/ | **49** | ✔ |
| DID Resolution | Decentralized Identifier Resolution | W3C — maturity to confirm (v0.3 published Feb 2026; charter lists v1.0) | — | https://www.w3.org/TR/did-resolution/ | **49** | ⚠ |
| CID 1.0 | Controlled Identifiers v1.0 | W3C Recommendation | 15 May 2025 | https://www.w3.org/TR/cid-1.0/ | **49** | ✔ |
| VCDM 2.0 | Verifiable Credentials Data Model v2.0 | W3C Recommendation | 15 May 2025 | https://www.w3.org/TR/vc-data-model-2.0/ | **50** | ✔ |
| VC-JOSE-COSE | Securing Verifiable Credentials using JOSE and COSE | W3C Recommendation | May 2025 | https://www.w3.org/TR/vc-jose-cose/ | **50** | ◐ |
| VC-DI | Verifiable Credential Data Integrity 1.0 | W3C Recommendation | May 2025 | https://www.w3.org/TR/vc-data-integrity/ | **50** | ◐ |
| BSL | Bitstring Status List v1.0 | W3C Recommendation | May 2025 | https://www.w3.org/TR/vc-bitstring-status-list/ | **50** | ◐ |
| ISO/IEC 18013-5 | Personal identification — ISO-compliant driving licence — Part 5: Mobile driving licence (mDL) application | ISO/IEC published | 2021 | https://www.iso.org/standard/69084.html | **50** | ◐ |
| ISO/IEC 18013-7 | Mobile driving licence — Part 7: add-on functions (online presentation) | Confirm edition and status | — | https://www.iso.org/ | **50** | ⚠ |
| EUDI ARF | European Digital Identity Wallet Architecture and Reference Framework | EU technical framework (versioned; confirm current version) | — | https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework | **50**, 61 | ⚠ |

#### 2.12 Authorization models and engines

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| ANSI INCITS 359 | Information Technology — Role Based Access Control | ANSI standard (2004; revision 2012) | 2004/2012 | https://www.incits.org/ | **22** | ◐ |
| Zanzibar | Pang et al., "Zanzibar: Google's Consistent, Global Authorization System", USENIX ATC 2019 | Peer-reviewed paper | Jul 2019 | https://www.usenix.org/conference/atc19/presentation/pang | **24**, 26 | ◐ |
| OPA / Rego | Open Policy Agent and the Rego language (v1.x; monthly releases) | CNCF graduated project | — | https://www.openpolicyagent.org/docs | **26** | ✔ (release cadence) ◐ (docs) |
| Cedar | Cedar policy language specification and SDK (4.x) | Open-source project (AWS-originated); used by Amazon Verified Permissions | — | https://docs.cedarpolicy.com/ | **26** | ◐ |
| UMA 2.0 | User-Managed Access (UMA) 2.0 Grant for OAuth 2.0 Authorization; Federated Authorization for UMA 2.0 | Kantara Initiative Recommendation — confirm date | — | https://kantarainitiative.org/ | **28** | ◐ |

*(AuthZEN Authorization API 1.0, XACML 3.0 and GNAP are listed in §2.3, §2.5 and §2.1.)*

#### 2.13 AI agent protocols

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| MCP 2026-07-28 | Model Context Protocol specification, revision 2026-07-28 (stateless core; authorization based on OAuth 2.1 drafts, RFC 9728 protected resource metadata, Client ID Metadata Documents preferred over Dynamic Client Registration) | Current protocol revision; project governed under the Linux Foundation's Agentic AI Foundation | 28 Jul 2026 | https://modelcontextprotocol.io/specification/2026-07-28 | **52A**, 52 | ✔ |
| MCP earlier revisions | 2025-11-25, 2025-06-18, 2025-03-26, 2024-11-05 | Superseded protocol revisions | — | https://modelcontextprotocol.io/specification/versioning | 52A | ✔ |
| A2A | Agent2Agent protocol | Open protocol (confirm governance, version, security model) | — | https://github.com/a2aproject/A2A | **52A** | ⚠ |

#### 2.14 Governance, compliance, regulation and security frameworks

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| ISO/IEC 27001:2022 | Information security management systems — Requirements | ISO/IEC published | 2022 | https://www.iso.org/standard/27001 | **61** | ◐ |
| ISO/IEC 27002:2022 | Information security controls | ISO/IEC published | 2022 | https://www.iso.org/standard/75652.html | **61** | ◐ |
| ISO/IEC 29115:2013 | Entity authentication assurance framework (revision in progress — confirm) | ISO/IEC published | 2013 | https://www.iso.org/standard/45138.html | **61**, 5 | ◐ / ⚠ |
| ISO/IEC 24760-1 | A framework for identity management — Part 1: Terminology and concepts | ISO/IEC published | 2019 | https://www.iso.org/standard/77582.html | **61**, 2 | ◐ |
| ISO/IEC 29146 | A framework for access management (confirm current edition) | ISO/IEC published | — | https://www.iso.org/ | 61, 21 | ⚠ |
| ISO/IEC 29100 | Privacy framework | ISO/IEC published (amended) | 2011 | https://www.iso.org/ | 51, 61 | ◐ |
| SOC 2 | AICPA Trust Services Criteria (2017, revised points of focus 2022) | AICPA framework | 2017/2022 | https://www.aicpa-cima.com/ | **61**, 55 | ◐ |
| PCI DSS v4.0.1 | Payment Card Industry Data Security Standard v4.0.1 (future-dated v4.x requirements effective 31 Mar 2025; PCI SSC request for comments on next iteration ran 3 Jun – 20 Jul 2026) | PCI SSC standard | 11 Jun 2024 | https://www.pcisecuritystandards.org/document_library/ | **61**, 6, 7, 43 | ✔ |
| GDPR | Regulation (EU) 2016/679 | EU law | 2016 (applies 2018) | https://eur-lex.europa.eu/eli/reg/2016/679/oj | **61**, 51 | ◐ |
| eIDAS 2.0 | Regulation (EU) 2024/1183 amending Regulation (EU) No 910/2014 (European Digital Identity Framework) | EU law | 2024 | https://eur-lex.europa.eu/eli/reg/2024/1183/oj | **61**, 50 | ◐ |
| PSD2 RTS SCA | Commission Delegated Regulation (EU) 2018/389 — strong customer authentication and common and secure communication | EU law (successor PSD3/PSR status to confirm) | 2018 | https://eur-lex.europa.eu/eli/reg_del/2018/389/oj | **61**, 7, 20 | ◐ / ⚠ |
| DORA | Regulation (EU) 2022/2554 — Digital Operational Resilience Act (applies from 17 Jan 2025) | EU law | 2022 | https://eur-lex.europa.eu/eli/reg/2022/2554/oj | **61**, 60 | ◐ |
| NIS2 | Directive (EU) 2022/2555 | EU law | 2022 | https://eur-lex.europa.eu/eli/dir/2022/2555/oj | 61 | ◐ |
| OWASP ASVS 5.0.0 | Application Security Verification Standard 5.0.0 (17 chapters; new standalone chapters for self-contained tokens and OAuth/OIDC) | OWASP Flagship standard | May 2025 | https://github.com/OWASP/ASVS | **61**, all | ✔ |
| OWASP API Top 10 | OWASP API Security Top 10 — 2023 edition | OWASP project | 2023 | https://owasp.org/API-Security/ | **45**, 61 | ◐ |
| MITRE ATT&CK | ATT&CK Enterprise matrix (cite version per chapter) | MITRE knowledge base | — | https://attack.mitre.org/ | **54**, 53 | ◐ |

#### 2.15 General and editorial references

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 4949 | Internet Security Glossary, Version 2 | Info | Aug 2007 | https://www.rfc-editor.org/rfc/rfc4949 | 2, Glossary | ◐ |
| RFC 2606 | Reserved Top Level DNS Names | BCP 32 | Jun 1999 | https://www.rfc-editor.org/rfc/rfc2606 | Editorial (example domains) | ◐ |
| RFC 6761 | Special-Use Domain Names (`.test`) | PS | Feb 2013 | https://www.rfc-editor.org/rfc/rfc6761 | Editorial, labs | ◐ |
| RFC 7942 | Improving Awareness of Running Code: The Implementation Status Section | BCP 205 | Jul 2016 | https://www.rfc-editor.org/rfc/rfc7942 | Research method | ◐ |
| RFC 9110 | HTTP Semantics | Internet Standard | Jun 2022 | https://www.rfc-editor.org/rfc/rfc9110 | 13, 45 | ◐ |

#### 2.16 Candidates for Chapter 61 research (not yet catalogued)

Additional jurisdictions and sector rules that Chapter 61 research must evaluate for inclusion, depending on decision D2 in `PROGRESS.md`: national data-protection laws outside the EU (for example India's Digital Personal Data Protection Act, 2023 and its rules); central-bank and payment-regulator authentication requirements for digital payments; US federal identity requirements (OMB M-22-09 Zero Trust strategy); UK and Australian digital identity trust frameworks; Open Banking/Open Finance ecosystem profiles of FAPI.

---

### 3. Standards dependencies

#### 3.1 The OAuth and OpenID stack

```mermaid
flowchart BT
    TLS["TLS 1.3<br/>RFC 9846"]
    JOSE["JOSE<br/>RFC 7515-7519"]
    OAUTH["OAuth 2.0<br/>RFC 6749 / 6750"]
    BCP["OAuth Security BCP<br/>RFC 9700"]
    PKCE["PKCE<br/>RFC 7636"]
    META["AS metadata RFC 8414<br/>RS metadata RFC 9728"]
    SC["Sender-constraining<br/>DPoP RFC 9449, mTLS RFC 8705"]
    REQ["PAR RFC 9126<br/>JAR RFC 9101, RAR RFC 9396"]
    TX["Token exchange<br/>RFC 8693"]
    OIDC["OpenID Connect Core 1.0"]
    FAPI["FAPI 2.0 Security Profile"]
    OIDF["OpenID Federation 1.0/1.1"]
    VCI["OpenID4VCI / OpenID4VP"]
    HAIP["HAIP 1.0"]
    SDJWT["SD-JWT RFC 9901<br/>SD-JWT VC draft"]
    O21["OAuth 2.1 draft"]
    MCP["MCP authorization<br/>2026-07-28"]
    CHAIN["Identity chaining draft"]

    JOSE --> OAUTH
    TLS --> OAUTH
    OAUTH --> BCP
    PKCE --> BCP
    OAUTH --> META
    OAUTH --> SC
    OAUTH --> REQ
    OAUTH --> TX
    OAUTH --> OIDC
    JOSE --> OIDC
    BCP --> FAPI
    SC --> FAPI
    REQ --> FAPI
    OIDC --> FAPI
    OIDC --> OIDF
    JOSE --> OIDF
    OAUTH --> VCI
    SDJWT --> VCI
    VCI --> HAIP
    FAPI --> HAIP
    OIDF --> HAIP
    BCP --> O21
    PKCE --> O21
    O21 --> MCP
    META --> MCP
    TX --> CHAIN
```

#### 3.2 Other key dependency chains

| Specification | Normatively builds on |
|---|---|
| SSF 1.0 / CAEP 1.0 / RISC 1.0 | SET (RFC 8417), SET delivery (RFC 8935, 8936), Subject Identifiers (RFC 9493), JWT (RFC 7519) |
| SPIFFE X509-SVID / JWT-SVID | X.509 (RFC 5280), JWT/JWS (RFC 7519, 7515) |
| WIMSE architecture | SPIFFE concepts, Transaction Tokens draft, RATS (RFC 9334) |
| Transaction Tokens | Token Exchange (RFC 8693), JWT (RFC 7519) |
| Identity chaining | Token Exchange (RFC 8693), JWT bearer grant (RFC 7523) |
| RFC 10024 hybrid TLS | TLS 1.3 (RFC 9846), hybrid framework (RFC 9954), FIPS 203 |
| WebAuthn L3 | CTAP 2.x (authenticator side), COSE (RFC 9052) |
| SD-JWT VC | SD-JWT (RFC 9901), JWT (RFC 7519), PoP semantics (RFC 7800, updated by the draft) |
| HAIP 1.0 | OpenID4VCI, OpenID4VP, SD-JWT VC, ISO/IEC 18013-5, FAPI 2.0 Security Profile, attestation-based client authentication |
| FAPI 2.0 Security Profile | RFC 9700, PKCE, PAR, DPoP or mTLS, RFC 9207, TLS BCP 195 |
| MCP authorization 2026-07-28 | OAuth 2.1 draft, RFC 9728, RFC 8414, RFC 8707, Client ID Metadata Documents draft |

---

### 4. Watchlist — specifications likely to change during authoring

Re-check these at the start of every wave in which a dependent chapter is written.

| Item | Watch for | Affects |
|---|---|---|
| OAuth 2.1 | WG Last Call, IESG approval, RFC publication | 13, 14, 52A |
| Token Status List; Identity chaining | RFC number assignment (both in RFC Editor queue) | 15, 47, 50 |
| SD-JWT VC | WGLC, RFC publication | 50 |
| Transaction Tokens | WGLC outcome | 30, 47 |
| Client ID Metadata Documents | Maturity; adoption beyond MCP | 15, 52A |
| WIMSE drafts | Identifier and S2S protocol progression | 29, 30, 32 |
| FIPS 206 (FN-DSA) | Final publication | 60A |
| ML-DSA in TLS; composite signatures; CA/B Forum PQC ballots | RFC publication; Web PKI acceptance | 31, 60A |
| WebAuthn Level 4 | First Public Working Draft | 8, 63 |
| DID 1.1, DID Resolution | Recommendation | 49 |
| MCP | Next revision; enterprise-managed authorization extension | 52, 52A |
| PCI DSS | Next version following the 2026 request for comments | 61 |
| OIDC for Identity Assurance | Final status | 11, 16 |
| CTAP 2.2, CXP/CXF | Final status | 8 |
| EUDI ARF / eIDAS implementing acts | Versions | 50, 61 |

---

### 5. Discrepancies and notes from Phase 1 research

1. **NIST SP 800-63-4 date.** NIST CSRC records the final as 31 July 2025; several secondary sources report "August 2025" (publication was announced around 1 August). The book uses **July 2025** with the CSRC date.
2. **RFC 9846 date.** An RFC Editor pre-publication PDF showed "May 2026"; the published RFC and the RFC Editor announcement (11 July 2026) give **July 2026**. The book uses July 2026.
3. **OAuth 2.1 revision.** The latest revision observed directly on the IETF Datatracker was -15 (2 March 2026). One secondary source referred to a later revision; this is unconfirmed. Chapters cite the revision current on the chapter's research date.
4. **"PQ/T hybrid" terminology.** One secondary source attributed the hybrid TLS key-exchange construction to RFC 9794. RFC 10024 itself cites RFC 9794 for *terminology* and RFC 9954 for the *hybrid key-exchange framework*. The book follows RFC 10024.
5. **MCP and Dynamic Client Registration.** Secondary sources disagree on whether dynamic registration is "deprecated" or merely no longer preferred in MCP 2026-07-28. The normative specification text must be read and quoted precisely in Chapter 52A.
6. **Spring Boot and Keycloak versions** move monthly; lab version pins are maintained in `labs/LAB_STRATEGY.md` §2, not here.


---

## ENTERPRISE ONE — Enterprise Reference Architecture

**Deliverable C · Status:** PROPOSED (Phase 1 baseline) · **Version:** 0.1.0 · **Date:** 2026-11-12

Enterprise One is the fictional but realistic organization used throughout the book. This document is the baseline; chapters refine it, and every refinement is recorded in §13. The final, complete architecture (the twelve artefacts listed in §7 of the authoring instruction) is produced in Chapter 64 and Appendix A.

The conceptual diagram in the authoring instruction is the starting point. It is **conceptual, not prescriptive**: this document separates *logical roles* from *deployable services*, adds trust boundaries, and names the identity flows that later chapters specify in detail.

---

### 1. Organization profile

#### 1.1 Given (from the authoring instruction)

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

#### 1.2 Assumptions added in Phase 1 (for approval)

| # | Assumption | Why it is needed |
|---|---|---|
| E1-A1 | **Proposed (decision D2):** Enterprise One is a regulated financial-services organization offering retail payments and lending, with card data in scope of PCI DSS and with obligations under strong-customer-authentication and operational-resilience regulation. | Makes FAPI 2.0 (Ch 20), SCA and step-up (Ch 7), audit evidence (Ch 42, 55) and regulatory mapping (Ch 61) concrete. If not approved, Enterprise One becomes a generic multinational and these chapters use a payments partner as the regulated example. |
| E1-A2 | Two AWS Regions are used: **Region A** (primary) and **Region B** (secondary/DR). Labs take the Region as a variable. | Multi-region identity (Ch 47, 60). |
| E1-A3 | Two on-premises data centres host the AD forest, legacy applications, mainframe-adjacent systems and an HSM pair. Connectivity to AWS is via dedicated links with an encrypted VPN backup. | Hybrid identity (Ch 18, 44); key custody (Ch 35). |
| E1-A4 | A cloud HR system is the authoritative source for workforce identities. | Joiner-mover-leaver (Ch 41). |
| E1-A5 | Workforce endpoints: about 11,000 managed laptops and 6,000 managed mobile devices, enrolled in a UEM platform. | Device identity (Ch 31A), device posture (Ch 40). |
| E1-A6 | About 300 privileged administrators across directory, cloud, platform, database, network and security functions. | PAM sizing (Ch 43). |
| E1-A7 | AI agents: (a) internal employee assistants calling enterprise tools; (b) a customer-facing support agent that can act on a customer's account with consent; (c) partner-operated agents calling Enterprise One APIs. | Agent identity cases (Ch 52, 52A). |

#### 1.3 Planning-capacity assumptions (illustrative, for Chapter 60)

| Metric | Assumption |
|---|---|
| Customer daily active users | ~20% of customers (~400,000/day) |
| Peak customer authentications | ~60 per second (sustained peak hour), ~250 per second burst |
| Peak external API requests | ~8,000 per second across 100 APIs |
| Workforce authentications | ~40,000 per day (including SSO renewals) |
| Workload credentials | 200 services × replicas (~2,000 pods in production); X.509-SVIDs rotated well before expiry (SPIRE rotates at half-life by default) |
| Machine-to-machine token issuance | ~300 per second peak |

---

### 2. Architecture principles

| ID | Principle | Consequence |
|---|---|---|
| AP-01 | **Identity is the control plane.** Every access path, human or non-human, is authenticated and authorized explicitly. | No network-location-based trust (Part VI). |
| AP-02 | **Separate identity planes for separate populations.** Workforce, customer and partner identities are managed in separate administrative domains with separate failure and breach domains. | CIAM is not the workforce IdP; partners federate through a broker. |
| AP-03 | **Phishing-resistant authentication by default** for the workforce and mandatory for privileged access; passkeys offered to customers with risk-based step-up. | WebAuthn/passkeys (Ch 8); AAL targets (§5). |
| AP-04 | **No long-lived credentials for workloads** where a platform-attested, short-lived alternative exists. | SPIFFE/SPIRE, EKS Pod Identity, IAM Roles Anywhere, workload federation for CI/CD (Part V). |
| AP-05 | **Sender-constrained tokens** for high-value APIs and all partner M2M access. | DPoP or mTLS-bound tokens (Ch 14). |
| AP-06 | **Central policy, distributed enforcement.** Policies are authored and governed centrally and evaluated close to the resource. | PDP replicas/sidecars with policy bundles (Ch 26–27). |
| AP-07 | **Explicit fail modes.** Every enforcement point documents fail-open or fail-closed behaviour; privileged and payment paths fail closed. | Ch 27, Ch 60. |
| AP-08 | **Everything emits identity telemetry** in a common schema to the SIEM/ITDR platform, and shares relevant events via SSF. | Ch 40A, 55. |
| AP-09 | **Key custody is a separate trust boundary.** Signing keys and CA keys live in HSM/KMS with dual control for roots. | Ch 31, 35, 56. |
| AP-10 | **Crypto-agile by design.** Algorithms are configuration, not code; an inventory of keys and algorithms is maintained. | Ch 4A, 60A. |
| AP-11 | **Agents are principals, never proxies of unlimited user power.** An agent acts with its own identity plus a bounded, auditable delegation from a human or organization. | Ch 52, 52A. |

---

### 3. Logical architecture

#### 3.1 Refined logical view

Figure E1.1 refines the conceptual diagram of the authoring instruction. Nodes are **logical roles**; §4 maps them to deployable services. Subgraphs are trust boundaries (§6).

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

*Figure E1.1 — Enterprise One logical architecture (baseline). Nodes are logical roles; subgraphs are trust boundaries. Not all edges are shown; the flow catalogues in §7 and §8 are authoritative.*

#### 3.2 Changes from the conceptual diagram, and why

| Change | Rationale |
|---|---|
| Single "Identity Provider" split into **workforce IdP** and **customer IdP (CIAM)** | AP-02: separate breach domains, different assurance, scale and privacy requirements. |
| **Federation broker** connects partners to *both* planes | Partners include partner employees (workforce-like access to B2B portals) and partner systems; brokering isolates 500 heterogeneous IdPs from internal applications (Ch 17). |
| **M2M authorization server** added | Partner systems and partner agents use client credentials with strong client authentication, not user federation (Ch 34). |
| PEP shown in **two places**: API gateway (coarse) and service mesh/service (fine) | Gateways cannot see resource-level context; fine-grained decisions happen near the data (Ch 27, 45). |
| **Token exchange and transaction token service** added | Identity propagation through call chains and for agents (Ch 15, 30, 52). |
| **SPIRE** issues workload identities; **PKI** is upstream of SPIRE | The conceptual "Machines → PKI" edge is refined: workloads obtain SVIDs by attestation, not by requesting certificates directly (Ch 32). |
| **AWS IAM/STS** shown as a per-account trust boundary | AWS authorization is evaluated by AWS in each account; Enterprise One federates into it (Ch 33, 58). |
| **Shared Signals** added to security operations | Session revocation and risk events flow between IdPs, SaaS and ITDR (Ch 40A). |
| **Identity-aware access proxy** added for workforce access to legacy and internal web apps | Zero Trust access without VPN-based network trust (Ch 39). |

---

### 4. Component inventory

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
| C-19 | Identity-aware access proxy | D | PEP for workforce web access | Envoy + OIDC filter / oauth2-proxy (labs) | Commercial ZTNA | TB-0 | 39 |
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

### 5. Identity categories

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

### 6. Trust boundaries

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

*Figure E1.2 — Simplified view of the principal trust boundaries on a single request path.*

---

### 7. Authentication flow catalogue (baseline)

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

#### 7.1 Representative sequence — AF-04 customer mobile sign-in with DPoP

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

*Figure E1.3 — Baseline for AF-04 (specified fully in Chapters 8, 14 and 46). Message details are indicative until the owning chapters are completed.*

#### 7.2 Representative sequence — AF-09/AF-10 workload identity to AWS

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

*Figure E1.4 — Workload identity is established once by attestation and then used for two different purposes: authentication to peers (SVID) and authorization to AWS (STS credentials). Specified in Chapters 32 and 33.*

#### 7.3 Representative sequence — AF-15 agent acting for an employee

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

*Figure E1.5 — Agents never receive the employee's original token for downstream use; they obtain a narrowed, audience-bound token in which both principals are visible. Specified in Chapters 15 and 52.*

---

### 8. Authorization flow catalogue (baseline)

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

---

### 9. Identity lifecycle flow catalogue (baseline)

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

### 10. Deployment assumptions

#### 10.1 AWS organization layout

| Organizational unit | Accounts (illustrative) | Purpose |
|---|---|---|
| Root / management | Management | AWS Organizations, SCPs; no workloads |
| Security | Security tooling, Log archive | Delegated administration for security services; immutable log storage |
| Identity | Identity | Keycloak CIAM and broker on dedicated EKS cluster; IAM Identity Center delegated administration |
| Infrastructure | Network, Shared services | Transit networking, private connectivity, DNS; private CA, shared registries |
| Workloads | Payments-prod, Lending-prod, Channels-prod, Payments-nonprod, … | Business workloads on EKS prod A/B and non-prod |
| Sandbox | Per-team sandboxes | Labs and experimentation (book labs run here) |

#### 10.2 Clusters and trust domains

| Cluster | Region | SPIFFE trust domain | Notes |
|---|---|---|---|
| `platform` | A | `prod.enterprise-one.example` | Identity and shared platform services |
| `prod-a` | A | `prod.enterprise-one.example` | Production workloads |
| `prod-b` | B | `prod.enterprise-one.example` | Production workloads (active-active or warm standby decided in Ch 60) |
| `nonprod` | A | `nonprod.enterprise-one.example` | Separate trust domain; never trusted by production |

One trust domain spanning production clusters with nested SPIRE servers is the baseline; the alternative (per-cluster trust domains with federation) is evaluated in Chapter 32 (ADR-003).

#### 10.3 On-premises

Single AD forest with a workforce domain; tiered administration (Ch 44); directory synchronization to the workforce cloud directory; legacy Kerberos and SAML applications reached through the identity-aware proxy; on-prem HSM pair holding the offline root CA key (TB-9).

#### 10.4 Technology baseline

Reference choices are listed in §4. Version pins for laboratories are in `labs/LAB_STRATEGY.md` §2. Initial architecture decisions are recorded in `ARCHITECTURE_DECISIONS.md`.

---

### 11. Initial identity risk register (baseline)

The complete threat model is produced in Chapter 64. The baseline risks below drive early chapter emphasis.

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

---

### 12. Open items for later chapters

| Item | Decided in |
|---|---|
| Active-active vs active-passive for CIAM across Regions | 60 |
| Single vs per-cluster SPIFFE trust domains (ADR-003) | 32 |
| Sidecar vs ambient mesh data plane | 36 |
| OpenID Federation for partner trust at scale vs bilateral metadata | 20 |
| JWT vs opaque access tokens per API class | 12A, 45 |
| Workforce IdP as single OP vs broker in front of it | 17, 57 |
| Product selection for IGA, PAM, SIEM (product-neutral evaluation criteria) | 42, 43, 55, 57 |

---

### 13. Refinement log

| Date | Chapter | Change | IDs affected |
|---|---|---|---|
| 2026-11-12 | Phase 1 | Baseline created | All |


---

## LABORATORY STRATEGY — Identity Engineering

**Deliverable D · Status:** PROPOSED (Phase 1) · **Version:** 0.1.0 · **Date:** 2026-11-12

This document defines the software, versions, environments, repository structure and chapter mapping for every laboratory in the book. It implements §9 of the authoring instruction.

---

### 1. Principles

1. **Local first.** Every laboratory that does not inherently require a cloud provider runs on a single workstation using containers, and Kubernetes labs run in local `kind` clusters. Cloud laboratories are clearly marked, costed and torn down.
2. **One shared foundation.** Labs build on a common base stack (§3.2) so that the reader sets up the IdP, local certificate authority, DNS and telemetry once.
3. **Reproducible.** Every version is pinned; every lab has an automated validation script; CI rebuilds labs from a clean checkout.
4. **Secure by default.** TLS everywhere, including locally, using the lab CA. No real credentials; secrets are generated at `make init` time and never committed.
5. **Protocol-visible.** Each lab exposes the protocol messages (HTTP traces, decoded tokens, certificate dumps) so the reader can compare them with the chapter's message examples.
6. **Safe offensive content.** Attack demonstrations run only in an isolated lab network against lab-owned targets (§9).
7. **Portable.** Linux, macOS (Apple silicon and Intel) and Windows with WSL2 are supported; images are multi-architecture.

---

### 2. Required software and versions

Versions below are the **baseline pins as of 2026-11-12**. "✔" means the current release line was verified on that date (`RESEARCH_REGISTER.md` §2); "pin at build" means the exact version is fixed when the first lab using it is built and recorded here. Pins are reviewed at the start of each writing wave; a version bump requires re-running every affected lab.

#### 2.1 Workstation and tooling

| Software | Baseline | Notes |
|---|---|---|
| Container runtime | Docker Engine / Docker Desktop, or Podman — pin at build | Compose v2 syntax; rootless supported where possible |
| `kind` | Pin at build | Local Kubernetes clusters |
| Kubernetes (lab clusters) | **1.35.x** | Chosen to remain inside both upstream support and Amazon EKS standard support during authoring; upstream latest is 1.37 ✔ |
| `kubectl` | Matching cluster minor ±1 | — |
| Helm | Current major — pin at build | — |
| Terraform | **1.16.x** ✔ | OpenTofu compatibility noted where tested (decision D6) |
| Terraform AWS provider | **6.x** ✔ | Pinned per module |
| AWS CLI | v2 — pin at build | — |
| OpenSSL | 3.5 or later — pin at build | 3.5 adds ML-KEM, ML-DSA and SLH-DSA (needed for Lab 41) — verify at build |
| `step` CLI and `step-ca` | Pin at build | Local certificate authority |
| `jq`, `jwt` decoding tools, `curl`, `httpie` | Current | Protocol inspection |
| Make | GNU Make 4.x | Every lab exposes `make init`, `make up`, `make validate`, `make down`, `make clean` |
| Browsers | Chromium-based and Firefox, current stable | WebAuthn labs use browser virtual authenticators; a hardware security key is optional |
| Mermaid CLI | Pin at build | Diagram rendering (publication pipeline) |

#### 2.2 Languages and frameworks

| Software | Baseline | Notes |
|---|---|---|
| Java | **25 (LTS)** | Supported by Spring Boot 4 ✔ |
| Spring Boot | **4.1.x** ✔ (4.2 if released before the first Java lab is built) | Spring Framework 7, Spring Security 7 |
| Spring Authorization Server | Version aligned with Spring Boot — pin at build | Used in Ch 13–15 |
| Java JOSE / WebAuthn libraries | Nimbus JOSE + JWT; a maintained WebAuthn server library — pin at build | — |
| Go | Current stable — pin at build | SPIFFE examples use `go-spiffe` |
| Python | 3.13 or later — pin at build | Detection scripts, agents, MCP servers |
| MCP SDKs | SDK versions implementing protocol revision **2026-07-28** ✔ — pin at build | Ch 52A |

#### 2.3 Identity, authorization and platform components

| Software | Baseline | Used by |
|---|---|---|
| Keycloak | **26.8.x** ✔ | Labs 01–09, 17, 31, 46, 48, 50, 51 |
| PostgreSQL | Current major — pin at build | Keycloak, SCIM service |
| Mailpit (mail capture) | Pin at build | Email OTP, recovery flows |
| Open Policy Agent | **1.x** (monthly; 1.20+ at research date) ✔ | Labs 11, 13, 15, 16, 27, 29 |
| Cedar (CLI and SDK) | **4.x** ✔ | Lab 14 |
| OpenFGA | Pin at build | Lab 12 |
| SPIRE | **1.15.x** ✔ | Labs 21, 23, 24, 30, 33, 42 |
| Istio | **1.31.x** ✔ | Labs 24, 30, 42 |
| cert-manager | Pin at build | Labs 25, 42 |
| External Secrets Operator | Pin at build | Labs 25, 42 |
| HashiCorp Vault (or OpenBao) | Pin at build (decision D5) | Labs 25, 47 |
| Envoy / oauth2-proxy | Pin at build | Labs 16, 26 |
| Samba AD DC | 4.x — pin at build | Labs 49, 43 |
| FreeRADIUS | 3.2.x — pin at build | Lab 36 |
| Software TPM (`swtpm`) and `tpm2-tools` | Pin at build | Lab 36 |
| OpenTelemetry Collector | Pin at build | Labs 35, 44 |
| Prometheus / Grafana | Pin at build | Observability across labs |
| OpenSearch (open-source SIEM substitute) | Pin at build | Labs 35, 44 |

#### 2.4 Cloud services (AWS)

Amazon EKS (Kubernetes 1.35 in the lab account unless retired), IAM, STS, IAM Identity Center, IAM Roles Anywhere, EKS Pod Identity, AWS KMS, AWS Secrets Manager, AWS Private CA (optional, costed), CloudTrail, Security Hub, Amazon Verified Permissions (optional, Cedar comparison).

---

### 3. Local development environment

#### 3.1 Host requirements

| Resource | Minimum | Recommended |
|---|---|---|
| CPU | 4 cores | 8 cores |
| Memory | 16 GB | 32 GB (multi-cluster labs 24, 30, 42) |
| Disk | 60 GB free | 120 GB |
| OS | Linux, macOS 14+, Windows 11 with WSL2 | — |

#### 3.2 Base stack (`labs/_base/`)

The base stack is started once with `make base-up` and reused by most labs.

```mermaid
flowchart LR
    subgraph HOST["Workstation"]
        DNS["Local DNS<br/>*.enterprise-one.test"]
        subgraph NET["Docker network e1-lab"]
            PROXY["Envoy edge proxy<br/>TLS termination"]
            KC["Keycloak<br/>idp.enterprise-one.test"]
            PG["PostgreSQL"]
            CA["step-ca<br/>ca.enterprise-one.test"]
            MAIL["Mailpit<br/>mail.enterprise-one.test"]
            OTEL["OpenTelemetry Collector"]
        end
        KIND["kind clusters<br/>(Kubernetes labs)"]
    end
    DNS --> PROXY
    PROXY --> KC
    KC --> PG
    KC --> MAIL
    CA -. "issues TLS certs" .-> PROXY
    CA -. "issues TLS certs" .-> KC
    KC --> OTEL
    KIND --> OTEL
```

*Figure D.1 — Local base stack.*

| Element | Convention |
|---|---|
| Domain | `*.enterprise-one.test` (reserved `.test` TLD, RFC 6761) resolved to `127.0.0.1` by a local resolver or a generated hosts file |
| Certificates | Root and intermediate generated by `make init` into `labs/_base/.pki/` (git-ignored); root installed into the OS and browser trust stores with explicit consent; removal documented in cleanup |
| Secrets | Generated into `labs/_base/.env` (git-ignored) by `make init`; `.env.example` committed with placeholder values only |
| Networks | Each lab joins `e1-lab`; attack labs use an additional isolated network with no egress (§9) |
| Telemetry | All components export logs and traces to the collector; protocol traces are viewable per lab |

#### 3.3 Lab profiles

Each lab enables only the services it needs, using Compose profiles or per-lab Compose files that extend the base stack. Kubernetes labs create clusters with a lab-specific `kind` configuration and tear them down in cleanup.

---

### 4. Kubernetes environment

| Cluster (kind) | Purpose | Labs |
|---|---|---|
| `e1-prod-a` | Primary workload cluster; SPIRE server, Istio | 21, 23, 24, 25, 30, 33, 34, 40, 42 |
| `e1-prod-b` | Second cluster for multi-cluster identity and trust-domain federation | 24, 30, 42 |
| `e1-nonprod` | Separate trust domain (`nonprod.enterprise-one.test`) for federation and isolation exercises | 21, 42 |

Standard add-ons installed by `make k8s-addons`: local registry, metrics server, cert-manager, SPIRE (server + agent DaemonSet + controller manager), Istio (configured to use SPIRE-issued identities in labs 24, 30 and 42), External Secrets Operator, OPA (as Envoy external authorization service), Prometheus and Grafana.

Kubernetes manifests follow `EDITORIAL_GUIDELINES.md` §10 (no `latest` tags, explicit `securityContext`, least-privilege RBAC).

---

### 5. AWS environment

#### 5.1 Account structure for labs

Cloud labs run in a **dedicated sandbox account** (or accounts) inside an AWS Organization, in a "Book Labs" organizational unit. Readers without an organization can use a standalone account, with the same guardrails applied as IAM policies where SCPs are unavailable.

| Guardrail | Mechanism |
|---|---|
| Restrict Regions to the lab Region(s) | Service control policy |
| Deny creation of IAM users with long-lived access keys | SCP / IAM policy; human access via IAM Identity Center |
| Protect CloudTrail and log buckets | SCP |
| Budget alarms at low thresholds | AWS Budgets (configured by `terraform/labs-bootstrap`) |
| Mandatory tags `book=identity-engineering`, `lab=<id>` | Tag policy + Terraform default tags |
| Automatic expiry | Scheduled teardown check flags resources older than 24 hours |

#### 5.2 Terraform conventions

- Bootstrap module (`terraform/labs-bootstrap`) creates the state bucket (S3 with native lock file), budget, CloudTrail check and an IAM Identity Center permission set for labs.
- Each cloud lab has its own root module with pinned providers and a `make destroy` target followed by a verification script that lists any tagged resources remaining.
- No credentials in code or state outputs; sensitive outputs are marked `sensitive`.

#### 5.3 Cost transparency

Each cloud lab states an estimated cost per hour of running time (for example, the EKS control plane is billed per cluster-hour) and the expected total for completing the lab, recalculated at build time from the AWS pricing pages.

| Cloud lab | Main billable resources |
|---|---|
| 22 — EKS workload identity | EKS control plane, small node group |
| 42 — Cloud-native reference deployment | EKS (two clusters), NAT, load balancers, KMS keys, Secrets Manager |
| Optional parts of 25, 33, 58 exercises | Secrets Manager, KMS, IAM Roles Anywhere, Private CA (if chosen) |

---

### 6. Code repository structure

```text
identity-engineering/
├── labs/
│   ├── LAB_STRATEGY.md
│   ├── _base/                      Base stack (compose, DNS, PKI, collector)
│   ├── _shared/                    Shared scripts: validation helpers, token decoder, trace viewer
│   └── lab-NN-<slug>/
│       ├── README.md               The lab text (all 13 required sections)
│       ├── Makefile                init, up, validate, down, clean
│       ├── compose.yaml            Local services (if any)
│       ├── k8s/                    Manifests / Helm values (if any)
│       ├── terraform/              Cloud resources (if any)
│       ├── src/                    Lab-specific code (or references into /code)
│       ├── expected/               Expected output samples (sanitized)
│       └── tests/validate.sh       Automated validation; exits non-zero on failure
├── code/
│   ├── java/                       Maven multi-module: e1-common, e1-resource-server, e1-bff, e1-scim, …
│   ├── go/                         Go modules: spiffe examples, token tools, ssf receiver, …
│   └── python/                     Packages: detections, agents, mcp-server, vc-wallet-sim, …
├── terraform/
│   ├── modules/                    Reusable modules (eks-identity, iam-roles-anywhere, kms, …)
│   ├── labs-bootstrap/
│   └── reference/                  Chapter 59 reference implementation
└── kubernetes/
    ├── base/                       Add-on configuration
    └── reference/                  Chapter 59 manifests
```

**CI** (per pull request): formatting and lint (Java, Go, Python, Terraform, Kubernetes manifests, Rego, Cedar), unit tests, policy tests, `terraform validate` and plan against a mock backend, and a nightly job that runs every local lab's `make up validate down` in a clean runner. Cloud labs run on demand.

---

### 7. Laboratory template

Every lab README contains the sections required by §9 of the authoring instruction, in this order:

1. **Objective** — what the reader will be able to demonstrate.
2. **Prerequisites** — chapters, prior labs, base stack.
3. **Architecture** — Mermaid diagram with Enterprise One component IDs.
4. **Required software** — with versions from §2.
5. **Directory structure**.
6. **Complete configuration** — every file needed, shown or referenced.
7. **Source code** — complete; nothing left as an exercise unless the step is labelled as an exercise.
8. **Commands** — in order, copy-pasteable.
9. **Expected output** — sanitized samples, including decoded tokens and protocol traces.
10. **Validation** — `make validate`, plus what it checks.
11. **Security checks** — negative tests that must fail (for example, replayed DPoP proof rejected, wrong audience rejected, expired SVID rejected).
12. **Troubleshooting** — common failure symptoms and fixes.
13. **Cleanup** — `make down` / `make clean` / `make destroy`, and how to verify nothing remains (including removal of the lab root CA from trust stores when the reader finishes the book).

---

### 8. Lab-to-chapter mapping

Labs 01–35 are the mandatory laboratories of §9 of the authoring instruction. Labs 36–51 are added so that every Part has hands-on work and every supplementary chapter has a lab. "Env": **L** = local containers, **K** = local Kubernetes (kind), **A** = AWS.

| Lab | Title | Chapter(s) | Env | Builds on | Key components |
|---|---|---|---|---|---|
| 01 | Build an identity provider using Keycloak | 4 | L | Base | Keycloak, PostgreSQL, realm-as-code |
| 02 | Implement password authentication (Argon2id, breached-password screening) | 6 | L | 01 | Keycloak password policy, Spring Security encoders |
| 03 | Implement MFA (TOTP, push with number matching simulated, step-up) | 7 | L | 01 | Keycloak OTP, RFC 9470 challenge |
| 04 | Implement passkey registration and login | 8 | L | 01 | WebAuthn RP (Java), virtual authenticators |
| 05 | OAuth authorization code flow with PKCE (+ hardening: PAR, DPoP, RFC 9207) | 13, 14 | L | 01 | Spring Authorization Server or Keycloak; Java client and RS |
| 06 | OpenID Connect login (RP in Java and Go; back-channel logout) | 16 | L | 05 | ID token validation, JWKS caching |
| 07 | SAML SSO (SP-initiated and IdP-initiated; signature validation) | 12 | L | 01 | Spring Security SAML2 SP, Keycloak SAML IdP |
| 08 | Configure enterprise federation (broker with two upstream IdPs, home realm discovery) | 17 | L | 06, 07 | Keycloak brokering |
| 09 | Secure session management (cookies, renewal, revocation, distributed logout) | 10 | L | 06 | Spring Session, Redis |
| 10 | Build RBAC authorization (hierarchies, SoD constraint) | 22 | L | 06 | Spring Security, IdP groups |
| 11 | Implement ABAC | 23 | L | 10 | OPA |
| 12 | Build a ReBAC model | 24 | L | — | OpenFGA |
| 13 | Implement OPA and Rego (with policy tests) | 26 | L | 11 | OPA, Regal lint |
| 14 | Implement Cedar authorization (with schema validation) | 26 | L | 13 | Cedar CLI/SDK |
| 15 | Build a centralized policy decision service (AuthZEN interface) | 27 | L | 13, 14 | PDP service, decision logs |
| 16 | Implement fine-grained API authorization | 45 | L | 15 | Envoy gateway, ext_authz, RS |
| 17 | Implement client credentials OAuth | 34 | L | 05 | M2M client, AS |
| 18 | Implement Private Key JWT client authentication | 34 (introduced in 14) | L | 17 | JWKS-registered client |
| 19 | Implement mTLS between services | 31 | L | Base | step-ca, Java/Go services |
| 20 | Build a certificate authority laboratory (root, intermediate, CRL, OCSP) | 31 | L | Base | step-ca or OpenSSL CA |
| 21 | Implement SPIFFE/SPIRE (attestation, X.509- and JWT-SVIDs, federation) | 32 | K | 20 | SPIRE, go-spiffe |
| 22 | Implement AWS EKS workload identity (EKS Pod Identity and IRSA) | 33 | A | — | EKS, IAM, Terraform |
| 23 | Implement service-to-service authentication (SVID mTLS + token propagation) | 30 | K | 21 | SPIRE, services |
| 24 | Configure Istio strict mTLS (with SPIRE identities, multi-cluster) | 36 | K | 21 | Istio |
| 25 | Implement automated certificate rotation (cert-manager, Vault, ESO) | 35 | K | 20 | cert-manager, Vault/OpenBao, ESO |
| 26 | Implement an identity-aware API gateway / access proxy | 39 | L | 06 | Envoy + OIDC, oauth2-proxy |
| 27 | Implement workload authorization (PE/PA/PEP mapping) | 38 | K | 15, 23 | OPA, mesh |
| 28 | Implement device-aware access policies | 40 | L | 26, 36 | Posture signal → PDP |
| 29 | Implement dynamic authorization (risk-driven session re-evaluation) | 40 | L | 15, 28 | PDP, risk signals |
| 30 | Implement service mesh Zero Trust (default deny, identity-based policies) | 39 | K | 24 | Istio AuthorizationPolicy |
| 31 | Implement OpenID Federation (trust anchor, intermediate, leaf, trust marks) | 20 | L | 06 | Federation entity statements |
| 32 | Implement verifiable credential issuance and verification (OpenID4VCI, OpenID4VP, SD-JWT VC, status list; DID resolution part A) | 50, 49 | L | 05 | Issuer, wallet simulator, verifier |
| 33 | Implement secure AI agent identity | 52 | K | 21 | Agent with SVID |
| 34 | Implement delegated agent authorization (token exchange with actor claims) | 52 | K | 33, 50 | Token exchange service, PDP |
| 35 | Build identity threat detection | 53 | L | 44 | Detection rules over identity telemetry |
| 36 | Device identity and attestation (TPM-backed certificate, EAP-TLS) | 31A | L | 20 | swtpm, FreeRADIUS, EST |
| 37 | Cryptographic workbench for identity engineers | 4A | L | — | Python/Java crypto APIs |
| 38 | JWT and JOSE: build, validate and break | 12A | L | — | Three-language JOSE examples; deliberately vulnerable validator |
| 39 | Shared Signals: transmitter, receiver, CAEP session revocation | 40A | L | 06 | SSF implementation |
| 40 | Securing an MCP server and gateway | 52A | K | 34 | MCP SDK, RFC 9728 metadata, gateway PEP |
| 41 | Post-quantum hybrid TLS and an ML-DSA test PKI | 60A | L | 20 | OpenSSL 3.5+, hybrid groups |
| 42 | Cloud-native identity reference deployment with Terraform | 59 | A (+K rehearsal) | 21–25 | EKS, SPIRE, Istio, ESO, cert-manager, OPA |
| 43 | Safe identity attack range (spraying, Kerberoasting, token replay, JWT attacks, OAuth redirect abuse) | 54 | L (isolated) | 49, 05, 38 | Isolated network, lab targets only |
| 44 | Identity telemetry pipeline (common event schema, CloudTrail sample ingestion) | 55 | L | Base | OpenTelemetry, OpenSearch |
| 45 | Signing-key compromise and IdP recovery drill | 56, 60 | L | 06, 39 | Key rotation, JWKS cache behaviour, session revocation |
| 46 | Joiner-mover-leaver automation with SCIM | 41, 19 | L | 01 | SCIM 2.0 server, HR simulator |
| 47 | Just-in-time privileged access with session recording | 43 | L | 01, 25 | JIT workflow, Vault/OpenBao, recorded SSH |
| 48 | SPA with Backend-for-Frontend (RFC 10017) | 46 | L | 05, 09 | BFF (Spring), SPA |
| 49 | Legacy directory lab: Kerberos and LDAP with Samba AD | 18, 44 | L | Base | Samba AD DC, Kerberos clients |
| 50 | Token exchange and cross-domain identity chaining | 15 | L | 05 | Two authorization servers, RFC 8693 + RFC 7523 |
| 51 | Multi-tenant identity and tenant-scoped authorization | 48 | L | 08, 12 | Keycloak organizations/realms, OpenFGA |

Chapters without a dedicated lab (for example 1–3, 5, 9, 11, 21, 25, 28, 29, 37, 42, 47, 57, 58, 61–64) include **exercises** that extend existing labs or are design exercises (architecture reviews, ADR writing, threat modelling).

---

### 9. Safety rules for attack demonstrations

- Attack labs (38 vulnerable validator, 43 attack range, parts of 07, 12A and 54 exercises) run only on an isolated Docker network with **no external egress** and only against lab-owned services.
- Deliberately vulnerable components are labelled in code and README, excluded from the reference implementation, and never published as images.
- No phishing infrastructure targeting real domains, no real credential corpora, no techniques against third-party services. Credential-stuffing demonstrations use a generated synthetic corpus.
- Each attack step is paired with the detection (Ch 53) and the preventive control (owning chapter) that defeats it; validation asserts that the defended configuration blocks the attack.

---

### 10. Validation, acceptance and maintenance

- A lab is accepted when it passes the lab acceptance checklist in `QUALITY_CHECKLIST.md`, including a clean-environment run by someone (or an independent agent) other than its author.
- `tests/validate.sh` checks both positive paths (the flow works) and the negative security checks of §7 item 11.
- Pins in §2 are re-verified at the start of each writing wave; changes are logged in the change log below and affected labs are re-run.

| Date | Change |
|---|---|
| 2026-11-12 | Baseline strategy, version pins and 51-lab mapping created. |


---

## PROGRESS — Identity Engineering

**Last updated:** 2026-11-12 · **Current phase:** Phase 1 — Research and book architecture (deliverables complete, awaiting approval)

---

### 1. Phase status

| Phase | Description | Status | Notes |
|---|---|---|---|
| 1 | Research and book architecture | **COMPLETE — AWAITING APPROVAL** | Deliverables A–E produced 2026-11-12. |
| 2 | Standards and research baseline | IN PROGRESS | Baseline catalogue built (`STANDARDS_CATALOGUE.md`); per-chapter refresh happens before each chapter (`BOOK_PLAN.md` §E.2). |
| 3 | Chapter authoring | NOT STARTED | Blocked on Phase 1 approval. |
| 4 | Technical review | NOT STARTED | Per chapter. |
| 5 | Book integration | NOT STARTED | Per part. |
| 6 | Final publication | NOT STARTED | — |

#### Phase 1 deliverables

| Deliverable | File(s) | Status |
|---|---|---|
| A — Final book blueprint | `BOOK_PLAN.md` Part A, `TABLE_OF_CONTENTS.md`, `CROSS_REFERENCES.md` | Complete — proposed |
| B — Standards catalogue | `STANDARDS_CATALOGUE.md`, `RESEARCH_REGISTER.md`, `BIBLIOGRAPHY.md` | Complete — baseline; per-chapter refresh pending |
| C — Enterprise reference architecture | `reference-architecture/ENTERPRISE_ONE.md`, `ARCHITECTURE_DECISIONS.md`, `adr/` | Complete — proposed |
| D — Practical laboratory strategy | `labs/LAB_STRATEGY.md` | Complete — proposed |
| E — Book production plan | `BOOK_PLAN.md` Part E, `QUALITY_CHECKLIST.md`, `EDITORIAL_GUIDELINES.md`, this file | Complete — proposed |
| Supporting | `GLOSSARY.md` (seed), `ACRONYMS.md` (seed), `README.md` | Seeded |

---

### 2. Chapter status

Status vocabulary: NOT STARTED · RESEARCHING · DRAFTING · TECHNICAL REVIEW · REVISION REQUIRED · COMPLETE.
"Std check" is the date standards were last re-verified for the chapter. "Review" links to the review record.

| Part | Ch | Title | Status | Version | Labs | Std check | Review |
|---|---|---|---|---|---|---|---|
| I | 1 | Introduction to Digital Identity | NOT STARTED | — | exercises | — | — |
| I | 2 | Identity, Authentication, Authorization and Accountability | NOT STARTED | — | exercises | — | — |
| I | 3 | Types of Digital Identity | NOT STARTED | — | exercises | — | — |
| I | 4 | Identity Architecture and Ecosystem | NOT STARTED | — | 01 | — | — |
| I | 4A | Cryptographic Foundations for Identity Engineering | NOT STARTED | — | 37 | — | — |
| II | 5 | Authentication Fundamentals | NOT STARTED | — | exercises | — | — |
| II | 6 | Passwords and Passwordless Authentication | NOT STARTED | — | 02 | — | — |
| II | 7 | Multi-Factor and Adaptive Authentication | NOT STARTED | — | 03 | — | — |
| II | 8 | FIDO2, WebAuthn, CTAP and Passkeys | NOT STARTED | — | 04 | — | — |
| II | 9 | Biometrics and Hardware-Backed Authentication | NOT STARTED | — | exercises | — | — |
| II | 10 | Sessions, Cookies and Authentication State | NOT STARTED | — | 09 | — | — |
| II | 11 | Identity Proofing, Enrollment and Recovery | NOT STARTED | — | exercises | — | — |
| III | 12 | SAML 2.0 | NOT STARTED | — | 07 | — | — |
| III | 12A | Tokens and Assertions: JWT and the JOSE Family | NOT STARTED | — | 38 | — | — |
| III | 13 | OAuth 2.0 Architecture and Fundamentals | NOT STARTED | — | 05 | — | — |
| III | 14 | Modern OAuth 2.0 Security | NOT STARTED | — | 05 (hardening), 18 (intro) | — | — |
| III | 15 | Advanced OAuth Capabilities | NOT STARTED | — | 50 | — | — |
| III | 16 | OpenID Connect | NOT STARTED | — | 06 | — | — |
| III | 17 | Enterprise Federation and Single Sign-On | NOT STARTED | — | 08 | — | — |
| III | 18 | Legacy and Network Authentication Protocols | NOT STARTED | — | 49 | — | — |
| III | 19 | SCIM and Identity Provisioning | NOT STARTED | — | 46 (shared with 41) | — | — |
| III | 20 | Advanced Federation and Financial-Grade Identity | NOT STARTED | — | 31 | — | — |
| IV | 21 | Authorization Fundamentals | NOT STARTED | — | exercises | — | — |
| IV | 22 | Role-Based Access Control | NOT STARTED | — | 10 | — | — |
| IV | 23 | Attribute-Based Access Control | NOT STARTED | — | 11 | — | — |
| IV | 24 | Relationship-Based Access Control | NOT STARTED | — | 12 | — | — |
| IV | 25 | Policy-Based Authorization | NOT STARTED | — | exercises | — | — |
| IV | 26 | Modern Authorization Engines | NOT STARTED | — | 13, 14 | — | — |
| IV | 27 | Authorization Architecture and Enforcement | NOT STARTED | — | 15 | — | — |
| IV | 28 | Advanced Authorization and Delegation | NOT STARTED | — | exercises | — | — |
| V | 29 | Non-Human Identity Engineering | NOT STARTED | — | exercises | — | — |
| V | 30 | Service-to-Service Authentication and Authorization | NOT STARTED | — | 23 | — | — |
| V | 31 | PKI, X.509 and Mutual TLS | NOT STARTED | — | 19, 20 | — | — |
| V | 31A | Device Identity, Attestation and Network Access | NOT STARTED | — | 36 | — | — |
| V | 32 | SPIFFE and SPIRE | NOT STARTED | — | 21 | — | — |
| V | 33 | Cloud Workload Identity | NOT STARTED | — | 22 | — | — |
| V | 34 | Machine-to-Machine OAuth | NOT STARTED | — | 17, 18 | — | — |
| V | 35 | Secrets and Credential Lifecycle Management | NOT STARTED | — | 25 | — | — |
| V | 36 | Service Mesh Identity and Security | NOT STARTED | — | 24 | — | — |
| VI | 37 | Zero Trust Principles | NOT STARTED | — | exercises | — | — |
| VI | 38 | NIST Zero Trust and BeyondCorp | NOT STARTED | — | 27 | — | — |
| VI | 39 | Zero Trust Networking and Microsegmentation | NOT STARTED | — | 26, 30 | — | — |
| VI | 40 | Continuous Authentication and Authorization | NOT STARTED | — | 28, 29 | — | — |
| VI | 40A | Shared Signals: SSF, CAEP and RISC | NOT STARTED | — | 39 | — | — |
| VII | 41 | Identity Lifecycle Management | NOT STARTED | — | 46 | — | — |
| VII | 42 | Identity Governance and Administration | NOT STARTED | — | exercises | — | — |
| VII | 43 | Privileged Access Management | NOT STARTED | — | 47 | — | — |
| VII | 44 | Directory Services and Enterprise Identity | NOT STARTED | — | 49 (reuse) | — | — |
| VIII | 45 | API Authentication and Authorization | NOT STARTED | — | 16 | — | — |
| VIII | 46 | Browser, Mobile, SPA and BFF Security | NOT STARTED | — | 48 | — | — |
| VIII | 47 | Distributed Systems and Multi-Cloud Identity | NOT STARTED | — | exercises | — | — |
| VIII | 48 | Multi-Tenant Identity and B2B Security | NOT STARTED | — | 51 | — | — |
| IX | 49 | Decentralized Identity and DID | NOT STARTED | — | 32 (part A) | — | — |
| IX | 50 | Verifiable Credentials and Digital Identity Wallets | NOT STARTED | — | 32 | — | — |
| IX | 51 | Privacy-Preserving Identity | NOT STARTED | — | exercises | — | — |
| IX | 52 | AI Agent Identity and Autonomous Authorization | NOT STARTED | — | 33, 34 | — | — |
| IX | 52A | Agent Protocol Security: MCP, Agent-to-Agent Trust and Enterprise-Managed Authorization | NOT STARTED | — | 40 | — | — |
| X | 53 | Identity Threat Detection and Response | NOT STARTED | — | 35 | — | — |
| X | 54 | Identity Attacks and Exploitation Techniques | NOT STARTED | — | 43 | — | — |
| X | 55 | Identity Security Monitoring and Audit | NOT STARTED | — | 44 | — | — |
| X | 56 | Identity Incident Response and Recovery | NOT STARTED | — | 45 | — | — |
| XI | 57 | Building an Enterprise Identity Platform | NOT STARTED | — | exercises | — | — |
| XI | 58 | Cloud Identity Architecture | NOT STARTED | — | exercises | — | — |
| XI | 59 | Kubernetes and Cloud-Native Identity Reference Architecture | NOT STARTED | — | 42 | — | — |
| XI | 60 | Identity Platform Operations, Migration and Resilience | NOT STARTED | — | 45 (shared with 56) | — | — |
| XI | 60A | Post-Quantum Migration for Identity Infrastructure | NOT STARTED | — | 41 | — | — |
| XII | 61 | Identity Standards and Regulatory Frameworks | NOT STARTED | — | exercises | — | — |
| XII | 62 | Enterprise Identity Governance and Architecture Maturity | NOT STARTED | — | exercises | — | — |
| XII | 63 | Future of Authentication and Authorization | NOT STARTED | — | exercises | — | — |
| XII | 64 | The Complete Enterprise Identity Blueprint | NOT STARTED | — | exercises | — | — |
**Totals:** 70 chapters — 0 COMPLETE · 0 in progress · 70 NOT STARTED. Laboratories: 51 planned (35 from the authoring instruction + 16 added), 0 validated.

---

### 3. Open decisions for the author

These need the author's decision before or during Phase 3. Each has a recommended default that will be applied if no decision is given.

| # | Decision | Recommended default |
|---|---|---|
| D1 | Approve the six supplementary chapters (4A, 12A, 31A, 40A, 52A, 60A)? | Approve all six. |
| D2 | Should Enterprise One be explicitly a regulated financial-services organization (payments and lending), making FAPI 2.0, PCI DSS v4.0.1, SOC 2 and operational-resilience regulation concrete in the case study? | Yes — a regulated profile exercises more of the book (FAPI, SCA, audit evidence) without excluding other industries. |
| D3 | Durable home for the project files (Git repository owned by the author, or a folder on the author's computer connected to the authoring environment). | A private Git repository, with an archive delivered after every session in the meantime. |
| D4 | Primary implementation language for listings where one language suffices. | Java 25 / Spring Boot 4.x for services; Go for infrastructure tooling and SPIFFE examples; Python for analysis and detection scripts. |
| D5 | Secrets manager in the reference implementation: HashiCorp Vault (Business Source License since 2023) or OpenBao (open-source fork) alongside AWS Secrets Manager. | AWS Secrets Manager as primary in AWS; Vault in labs with an OpenBao compatibility note. |
| D6 | Infrastructure-as-code tool: Terraform (Business Source License) or OpenTofu (open-source fork). | Terraform as specified, with OpenTofu compatibility noted and tested where practical. |
| D7 | Target chapter length for Full chapters. | 12,000–25,000 words; split a chapter rather than exceed ~30,000 words. |

---

### 4. Change log

| Date | Change |
|---|---|
| 2026-11-12 | Project initialized. Phase 1 deliverables A–E created. Standards baseline researched (see `RESEARCH_REGISTER.md` §2). |
