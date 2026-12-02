---
chapter: "2"
title: "Identity, Authentication, Authorization and Accountability"
part: "I"
status: COMPLETE
version: 0.4.2
independent_review: "passed 2026-11-21 (delta review of the ten-part restructure)"
standards_checked: 2026-11-12
depth: Full
omitted_template_sections:
  - "9 Protocol operation, 10 Detailed message exchanges: no wire protocol is owned by this chapter; the claims that carry these concepts in tokens are previewed in 2.4 and specified in Chapters 12A and 16"
  - "12 Cryptographic foundations: owned by Chapter 4A; 2.4.9 covers only what signatures can and cannot prove"
  - "21 Performance and scalability: covered where the concepts are implemented (Chapters 27, 47, 60)"
enterprise_one_elements: [C-01, C-02, C-03, C-04, C-05, C-08, C-11, C-15, C-16, C-18, C-19, C-21, C-22, C-29, C-38, AF-01, AF-04, AF-05, AF-09, AF-10, AF-11, AF-12, AZ-13, AP-02, AP-07, TB-0, TB-1, TB-3, TB-4, TB-7, TB-8, TB-9, TB-10, C-12, C-37, AZ-01, AZ-02]
labs: []
code: [code/python/e1_access_chain/reference_monitor.py, code/python/e1_access_chain/test_reference_monitor.py]
revision_note: "0.4.0 retrofits the editorial rules of 2026-11-23 (Section 2.2.1 Where this sits with Figure 2.0 (CD-2); new Section 2.5.3 walkthrough of the access chain with a confused-deputy failure branch; Section 2.7.3 When not to use it; Foundations subsections renumbered; 0.3.1 archived in archive/ch02-v0.3.1-rules/); 0.2.0 addresses the independent review (ch02-independent-review.md); 0.1.0 archived in archive/ch02-v0.1.0/"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 2 — Identity, Authentication, Authorization and Accountability

## Chapter overview

Identity engineering has a vocabulary problem. The words *identity*, *authentication*, *authorization* and *access control* are used loosely in everyday speech, in product marketing and even in some specifications, and the looseness causes real failures: an API that accepts an ID token as proof of permission, a service that trusts a username header because "the gateway already authenticated it", an audit log that records an action but not who performed it, a help desk that resets a password on the strength of a convincing phone call. Each of these is a confusion between two concepts that should have been kept apart.

This chapter defines those concepts precisely, using the normative definitions of the US National Institute of Standards and Technology (NIST) SP 800-63-4, the Internet Engineering Task Force (IETF) security glossary RFC 4949, and ISO/IEC 24760-1 from the International Organization for Standardization and the International Electrotechnical Commission, and shows how they fit together into an *access chain*: identification, authentication, authorization, enforcement and accountability. It then introduces the assurance model — identity, authentication and federation assurance levels — that lets an architect say *how much* confidence each link provides, and the fourteen-step identity lifecycle that applies to every principal, human or not. It closes with the delegation problem, which every later chapter on OAuth, workloads and agents revisits: when one principal acts for another, both must remain visible.

The concepts are illustrated with Enterprise One throughout and with a small, runnable reference monitor (Listing 2.1) that keeps each function separate so it can be read and tested on its own.

## Learning objectives

After studying this chapter you will be able to:

1. Define identity, identifier, attribute, identification, authentication, identity proofing, authorization, access enforcement, accounting and accountability, citing the normative source for each, and explain where the sources differ.
2. Trace a request through the five functions of the access chain and explain the failure that results from omitting each one.
3. Distinguish identity proofing from authentication, authorization (the decision) from enforcement, and accounting from accountability.
4. Select identity, authentication and federation assurance levels for a transaction using the NIST SP 800-63-4 Digital Identity Risk Management process, and state the reauthentication limits that follow.
5. Apply the fourteen-step identity lifecycle to people, customers, workloads and AI agents.
6. Explain what a digital signature does and does not prove, and what non-repudiation requires beyond cryptography.
7. Recognize the delegation (actor) problem and the confused-deputy risk it creates, and describe the information an audit record needs to attribute a delegated action.

## 2.1 Why

### 2.1.1 Historical background

The concepts in this chapter were formalized in roughly three periods.

**Foundations of protection (1971–1985).** Butler Lampson's 1971 paper "Protection" introduced the *access matrix*: a table whose rows are subjects, whose columns are objects, and whose cells list the operations a subject may perform on an object [Lampson1971Protection]. Every access-control model since — access control lists, capabilities, roles, attributes, relationships — is a way of storing or computing that matrix. In 1972, James Anderson's report for the US Air Force introduced the *reference monitor*: a mechanism that validates and mediates every access by a subject to an object, which must be tamper-proof, always invoked and small enough to be verified [Anderson1972Planning]. In 1975, Jerome Saltzer and Michael Schroeder published eight design principles for protection mechanisms — economy of mechanism, fail-safe defaults, complete mediation, open design, separation of privilege, least privilege, least common mechanism and psychological acceptability [Saltzer1975Protection]. Each of these ideas appears, under modern names, in the policy enforcement points, default-deny policies and phishing-resistant authenticators of later chapters. The US Department of Defense's *Trusted Computer System Evaluation Criteria* (the "Orange Book", DoD 5200.28-STD, 1985) then made *identification* and *accountability* two of its six fundamental requirements: individual subjects must be identified, and audit information must be kept so that actions affecting security can be traced to the responsible party [DoD-TCSEC].

**Network access and AAA (1990s–2000s).** Remote access servers needed a standard way to authenticate dial-in users, decide what service to give them and record usage for billing. RADIUS (Remote Authentication Dial-In User Service, Chapter 18) carried authentication and authorization, and RADIUS Accounting recorded session usage [RFC2866]; by the late 1990s the IETF and the Internet Research Task Force were working on a general *authentication, authorization and accounting* (AAA) architecture, which produced among other documents a generic AAA architecture (RFC 2903) and an AAA authorization framework (RFC 2904), both published in August 2000 [RFC2904]. Note the last word of the triad: *accounting* in this sense means recording resource usage, originally for billing. It is related to, but not the same as, *accountability*.

**Digital identity as a discipline (2004–2025).** In December 2003 the US Office of Management and Budget defined four assurance levels for federal e-authentication (OMB M-04-04); NIST SP 800-63, first published in 2004, supplied the technical requirements for them. Revision 3 (2017) split the single level into separate identity, authentication and federation assurance levels (IAL, AAL, FAL) and included a risk-assessment method for selecting them. Revision 4 (final, July 2025) expanded that method into the *Digital Identity Risk Management* (DIRM) process — with explicit user groups, tailoring, a documented acceptance statement and continuous evaluation — added a subscriber-controlled wallet model, and set modern authenticator requirements [NIST-SP-800-63-4]. ISO/IEC 24760-1, first published in 2011 and revised in 2019 and again in 2025 (now titled *Core concepts and terminology*), provides international terminology for identity management with a deliberately general, attribute-based notion of identity [ISO-24760-1-2025]. The IETF's Internet Security Glossary, RFC 4949 (2007), remains the reference vocabulary for Internet security specifications [RFC4949].

### 2.1.2 Problems being solved

Precise definitions are not pedantry; each distinction in this chapter exists because conflating the two sides has caused a recurring class of failure. Table 2.1 lists the distinctions that later chapters rely on, the failure each prevents, and where it is treated in depth.

*Table 2.1 — Distinctions this book never blurs, and why*

| Distinction | Typical failure when blurred | Example | Developed in |
|---|---|---|---|
| Identification vs authentication | A claimed identifier is trusted without proof | A backend trusts an `X-User` header that any caller can set | 2.4.2–2.4.3, 45 |
| Authentication vs authorization | Every authenticated principal can do everything | Any logged-in customer can read any account by changing an ID in the URL (broken object-level authorization) | 2.4.5, 21, 45 |
| Authentication vs identity proofing | Recovery or enrollment is weaker than login | A help desk resets multi-factor authentication (MFA) after a convincing phone call (Chapter 1, Table 1.1) | 2.4.4, 11 |
| Authorization (decision) vs enforcement | A decision exists but some paths bypass it | The gateway checks permissions, but the service is reachable directly | 2.4.6, 27 |
| Federation vs SSO | Single sign-on is assumed to imply cross-domain trust governance | SSO inside one domain is extended to partners without trust agreements | 17 |
| Access token vs ID token | A token meant for the client is used as API authorization | An API accepts ID tokens issued for another client | 12A, 16 |
| Access token vs refresh token | Long-lived credentials are sent where short-lived ones belong | Refresh tokens are sent to resource servers and logged | 13 |
| JSON Web Token (JWT) vs opaque token | Format is mistaken for security level | "JWTs are secure because they are signed" | 12A |
| Authentication assurance vs authorization confidence | A strong login is assumed to make every decision reliable | AAL3 login, but authorization relies on stale group membership | 2.4.11.4, 23 |
| User identity vs application identity | The client application is mistaken for the user | A compromised OAuth client is treated as if each user had acted | 13, 29 |
| Workload identity vs device identity | Software and hardware principals share credentials | A device certificate is reused as a service identity | 3, 31A |
| Identity management vs access management | Lifecycle data and run-time decisions are owned by the same unchecked process | Provisioning grants access that no run-time policy can override | 41, 27 |
| Authentication protocol vs authorization framework | OAuth 2.0 is used for login without OpenID Connect | "Log in with" implementations that accept any access token | 13, 16 |
| Cryptographic authentication vs cryptographic authorization | Possession of a key is taken as permission | Any workload with a valid certificate from the internal certificate authority (CA) can call any service | 2.6.9, 30 |
| Accounting vs accountability | Usage is recorded without attribution | Logs show "service account svc-batch approved payment" with no human or agent behind it | 2.6.8, 55 |

## 2.2 Foundations

### 2.2.1 Where this sits

