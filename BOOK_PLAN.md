# BOOK PLAN — Identity Engineering

**Document:** Phase 1 book blueprint (Deliverable A) and book production plan (Deliverable E)
**Status:** PROPOSED — awaiting author approval
**Version:** 0.1.0 · **Date:** 2026-11-12
**Related files:** `TABLE_OF_CONTENTS.md` (full section-level TOC), `CROSS_REFERENCES.md` (dependency graph and topic ownership), `STANDARDS_CATALOGUE.md` (Deliverable B), `reference-architecture/ENTERPRISE_ONE.md` (Deliverable C), `labs/LAB_STRATEGY.md` (Deliverable D)

---

## Part A — Final book blueprint

### A.1 Title and subtitle

**Title:** IDENTITY ENGINEERING
**Subtitle:** The Complete Guide to Modern Authentication, Authorization, Digital Identity, Federation and Zero Trust

The title and subtitle are retained unchanged. Research in Phase 1 did not identify a reason to change them: the subtitle's five nouns map cleanly onto Parts II, IV, I/IX, III and VI respectively, and the machine-identity and operations material (Parts V, X, XI) is covered by "Engineering" in the main title.

### A.2 Scope statement

The book covers the complete engineering lifecycle — design, implementation, security analysis, operation and evolution — of identity systems for human and non-human principals in an enterprise that spans on-premises infrastructure, multiple AWS accounts, Kubernetes, public APIs, business partners, consumers and AI agents.

Explicitly **in scope**: protocols and their message-level behaviour; cryptographic foundations as they apply to identity; authorization models and engines; workload and device identity; governance, privileged access and identity operations; threat detection and incident response; decentralized and wallet-based identity; AI agent identity; standards and regulation as they constrain architecture.

Explicitly **out of scope** (referenced, not taught): general network security beyond identity-aware enforcement; general application security beyond authentication, session and authorization concerns; physical access control; blockchain consensus mechanisms (only as far as DID methods depend on them); legal advice on regulatory interpretation.

### A.3 Structural decisions

1. **The 64-chapter baseline is preserved.** No listed chapter is removed or merged. Where the baseline lists the same topic in several chapters, each topic is given one *owning* chapter that teaches it in full; other chapters apply it and cross-reference the owner (see `CROSS_REFERENCES.md` §2).
2. **Six supplementary chapters are added** (rationale in §A.5). During authoring they carry letter suffixes (4A, 12A, 31A, 40A, 52A, 60A) so that the baseline numbering 1–64 used in the authoring instruction stays stable for cross-referencing. Final sequential renumbering (1–70) happens in Phase 6; the mapping table is in `TABLE_OF_CONTENTS.md` §3.
3. **Twelve parts are retained** with their baseline names.
4. **Enterprise One** is the single continuous case study. Every chapter that introduces an architecture element states where it sits in Enterprise One and which reference-architecture identifiers (components `C-xx`, trust boundaries `TB-x`, flows `AF-xx`/`AZ-xx`/`LF-xx`) it adds or refines.
5. **Standards status is first-class.** Every normative claim carries the status of its source (RFC / BCP / OpenID Final / W3C Recommendation / Internet-Draft / vendor feature), using the status vocabulary in `EDITORIAL_GUIDELINES.md` §6.

### A.4 Final table of contents (summary)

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

### A.5 Missing topics identified, and how each is handled

Research against the current standards landscape (see `RESEARCH_REGISTER.md` §2) identified the following gaps in the baseline. Each is resolved either by a new chapter (when the topic has its own protocol family, threat model and lab) or by a new section in an existing chapter.

#### A.5.1 New chapters

| New chapter | Why the baseline needs it | Placement rationale |
|---|---|---|
| **4A — Cryptographic Foundations for Identity Engineering** | The prerequisites assume "basic cryptography", but Chapters 6, 8, 12A, 14, 31, 32, 49–51 and 63 all depend on precise understanding of hash functions, MACs, digital signatures, key agreement, KEMs, KDFs, AEAD, randomness, key storage and cryptographic agility. Without a shared chapter, each protocol chapter would re-teach these, violating the "do not pad with repetitive content" rule. | End of Part I, before any protocol chapter. Establishes notation used throughout. |
| **12A — Tokens and Assertions: JWT and the JOSE Family** | JWT/JWS/JWE/JWK/JWA (RFC 7515–7519), JWT BCP (RFC 8725), JWT access-token profile (RFC 9068), JWK thumbprints and PoP key semantics (RFC 7638, 7800) underpin OAuth, OIDC, DPoP, SD-JWT, SPIFFE JWT-SVIDs, SETs and transaction tokens. The baseline distributes them across Chapters 13, 16 and 45 and the comparison "JWT versus opaque tokens" has no owner. | Between SAML (XML-based assertions) and OAuth, so the reader compares the two assertion families directly. |
| **31A — Device Identity, Attestation and Network Access** | Section 3.3 of the authoring instruction requires "workload identity versus device identity" to be distinguished, but no chapter owns device identity. Device certificates, TPM-based attestation, the IETF RATS architecture (RFC 9334), MDM/UEM-issued identities, IEEE 802.1X/EAP-TLS and device posture for Zero Trust have no home. | After PKI (Chapter 31), on which it depends; before SPIFFE, which reuses the attestation concepts for workloads. |
| **40A — Shared Signals: SSF, CAEP and RISC** | The OpenID Shared Signals Framework 1.0, CAEP 1.0 and RISC 1.0 became OpenID Final Specifications in August 2025, building on Security Event Tokens (RFC 8417) and SET delivery (RFC 8935/8936). They are now the standard mechanism for continuous access evaluation across organizational boundaries and deserve full protocol treatment rather than a mention in Chapter 40. | Directly after Chapter 40 (continuous authentication and authorization), which motivates it. |
| **52A — Agent Protocol Security: MCP, Agent-to-Agent Trust and Enterprise-Managed Authorization** | The Model Context Protocol published its 2026-07-28 revision, the largest since launch, with substantial changes to its OAuth-based authorization model (protected resource metadata discovery, Client ID Metadata Documents replacing Dynamic Client Registration as the preferred registration path, issuer validation) and a stateless core. Chapter 52 must teach agent identity concepts; protocol-level security of MCP and agent-to-agent protocols is large enough to need its own chapter and lab. | Directly after Chapter 52. |
| **60A — Post-Quantum Migration for Identity Infrastructure** | Post-quantum cryptography is no longer only "future" material (Chapter 63). FIPS 203/204/205 are final (August 2024); hybrid ML-KEM key agreement for TLS 1.3 is now a Proposed Standard (RFC 10024, August 2026); ML-DSA and ML-KEM algorithm identifiers for X.509 are published (RFC 9881, RFC 9935). Identity platforms must plan inventory, hybrid deployment, certificate hierarchy migration and token-signing migration now. | In Part XI (operations), because the subject is migration engineering; Chapter 63 retains the forward-looking discussion. |

#### A.5.2 New sections in existing chapters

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

#### A.5.3 Corrections to the baseline TOC

- **Chapter 32** lists "Workload attestation" twice. The second occurrence is replaced by **"Attestation plugin model and selector design"**, which is a distinct topic.
- **Chapter 14** lists "Client authentication" and Chapter 13 also lists it. Chapter 13 owns the client authentication *framework* (confidential vs public clients, `client_secret_basic`); Chapter 14 owns the *strong* methods (Private Key JWT, mTLS). Chapter 34 applies both to M2M.
- **Chapter 14 "Token binding concepts"** is retained but explicitly framed historically: the IETF Token Binding protocol (RFC 8471–8473) saw minimal browser deployment, and modern sender-constraining uses DPoP or mTLS. The section explains why, as a lesson in protocol adoption.
- **Chapter 16 "Hybrid and implicit flow history"** is retained; the implicit grant is presented as deprecated by RFC 9700 and omitted from OAuth 2.1 drafts.

### A.6 Overlapping subjects and resolution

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

### A.7 Chapter objectives and dependencies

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

### A.8 Recommended reorganizations (proposed, not applied)

These are recommendations for the author's decision. None is applied in this blueprint.

1. **Move Chapter 21 (Authorization Fundamentals) earlier?** — *Not recommended.* Although OAuth (Part III) uses the word "authorization", OAuth is a delegation framework rather than an access-control model. Keeping Part IV after Part III lets Chapter 21 explicitly contrast "OAuth authorization" with access-control decisions, which is one of the required distinctions.
2. **Split Chapter 54 into two chapters (credential attacks; federation/token/workload attacks)?** — *Deferred.* Decide after Chapter 54 research; it lists 17 attack classes, each needing a safe lab demonstration.
3. **Merge "Cloud Identity Architecture" (58) material into 33?** — *Not permitted* by the instruction and not recommended: 33 is mechanism-level, 58 is estate-level architecture.

---

## Part E — Book production plan

### E.1 Writing sequence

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

### E.2 Research sequence (per chapter)

Research is performed immediately before each chapter is drafted, not in bulk, because standards status changes (Phase 1 research found at least eight relevant publications between July and November 2026 alone).