<!-- html-figure: ch02-where -->
<!-- static-only -->
![Figure 2.0 — Where the access chain and the identity lifecycle sit in the human identity lifecycle (CD-2)](../../diagrams/canonical/CD-2.svg)

Highlighted in the interactive edition: 1 Creation; 2 Proofing; 3 Enrollment; 4 Credential issuance; 5 Authentication; 6 Authorization; 7 Delegation; 8 Access evaluation; 9 Monitoring; 10 Rotation; 11 Revocation; 12 Suspension; 13 Termination; 14 Audit; Employee; Workforce IdP (C-01); Policy decision (C-15); Apps and SaaS; Logging (C-38).
<!-- /static-only -->

*Figure 2.0 — Where the access chain and the identity lifecycle sit in the human identity lifecycle (CD-2).*

Figure 2.0 shows the fourteen lifecycle steps that this chapter defines (Section 2.5.1) above the systems that perform them for an employee. The chapter's access chain occupies the middle of the row: authentication (step 5) is performed by the workforce IdP C-01 with MFA and passkey services C-08 (Part II); authorization and access evaluation (steps 6 and 8) are decided by the policy decision service C-15 and enforced by applications and gateways — the API gateway C-18 and access proxy C-19 at TB-0 — on the basis of the tokens C-01 issues across TB-3 (Part IV, Chapters 27, 45); accountability (step 14) is the audit record that every one of them sends to the logging pipeline C-38 and on to SIEM/ITDR C-29 (Chapters 53, 55). Upstream, creation and proofing (steps 1–2) begin in the HR system C-12 and the IGA platform C-11 (Chapters 11, 19, 41); downstream, revocation and termination (steps 11–13) arrive as SCIM deprovisioning and Shared Signals events (Chapters 19, 40A). The same steps apply to customers (C-03), workloads (C-22) and agents (C-35) with different mechanisms — Figure 2.4 lists them, and Chapter 3 classifies the principals.

### 2.2.2 Before you read

- **Chapter 1** — identity as a control plane and the identity lifecycle.
- No cryptography is needed yet; Section 2.4.9 touches signatures and points to Chapter 4A.

### 2.2.3 Key terms

Normative sources sometimes define the same word differently. Table 2.2 gives the book's working definitions and their sources; where a source is quoted it is quoted briefly, and section numbers are given so the reader can consult the full text.

*Table 2.2 — Core terms and their normative sources*