1. **Status refresh** — re-verify every standard mapped to the chapter in `STANDARDS_CATALOGUE.md` against its official source (IETF Datatracker / RFC Editor, openid.net/specs, W3C TR history pages, NIST CSRC, vendor documentation). Record date checked.
2. **Primary-source reading** — read the normative text of each owned specification (not summaries). Record section numbers relied upon.
3. **Errata and security research** — check RFC errata, published CVEs for reference implementations, and peer-reviewed formal analyses (for example, the formal analyses of OAuth, OpenID Connect and FAPI 2.0 by the University of Stuttgart group).
4. **Implementation verification** — confirm product behaviour and configuration field names against current vendor documentation for the pinned lab versions (`labs/LAB_STRATEGY.md` §2).
5. **Record** — update `RESEARCH_REGISTER.md` (what was checked, when, outcome) and `BIBLIOGRAPHY.md`.

Research source priority follows §11 of the authoring instruction. Secondary sources (blogs, vendor marketing) are never cited as the basis for a normative or status claim.

### E.3 Chapter authoring workflow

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

### E.4 Technical review methodology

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

### E.5 Publication format

**Primary edition (decided 2026-11-12 by the author): an interactive HTML book.** Each chapter is published as a web page with book-wide navigation, an on-this-page outline and *interactive figures* — animated, step-through or explorable diagrams for flows that are hard to follow on paper (protocol sequences, token lifecycles, trust chains, attack paths). The edition is built by `publication/html/build.py` from the Markdown sources and the figure components in `publication/html/figures/`, and is published as a private web artifact that the author can share. Rules for interactive figures are in `EDITORIAL_GUIDELINES.md` §8.1. PDF and EPUB remain possible secondary outputs from the same sources, using the Mermaid diagrams and static fallback tables.

**Source format:** CommonMark-compatible Markdown with GitHub-flavoured tables, fenced code blocks and Mermaid diagrams, one file per chapter (`chapters/<part>/chNN-<slug>.md`), UTF-8, LF line endings.

**Secondary build (optional):** Pandoc-based pipeline in `publication/` producing:

- **PDF** (print and screen) via Pandoc → LaTeX, with Mermaid diagrams pre-rendered to SVG/PDF by Mermaid CLI.
- **EPUB 3** for e-readers.
- **HTML** static site with search, for the online companion.

Code, Terraform and Kubernetes manifests are kept as separately testable files and pulled into the book by include directives, so that the printed listing is always the tested listing.

**Front and back matter** (Phase 6 of the instruction): title page; copyright and publication placeholders; preface; how to use this book; prerequisites; table of contents; 70 chapters; glossary; acronym index; standards index; RFC index; architecture diagram index; laboratory index; bibliography; subject index; Appendix A — complete Enterprise One architecture. Additional appendices proposed: **B** — Lab environment setup reference; **C** — Message format quick reference (OAuth/OIDC/SAML/WebAuthn parameters); **D** — Standards status timeline; **E** — ADR collection; **F** — Identity system testing and conformance.

### E.6 Quality gates

Quality gates are defined in `QUALITY_CHECKLIST.md`. They implement the ten gates in §18 of the instruction, with a concrete pass criterion for each.

### E.7 Progress tracking

`PROGRESS.md` holds the status of every chapter (status vocabulary from §18 of the instruction), its review record, its lab status and the date of last standards refresh. It is updated after every chapter state change. Project-level milestones:

| Milestone | Exit criterion |
|---|---|
| M0 — Phase 1 approved | Author approves this blueprint (or approves with changes). |
| M1 — Lab foundation | Local lab base (`labs/LAB_STRATEGY.md` §3) builds and passes smoke tests. |
| M2…M13 — Part complete | All chapters in the wave COMPLETE and Part integration review done. |
| M14 — Publication | Phase 6 artefacts built and checked. |

### E.8 Durability of the project files

The authoring instruction requires that completed work does not live only in conversation history. The working copy of this project lives in the authoring workspace and is delivered as an archive after every working session. A durable home must be chosen by the author before Phase 3 begins — for example, a Git repository the author owns, or a folder on the author's computer connected to the authoring environment. See the open decisions in `PROGRESS.md` §3.

### E.9 Scale estimate

For planning only. A Full-depth protocol chapter with diagrams, message examples, threat model and a complete lab is expected to be 12,000–25,000 words plus code; a Focused chapter 5,000–9,000 words. With 64 Full and 6 Focused chapters the main text is expected to be in the order of 0.9–1.4 million words, plus the code and infrastructure repository. Each Full chapter is expected to require several working sessions (research, drafting in sections, lab build and execution, independent review, revision).