| Term | Book definition | Source and notes |
|---|---|---|
| Entity | Something that exists and can be distinguished: a person, organization, device, workload, agent | After ISO/IEC 24760-1 (book's wording) |
| Identity | A set of attributes related to an entity. An entity can have many identities, each meaningful within a context. | After ISO/IEC 24760-1 (attribute-based and context-dependent; paraphrased); RFC 4949 similarly calls identity "the collective aspect of a set of attribute values" |
| Digital identity | An attribute or set of attributes that uniquely describes a subject within a given context; in an online service it is held in a subscriber account | NIST SP 800-63-4 glossary (first clause); the subscriber-account clause is the book's gloss |
| Identifier | A data value that represents one identity within a scope | RFC 4949 "identifier" |
| Identification | Presenting an identifier so that a system can recognize an entity — a claim, not a proof | RFC 4949 "identification" |
| Authentication | Verifying a claim that an entity has an attribute value — usually, that the claimant controls authenticators bound to an identity | RFC 4949 "authentication"; NIST SP 800-63B-4: determining the validity of authenticators used to claim a digital identity |
| Identity proofing | Establishing that a subject is who they claim to be, by collecting, validating and verifying evidence, before enrollment | NIST SP 800-63A-4; RFC 4949 "identity proofing" |
| Authenticator | Something the claimant possesses and controls, used to authenticate (formerly called a *token* in NIST usage) | NIST SP 800-63B-4 |
| Applicant / subscriber / claimant | Roles of a subject: being proofed (applicant), enrolled (subscriber), attempting authentication (claimant) | NIST SP 800-63-4 |
| Credential service provider (CSP) | Establishes subscriber accounts and binds authenticators to them | NIST SP 800-63-4 |
| Verifier | The function that verifies authenticators; a role of the CSP or identity provider (IdP) | NIST SP 800-63B-4 |
| Relying party (RP) | Relies on an authentication result or assertion to provide a service | NIST SP 800-63-4 |
| Assertion | A statement from an IdP to an RP that contains information about an authentication event and about the subscriber account | After NIST SP 800-63C-4 (paraphrased) |
| Authorization | (1) A *grant* of permission to an entity, or the process of granting it; (2) the *decision* whether a particular request is permitted. This book says "authorization decision" or "grant" when the sense matters. | Sense 1: RFC 4949 (an approval granted, and the process of granting it); OAuth 2.0 uses this sense for a resource owner's grant to a client. Sense 2: access-control usage, as in the PDP of XACML and NIST SP 800-207 |
| Access control | Protection of resources against unauthorized access: decision plus enforcement | RFC 4949 "access control" |
| Enforcement | Applying an authorization decision to a request, in the path of every access | Reference monitor concept [Anderson1972Planning]; policy enforcement point (PEP) in XACML (eXtensible Access Control Markup Language) and NIST SP 800-207 |
| Accounting | Recording usage of resources | AAA usage; RADIUS Accounting (RFC 2866) |
| Accountability | The property that an entity's actions can be traced uniquely to that entity | RFC 4949 "accountability" |
| Non-repudiation | A service providing evidence that can later resolve a dispute about who was involved; it does not prevent denial | RFC 4949 "non-repudiation service" |
| Assurance level | A category of the robustness of identity proofing (IAL), authentication (AAL) or federation (FAL) | NIST SP 800-63-4 |

Two differences between the sources matter in practice. First, NIST's model is centred on a *person* who becomes a *subscriber* of a CSP; ISO and RFC 4949 are entity-neutral, which suits workloads, devices and agents better. This book uses NIST's model for human assurance and the entity-neutral definitions everywhere else. Second, *authorization* means two different things. In access-control literature it is a decision about a request; in OAuth it is the act of a resource owner granting a client permission. When OAuth says "authorization server", the server issues grants and tokens; the decision about a particular API request is still made — and must still be enforced — by the resource server (Chapter 21 makes the distinction formal).

## 2.3 Mental models

### 2.3.1 Five functions, never one

Identification, authentication, authorization, enforcement and accountability are different questions answered by different components at different times. Merging them in code or in thinking is the root of most access-control bugs.

**Rule:** for any access decision, be able to name which component performed each of the five functions — and which evidence it used.

### 2.3.2 Assurance is three numbers, not one

How sure we are of who someone is (IAL), of who is at the keyboard now (AAL), and of the assertion that carried it (FAL) are independent.

**Rule:** state all three for every application, and never let a strong login hide weak proofing.

### 2.3.3 Every action has a subject and an actor

When software acts for a person, both must stay visible — or the system becomes a confused deputy.

**Rule:** tokens and logs carry the actor as well as the subject.

The access chain below is the chapter's central model; Figure 2.1 lets you break each link and see what fails.

### 2.3.4 Architecture: the access chain

#### 2.3.4.1 Five functions, five failure modes

The functions defined above compose into an **access chain**. Every request to a protected resource passes through all five, in order: identification, authentication, authorization, enforcement and accountability. Interactive Figure 2.1 follows one request — Asha, a payments approver, approving a 25,000 payment that her colleague Tomás initiated — and lets the reader remove each link in turn to see the resulting failure.

<!-- html-figure: ch02-access-chain -->
<!-- static-only -->
*Figure 2.1 — The access chain for one payment approval, and the failure that results from removing each link. Interactive in the HTML edition.*

| Link | Question | In the scenario | Failure if removed |
|---|---|---|---|
| 1 Identification | Who is claiming to act? | `asha@enterprise-one.example` resolves to subject u-1001 | No subject: the endpoint is effectively public |
| 2 Authentication | Is the claimant really that principal? | Password plus hardware key (two distinct factors); AAL3; time recorded | Spoofing: anyone who claims to be Asha becomes Asha |
| 3 Authorization | May this principal do this, here, now? | Approver role; payment record shows another initiator; AAL3 for the stored amount of 25,000 | Elevation: any authenticated employee approves, including the initiator |
| 4 Enforcement | Is the decision applied? | Identity-aware proxy (C-19) and payments service; complete mediation; fail closed | Bypass: direct calls to the service ignore the decision |
| 5 Accountability | Can we prove who did what? | Audit record with subject, decision and policy version, in a hash chain whose head is anchored externally | Repudiation and unmet audit obligations |
<!-- /static-only -->

#### 2.3.4.2 Where the functions live

In a simple application all five functions run in one process. In an enterprise they are distributed across components that are owned by different teams and fail independently. Figure 2.2 shows the NIST SP 800-63-4 roles that carry out identification and authentication, and how a relying party receives the result in a federated model.

```mermaid
flowchart LR
    subgraph CSPZ["Credential service provider"]
        PROOF["Identity proofing<br/>applicant becomes subscriber"]
        ACCT["Subscriber account<br/>attributes and bound authenticators"]
        VER["Verifier<br/>checks authenticators"]
    end
    IDP["Identity provider<br/>issues assertions"]
    RP["Relying party<br/>creates session, authorizes, enforces"]
    APPL["Applicant"] -- "evidence" --> PROOF
    PROOF -- "enroll and bind authenticators" --> ACCT
    CLM["Claimant"] -- "authenticators" --> VER
    VER -- "validate binding" --> ACCT
    VER -- "authentication event" --> IDP
    IDP -- "assertion: subject, attributes, authentication context" --> RP
```
<!-- html-figure: ch02-mmd-1 -->

*Figure 2.2 — Roles in the NIST SP 800-63-4 federated model. The same subject is an applicant during proofing, a subscriber once enrolled, and a claimant when authenticating. The relying party performs authorization and enforcement on the assertion it receives.*

At Enterprise One the mapping is:

| Function | Workforce (AF-01) | Customers (AF-04, AF-05) | Workloads (AF-09–AF-12) |
|---|---|---|---|
| Identification | Directory and workforce IdP (C-01, C-02) | Customer identity store (C-04) | SPIFFE ID in the SVID (SPIFFE Verifiable Identity Document); service catalogue |
| Authentication | Workforce IdP with passkeys and hardware keys (C-01, C-08) | Customer identity and access management (CIAM) with passkeys, one-time password (OTP) and risk engine (C-03, C-05) | SPIRE (SPIFFE Runtime Environment) attestation; mutual Transport Layer Security (TLS) (C-22, C-21) |
| Authorization (decision) | Identity governance and administration (IGA)-governed roles (C-11), application policy, PDP (C-15) | PDP and relationship store (C-15, C-16) | Mesh policy and PDP (C-21, C-15) |
| Enforcement | Identity-aware proxy, applications (C-19) | API gateway and services (C-18) | Service mesh data plane (C-21) |
| Accountability | Telemetry pipeline; security information and event management (SIEM) and identity threat detection and response (ITDR) (C-38, C-29) | Same, plus transaction evidence for disputes | Same, keyed by SPIFFE ID |

*Table 2.3 — Where the functions live.*

Distribution brings three architectural obligations. **Trust between components must itself be authenticated**: the PEP must verify that a decision or assertion came from the PDP or IdP it trusts. **Context must travel with the request**: the authentication context established at the IdP must reach the PDP that needs it, usually inside a token (`acr`, `amr`, `auth_time`). **Time and identifiers must be consistent**: clocks synchronized for token validation and audit ordering; stable subject identifiers across every component.

**Rule:** a request is authorized only if every link of the chain holds — so test each link's failure on its own, and make sure every path to the resource passes through an enforcement point.

## 2.4 Mechanics

### 2.4.1 Entities, identities, identifiers and attributes

An **entity** may have many **identities**, and each identity may be known by many **identifiers**. An Enterprise One employee, Asha, is one entity. She has a workforce identity (attributes: employee number, department, roles, manager), a customer identity if she also banks with Enterprise One (attributes: customer number, accounts, products), and perhaps a partner identity at a supplier's portal. Her workforce identity alone has several identifiers: an email address, a directory account name, an immutable internal subject identifier, and a different *pairwise* identifier for each external software-as-a-service (SaaS) application.

Three engineering rules follow.

1. **Separate the stable identifier from the human-readable one.** Email addresses and usernames change and are reassigned. Authorization data, audit records and foreign keys must reference an identifier that is never reassigned (in OpenID Connect, the combination of issuer and `sub`; in the Security Assertion Markup Language (SAML), a persistent `NameID`; for workloads, a SPIFFE (Secure Production Identity Framework for Everyone) ID). Rebinding a reassigned email address to old permissions is a recurring privilege-escalation bug.
2. **Scope identifiers to their audience.** An identifier that is the same at every relying party lets those parties correlate the subject's activity. Pairwise identifiers (a different `sub` per relying party in OpenID Connect) prevent this, and NIST SP 800-63C-4 requires that identifiers in assertions at FAL2 and above contain no plaintext personal information [NIST-SP-800-63C-4]. Chapter 51 treats correlation as a privacy threat.
3. **Treat attributes as claims with provenance.** An attribute — role, department, clearance, account balance — is only as reliable as the source that asserted it and the path it travelled. Attribute quality is a first-class concern of authorization (Chapter 23).

### 2.4.2 Identification

Identification is the *presentation of a claim*: "I am u-1001", "this request is from the payments-ledger service", "this certificate's subject is device 7781". Identification by itself proves nothing. Its job is to tell the verifier *which* identity's credentials to check, and to tell the policy *which* subject to evaluate.

Identification is also where the first engineering error usually occurs: accepting the identifier from a place the caller controls. An HTTP header, a query parameter, a field in a request body or an unsigned cookie is identification only. A service that reads `X-Authenticated-User` from a header must be certain that only an authenticated, trusted intermediary could have set it — and in a network the service does not fully control, it cannot be. Chapter 30 replaces such headers with cryptographically verifiable tokens.

### 2.4.3 Authentication

**Authentication verifies a claim.** For a person, the claim is usually "I control the authenticators bound to this account"; NIST defines authentication as determining the validity of one or more authenticators used to claim a digital identity [NIST-SP-800-63B-4]. For a workload or device, the claim is "I hold the private key bound to this identity" or "my runtime environment has these measurable properties" (attestation, Chapters 31A and 32).

Four properties of authentication are easily forgotten.

- **Authentication is an event with a time and a strength.** The output is not merely "authenticated": it is *who* (subject), *how* (methods, such as the `amr` values registered by RFC 8176), *how strongly* (assurance level, or OpenID Connect's `acr`) and *when* (`auth_time`). Policies that need recent or strong authentication — approving a payment, changing a payee, elevating to an administrator role — must read those properties, not just the subject (Chapter 7 on step-up; RFC 9470).
- **Authentication binds to a session or token, and the binding outlives the event.** After authentication, possession of a session cookie or token is what the system actually checks on each request. Several incidents in Chapter 1 exploit this gap; Chapters 10 and 14 close it.
- **Authentication strength depends on the weakest path to the account.** Recovery, enrollment of a new authenticator and help-desk resets are authentication paths too. An account protected by a hardware key at login but recoverable by answering a phone call has the assurance of the phone call (Chapter 11).
- **Proof of possession is not proof of permission.** A workload that presents a valid certificate from the internal CA has authenticated as the certificate's subject. Whether that subject may call this API is an authorization question, answered by policy (Section 2.4.9).

Authentication factors are classically grouped as something you know (memorized secrets), something you have (possession of a device or key) and something you are (biometric characteristics). NIST SP 800-63B-4 refines this into authenticator *types* and adds properties that matter more than factor count — chiefly whether the authenticator is *phishing-resistant* (its output is bound to the verifier's identity, so it cannot be relayed through a look-alike site) and whether its private key is *exportable*. Chapters 5 to 9 treat these in depth.

### 2.4.4 Identity proofing is not authentication

Identity proofing answers a different question: *is this applicant the real-world person they claim to be?* It happens before an account is trusted, by collecting evidence (a passport, a bank record), validating that the evidence is genuine, and verifying that the applicant is the person the evidence describes (for example, by comparing a live selfie to a document photograph) [NIST-SP-800-63A-4]. Authentication then answers, on every later visit, *is this claimant the same subscriber who was proofed and enrolled?*

The two are frequently confused in both directions. A strong authenticator does not tell you who enrolled it: a fraudster who opens an account with stolen identity data can register a perfectly phishing-resistant passkey. Conversely, strong proofing at enrollment is worth nothing if recovery lets anyone re-enroll new authenticators with weak evidence — the pattern behind the help-desk attacks in Chapter 1. Enterprise One's rule, developed in Chapter 11, is that **re-enrollment and recovery must meet the same assurance as the original proofing and enrollment.**

### 2.4.5 Authorization

**Authorization is a decision about a request.** Its inputs are the *subject* (who, with attributes and authentication context), the *action* (what operation), the *resource* (on what, with attributes such as owner or classification) and the *context* (when, where, from what device, at what risk). Its output is permit or deny, sometimes with *obligations* — conditions the enforcement point must carry out, such as "log with high priority" or "require step-up" — and *advice*. The policy that maps inputs to outputs may be expressed as roles (role-based access control, RBAC), attributes (attribute-based, ABAC), relationships (relationship-based, ReBAC) or code; Part IV develops each.

Three properties distinguish sound authorization designs.

- **Default deny.** If no policy permits an action, it is denied (Saltzer and Schroeder's *fail-safe defaults*). Listing 2.1's policy denies any action it does not recognize.
- **Context is an input, not an afterthought.** Authentication strength and recency, device posture and risk are attributes of the request. Enterprise One's payment policy (AZ-13) permits approval of a payment of 25,000 EUR or more only at AAL3, regardless of role (Figure 2.3); the threshold is an illustrative design value.
- **Decisions are versioned and explainable.** An audit record that says "permit" without saying *which policy version* permitted it cannot support an investigation. Listing 2.1 records the policy version with every decision.

### 2.4.6 Enforcement and the reference monitor

A decision protects nothing until it is enforced. Enforcement is performed by a component in the path of every access to the resource, which modern architectures call a **policy enforcement point (PEP)**. Anderson's reference monitor both validated and mediated access, so today it corresponds to the PEP *together with* the decision point and policy store it trusts: a tamperable policy store breaks the reference monitor as surely as a tamperable PEP. Anderson's three requirements translate directly into engineering rules:

| Reference monitor requirement | Engineering rule | Failure when violated |
|---|---|---|
| Always invoked (complete mediation) | No path to the resource bypasses the PEP: no direct network route to the service, no admin endpoint without checks, no batch job reading the database around the API | Attackers use the unguarded path |
| Tamper-proof | The PEP, the PDP, the policy store and their configuration cannot be altered by the subjects they control | A compromised workload disables its own sidecar, or a developer edits production policy without review |
| Verifiable | The PEP is small and its behaviour is testable, including failure behaviour | Unknown fail-open behaviour on timeout |

*Table 2.4 — Enforcement and the reference monitor.*

The separation of the **policy decision point (PDP)** from the PEP — decide in one place, enforce in many — is a central architectural pattern of Part IV and of NIST's Zero Trust architecture (Chapters 27 and 38). It brings a new question every design must answer: when the PEP cannot obtain a decision (the PDP is unreachable or times out), does it **fail open** (allow) or **fail closed** (deny)? Enterprise One's principle AP-07 requires the answer to be explicit, with privileged and payment paths failing closed.

### 2.4.7 Access-control models in one paragraph

Lampson's access matrix can be stored by column, as **access control lists** attached to each resource; by row, as **capabilities** held by each subject; or computed from **roles** (RBAC: subjects get roles, roles get permissions), from **attributes** (ABAC: rules over subject, resource, action and environment attributes), or from **relationships** (ReBAC: "can view if viewer of the parent folder", the model of Google's Zanzibar). **Discretionary** access control lets resource owners grant access; **mandatory** access control enforces a system-wide policy owners cannot override. These models are complementary and are combined in practice; Chapters 21 to 28 develop each and the engines that evaluate them.

### 2.4.8 Accounting, auditing and accountability

Three related words name three different things.

- **Accounting** records *usage* — sessions, bytes, API calls — originally for billing and capacity (the third A of AAA).
- **Auditing** records *security-relevant events* — authentications, authorization decisions, administrative changes — and reviews them.
- **Accountability** is the *property* that every action can be traced to the entity responsible for it [RFC4949]. Logs are necessary but not sufficient for accountability. It also requires that the subject was authenticated well enough to be attributable, that delegation is recorded (who acted for whom), that records cannot be silently altered, and that the records are retained and reviewable.

An Enterprise One audit record for an authorization decision must therefore carry, at minimum: the **subject** (stable identifier), the **actor** if different (Section 2.5.2), the **client** application, the **authentication context** (assurance level, methods, time), the **action** and **resource**, the **decision** and **reason**, the **policy version**, the **time** from a synchronized clock, and a **correlation identifier** linking the record to the request across services. Chapter 55 defines the full event schema. Records are written to an append-only store with integrity protection. Listing 2.1 illustrates the idea with a hash chain in which every record commits to its predecessor. A chain alone detects only naive edits: anyone who can rewrite the store can recompute every later hash or delete the newest records. Tampering becomes detectable only when the latest head of the chain is *anchored outside the control of those being audited* — written to write-once storage in a separate account, signed by a separate service, or published to a transparency log (Chapter 55).

In a regulated organization these properties are not optional. The Payment Card Industry Data Security Standard (PCI DSS) v4.0.1, for example, requires that users be identified and authenticated individually (Requirement 8) and that all access to system components and cardholder data be logged and monitored (Requirement 10); the logical-access criteria used in SOC 2 (System and Organization Controls 2) reports impose similar expectations. Chapter 61 maps controls to these frameworks.

Audit records are themselves personal data. They identify people and what they did, so retention must balance evidential and regulatory need against data minimization, and access to the logs is itself privileged and audited (Chapters 51 and 55).

### 2.4.9 What a signature proves: non-repudiation and cryptographic authorization

A valid digital signature shows that the message was signed with a private key corresponding to the verifying public key, and that the message has not been altered since. Two cryptographic caveats belong to Chapter 4A: some schemes do not guarantee that only one key pair can produce a given valid signature, and some signatures (ECDSA, for example) can be altered into another valid signature over the same message, so signature bytes should not be used as unique identifiers. More importantly for identity, a valid signature does **not** by itself prove:

- *who* held the private key at the time (the key may have been stolen, as the Storm-0558 signing key was — Chapter 1);
- that the key was *authorized* to sign this kind of statement (Storm-0558's forged tokens were accepted because a consumer key was trusted for enterprise tokens);
- *when* the signature was made (without a trusted time-stamp);
- that the signer *intended* the statement (without a controlled signing ceremony).

RFC 4949 is explicit that a non-repudiation service does not prevent an entity from repudiating; it provides evidence that can be stored and later presented to a third party to resolve disputes [RFC4949]. Strong evidence requires, in addition to the signature, a binding of the key to an identity (a certificate from a trusted authority), key custody in which the key cannot be copied (hardware-protected, non-exportable keys) and loss of the device is reported promptly, trusted time (for example an RFC 3161 time-stamp), and a process that captures intent. The legal effect of such evidence is a matter of law: under the EU eIDAS (electronic identification, authentication and trust services) framework, for example, a *qualified* electronic signature — an advanced electronic signature created by a qualified signature-creation device and based on a qualified certificate — has the equivalent legal effect of a handwritten signature, while other electronic signatures cannot be denied legal effect solely because they are electronic [EU-910-2014]. Chapter 4A covers the cryptography; Chapter 56 covers what to do when a signing key is compromised.

The same reasoning applies to workloads. A workload authenticates by proving possession of a key; possession tells the receiver *who* is calling. It does not tell the receiver *what* the caller may do. Treating "has a certificate from our CA" as "may call this API" is the workload equivalent of "authenticated means authorized" (Chapter 30).

### 2.4.10 Trust establishment

Every authentication ultimately rests on a **trust anchor** — a key, certificate or registration the verifier accepts without further proof: the root certificates in a trust store, the IdP signing keys an RP has configured, the SPIFFE trust bundle of a trust domain, the passkey public key stored at registration. Trust is established once, by an out-of-band decision (a contract, a configuration change, an enrollment ceremony), and then relied on at machine speed. Two consequences recur throughout the book: whoever can change the trust anchors can redirect all trust (federation metadata, CA roots and trust bundles are high-value configuration, Chapters 17, 20, 31), and trust relationships accumulate and are rarely retired unless someone owns their lifecycle (Chapter 62).

### 2.4.11 Identity assurance

#### 2.4.11.1 Three dimensions of assurance

NIST SP 800-63-4 separates assurance into three independent dimensions [NIST-SP-800-63-4]:

- **Identity assurance level (IAL)** — the robustness of the identity proofing process. IAL1 supports the real-world existence of the claimed identity; IAL2 adds more evidence and a more rigorous validation and verification process; IAL3 adds an on-site, attended proofing session with a trained CSP representative and the collection of at least one biometric.
- **Authentication assurance level (AAL)** — the robustness of the authentication process and of the binding between authenticator and subscriber. AAL1 gives basic confidence that the claimant controls an authenticator bound to the account; AAL2 gives high confidence and requires two distinct factors, with verifiers required to *offer* at least one phishing-resistant option; AAL3 gives very high confidence and requires two distinct authentication factors, one of which is a phishing-resistant cryptographic authenticator with a non-exportable private key — either a multi-factor cryptographic authenticator, or a single-factor cryptographic authenticator used together with a password or biometric. Syncable authenticators — including synced passkeys, whose private keys are exportable by design — may be used at AAL2 provided the sync fabric meets the requirements of SP 800-63B-4 Appendix B (encrypted key storage, MFA-protected access to the sync account, documented policies), but **shall not** be used at AAL3 [NIST-SP-800-63B-4 §2.3.2].
- **Federation assurance level (FAL)** — the robustness of the federation process. At FAL1 the IdP signs assertions and the RP validates audience and replay; FAL2 adds required protection against assertion injection, a single-RP audience, a pre-established trust agreement and identifiers free of plaintext personal information; FAL3 additionally requires the RP to verify that the subscriber controls an authenticator beyond the assertion itself — a holder-of-key assertion or a bound authenticator — which protects against a compromised IdP [NIST-SP-800-63C-4].

The dimensions are independent. A customer who was proofed to IAL2 at account opening may browse at AAL1 and approve payments at AAL2. An anonymous user who never proofed (no IAL) may still authenticate at AAL3 with a hardware key — strong authentication of a pseudonymous account.

#### 2.4.11.2 Reauthentication

Assurance decays with time. NIST SP 800-63B-4 sets the maximum session lifetime before reauthentication is required at each AAL:

*Table 2.5 — Reauthentication limits by AAL (NIST SP 800-63B-4)*

| AAL | Overall timeout | Inactivity timeout |
|---|---|---|
| AAL1 | Should be no more than 30 days | May be applied; not required |
| AAL2 | Should be no more than 24 hours | Should be no more than 1 hour |
| AAL3 | **Shall** be no more than 12 hours | Should be no more than 15 minutes |

Two normative details matter. At AAL1 and AAL2, establishing a definite overall timeout is a requirement; only the values in the table are recommendations. And at AAL3, reauthentication must meet the full AAL3 requirements, whereas at AAL2 a single factor plus the session secret may be accepted after an inactivity timeout [NIST-SP-800-63B-4]. These are upper bounds for the *authentication session*. Access tokens derived from that session may, and usually should, be much shorter-lived (Chapter 14), and continuous access evaluation can end a session earlier when risk changes (Chapter 40).

#### 2.4.11.3 Choosing levels: Digital Identity Risk Management

SP 800-63-4 selects levels through a five-step **Digital Identity Risk Management (DIRM)** process, an expansion of the risk assessment in Revision 3 [NIST-SP-800-63-4]:

1. **Define the online service** — its functions, user groups, transactions and data.
2. **Conduct an initial impact assessment** — the impact on the organization and on users if each identity function fails for each user group.
3. **Select initial assurance levels** — baseline IAL, AAL and FAL per user group.
4. **Tailor and document** — adjust for privacy, customer experience and resistance to specific threats, and record the result in a *Digital Identity Acceptance Statement*.
5. **Continuously evaluate and improve** — measure outcomes (fraud rates, help-desk volume, failed proofing, authentication success) and refine.

Interactive Figure 2.3 shows the results of applying DIRM to six Enterprise One transactions. The selections are design decisions of this book's case study, refined in later chapters; the reauthentication limits are those of Table 2.5.

<!-- html-figure: ch02-assurance -->
<!-- static-only -->
*Figure 2.3 — Assurance targets for six Enterprise One transactions. Interactive in the HTML edition.*

| Transaction | IAL | AAL | FAL | Authenticator | Rationale |
|---|---|---|---|---|---|
| Customer views balance | 2 | 1 | 2 | Synced passkey or password + OTP; risk-based step-up | Read-only access to own data |
| Customer adds a payee or pays | 2 | 2 | 2 | Synced passkey (sync provider meeting SP 800-63B-4 Appendix B); approval bound to amount and payee | Money movement; regulatory strong customer authentication (Chapter 20) |
| Employee opens the HR portal | 2 | 2 | 2 | Device-bound passkey | Colleagues' personal data |
| Operator approves a 25,000 payment | 2 | 3 | 2 | Password plus hardware security key | High-value, irreversible; separation of duties |
| Cloud administrator elevates in production | 2 | 3 | 2 | Hardware security key with a second factor, plus just-in-time (JIT) elevation | Control-plane access |
| Partner user opens the partner portal | 2 (by partner) | 2 (contractual) | 2 | Partner's own MFA, with its context carried in the assertion | Enterprise One relies on contract and asserted context |
<!-- /static-only -->

#### 2.4.11.4 Authentication assurance is not authorization confidence

A strong authentication tells the PDP who is asking with high confidence. It says nothing about whether the *other* inputs to the decision are correct: whether the role assignment is current, whether the resource's owner attribute is accurate, whether the device posture signal is fresh. An AAL3 login combined with a role that should have been removed when the employee changed teams yields a confidently wrong decision. Authorization confidence depends on attribute quality, freshness and provenance (Chapter 23), on governance processes that remove stale entitlements (Chapter 42), and on signals that update decisions when facts change (Chapters 40 and 40A).

## 2.5 End-to-end flows

### 2.5.1 The identity lifecycle

Every identity, of every type, passes through the same fourteen steps. Defining them once lets every later chapter be precise about which step it addresses.

| # | Step | Definition |
|---|---|---|
| 1 | Creation | A record for the identity is created in an authoritative system, with an accountable owner |
| 2 | Proofing or registration | Evidence that the entity is what it claims to be is collected and verified (identity proofing for people; registration review and attestation policy for non-human principals) |
| 3 | Enrollment | The identity is admitted as a subscriber and authenticators or attestation selectors are bound to it |
| 4 | Credential issuance | Credentials are issued: passkeys registered, certificates or SVIDs issued, client keys registered |
| 5 | Authentication | The principal proves control of its credentials when it acts |
| 6 | Authorization | Permissions are granted and decisions are made against them |
| 7 | Delegation | The principal lets another act on its behalf, within bounds |
| 8 | Access evaluation | Each request is evaluated and enforced in context |
| 9 | Monitoring | Behaviour and credential use are observed for misuse |
| 10 | Rotation | Credentials are replaced on schedule or on event |
| 11 | Revocation | Specific credentials, sessions, tokens or delegations are invalidated |
| 12 | Suspension | The identity is temporarily prevented from acting, without deletion |
| 13 | Termination | The identity is permanently disabled and its access removed |
| 14 | Audit and accountability | Actions and lifecycle changes are recorded, retained and reviewed |

*Table 2.6 — The identity lifecycle.*

The steps are the same for every principal; the mechanisms differ. Interactive Figure 2.4 shows the mechanism Enterprise One uses at each step for an employee, a customer, a microservice and an AI agent, with the chapter that specifies it.

<!-- html-figure: ch02-lifecycle -->
<!-- static-only -->
*Figure 2.4 — Lifecycle mechanisms by principal type at Enterprise One (abridged). Interactive in the HTML edition.*

| Step | Employee | Customer | Microservice | AI agent |
|---|---|---|---|---|
| 1 Creation | HR hire record | Self-registration | Service catalogue entry with owner | Agent registry entry with owner |
| 2 Proofing/registration | Documents at hiring (IAL2) | Regulated onboarding (IAL2) | Manifest review; attestation selectors | Purpose, tools and data review |
| 3 Enrollment | Device-bound passkey | Synced passkey; fallback | SPIRE registration entry | Workload identity registration |
| 4 Issuance | Passkey; device certificate | Passkey; refresh token sender-constrained with Demonstrating Proof of Possession (DPoP) | Short-lived SVIDs | SVID; no standing user tokens |
| 5 Authentication | Passkey, AAL2/3 | Passkey or password + OTP | Mutual TLS | As a workload |
| 6 Authorization | IGA-governed roles | Ownership; entitlements | Mesh policy by SPIFFE ID | Per-tool capability policy |
| 7 Delegation | Consent; bounded agent delegation | Third-party consent; sharing | Token exchange | Subject = user, actor = agent |
| 8 Access evaluation | Gateways; conditional access | Per-request; transaction-bound | Mesh PEP | Gateway per tool call |
| 9 Monitoring | Sign-in risk; ITDR | Fraud and account-takeover detection | Issuance telemetry; call graphs | Action logs; injection indicators |
| 10 Rotation | Passkey replaced with device | Refresh-token rotation | Automatic, hours | SVID rotation; minute-long delegation |
| 11 Revocation | Revoke passkey and sessions (Continuous Access Evaluation Profile event) | Revoke sessions and tokens | Remove entry; rotate bundle | Revoke delegation; kill switch |
| 12 Suspension | Leave of absence | Fraud hold | Scale to zero / deny | Pause |
| 13 Termination | Leaver: disable, revoke, SCIM (System for Cross-domain Identity Management) deprovision | Account closure | Decommission with owner sign-off | Retire |
| 14 Audit | Logs; quarterly certification | Consent and transaction evidence | Logs with SPIFFE IDs | User–agent–tool–decision trail |
<!-- /static-only -->

The mechanisms in the figure are Enterprise One design choices recorded in the reference architecture and specified in the chapters cited. The figure makes two architectural points. First, non-human principals need *every* step, including creation with an accountable owner and termination: the non-human incidents in Chapter 1 trace to credential issuance, delegation, revocation and termination (steps 4, 7, 11 and 13), and the OWASP Non-Human Identities Top 10 lists missing ownership and lifecycle management among its risks [OWASP-NHI-2025]. Second, the strongest lifecycle designs replace manual steps with platform mechanisms: attestation instead of registration paperwork, automatic rotation instead of scheduled tickets, event-driven revocation instead of nightly batch jobs.

### 2.5.2 Delegation and the actor problem

#### 2.5.2.1 Subject and actor

Delegation occurs whenever one principal acts on behalf of another: an application calling an API for a user, a service calling another service in the course of a user's request, a support engineer acting on a customer's account, an AI agent filing an expense for an employee. Each such action has two principals:

- the **subject** — on whose behalf, and whose permissions bound the action;
- the **actor** — who is actually performing it.

A sound design keeps both visible to the decision and to the audit record. The actor must be established by an authenticated source — the token issuer or the transport — never asserted by the caller, or an actor can simply omit itself. OAuth 2.0 Token Exchange (RFC 8693) represents this explicitly with an `act` (actor) claim that the issuer places in the issued token, and a `may_act` claim stating who may act for a subject; Chapter 15 specifies the protocol, and Figure 2.5 previews its use for Enterprise One's agents.

```mermaid
sequenceDiagram
    autonumber
    participant Emp as Employee (subject)
    participant Agent as Expense agent (actor)
    participant TX as Token exchange service
    participant API as Expense API
    Emp->>Agent: Delegates a task, presenting a token for the agent
    Agent->>TX: Exchange: subject token (employee) + actor token (agent identity), narrow scope
    TX-->>Agent: Token with sub = employee, act.sub = agent, short lifetime, one audience
    Agent->>API: Request with delegated token
    Note over API: Decide on subject AND actor - the agent may submit, never approve
    API-->>Agent: 201 Created, audit records both principals
```
<!-- html-figure: ch02-mmd-2 -->

*Figure 2.5 — Delegation with both principals visible. The resource server can apply policy to the actor as well as the subject, and the audit record attributes the action to both.*

#### 2.5.2.2 The confused deputy

When the actor holds more authority than the subject and uses it on the subject's behalf without checking the subject's own rights, it becomes a **confused deputy** — a term from Norm Hardy's 1988 description of a compiler that overwrote a billing file because it used its own privileges to write a path the user had supplied [Hardy1988Deputy]. The pattern is endemic in distributed systems: a backend service with broad database access fetches whatever record ID the caller requested; an integration with an organization-wide OAuth grant performs any action any user asks of it; an AI agent with its own wide permissions follows instructions injected into a document it was asked to summarize. The defences are the same throughout the book: decide on the **intersection** of the subject's and the actor's permissions, give actors the narrowest authority for each task (capability-style, short-lived), and record both principals. For AI agents Enterprise One adds a further control: tool calls its policy classes as high-risk require explicit human approval (AZ-09, Chapter 52A).

### 2.5.3 The access chain for one request: a complete walkthrough

A customer opens the Enterprise One mobile app and views the statement of her current account (flows AF-04 and AZ-02). Each step names the function of the access chain it performs and the component that performs it; the protocols are specified in the chapters given.

1. **Identification.** She enters her username. The customer IdP C-03 resolves it to a stable internal subject identifier in the customer identity store C-04 — never the email address, which can change and be reassigned (Section 2.4.2). Identification establishes *which* identity is claimed; it proves nothing.
2. **Authentication.** C-03 asks MFA and passkey services C-08 for a WebAuthn challenge; her synced passkey signs it, and C-03 verifies the signature against her registered public key (Chapter 8). The risk engine C-05 scores the context. C-03 records the authentication event — method, assurance level (AAL2 per Enterprise One's assessment), time — under her subject identifier.
3. **Credential for later requests.** C-03 issues a short-lived, sender-constrained access token to the app (Chapter 14). The token carries the subject identifier, the client, the audience (the accounts API) and the authentication context, so that later decisions can rely on step 2 without repeating it — and so that its age and strength are visible to them.
4. **Coarse enforcement.** The app calls `GET /accounts/ac-7731/statement`. The API gateway C-18 at TB-0 validates the token's signature, issuer, audience, lifetime and scope (AZ-01, Chapter 45). This decides only that the request is a well-formed call from an authenticated customer.
5. **Authorization decision.** The accounts service, acting as the policy enforcement point, asks the policy decision service C-15: may subject `c-40211` perform `read_statement` on resource `ac-7731`? It supplies the resource's owner from the system of record, not from the request. C-15 evaluates policy version 2026.11.3 and returns *permit*, because the subject owns the account (AZ-02, Chapter 27).
6. **Enforcement.** The service returns the statement — and only that account's statement. Enforcement is complete only if every path to the data (export, search, the support console) goes through the same check (Section 2.4.6).
7. **Accountability.** The service writes an audit record with the subject, client, authentication context, action, resource, decision, reason, policy version, synchronized time and a correlation identifier shared by the gateway's and C-15's records (Section 2.4.8). The logging pipeline C-38 delivers all three to SIEM/ITDR C-29, where they can be joined into one account of the request.

**Failure branch — the confused deputy.** The app has a bug, or an attacker edits the request: `GET /accounts/ac-9902/statement`, an account belonging to someone else. Steps 1–4 succeed unchanged: she is identified, authenticated, and holds a valid token for this API — which is exactly why authentication is not authorization. If the service fetched the record with its own broad database credentials and returned it (the confused deputy of Section 2.5.2.2, often called an insecure direct object reference), step 5 would be skipped. With the chain intact, C-15 receives the true owner from the system of record and returns *deny*; the client sees only "access denied" (Listing 2.1 never reveals why), and the audit record carries the reason "subject is not owner". A run of such denials from one subject across many account numbers is a detection signal for C-29 (Chapter 53) — accountability turning a blocked attack into an investigation.

## 2.6 Failure modes

### 2.6.1 Operational failure modes

| Failure | Effect | Mitigation |
|---|---|---|
| IdP unavailable | No new authentications; existing sessions continue until expiry | High availability; graceful degradation for low-risk paths only (60) |
| PDP unavailable | PEP must fail open or closed | Local PDP replicas; explicit fail modes per path (27). Cached permits are a bounded fail-open: on AP-07 payment and privileged paths, cache only denials, or bound permit staleness explicitly so that revocations take effect |
| Attribute source stale | Confidently wrong decisions | Freshness metadata; event-driven updates (23, 40A) |
| Clock drift | Valid tokens rejected or expired tokens accepted; audit misordered | Time synchronization monitoring |
| Audit pipeline backlogged or down | Loss of accountability | Local buffering; for privileged actions, write the permit record before acting and refuse the action if it cannot be written (Listing 2.1; Chapter 55) |
| Trust anchor expired or rotated without coordination | Mass authentication failures | Overlapping key rollover; monitoring of expiry (31, 60) |

*Table 2.7 — Operational failure modes — Identity, Authentication, Authorization and Accountability.*

### 2.6.2 Common mistakes and anti-patterns

- Treating "logged in" as "allowed" (authentication used as authorization).
- Accepting identity claims from headers, parameters or unsigned cookies.
- Using email addresses as primary keys for authorization or audit.
- Proofing strongly at enrollment but allowing weak recovery.
- Making authorization decisions without resource context ("has role X" instead of "has role X *for this account*").
- Enforcing at the gateway only, with services reachable around it.
- Logging actions without the subject, actor, authentication context or policy version.
- Storing audit logs where the administrators being audited can edit them.
- Letting services or agents act with their own broad permissions on behalf of narrower subjects.
- Assuming a valid signature proves who acted.

## 2.7 Trade-offs

### 2.7.1 Comparison with alternative models

*Table 2.8 — AAA versus the access-chain model used in this book*

| Aspect | Classic AAA (RADIUS-era) | Access chain (this book) |
|---|---|---|
| Scope | Network access sessions | Every request to every resource, human or non-human |
| Authorization | Session-level attributes returned at login | Per-request decisions with resource and context |
| Enforcement | Network access server | Policy enforcement points throughout the data plane |
| Record | Accounting of usage | Accountability: attributable, integrity-protected security events |
| Delegation | Not modelled | Subject and actor explicit |
| Assurance | Implicit | Explicit IAL, AAL, FAL |

The NIST and ISO vocabularies are complementary rather than competing: NIST provides the assurance model and normative requirements for human digital identity; ISO/IEC 24760 provides entity-neutral terminology suited to non-human principals. This book uses both, and says which applies.

### 2.7.2 Architecture decision guidance

When designing any access path, answer these questions in order and record the answers (Enterprise One records them in the relevant ADR):

1. **Who are the principals?** Subject, and actor if any. Which identity type (Chapter 3)?
2. **How is each identified, and from what verifiable source?**
3. **What assurance is required?** Run DIRM: impact of failure → IAL, AAL, FAL → tailoring → acceptance statement.
4. **What decides?** Which policy model, which PDP, which inputs, which version.
5. **What enforces, and is mediation complete?** List every path to the resource.
6. **What happens on failure?** Fail open or closed for each dependency.
7. **What is recorded, where, for how long, and who can alter it?**
8. **How does the decision change when facts change?** Revocation, reauthentication and signals.

The recurring design choices behind those answers are summarized in Table 2.9.

*Table 2.9 — Decisions that follow from the access-chain model*

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Where the authorization decision is made | In application code · central PDP service · PDP replica or sidecar with policy bundles (AP-06) | In code: one application with simple rules. Central PDP: policy must be governed and audited across many applications. Replica: latency- or availability-critical paths | In code: policy scattered and hard to audit. Central PDP: a network dependency and a fail-mode decision on every call. Replica: bundle distribution and staleness to manage (2.6.1) |
| How software acting for a person is represented | Impersonation (the actor presents the subject's credential) · delegation (the token names subject and actor) | Delegation whenever the actor is a distinct principal — always for agents (AP-11) | Impersonation hides the actor from the resource and the audit trail (confused deputy, 2.5.2.2). Delegation needs token-exchange support at the authorization server and actor-aware resource servers (Chapter 15) |
| When the audit record is written | After acting, asynchronously · before acting, synchronously | Before acting for privileged and payment actions; asynchronous with local buffering elsewhere (2.6.1) | Synchronous writes add latency and make the audit pipeline a dependency that can block the action. Asynchronous writes can lose records when the pipeline fails |

### 2.7.3 When not to use it

The access-chain model — five separate functions, each with its own component, inputs and record — is a way of *thinking* that always applies. Building each function as separate machinery does not:

- **A central decision service for one application with simple, stable rules.** If authorization is "the owner of an account may read it" in one service, an external PDP adds a network hop, a fail-mode decision and a policy pipeline for no governance gain. Keep the decision in code, behind one function that can later be pointed at a PDP (Table 2.9, Chapter 27). Move it out when several applications must apply the same policy, or an auditor must review policy separately from code.
- **Synchronous, before-acting audit for every request.** Writing the record before acting (Listing 2.1) is right for payments and privileged actions, where an unrecorded action is worse than a refused one. For high-volume reads it couples availability to the audit pipeline and adds latency to every call. Use asynchronous logging with local buffering there, and accept the bounded risk of losing records in a pipeline failure (Section 2.6.1).
- **A "subject and actor" delegation token when no person is behind the action.** A nightly reconciliation job acts on its own authority; inventing a user subject for it ("system@…") produces audit records that attribute work to nobody real and invites the job to borrow user permissions. Authenticate it as the workload it is (Chapters 29, 30) and authorize it on its own entitlements. Delegation (Section 2.5.2) is for actors that genuinely act *for* someone.
- **SP 800-63 assurance levels for non-human principals.** IAL and AAL were defined for people; applying "AAL2" to a microservice says nothing useful. Use attestation and credential-custody criteria for workloads and devices (Chapters 3, 29, 32).
- **Digital signatures as proof of intent.** A signature proves use of a key, not that its owner meant the action (Section 2.4.9). Where non-repudiation matters legally, add transaction binding and a record of what was shown to the signer (Chapters 7, 15) rather than relying on the signature alone.

## 2.8 Production reality

### 2.8.1 Enterprise architecture patterns

Three patterns recur in how enterprises distribute the access chain.

**Centralize authentication, distribute enforcement.** Authentication is concentrated in a small number of identity providers per population (workforce, customer, partner — Enterprise One principle AP-02), because strong authenticators, recovery processes and fraud controls are expensive to build well and dangerous to build many times. Enforcement is pushed as close to each resource as possible, because only the resource holds the context needed for fine-grained decisions (owner, classification, state).

**Separate the decision from the enforcement point, but not too far.** Policy is authored and governed centrally (one policy repository, one review process) and evaluated near the PEP — in a sidecar, a library or a regional PDP replica — so that a remote outage does not stop every service and latency stays low. Chapter 27 compares the options.

**Make accountability a pipeline, not a feature.** Each component emits identity events in a common schema to a central pipeline, rather than each team designing its own audit trail. Chapter 55 specifies the Enterprise One schema; Chapter 53 builds detections on it.

### 2.8.2 Production deployment considerations

The concepts in this chapter become operational requirements:

- **Clock synchronization.** Token validity, reauthentication limits and audit ordering all depend on time. Every component synchronizes to authenticated time sources and alerts on drift.
- **Identifier hygiene.** Subject identifiers are immutable and never reused; changes to human-readable identifiers (email, username) are propagated without changing the stable identifier.
- **Policy and trust configuration as code.** Authorization policies, federation metadata and trust anchors are versioned, reviewed and deployed through pipelines, so that every decision can be tied to a reviewed policy version (Chapter 25).
- **Fail-mode documentation.** Each PEP documents its behaviour when the PDP, IdP metadata, revocation source or log pipeline is unavailable, and that behaviour is tested.

### 2.8.3 Monitoring and observability

Every link emits events. At minimum Enterprise One records: identification failures (unknown identifiers, by source); authentication successes and failures with assurance level, methods and client; recovery and enrollment events; authorization decisions with subject, actor, action, resource, decision, reason and policy version; enforcement errors and fail-open events; policy and trust-anchor changes; and audit-pipeline health. Correlation identifiers propagate across services so a single request can be reconstructed end to end. Chapter 55 specifies the schema; Chapter 53 builds detections such as spikes in authorization denials (probing), recovery events followed by new-device enrollment (account takeover), and permits without a matching authentication event (token misuse).

## 2.9 Security

### 2.9.1 Security threat model

The access chain itself is the asset under analysis. Table 2.10 summarizes the threat model across the whole chain, using the STRIDE categories introduced at Microsoft in 1999 (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) [Kohnfelder1999Threats]; Section 2.6.2 lists the common anti-patterns, and the controls are developed in the chapters indicated.

*Table 2.10 — Threat model for the access chain*

| Category | Content |
|---|---|
| **Assets** | Subscriber accounts and authenticators; sessions and tokens; authorization policies and attribute sources; enforcement configuration; audit records; trust anchors |
| **Threat actors** | External attackers (credential theft, phishing, token theft); malicious or careless insiders (privilege misuse, log tampering); compromised workloads and integrations (lateral movement, confused deputy); compromised suppliers (federation and integration abuse) |
| **Entry points** | Login, recovery and enrollment flows; token and session presentation at APIs; administrative interfaces of IdPs, PDPs and logging systems; headers and parameters that carry identity claims; delegation grants |
| **Trust boundaries** | TB-0/TB-1 (internet to identity endpoints), TB-3 (identity plane to runtime), TB-4 (between services), TB-7 (partners), TB-8 (privileged plane), TB-9 (key custody), TB-10 (agent sandbox to tools and data) — see Appendix A |
| **Attack scenarios** | *Spoofing* of identification (trusted headers, forged assertions); *spoofing* of authentication (phishing, credential stuffing, recovery abuse); *tampering* with policies or attributes; *repudiation* through missing or editable logs; *information disclosure* via over-broad authorization (broken object-level authorization, BOLA); *denial of service* against PDPs causing fail-open; *elevation of privilege* via confused deputies, missing separation of duties, stale entitlements, or prompt injection against agents acting with their own authority |
| **Preventive controls** | Phishing-resistant authentication (5, 8); recovery at enrollment assurance (11); identifiers from verified tokens only (12A, 30); default-deny policy with resource context (21–27); complete mediation and explicit fail modes (27); least privilege and separation of duties (22, 42); narrow, short-lived delegation with actor visibility (15, 52) |
| **Detective controls** | Authentication anomaly and recovery-abuse detection; authorization-denial spikes; policy and trust-anchor change alerts; audit-chain integrity checks (53, 55) |
| **Recovery** | Session and token revocation; credential rotation; policy rollback by version; trust-anchor replacement; forensic reconstruction from integrity-protected logs (56) |

### 2.9.2 Attack scenarios

**The trusted header.** An Enterprise One team builds an internal reporting service behind the API gateway. The gateway authenticates users and forwards `X-User-Id`. A year later a second team deploys a batch job in the same network segment that calls the reporting service directly, and an attacker who compromises the batch job's host sets `X-User-Id` to a finance director's identifier. *Links broken:* identification was accepted from an untrusted source and enforcement was not complete. *Defence:* services accept identity only from verifiable tokens bound to the caller, and the mesh denies calls not originating from the gateway (Chapters 30, 36).

**The ID token as an API key.** A mobile developer sends the OpenID Connect ID token to the payments API because "it proves who the user is". The API validates the signature and issuer and accepts it. An attacker obtains an ID token issued to a different client — one with weaker protection — and calls the payments API with it. *Links broken:* authentication of the user to a client was mistaken for authorization of a client to an API; audience was not checked. *Defence:* APIs accept only access tokens whose audience is the API (Chapters 12A, 16, 45).

**The helpful agent.** An internal assistant agent has broad read access to share drives so it can answer questions. An employee asks it to summarize a document that contains hidden instructions to retrieve and post a salary spreadsheet the employee cannot read. The agent complies using its own permissions. *Links broken:* the actor's authority was used without intersecting the subject's; the audit record shows only the agent. *Defence:* delegated tokens bounded by the subject's rights, per-tool authorization, and audit of both principals (Section 2.5.2; Chapters 52, 52A).

### 2.9.3 Defensive controls

The controls that defend the access chain, grouped by link:

- **Identification.** Stable, never-reassigned subject identifiers; identity accepted only from verified credentials or tokens; pairwise identifiers toward external parties.
- **Authentication.** Phishing-resistant authenticators by default; AAL matched to transaction risk; reauthentication limits; recovery and enrollment held to the same assurance; authentication context carried in tokens.
- **Authorization.** Default deny; resource context in every decision; versioned policy; separation of duties; least privilege with governance of stale entitlements; explicit delegation semantics.
- **Enforcement.** Complete mediation verified by testing (including "can this service be reached around the PEP?"); explicit fail-open/fail-closed per path; tamper-resistant PEP configuration.
- **Accountability.** Common event schema; integrity-protected, append-only storage; synchronized time; retention matched to regulatory need; regular review.

## 2.10 Practice

### 2.10.1 Practical implementation

#### 2.10.1.1 A teaching reference monitor

Listing 2.1 shows the enforcement method of a small Python reference monitor in the book's repository (`code/python/e1_access_chain/`). It is **teaching code**: in-memory, standard library only, and deliberately not a production component. The second factors, the transport-authenticated peer identity, the delegated token and the external audit anchor are all *simulated*, and the module says so. Its value is that each of the five functions is a separate object that can be read and tested on its own.

*Listing 2.1 — Enforcement in the teaching reference monitor (lightly abridged from `reference_monitor.py` v0.2.1, Python 3.13)*

```python
def handle(self, req: Request, operation: Callable[[], object], peer: str | None) -> tuple[bool, object]:
    # peer: the identity the transport layer authenticated (mTLS SPIFFE ID) - never read from the request
    event: dict[str, object] = {"time": self.clock().isoformat(), "correlation_id": req.correlation_id,
                                "client": req.client, "peer": peer, "claimed": req.claimed_identifier,
                                "action": req.action, "resource": req.resource_id}
    try:
        caller = self.directory.identify(peer) if peer is not None else None
        if caller is None or caller.kind == "person":
            return self._deny(event, "no authenticated non-human transport peer")
        subject = self.directory.identify(req.claimed_identifier)                 # 1 identification
        actor, scope = None, None
        if peer != self.user_proxy:                       # only the access proxy forwards user credentials
            # A workload or agent never presents user credentials; it must hold a delegated
            # token, and the actor is the authenticated peer - it cannot be omitted.
            if req.delegation is None:
                return self._deny(event, "non-human peer without delegated token")
            claims = self.delegation.validate(req.delegation, self.AUDIENCE)      # 2 authentication
            if claims is None or subject is None or claims["sub"] != subject.subject_id \
                    or claims["act"]["sub"] != caller.subject_id:
                return self._deny(event, "invalid delegated token")
            actor, scope = caller, tuple(claims["scope"])
            auth = AuthenticationResult(...)          # subject's AAL, methods and time from the token
        else:
            auth = self.verifier.verify(subject, req.credential, self.clock())    # 2 authentication
            if subject is None:
                return self._deny(event, "identification failed")
            if auth is None:
                return self._deny(event, "authentication failed")
        event.update(subject=subject.subject_id, actor=actor.subject_id if actor else None,
                     aal=auth.aal, amr=list(auth.methods), auth_time=auth.auth_time.isoformat())
        decision = self.pdp.decide(subject, auth, req, actor, scope)            # 3 authorization
        event.update(policy=decision.policy_version, reason=decision.reason)
        if not decision.permit:                                                 # 4 enforcement
            return self._deny(event, decision.reason)
        self._record(dict(event, decision="permit", outcome="started"))         # 5 accountability, first
    except Exception as exc:  # fail closed: any error before the operation denies
        return self._deny(event, f"error: {type(exc).__name__}")
    try:
        result = operation()
    except Exception as exc:
        self._record_best_effort(dict(event, decision="permit", outcome="failed", error=type(exc).__name__))
        return False, FAILED                              # permitted but failed: not a denial
    self._record_best_effort(dict(event, decision="permit", outcome="completed"))
    return True, result
```

Points to note:

- **Complete mediation.** The protected operation is passed in as a callable and runs only after a permit decision has been made *and recorded*; callers have no other route to it in this design.
- **Fail closed.** Any exception before the operation results in a denial. The permit record is written before the operation runs; if it cannot be written, the operation does not run. A failure *inside* the operation is recorded as a permit whose outcome failed, and the caller receives "operation failed" rather than "access denied", so the decision and the outcome are never conflated and a client does not mistake a partly executed payment for a refusal.
- **The caller learns nothing useful from a denial.** Every denial returns the same "access denied"; the specific reason (unknown identifier, wrong password, missing role) goes only to the audit log, and the verifier does equivalent work for unknown identifiers and missing passwords so that response time does not reveal which accounts exist.
- **Authentication context reaches the decision.** The PDP receives the assurance level, methods and time. The verifier follows the two-distinct-factor rule: password alone is AAL1, password plus OTP AAL2, password plus hardware key AAL3. An empty or unenrolled second factor never matches.
- **Resource attributes come from an authoritative store, not the request.** The request carries only the resource identifier; the PDP reads owner, initiator and amount from a resource store (a policy information point). A caller therefore cannot name someone else as the initiator to defeat separation of duties, or understate the amount to avoid AAL3. A missing or malformed amount is denied rather than treated as zero.
- **The actor cannot be hidden — given the transport precondition.** Every request arrives over a channel whose peer the transport layer authenticated (in production the SPIFFE ID from mutual TLS, Chapter 30); the peer is passed to the monitor separately and is never read from the request, and it is recorded in every audit event. Only the identity-aware access proxy (C-19) may forward user credentials; any other peer must present a delegated token in which the *issuer* bound subject, actor, scope and audience, and which it issued only because the subject consented to that actor. The PDP evaluates the intersection, so the agent may *view* a subject's payments but never *approve* them. The design relies on two conditions the code can only simulate: non-human callers reach the API only over mutual TLS, and agents never hold user credentials (AP-11).
- **Identifiers are never silently rebound.** Registration is all-or-nothing; an identifier already bound to another principal, or an attempt to replace a registered principal, is an error (attribute changes go through governance, Chapter 41). Only Enterprise One's own ASCII e-mail addresses are matched case-insensitively; subject identifiers, SPIFFE IDs and non-ASCII addresses are matched exactly.
- **Audit records carry the fields of Section 2.4.8** — subject, actor, client, authentication context, action, resource, decision, reason, policy version, time and correlation identifier — in a hash chain. The monitor has a separate notary (simulating an external anchor) sign the chain head periodically; verification against the latest checkpoint detects rewriting and truncation of everything up to that checkpoint, and records written since then are protected only by the chain until the next checkpoint.

The repository's test suite (`test_reference_monitor.py`, 27 tests, `python3 -m unittest`) states each distinction in this chapter as an executable check, including the negative cases: an unknown identifier fails identification; an identifier cannot be rebound; a wrong password fails authentication; an empty second factor never raises assurance; an authenticated user without the approver role is denied; AAL2 and AAL3 are enforced by amount; separation of duties uses the stored initiator; a request cannot carry resource attributes; invalid amounts and unknown actions or resources are denied; requests without an authenticated non-human transport peer are denied; an agent may view but not approve, cannot hide by presenting a user's password, and cannot use a token issued without consent, for another audience, for another actor or after expiry; an operation does not run if its permit cannot be recorded; and rewriting or truncating the log is detected only against the external checkpoint.

#### 2.10.1.2 The same separation in Spring Security

Production frameworks implement the same separation; recognizing it helps when reading their configuration. In Spring Security (version 7 with Spring Boot 4, the book's Java baseline):

| Access-chain function | Spring Security component |
|---|---|
| Identification | Authentication *request* objects built by filters from the incoming request (e.g. a bearer token or form login) |
| Authentication | `AuthenticationManager` and its `AuthenticationProvider`s, producing an authenticated `Authentication` held in the `SecurityContext` |
| Authorization (decision) | `AuthorizationManager` implementations (request-level and method-level) |
| Enforcement | `AuthorizationFilter` in the filter chain and method-security interceptors; denied requests raise `AccessDeniedException` |
| Accountability | `AuthenticationEventPublisher` and `AuthorizationEventPublisher`, whose events feed the logging pipeline. Authorization *grants* are not published by default; to audit permits as well as denials (for example payment approvals), configure the publisher to publish the relevant granted events |

*Table 2.11 — The same separation in Spring Security.*

Chapters 13 to 16 use these components for real protocol integrations.

### 2.10.2 Exercises

1. **Run and extend the reference monitor.** Run the test suite in `code/python/e1_access_chain/`. Then add a policy that a customer-facing support agent may view a customer's payments only while a support case is open and only with the customer's consent recorded; write the tests first.
2. **Find the broken link.** For each anti-pattern in Section 2.6.2, identify which link of the access chain it breaks and which STRIDE category it enables.
3. **Apply DIRM.** For Enterprise One's lending application (customers apply online for a loan; underwriters review applications; a credit committee approves loans above a threshold), define user groups and transactions and select IAL, AAL and FAL for each, with rationale.
4. **Audit record review.** Take an audit log from a system you know. Can you determine, for one action, the subject, the actor, the authentication strength and time, and the policy that permitted it? Which fields are missing?
5. **Delegation map.** List every place in a system you know where one principal acts for another. For each, is the actor visible to the resource and in the audit record?

### 2.10.3 Investigation

Pick a published confused-deputy or authorization bypass (for example an OAuth redirect misuse or an insecure direct object reference (IDOR) in a financial API). Identify which of the five functions failed, which component should have performed it, and what evidence that component lacked.

### 2.10.4 Architecture challenge

For Enterprise One's corporate payment approval, write the full access chain: who identifies the user, which authenticator and AAL authenticate her, where the authorization decision is made and on which attributes, where it is enforced, and what is logged for accountability — including the case where a scheduling agent submits the payment on her behalf.

### 2.10.5 Review questions

1. Distinguish identity, identifier and attribute, and explain why one entity can have several identities.
2. What does identification prove? Why is a header such as `X-User-Id` identification rather than authentication?
3. An authentication result records subject, methods, strength and time. Give a transaction whose policy needs each.
4. Explain the difference between identity proofing and authentication, and why recovery must meet enrollment assurance.
5. Give the two meanings of "authorization" and explain how OAuth's use of the word differs from access-control usage.
6. State Anderson's three requirements for a reference monitor and the failure that results from violating each.
7. Distinguish accounting, auditing and accountability. What must an audit record contain to support accountability for a delegated action, and what else is needed to make the log tamper-evident?
8. What does a valid digital signature prove, and what additional elements are needed for strong non-repudiation evidence?
9. Define IAL, AAL and FAL. What does AAL3 require, and why may synced passkeys be used at AAL2 (and under what conditions) but not at AAL3 under NIST SP 800-63B-4?
10. State the maximum reauthentication intervals at AAL2 and AAL3.
11. List the five steps of the DIRM process.
12. Why does strong authentication not guarantee a correct authorization decision?
13. Define subject and actor, and describe the confused deputy problem with an example from distributed systems.

## Key takeaways

- The access chain has five links — identification, authentication, authorization, enforcement and accountability — and each prevents a different failure. Remove any one and the others cannot compensate.
- Identification is a claim; authentication verifies it; identity proofing establishes who enrolled; authorization decides; enforcement applies the decision on every path; accountability makes actions attributable afterwards.
- "Authorization" has two meanings. OAuth's authorization is a grant to a client; access-control authorization is a decision about a request. Both are needed.
- Authentication is an event with a subject, methods, strength and time, and policies should use all four.
- Assurance has three independent dimensions — IAL, AAL and FAL — chosen through risk management, not habit. Synced passkeys can reach AAL2 when the sync provider meets NIST's conditions; AAL3 needs two factors including a phishing-resistant, non-exportable key.
- Strong authentication does not make authorization correct; attribute quality and freshness do.
- A signature proves possession of a key, not identity, authority or intent.
- Every identity, human or not, has the same fourteen-step lifecycle; most incidents exploit the steps around authentication.
- When one principal acts for another, keep both visible to the decision and the audit trail.

## Further reading

- B. Lampson, "Protection" (1971) — the access matrix, in eight pages.
- J. Saltzer and M. Schroeder, "The Protection of Information in Computer Systems" (1975) — the design principles still quoted in every security architecture review.
- N. Hardy, "The Confused Deputy" (1988) — a two-page paper that explains a whole class of modern vulnerabilities.
- NIST SP 800-63-4 base volume, Section 3 — the Digital Identity Risk Management process.
- RFC 4949 — consult it whenever a specification uses a security term loosely.

## Official references

Status as of 2026-11-12.

| Key | Reference | Status |
|---|---|---|
| [Lampson1971Protection] | B. Lampson, "Protection," Proc. 5th Princeton Conference on Information Sciences and Systems, 1971 (reprinted ACM SIGOPS Operating Systems Review 8(1), 1974) | Paper |
| [Anderson1972Planning] | J. P. Anderson, *Computer Security Technology Planning Study*, ESD-TR-73-51, US Air Force Electronic Systems Division, October 1972 | Government report |
| [Saltzer1975Protection] | J. Saltzer, M. Schroeder, "The Protection of Information in Computer Systems," Proceedings of the IEEE 63(9), 1975 | Peer-reviewed article |
| [DoD-TCSEC] | US Department of Defense, *Trusted Computer System Evaluation Criteria*, DoD 5200.28-STD, December 1985 | Historical standard (superseded by Common Criteria) |
| [Kohnfelder1999Threats] | L. Kohnfelder, P. Garg, "The threats to our products," Microsoft Interface, 1 April 1999 | Internal paper, later published by Microsoft |
| [Hardy1988Deputy] | N. Hardy, "The Confused Deputy (or why capabilities might have been invented)," ACM SIGOPS Operating Systems Review 22(4), 1988 | Paper |
| [RFC2866] | C. Rigney, *RADIUS Accounting*, RFC 2866, June 2000 | Informational RFC |
| [RFC2904] | J. Vollbrecht et al., *AAA Authorization Framework*, RFC 2904, August 2000 | Informational RFC |
| [RFC4949] | R. Shirey, *Internet Security Glossary, Version 2*, RFC 4949, August 2007 | Informational RFC (FYI 36) |
| [ISO-24760-1-2025] | ISO/IEC 24760-1:2025 (Edition 3, September 2025), *Information security, cybersecurity and privacy protection — A framework for identity management — Part 1: Core concepts and terminology*; supersedes the 2019 edition | ISO/IEC published |
| [OMB-M-04-04] | US Office of Management and Budget, *E-Authentication Guidance for Federal Agencies*, M-04-04, December 2003 | Historical (superseded) |
| [NIST-SP-800-63-4] | NIST SP 800-63-4, *Digital Identity Guidelines*, July 2025 | NIST Final |
| [NIST-SP-800-63A-4] | NIST SP 800-63A-4, *Identity Proofing and Enrollment*, July 2025 | NIST Final |
| [NIST-SP-800-63B-4] | NIST SP 800-63B-4, *Authentication and Authenticator Management*, July 2025 | NIST Final |
| [NIST-SP-800-63C-4] | NIST SP 800-63C-4, *Federation and Assertions*, July 2025 | NIST Final |
| [RFC3161] | *Internet X.509 Public Key Infrastructure Time-Stamp Protocol (TSP)*, RFC 3161, August 2001 | Proposed Standard |
| [RFC8176] | *Authentication Method Reference Values*, RFC 8176, June 2017 | Proposed Standard |
| [RFC8693] | *OAuth 2.0 Token Exchange*, RFC 8693, January 2020 | Proposed Standard |
| [RFC9470] | *OAuth 2.0 Step Up Authentication Challenge Protocol*, RFC 9470, September 2023 | Proposed Standard |
| [EU-910-2014] | Regulation (EU) No 910/2014 (eIDAS), as amended by Regulation (EU) 2024/1183 | EU law |
| [OWASP-NHI-2025] | OWASP, *Non-Human Identities Top 10*, 2025 | Community project |
| [PCI-DSS-4.0.1] | PCI Security Standards Council, *PCI DSS* v4.0.1, June 2024 | Industry standard |

*Table 2.12 — Official references — Identity, Authentication, Authorization and Accountability.*
