---
chapter: "3"
title: "Types of Digital Identity"
part: "I"
status: COMPLETE
version: 0.4.2
independent_review: "passed 2026-11-21 (delta review of the ten-part restructure)"
standards_checked: 2026-11-12
depth: Focused
omitted_template_sections:
  - "9 Protocol operation, 10 Detailed message exchanges, 11 Data formats: each identity type's protocols are specified in its owning chapter (Table 3.2)"
  - "12 Cryptographic foundations: owned by Chapter 4A"
  - "19 Production deployment, 21 Performance and scalability: covered by the owning chapters for each type"
  - "26 Hands-on laboratory: replaced by Listing 3.1 and design exercises (Section 3.10.2)"
enterprise_one_elements: [C-01, C-02, C-03, C-06, C-07, C-10, C-11, C-12, C-13, C-17, C-22, C-23, C-24, C-25, C-31, C-33, C-35, C-36, AP-02, AP-04, AP-09, AP-11, LF-01, LF-02, LF-03, LF-04, LF-05, LF-06, LF-07, LF-08, LF-10, LF-11, C-20, C-21, C-15, AF-09, AF-10, AF-12]
labs: []
revision_note: "0.4.0 retrofits the editorial rules of 2026-11-23 (Section 3.2.1 Where this sits with Figure 3.0 (CD-1); new Section 3.5.3 walkthrough of one service's identities from creation to termination with an orphan failure branch; Section 3.7.2 When not to use it; Foundations subsections renumbered; 0.3.1 archived in archive/ch03-v0.3.1-rules/); 0.2.x addresses the independent review and its fix verification (ch03-independent-review.md); 0.1.0 and 0.2.0 archived under archive/"
code: [code/python/e1_identity_inventory/inventory.py, code/python/e1_identity_inventory/test_inventory.py]
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 3 — Types of Digital Identity

## Chapter overview

Chapter 2 defined what an identity is and what the access chain does with it. This chapter asks a practical question that every identity programme has to answer before it can govern anything: *what kinds of principal does the enterprise actually have, and how does each kind differ?*

The question matters because the controls that work for one kind of principal fail for another. An employee can be identity-proofed at hiring and asked to touch a security key; a container that lives for ninety seconds cannot. A customer chooses whether to register and can walk away; a service account exists because a team once needed it and will exist until someone deliberately removes it. An AI agent is software, but it acts for a person and decides what to do next. Treating all of these as "users" — or treating all non-human principals as one undifferentiated mass of "machine identities" — produces governance that is too heavy for some and too light for others.

The chapter therefore does three things. It defines a small set of **dimensions** along which identities differ — nature, relationship, authoritative source, credential, assurance mechanism, lifecycle trigger and privilege — and uses them to separate twelve **identity types**, each mapped to Enterprise One's populations and to the chapters that specify it. Types are defined by *what an identity is*; how its credential is managed is recorded separately as its *credential maturity*, so that improving a credential never changes an identity's type. It shows how the type of an identity determines which plane issues it, which trust boundary it crosses and which risks dominate. And it gives a teaching inventory checker (Listing 3.1) that applies type-aware hygiene rules, several of them drawn from the Open Worldwide Application Security Project (OWASP) Non-Human Identities Top 10.

## Learning objectives

After studying this chapter you will be able to:

1. Classify any principal in an enterprise into one of twelve identity types, and explain why one entity may hold identities of several types.
2. State, for each type, its authoritative source, typical credential, assurance mechanism, lifecycle trigger and characteristic risk.
3. Distinguish the overlapping industry terms *service account*, *machine identity*, *workload identity*, *device identity* and *non-human identity*, state how this book uses each, and record credential maturity separately from type.
4. Explain why privileged identity is a separate account rather than an attribute of an everyday account.
5. Describe why an AI agent is modelled as a workload identity plus a delegation, and why decentralized identity is a trust model rather than a population.
6. Apply type-aware hygiene rules to an identity inventory and relate them to the OWASP Non-Human Identities Top 10.

## 3.1 Why

### 3.1.1 Historical background

For most of computing history the only principal anyone named was the *user*. Host-based systems had user accounts; the occasional program that needed to run unattended was given a user account too, with a password someone typed into a configuration file. Directories added *computer accounts* so that machines could join a domain and authenticate with Kerberos, and in Windows estates the *service account* — a user account created to provide a security context for a service — became the standard way to give software an identity [MS-SVC-ACCOUNTS].

Three later developments made that vocabulary inadequate.

**The customer became a separate population.** As commerce moved online in the late 1990s and 2000s, organizations began running identity systems for millions of customers alongside the workforce directory. The two populations have different sources of truth, scale, privacy obligations and fraud patterns, and the discipline of customer identity and access management (CIAM) grew up to serve the second. Chapter 1 described Enterprise One's decision to keep them in separate planes (AP-02).

**Software began to need identities at scale.** OAuth 2.0 gave applications a registered identity of their own — the *client* — distinct from the user they act for, with *confidential* and *public* client types according to whether the client can keep a secret [RFC6749 §2.1]. Cloud platforms then made every API call an identity-authorized action and gave workloads platform-issued credentials: cloud identity and access management (IAM) roles, Kubernetes service accounts with bound, time-limited tokens [K8S-SA], and attested identities such as those of the Secure Production Identity Framework for Everyone (SPIFFE) [SPIFFE-ID]. The architecture draft of the Internet Engineering Task Force's (IETF) Workload Identity in Multi System Environments (WIMSE) working group defines a *workload* as an independently addressable and executable software entity [I-D.wimse-arch].

**Hardware and autonomous software arrived as principals.** The Institute of Electrical and Electronics Engineers' (IEEE) 802.1AR standard defined secure device identifiers bound to hardware [IEEE-802.1AR-2018], and the IETF's Remote ATtestation procedureS (RATS) work defined how devices and software prove their state [RFC9334], including a token format whose "entity" explicitly never refers to a person or organization [RFC9711]. In the 2020s, software agents built on large language models began acting on behalf of people, and the US National Institute of Standards and Technology's (NIST) National Cybersecurity Center of Excellence (NCCoE) published a concept paper on agent identity and authorization in 2026 [NIST-NCCOE-AGENT-2026].

Throughout, industry vocabulary lagged. Vendors used *machine identity* to mean certificates and keys, *non-human identity* (NHI) to mean everything that is not a person, and *workload identity* to mean either cloud roles or SPIFFE. The OWASP Non-Human Identities Top 10, published as a 2025 edition, gave the NHI risks a shared, ranked list [OWASP-NHI-2025]. Section 3.2.3 fixes the terms this book uses.

### 3.1.2 Problems being solved

A taxonomy is only useful if it changes decisions. This one exists to solve five recurring problems.

- **Controls designed for people are applied to software, and vice versa.** Password-expiry rules are applied to service accounts that nobody logs into, while workloads are given passwords because "every account needs one". Phishing-resistant authentication is a human control; attestation is a non-human one.
- **Non-human identities have no owner.** People have managers and human resources (HR) records; a service account created for a project five years ago often has neither, and is never retired. The OWASP list ranks *improper offboarding* first among NHI risks [OWASP-NHI-2025].
- **One identity is used for several purposes.** A single service account is shared by many applications, used in production and test, and occasionally signed into by an administrator. Each reuse widens the blast radius of a compromise and removes accountability.
- **Privilege is attached to everyday identities.** An administrator who reads email and approves production changes with the same account exposes the second to the phishing risk of the first.
- **New principal kinds are forced into old categories.** An AI agent registered as "just a service account" loses the information that it acts *for someone*; a customer's wallet credential handled as "just another login" loses the fact that the customer, not the bank, holds it.

## 3.2 Foundations

### 3.2.1 Where this sits

<!-- html-figure: ch03-where -->
<!-- static-only -->
![Figure 3.0 — Where the twelve identity types sit: populations and the planes that issue their identities (CD-1)](../../diagrams/canonical/CD-1.svg)

Highlighted in the interactive edition: Employees; Customers; Partners; AI agents; Workloads; Devices; Workforce IdP (C-01); Customer IdP / AS (C-03); Federation broker (C-06); M2M auth server (C-07); PAM (C-13); SPIRE (C-22); EKS Pod Identity (C-23); Agent runtime (C-35); IGA / CIEM (C-11).
<!-- /static-only -->

*Figure 3.0 — Where the twelve identity types sit: populations and the planes that issue their identities (CD-1).*

Figure 3.0 highlights the populations of principals on the left of the ecosystem diagram and the systems that issue each of them an identity — the subject of this chapter. Workforce and privileged identities are issued by the workforce IdP C-01 and governed by the IGA platform C-11, with privileged elevation through PAM C-13 across TB-8 (Chapters 16, 42, 43); consumer identities by the customer IdP C-03 in its own plane TB-2C (Chapters 13–16); partner identities by the partner's own IdP, accepted through the federation broker C-06 across TB-7 (Chapter 17); application identities are client registrations at C-03 or the M2M authorization server C-07 (Chapters 13, 34); workload identities are SVIDs from SPIRE C-22 and role sessions through EKS Pod Identity C-23 (Chapters 32, 33); devices get certificates through device management C-31 (Chapter 31A); and agents in the agent runtime C-35 combine a workload identity with delegated tokens from token exchange C-17 (Chapters 28, 52). What the types share is the lifecycle of Chapter 2; what differs is which system creates and terminates each one, which is why the type of an identity decides where its governance lives.

### 3.2.2 Before you read

- **Chapter 1** — human and non-human identities in one architecture.
- **Chapter 2** — identifiers, attributes, assurance and the identity lifecycle; this chapter applies them per identity type.

### 3.2.3 Key terms

*Table 3.1 — Terms used for kinds of identity in this book*

| Term | Book definition | Notes on industry usage |
|---|---|---|
| Principal | Any entity that can be authenticated and authorized: a person, software, hardware, or an organization acting through them | Used in Kerberos, cloud IAM and Java security in this sense |
| Account | A record in one identity store (directory, identity provider, software-as-a-service tenant, database) that represents a principal there | One principal usually has many accounts |
| Human identity | An identity whose subject is a person | Workforce, consumer, partner and privileged types |
| Non-human identity (NHI) | Umbrella term for any identity whose subject is not a person | OWASP and most vendors use it the same way |
| Service account | An account record created for software in an identity store — a directory, database, software-as-a-service (SaaS) tenant or cluster. Its credential may be an administered secret, a directory-managed password or a platform-issued token | Microsoft defines a service account as a user account that provides a security context for services, including its managed service accounts [MS-SVC-ACCOUNTS]; Google Cloud and Kubernetes call the principals their workloads run as "service accounts" and issue them short-lived credentials. This book classifies the account record as a service account and the identity a running workload presents as a workload identity |
| Machine identity | The identity of a host: a server or operating-system instance, physical or virtual | Many vendors use *machine identity* for all certificates and keys, or as a synonym of NHI; this book does not. Protecting a host's key in hardware does not make it a device |
| Device identity | The identity of a physical endpoint: laptop, phone, appliance or Internet of Things (IoT) device. Its keys may or may not be bound to hardware | IEEE 802.1AR calls hardware-bound device identifiers Secure Device Identifiers (DevIDs) |
| Workload identity | An identifier for running software, issued by a workload identity platform after it verifies the workload | WIMSE: a workload is "an independently addressable and executable software entity" [I-D.wimse-arch]. Microsoft Entra's "workload identities" cover applications, service principals and managed identities, which this book classifies as application or service-account identities |
| Application identity | The registration of software with an identity provider or authorization server: an OAuth client or Security Assertion Markup Language (SAML) service provider | Distinct from the workload that runs the software |
| API identity | The identifier of a protected resource, used as the audience of tokens issued for it | OAuth calls it a resource server or protected resource |
| AI agent identity | The identity of software that decides which actions to take for a person or organization: its own identity plus a delegation from the person or organization it acts for | Terminology still settling; see Section 3.4.11 |
| Decentralized identity | A trust model in which the subject holds and presents its own identifiers and credentials | Not a separate population: a customer, partner or employee may use it |
| Privileged identity | A dedicated account with administrative authority, separate from the person's everyday account | Privilege is an attribute; a privileged *identity* is a separate account that carries it |
| Credential maturity | Two attributes recorded for each credential of a non-human identity. *Kind*: administered static secret; secret managed and rotated by a platform; long-lived key pair (for example a client's signing key or a host or device certificate); or short-lived credential issued by a platform after verifying the holder. *Binding*: bearer, proof of possession of a key, or proof of possession of a non-exportable hardware key | The book's term. Enterprise One's target (AP-04) is a short-lived platform-issued credential, key-bound where the platform supports it; long-lived key pairs should be hardware-protected |

## 3.3 Mental models

### 3.3.1 A type is a bundle of lifecycle, credential and assurance decisions

Calling a principal "workforce", "workload" or "agent" is useful only because it predicts how it is created, how it authenticates, who owns it, how it is reviewed and how it ends.

**Rule:** classify a principal by how it behaves across its lifecycle, not by what the account is called.

### 3.3.2 Every non-human identity needs a human owner

Service accounts, OAuth clients and agents act without a person present, but someone must answer for them.

**Rule:** no non-human identity without a named owner and an expiry or review date.

### 3.3.3 The type decides which plane issues the credential

Workforce identities come from HR-driven directories, customers from the customer identity (CIAM) platform, workloads from platform identity (SPIFFE, cloud IAM). Mixing planes — a workload using an employee's account — breaks every downstream control.

**Rule:** issue each type's credentials from its own plane.

The dimensions below make these models concrete; Figure 3.1 places all twelve types on them.

### 3.3.4 Dimensions of classification

Identity types differ along seven dimensions. Each dimension drives a different control.

*Table 3.2 — Dimensions that distinguish identity types*

| Dimension | Question | Why it matters |
|---|---|---|
| Nature | Is the subject a person, software, hardware, or software acting for a person? | Determines whether identity proofing and phishing-resistant authentication apply, or attestation |
| Relationship | Employee, contractor, customer, partner, or none? | Determines the authoritative source, legal basis and privacy obligations |
| Authoritative source | Which system says this identity should exist? | Determines who triggers creation and termination |
| Credential | What does it present, and where does the secret or key live? | Determines theft and replay risk, and rotation needs |
| Assurance mechanism | How is confidence in the identity established? | Identity proofing and authenticator strength for people; registration review and attestation for non-human principals |
| Lifecycle trigger | What event creates, changes and ends it? | Determines whether it can be retired automatically |
| Privilege | Can it change other identities, policies, keys or infrastructure? | Determines separation, elevation and monitoring requirements |

Types are defined by the first three dimensions and by the identity's role — what the identity *is*. The other dimensions describe typical properties of each type. In particular, a credential can improve without the type changing: a service account that moves from an administered password to a directory-managed password is still a service account, and a host whose key moves into a Trusted Platform Module (TPM) is still a host. That improvement is recorded as the identity's **credential maturity** — the kind of credential and how it is bound (Table 3.1) — and the inventory checker of Section 3.10.1 records both.

Applying these dimensions to Enterprise One yields twelve types. Interactive Figure 3.1 lets the reader compare them along one dimension at a time; the static table that follows it gives the same information.

<!-- html-figure: ch03-taxonomy -->
<!-- static-only -->
*Figure 3.1 — Twelve identity types at Enterprise One. Interactive in the HTML edition.*

| Type | Group | At Enterprise One | Authoritative source | Credential | Assurance | Lifecycle trigger | Characteristic risk | Chapters |
|---|---|---|---|---|---|---|---|---|
| Workforce | Human | 10,000 people, including about 1,500 contractors | HR system (C-12); vendor management and a sponsor for contractors | Device-bound passkeys on managed devices | Identity proofing at hiring to identity assurance level 2 (IAL2); authentication assurance level 2 (AAL2) at sign-in | HR joiner, mover and leaver events (LF-01 to LF-03) | Phishing, push fatigue and help-desk recovery abuse; leavers left active | 5, 8, 41, 44 |
| Consumer | Human | 2,000,000 customers | Self-registration, with identity proofing for regulated products | Synced passkeys; password plus one-time code as fallback | IAL per product; AAL1 for browsing, AAL2 for payments and profile changes | Customer-driven registration, recovery and closure (LF-04, LF-05) | Account takeover, credential stuffing, fraud at registration and recovery | 6–8, 11, 20, 51 |
| Partner | Human | Users of 500 partner organizations | The partner's own identity provider, under contract | The partner's credentials, federated through the broker (C-06) | Contractual minimums; authentication context carried in the assertion; federation assurance level 2 (FAL2) target | Partner's processes plus partner onboarding and offboarding (LF-08) | Partner leavers who can still sign in; over-broad trust; local fallback accounts | 17, 48 |
| Privileged | Human | About 300 administrators | HR plus role assignment in identity governance (C-11) | Hardware security keys; just-in-time elevation through privileged access management (PAM, C-13) | AAL3 | Role assignment, time-bound elevation and periodic certification | Standing privilege; privilege on everyday accounts; hijacked admin sessions | 43 |
| Application | Non-human: registrations and accounts | 300 internal applications plus external clients | Application registry with an accountable owner | Private-key JSON Web Token (JWT) or mutual Transport Layer Security (TLS) client authentication; SAML metadata signing keys | Registration review; strength of client authentication | Application onboarding and decommissioning (LF-07) | Leaked client secrets; over-scoped consent; abandoned registrations | 13, 14, 29 |
| Service account | Non-human: registrations and accounts | Legacy directory, database and SaaS service accounts | The requesting team, recorded with an owner in identity governance | Administered passwords or keytabs; passwords managed by the directory (group Managed Service Accounts) where supported | Owner attestation and periodic review | Request, periodic review and retirement | Never-expiring passwords; shared or human use; orphaned accounts | 18, 29, 35, 44 |
| Machine (host) | Non-human: running software and hardware | About 2,000 on-premises servers | Configuration management database (CMDB) | Machine certificates from the private public key infrastructure (PKI, C-25); Kerberos computer accounts (C-02) | Enrollment during provisioning; hardware key protection where available | Provisioning, certificate renewal and decommissioning | Expired certificates causing outages; certificates of retired hosts left valid | 18, 31 |
| Device | Non-human: running software and hardware | About 17,000 managed devices | Unified endpoint management (UEM, C-31) | Device certificates with keys in a Trusted Platform Module (TPM) or secure enclave; IEEE 802.1AR identifiers where supported | Hardware attestation and device posture | Device enrollment and retirement (LF-11) | Keys extracted from unprotected devices; lost devices; posture drift | 31A |
| Workload | Non-human: running software and hardware | 200 microservices, plus cloud workloads and continuous integration and delivery (CI/CD) pipelines | Service catalogue, deployment manifests and infrastructure as code | SPIFFE Verifiable Identity Documents (SVIDs) from the SPIFFE Runtime Environment (SPIRE, C-22); AWS Security Token Service (STS) sessions via Amazon Elastic Kubernetes Service (EKS) Pod Identity or IAM Roles for Service Accounts (IRSA, C-23); OpenID Connect tokens from the CI platform (C-33) | Platform attestation | Deployment (LF-06); short-lived credentials renewed automatically (actual acceptance periods are platform-dependent) | Theft and replay of platform-issued tokens; stored secrets instead of attestation; one identity shared by many workloads | 29–33, 36 |
| API (resource) | Non-human: registrations and accounts | 100 externally exposed APIs | API catalogue | None presented to callers as a principal; a resource identifier used as token audience, plus a TLS server certificate | Audience restriction; integrity of its metadata | API publication and retirement | Tokens accepted for the wrong audience; undocumented (shadow) APIs | 21, 45 |
| AI agent | Hybrid: agents and holder-held credentials | Tens of internal agent types, a customer-facing agent, partner-operated agents | Agent registry for Enterprise One's agents (run on C-35); partner onboarding for partner-operated agents | Enterprise One agents: own workload identity plus delegated tokens from token exchange (C-17); partner agents: the partner's OAuth client credentials from the machine-to-machine (M2M) authorization server (C-07) with agent-identifier claims | Workload attestation plus delegation policy; for partner agents, client authentication plus contract | Agent registration and retirement (LF-10) or partner offboarding (LF-08); a delegation per task | Over-broad delegation; injected instructions turning it into a confused deputy; holding user credentials | 52, 52A |
| Decentralized | Hybrid: agents and holder-held credentials | Optional customer onboarding with wallet credentials | Credential issuers (for example governments and banks); the holder controls the wallet | Wallet-held verifiable credentials (SD-JWT-based credentials, ISO mobile documents); decentralized identifiers (DIDs) | Trust in the issuer plus proof that the presenter is the holder | Issuance and status by the issuer; presentation by the holder | Issuer trust management; revocation and status checking; correlation across verifiers | 49–51 |
<!-- /static-only -->

The sections that follow describe each type. Populations are Enterprise One planning assumptions recorded in the reference architecture, published as Appendix A.

**Rule:** an identity is classified only when it can be placed on all seven dimensions; two identities that differ on any one of them need different controls.

## 3.4 Mechanics

### 3.4.1 Workforce identity

Workforce identities belong to the people who work for the organization: employees and contractors. Their defining property is that an **authoritative source outside the identity system** — the HR system for employees, vendor management and a named sponsor for contractors — says when they should exist and what they should be able to do. Joiner, mover and leaver events in that source drive provisioning, entitlement changes and termination (Chapter 41). Because the person is known to the organization, workforce identities can be identity-proofed at hiring and given strong, organization-managed authenticators: at Enterprise One, device-bound passkeys on managed devices (Chapter 8). Enterprise One has 10,000 workforce identities, including about 1,500 contractors.

The characteristic workforce risks are social engineering of authentication and recovery — phishing, and the repeated push prompts and help-desk resets of Chapter 1's Table 1.1 — and the *leaver who is still active*, because termination in the HR system did not reach every account the person had.

### 3.4.2 Consumer identity

Consumer identities belong to customers. The relationship is reversed: the customer chooses to register, owns the account in a practical sense, and can abandon it at any time. There is usually no external authoritative source; the identity *is* what the customer told the organization, plus whatever the organization verified. For regulated products — opening a payment account, taking a loan — Enterprise One, which has 2,000,000 customers, proofs the customer to a required identity assurance level before the product is activated (Chapter 11).

Scale and privacy dominate the design. Two million customers cannot be given hardware keys, so authentication relies on synced passkeys with fallbacks and risk-based step-up (Chapters 7 and 8). Personal data must be processed for specified, explicit and legitimate purposes and limited to what is necessary, as data-protection law such as the EU General Data Protection Regulation (GDPR) requires (Article 5) [GDPR]. Those principles apply to employees' data just as much; what differs for customers is the scale, the number of channels and services that collect data, and the fact that customers can leave and take their trust with them. The characteristic risks are account takeover through credential stuffing and phishing, fraud at registration and recovery, and correlation of customers' activity across services (Chapter 51).

### 3.4.3 Partner identity

Partner identities belong to people employed by another organization — at Enterprise One, the staff of 500 partner organizations — who need access to the enterprise's systems: a supplier's staff using a procurement portal, a broker's agents using a lending portal. The **partner is the authoritative source**: it hires and terminates those people and, in a federated design, authenticates them at its own identity provider. Enterprise One relies on the partner's assertion, received from the partner's identity provider (IdP) through a federation broker (C-06), and on a contract that sets minimum authentication strength and requires timely offboarding (Chapters 17 and 48).

The characteristic risk is a gap between the two organizations' lifecycles: a person leaves the partner but retains access, because the partner did not tell Enterprise One or because a local fallback account was created outside the federation. Assertions should carry the authentication context, and Enterprise One provisions partner accounts with the System for Cross-domain Identity Management (SCIM) where partners support it, so that deprovisioning at the partner propagates (Chapter 19).

### 3.4.4 Privileged identity

Privilege is the ability to change other identities, policies, keys or infrastructure. It is an *attribute*, but this book treats a **privileged identity** as a separate *account*, because the safest way to protect privilege is to keep it off the account a person uses for email, browsing and collaboration. NIST SP 800-53 requires that users of accounts *or roles* with access to security functions use non-privileged accounts *or roles* when performing other functions (AC-6(2)) [NIST-SP-800-53r5]. The control therefore allows a change of role to serve; Enterprise One chooses the stricter design of a separate account, because it keeps the privileged credential off the device and session used for everyday work.

At Enterprise One, about 300 administrators have a dedicated privileged identity in addition to their workforce identity. It authenticates only with hardware security keys at authentication assurance level 3 (AAL3), holds little or no standing privilege, and gains administrative rights through just-in-time elevation in the privileged access management (PAM) platform (C-13), with approval, time limits and session recording (Chapter 43). The characteristic risks are standing privilege, privilege attached to everyday accounts, and theft of administrative sessions.

### 3.4.5 Application identity

An application identity is the **registration of software with an identity provider or authorization server**: an OAuth client or OpenID Connect (OIDC) relying party, or a SAML service provider. It answers "which application is asking for tokens?" rather than "which process is running?". OAuth distinguishes *confidential* clients, which can authenticate to the authorization server with a credential they keep secret, from *public* clients, such as browser and native apps, which cannot [RFC6749 §2.1]. Clients may be registered by administrators or dynamically [RFC7591].

Enterprise One registers each of its 300 internal applications and every external client in an application registry with an accountable owner (LF-07). Confidential clients authenticate with asymmetric keys — the `private_key_jwt` method of OpenID Connect [OIDF-OIDC-CORE], which uses the JSON Web Token (JWT) client authentication profile of RFC 7523 [RFC7523], or mutual Transport Layer Security (TLS) [RFC8705] — rather than shared client secrets (Chapters 13 and 14). RFC 7523's rules for the `aud` value of such assertions were tightened in November 2026 by RFC 10070, which requires the authorization server's issuer identifier as the sole audience [RFC10070]; Chapter 14 follows it. The characteristic risks are leaked client secrets, over-scoped consent granted to a client, and *forgotten registrations* that keep their credentials and permissions long after anyone reviewed them — the pattern of the legacy test OAuth application with elevated access that was abused in the Midnight Blizzard incident (Chapter 1).

Note that a modern application usually has *two* identities: its registration (application identity) and the identity of the workload that runs it. They have different lifecycles — a registration outlives any single deployment — and should not be confused.

### 3.4.6 Service accounts

A service account is an **account record created for software in an identity store**: a directory account under which a Windows service runs, a database login used by a reporting job, an integration user in a SaaS tenant, a Kubernetes ServiceAccount object in a cluster. It is defined by what it is — an account for software — not by how its credential is managed, and its credential maturity varies widely.

At the bottom of the scale, the account looks like a user account, and that is its weakness: its password or key is set by someone, stored somewhere the software can read it, and often never changed. Ownership, if it is recorded at all, is usually an optional field that nobody maintains, so the identity store cannot say which team needs the account or whether it is still needed.

Platforms have raised the floor where they can. In Active Directory, group Managed Service Accounts (gMSAs) let the domain manage the password: the domain controller computes it from a key provided by the Key Distribution Service (KDS) and the account's attributes, and authorized hosts retrieve it automatically, so no administrator handles it [MS-GMSA]. That moves the secret rather than removing it: the KDS root key is a domain-wide secret, and any principal allowed to retrieve a gMSA's password can impersonate it, so both are high-value assets under Enterprise One's key-custody principle (AP-09, Chapter 44). Microsoft also offers delegated Managed Service Accounts (dMSAs) [MS-SVC-ACCOUNTS]. At the top of the scale, Kubernetes and some cloud platforms issue short-lived, platform-verified credentials to the workloads that run as a service account; the identity those workloads present is classified in this book as a workload identity (Section 3.4.9), while the account record remains a service account.

Payment-card rules recognize the risk: the Payment Card Industry Data Security Standard (PCI DSS) v4.0.1, Requirement 8.6, addresses the management of system and application accounts, including preventing their interactive use except in exceptional circumstances and forbidding hard-coded passwords for accounts that can be used for interactive login [PCI-DSS-4.0.1].

The characteristic risks of service accounts with administered secrets are exactly those the OWASP list names: secrets that never expire (NHI7), accounts shared across applications (NHI9) and environments (NHI8), humans signing in as the service account (NHI10), and accounts left behind when their purpose ends (NHI1) [OWASP-NHI-2025]. Enterprise One's policy (AP-04) is to move software to workload identity wherever the platform allows, and to give every remaining service account an owner, a review date and the highest credential maturity its platform supports (Chapters 29 and 35).

### 3.4.7 Machine identity

This book uses *machine identity* narrowly, for **hosts**: servers and operating-system instances, physical or virtual. In a Windows domain each joined computer has a computer account and Kerberos keys in Active Directory (C-02); in most estates each server also holds an X.509 certificate from a private certificate authority (CA), used for TLS and for authenticating to management services. Enterprise One's 2,000 on-premises servers are tracked in the configuration management database (CMDB) and receive certificates from its private public key infrastructure (PKI, C-25), and on-premises workloads that call AWS use those certificates through IAM Roles Anywhere (C-24, Chapter 33).

The characteristic risks are operational as much as adversarial. Expired certificates cause outages, which is why certificate lifetimes, renewal automation and inventory matter (Chapters 31 and 35); and the certificates of decommissioned hosts are left valid, so a private key copied from a retired server's disk remains usable. Where a host has a TPM, keeping its private key non-exportable in the TPM reduces the second risk — the key cannot be copied from disk — but does not remove it: the key can still be used in place while the host runs, and a retired host whose TPM was not cleared still holds it. Revocation and TPM clearing at decommissioning remain necessary. A host whose key is in a TPM is still a machine identity; hardware protection is a property of its credential.

### 3.4.8 Device identity

A device identity identifies a **physical endpoint** — laptop, phone, network appliance, sensor. The strongest device identities use keys bound to the hardware; cheaper devices may hold keys in ordinary storage, which is a weaker credential maturity, not a different type. IEEE 802.1AR-2018 defines Secure Device Identifiers: an Initial Device Identifier (IDevID) installed by the manufacturer and protected from modification, and locally significant device identifiers (LDevIDs) that the operating organization creates, each cryptographically bound to the device [IEEE-802.1AR-2018]; an amendment adding the Module-Lattice-Based Digital Signature Algorithm (ML-DSA) has been approved and is in pre-publication editing. On general-purpose endpoints the equivalent is a certificate whose private key is generated in a TPM or secure enclave and issued by the organization's unified endpoint management (UEM) service (C-31). Enterprise One manages about 17,000 devices.

Device identity is distinct from the identity of the person using the device and from the workloads running on it, but it feeds both: Enterprise One's conditional-access policies require a compliant, attested managed device for workforce sign-in, and network access control admits devices by certificate (Chapter 31A). Attestation lets a device prove not only *which* device it is but *what state* it is in: the IETF's RATS architecture defines the roles and flows of attestation [RFC9334], and the Entity Attestation Token (EAT) defines a token format for the evidence [RFC9711]. The characteristic risks are keys extracted from devices without hardware protection, lost or stolen devices, and posture that drifts after enrollment.

### 3.4.9 Workload identity

A workload identity is an **identifier for running software, issued by a workload identity platform after it verifies the workload**. Instead of reading a stored secret, the workload proves where and how it is running — which Kubernetes namespace and service account, which cloud instance or function, which continuous integration (CI) job — and the platform issues it a short-lived credential. Three mechanisms dominate:

- **SPIFFE.** A workload's identity is a URI of the form `spiffe://trust-domain/path`, where the trust domain names the trust root of the issuing system and the path identifies the workload [SPIFFE-ID]. The SPIFFE Runtime Environment (SPIRE) attests the workload and issues SPIFFE Verifiable Identity Documents (SVIDs). The SPIFFE ID specification lists three document types: X.509-SVIDs, JWT-SVIDs and WIT-SVIDs, the last an incubating profile of the WIMSE workload identity token, which is itself still an Internet-Draft. Enterprise One's production trust domain is `prod.enterprise-one.example` (Chapter 32).
- **Kubernetes service accounts.** Pods receive bound service account tokens obtained through the TokenRequest API and mounted as projected volumes; the kubelet renews them before they expire. Since Kubernetes v1.24, Kubernetes no longer generates long-lived, Secret-based tokens automatically [K8S-SA]. Expiry is shorter on paper than in practice: by default the upstream API server extends tokens injected at admission to a validity of up to one year (the `--service-account-extend-token-expiration` option) [K8S-APISERVER], and Amazon EKS documents a 90-day extended period, annotating requests that use tokens older than an hour [AWS-EKS-SA]. Chapter 33 shows how to shorten this.
- **Cloud platform identities.** On AWS, Amazon Elastic Kubernetes Service (EKS) Pod Identity and IAM Roles for Service Accounts (IRSA, C-23) exchange a workload's platform credential for temporary AWS Security Token Service (STS) credentials of an IAM role, on-premises workloads use IAM Roles Anywhere with certificates (C-24), and CI pipelines present OpenID Connect tokens issued by the CI platform (C-33) to obtain cloud credentials without stored keys (Chapter 33).

The WIMSE architecture draft generalizes these: a *trust domain* is a logical grouping of systems that share security controls and policies, a *workload identifier* names a workload uniquely within it, and *workload identity credentials* — X.509 certificates or workload identity tokens, usually bound to a private key — carry that identifier [I-D.wimse-arch]. The WIMSE documents remain Internet-Drafts.

Workload identity is the target state for most non-human principals at Enterprise One (AP-04), which runs 200 microservices plus its cloud workloads and CI/CD pipelines on it. Its advantage is **no long-lived stored secret**: credentials are nominally short-lived, renewed automatically, and created and destroyed with the deployment — although, as the Kubernetes example shows, how long a platform actually *accepts* them must be checked. It is *not* free of secrets. STS session credentials, JWT-SVIDs, Kubernetes tokens and CI tokens are bearer credentials that anyone who copies them can replay until they expire, and an X.509-SVID is only as safe as its private key. The controls therefore still matter: short lifetimes enforced in practice, audience restriction, sender-constrained tokens where supported, hardening of instance metadata services, keeping tokens out of logs, and monitoring for use from unexpected places (Chapters 14, 30 and 33). The other characteristic risks come from bypassing workload identity — a stored secret used "temporarily" — and from coarse mapping, where many workloads share one identity or one cloud role.

### 3.4.10 API identity

An API is usually thought of as something that is *called*, not as a principal. It needs an identity nonetheless, because tokens must say which API they are for. In OAuth terms an API is a protected resource served by a resource server. A client can name the resource it wants a token for using a resource indicator [RFC8707]; the authorization server should then audience-restrict the token to that resource, using the identifier or a value mapped from it, and the API must reject tokens whose audience is not its own (Chapter 2, Section 2.9.2). A protected resource can publish metadata about itself — its identifier, the authorization servers that can issue tokens for it, the scopes it supports — at a well-known location defined by RFC 9728 (April 2025) [RFC9728].

The API also authenticates to its callers, usually with a TLS server certificate. Enterprise One's 100 external APIs are recorded in an API catalogue with their resource identifiers and owners (Chapter 45). The characteristic risks are tokens accepted for the wrong audience and *shadow APIs* that exist outside the catalogue and therefore outside its policies.

### 3.4.11 AI agent identity

An AI agent is software that **decides which actions to take**, using tools and data, on behalf of a person or organization. That combination is what makes it different. Like a workload, it is software and should have its own platform-asserted identity. Unlike most workloads, it acts *for* someone, with authority that should be bounded by what that person or organization may do and by what the task requires, and its choice of actions can be influenced by the content it processes.

This book therefore models an agent identity as **two things together**: the agent's own identity, and a delegation from the person or organization it acts for, carried in a token in which the issuer names both the subject and the actor (OAuth 2.0 Token Exchange, RFC 8693 [RFC8693]; Chapter 2, Section 2.5.2). Enterprise One's principle AP-11 forbids the shortcut of giving an agent a user's credentials: an agent with a user's password or refresh token is indistinguishable from the user and holds all of the user's authority.

Enterprise One has three agent populations, and the model applies to each differently:

- **Internal assistant agents** run on Enterprise One's agent runtime (C-35), have their own SPIFFE workload identity, and obtain short-lived delegated tokens for an employee from the token exchange service (C-17).
- **The customer-facing support agent** has its own workload identity and, in each session, a delegated token issued through the customer identity plane and C-17 with the customer's consent.
- **Partner-operated agents** run in the partner's environment. To Enterprise One they are the partner organization's OAuth clients, registered on the machine-to-machine (M2M) authorization server (C-07) during partner onboarding, carrying claims that identify the agent; the delegation is organization-level, set by contract and client permissions, rather than a per-user token. Because those agent-identifier claims are asserted by the partner rather than by an Enterprise One issuer, they are not an authenticated actor in the sense of Chapter 2, Section 2.5.2: Enterprise One authenticates the partner's client, and accountability for which partner agent acted is contractual.

Standards for agent identity are not settled. NIST's NCCoE published *Accelerating the Adoption of Software and Artificial Intelligence Agent Identity and Authorization* as a concept paper, an initial public draft for comment, in February 2026 [NIST-NCCOE-AGENT-2026]. The Model Context Protocol (MCP) defines an optional, OAuth-based flow by which an MCP client obtains tokens to call an MCP server on behalf of a resource owner [MCP-2026-07-28]; it does not define agent identity itself. Chapters 52 and 52A treat both in depth. The characteristic risks are over-broad delegation, injected instructions that turn the agent into a confused deputy, and agents holding user credentials.

### 3.4.12 Decentralized identity

Decentralized identity is best understood as a **trust model** rather than a population. In the models of the previous sections, an organization creates the identifier and holds the record. In a decentralized model, the subject holds identifiers and credentials in a wallet and presents them; verifiers check them against the issuer's keys without contacting the issuer each time. The building blocks are World Wide Web Consortium (W3C) Decentralized Identifiers (DIDs) — DID v1.0 is a W3C Recommendation (July 2022) [W3C-DID-1.0], and DID v1.1 reached Candidate Recommendation in March 2026 [W3C-DID-1.1] — and verifiable credentials in formats such as the W3C Verifiable Credentials Data Model 2.0 [W3C-VCDM-2], credentials based on Selective Disclosure for JWTs (SD-JWT) and ISO mobile documents, issued and presented with the OpenID for Verifiable Credentials protocols (Chapters 49–51).

The model is moving from pilots into regulation. The amended EU regulation on electronic identification, authentication and trust services (eIDAS) requires each Member State to provide at least one European Digital Identity Wallet within 24 months of the entry into force of the relevant implementing acts [EU-2024-1183]. The core implementing acts under Articles 5a(23) and 5c(6), including Implementing Regulations (EU) 2024/2979 and 2024/2981, entered into force on 24 December 2024 [EU-2024-2979], which places the deadline on 24 December 2026. Regulated private relying parties must accept the wallets, at the user's voluntary request, no later than 36 months after the same acts (Chapter 50).

For Enterprise One, decentralized identity is an *option for customers* at onboarding: a customer may prove attributes by presenting wallet credentials to the verifier (C-36) instead of uploading documents. The customer remains a consumer identity; what changes is who issues and holds the credential. The characteristic risks are managing trust in many issuers, checking revocation and status, and correlation of a holder's presentations across verifiers.

### 3.4.13 Architecture: identity types and the planes that issue them

Each identity type is issued and governed by a specific part of the architecture, and crosses specific trust boundaries. Figure 3.2 maps Enterprise One's types to their issuers.

```mermaid
flowchart LR
    subgraph HUM["Human identity types"]
        WF["Workforce"]
        PR["Privileged"]
        CU["Consumer"]
        PA["Partner"]
    end
    subgraph NHI["Non-human identity types"]
        APP["Application"]
        SA["Service account"]
        MA["Machine (host)"]
        DE["Device"]
        WL["Workload"]
        API["API (resource)"]
    end
    AG["AI agent"]
    DC["Wallet credentials (decentralized model)"]
    subgraph ISS["Issuers and authoritative sources at Enterprise One"]
        HR["HR system C-12 and identity governance C-11"]
        WIDP["Workforce IdP C-01 and PAM C-13"]
        AD["Active Directory C-02"]
        CIAM["Customer IdP C-03"]
        BRK["Partner broker C-06"]
        M2M["M2M authorization server C-07"]
        REG["Application and API registries"]
        PKI["Private PKI C-25"]
        UEM["UEM C-31"]
        WIP["SPIRE C-22, EKS Pod Identity and IRSA C-23, IAM Roles Anywhere C-24, AWS STS C-10, CI OIDC C-33"]
        TX["Token exchange C-17"]
        VER["Credential verifier C-36"]
    end
    EXT["External credential issuers"]
    HR --> WF
    HR --> PR
    WIDP --> WF
    WIDP --> PR
    CIAM --> CU
    BRK --> PA
    REG --> APP
    REG --> API
    AD --> SA
    AD --> MA
    PKI --> MA
    UEM --> DE
    WIP --> WL
    WIP --> AG
    TX -- "delegated tokens" --> AG
    M2M -- "partner agents as clients" --> AG
    EXT --> DC
    VER -. "verifies" .-> DC
    DC -. "presented by" .-> CU
    HR -. "owner of record for every non-human type" .-> NHI
```
<!-- html-figure: ch03-mmd-1 -->

*Figure 3.2 — Which part of Enterprise One issues or governs each identity type. Workforce, customer and partner identities live in separate planes (AP-02), with privileged accounts in the workforce plane behind PAM; non-human types are issued by Active Directory, registries, the PKI, device management and workload identity platforms; Enterprise One's agents combine a workload identity with delegated tokens, while partner-operated agents arrive as partner OAuth clients. Every non-human identity has an owner of record linked to the HR system.*

Three architectural consequences follow.

**The type determines the plane.** Workforce, consumer and partner identities live in separate planes with separate administrators, keys and logs, so that a compromise in one does not become a compromise in another (AP-02, Chapter 57); privileged identities are separate accounts in the workforce plane, guarded by PAM.

**One entity, several identities.** A developer has a workforce identity and a privileged identity. The payments service has an application identity (its OAuth client), a workload identity (its SPIFFE ID) and possibly a cloud role. The customer-facing agent has a workload identity and, in each session, a delegation from a customer. Governance must link these identities to the entity and to an owner, while authentication and authorization keep them distinct. Figure 3.3 helps classify each identity separately.

**Assurance is established differently by type.** For people, confidence comes from identity proofing and authenticator strength, measured as IAL and AAL (Chapter 2, Section 2.4.11). For non-human principals, the equivalent questions are *who approved this registration* and *what evidence did the platform verify before issuing the credential* — registration review and attestation (Chapters 31A and 32). NIST SP 800-63-4 defines its assurance levels for natural persons and states that it does not explicitly address machine-to-machine authentication, Internet of Things devices or API access on behalf of subjects [NIST-SP-800-63-4]; this book therefore does not apply IAL, AAL or FAL to non-human identities.

### 3.4.14 Assurance by identity type

*Table 3.3 — How confidence is established for each family of types*

| Family | Assurance question | Mechanism | Measured as |
|---|---|---|---|
| Workforce, privileged | Is this the person human resources (HR) hired, and are they present now? | Identity proofing at hiring; phishing-resistant authenticators | Identity and authentication assurance levels (IAL, AAL; NIST SP 800-63-4) |
| Consumer | Is this the person who registered, and for regulated products, the person they claim to be? | Proofing for regulated products; passkeys; risk-based step-up | IAL per product, AAL per transaction |
| Partner | Did the partner authenticate this person as contracted? | Federation with authentication context; contract | Federation assurance level (FAL), asserted AAL |
| Application, service account | Who approved this registration, and does the software hold the registered key? | Registration review; client authentication | Registration policy; client authentication method |
| Machine, device | Is this the enrolled hardware, in an acceptable state? | Hardware-bound keys; attestation | Attestation evidence and posture |
| Workload | Is this the software the platform says it is? | Platform attestation; short-lived credentials | Attestation policy (selectors) |
| AI agent | Which agent is this, and who delegated what to it? | Workload attestation plus delegation; for partner agents, client authentication plus contract | Attestation plus delegation scope |
| Decentralized | Did a trusted issuer issue this, and is the presenter the holder? | Issuer signature; holder binding; status check | Issuer trust framework |

## 3.5 End-to-end flows

### 3.5.1 Lifecycle by identity type

Chapter 2 defined fourteen lifecycle steps for every identity. What differs by type is the **trigger** for each step and **who owns** it. Table 3.4 summarizes creation and termination, the two steps most often missed.

*Table 3.4 — Who creates and who ends each identity type*

| Type | Creation is triggered by | Termination is triggered by | Common failure |
|---|---|---|---|
| Workforce | HR hire event | HR termination event | A target system is not connected to provisioning |
| Consumer | The customer registering | The customer closing the account, or inactivity policy | Dormant accounts with reused passwords |
| Partner | Partner onboarding and the partner's IdP | The partner's leaver process; contract end | The partner does not deprovision |
| Privileged | Role assignment approved in identity governance and administration (IGA) | Role removal; the person's leaver event | Privileged accounts survive the person |
| Application | Application onboarding | Application decommissioning | Registration and its credentials outlive the app |
| Service account | A team's request | The owner's decision — if an owner exists | No owner, so no termination |
| Machine | Server provisioning | Decommissioning | Certificate and computer account left valid |
| Device | Device enrollment | Device retirement or loss | Lost device not revoked |
| Workload | Deployment | Undeployment | Registration entries and roles left behind |
| API | API publication | API retirement | Shadow and zombie APIs |
| AI agent | Agent registration; per-task delegation | Agent retirement; delegation expiry | Standing delegations |
| Decentralized | Issuer issues a credential | Issuer revokes or credential expires | Verifiers do not check status |

The pattern is clear: types whose termination depends on an event in an authoritative source (HR, the platform's deployment system) are retired reliably when that source is integrated; types whose termination depends on a person remembering — service accounts, application registrations — accumulate. Every non-human identity at Enterprise One therefore has an **owner of record**: a person accountable for it, linked to the HR system, so that the owner's own leaver event triggers a review of everything they own (Chapters 29 and 41).

### 3.5.2 Classifying a principal

Classification follows a short decision tree. Interactive Figure 3.3 walks through it; the static version is shown here.

```mermaid
flowchart TD
    q1{"Is the identity you are classifying used by a person, signing in for themselves?"}
    q2{"Who established the identity?"}
    q3{"Is this the account the person uses for administrative tasks?"}
    q4{"Does it decide which actions to take, on behalf of a person or organization (for example, an agent built on a language model)?"}
    q5{"Is this identity the host's own identity, such as the computer account or host certificate of a server or operating-system instance, rather than a session issued to software running on it?"}
    q6{"Is this identity the device's own identity, such as the certificate of a laptop, phone, appliance or sensor?"}
    q7{"Is this identity a registration with an identity provider or authorization server (an OAuth client or SAML service provider)?"}
    q8{"Is this identity a resource identifier that tokens are issued for (an audience), rather than something that calls?"}
    q9{"Is it an identifier for running software issued by a workload identity platform after verifying the workload?"}
    q1 -- "Yes" --> q2
    q1 -- "No, it is used by software or hardware" --> q4
    q2 -- "Enterprise One, because the person works for it" --> q3
    q2 -- "Enterprise One, because the person is a customer" --> r_consumer["Consumer"]
    q2 -- "The person's own employer, a partner organization" --> r_partner["Partner"]
    q2 -- "An issuer the person chose, they present it from their own wallet" --> r_decentralized["Decentralized"]
    q3 -- "Yes" --> r_privileged["Privileged"]
    q3 -- "No, their everyday account" --> r_workforce["Workforce"]
    q4 -- "Yes" --> r_agent["AI agent"]
    q4 -- "No" --> q5
    q5 -- "Yes" --> r_machine["Machine (host)"]
    q5 -- "No" --> q6
    q6 -- "Yes" --> r_device["Device"]
    q6 -- "No" --> q7
    q7 -- "Yes" --> r_application["Application"]
    q7 -- "No" --> q8
    q8 -- "Yes" --> r_api["API (resource)"]
    q8 -- "No" --> q9
    q9 -- "Yes" --> r_workload["Workload"]
    q9 -- "No, it is an account record created for software in a directory, database, SaaS tenant or cluster" --> r_service["Service account"]
```
<!-- html-figure: ch03-classify -->

*Figure 3.3 — Decision tree for classifying one identity. Classify each identity of an entity separately: the payments service's SPIFFE ID is a workload identity, its OAuth client registration an application identity, and its resource identifier an API identity.*

Three rules keep classification honest. First, **classify identities, not entities**: one entity can and usually does have several identities. Second, **classify the identity, not the thing it runs on**: a role session issued to software on a server is a workload identity, even though the server also has its own machine identity. Third, **record credential maturity alongside the type**: a microservice that authenticates with a stored password in a directory account is using a service account at the lowest maturity, and recording that is what reveals the gap between it and the workload identity it should have.

### 3.5.3 One service, several identities: a complete walkthrough

Figure 3.3's caption says that the payments service has a workload identity, an application identity and an API identity. This walkthrough follows all three through the lifecycle, naming the component that acts at each step (flows AF-09, AF-10, AF-12).

1. **Creation, with an owner.** The payments team registers `payments-api` in the service catalogue with an owner of record — a named engineer whose record lives in the HR system C-12 — and a data classification. Without the owner, nobody will ever be asked to retire what follows (INV-01 in Listing 3.1).
2. **Registration (the non-human equivalent of proofing).** The platform team reviews the request and creates a SPIRE registration entry at C-22: the SPIFFE ID `spiffe://prod.enterprise-one.example/ns/payments/sa/payments-api` is issued only to pods in namespace `payments` running under the Kubernetes service account `payments-api` in the production clusters C-20 (Chapter 32). In parallel, the API's resource identifier is registered at the customer authorization server C-03 so that tokens can name it as their audience — an **API identity**.
3. **Credential issuance — workload identity.** When a pod starts, the SPIRE agent on its node attests it against the entry's selectors and delivers a short-lived X.509-SVID over the Workload API (AF-09). Nothing is stored in an image or a configuration file.
4. **Credential issuance — cloud role session.** The same pod needs AWS KMS. EKS Pod Identity C-23 exchanges the pod's Kubernetes service-account identity for temporary credentials of an IAM role from AWS IAM/STS C-10 (AF-10, Chapter 33) — a second workload identity of the same entity, in a different trust domain (TB-5).
5. **Application identity.** The payments service also calls a partner's API as an OAuth client; that registration, with its public key for Private Key JWT, is an **application identity** with its own owner and rotation schedule (Chapters 14, 34).
6. **Use.** A request from the API gateway reaches `payments-api` carrying a customer's access token whose audience is the payments API identity; the service calls `ledger` over mTLS, presenting its X.509-SVID, and the service mesh C-21 admits the call by SPIFFE ID (AF-12, AZ-06). Three kinds of identity, three verifiers: C-18 checks the API audience, C-21 checks the SVID, AWS checks the role session.
7. **Rotation.** SVIDs rotate automatically within hours; role-session credentials expire on their own; the partner client key rotates on the schedule its owner set. Only the last depends on a person.
8. **Termination.** The service is retired. Undeploying it stops SVID and role-session issuance — but the SPIRE entry, the IAM role, the API registration at C-03 and the partner client registration all remain until someone removes them. Enterprise One's decommissioning checklist removes each, with the owner signing off, and the inventory records the identity as terminated.

**Failure branch — the orphan.** The owner leaves Enterprise One. Her HR leaver event disables her own accounts (Chapter 19), but nothing in steps 2–5 refers to her account, so the service's identities keep working. The next inventory run of Listing 3.1 raises INV-02 ("owner has left; reassign ownership or retire the identity") for each of the four records. If nobody acts, the partner client key — the only long-lived credential among them — is now unowned: nobody will rotate it, and nobody will notice if it leaks (NHI1:2025 Improper Offboarding). The control is the owner link itself: the owner's leaver event should have triggered a review of everything she owned (Section 3.5.1), with reassignment tracked in the IGA platform C-11; INV-02 is the backstop that catches the review that was missed (Chapters 29, 41).

## 3.6 Failure modes

### 3.6.1 How identity typing fails in practice

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Orphaned non-human identities | Owner leaves; nobody inherits the service account | Credentials live for years unreviewed | Owner field required; leaver process reassigns or disables |
| Misclassified accounts | A shared mailbox or bot runs under a workforce account | Joiner/mover/leaver and MFA policy misapplied | Classification at creation; periodic inventory reconciliation (Listing 3.1, Section 3.10.1) |
| Privileged drift | Ordinary accounts accumulate admin rights | Privileged identities without privileged controls | Separate privileged accounts; just-in-time elevation (Chapter 43) |
| Agent identity reuse | AI agents run with a user's token | Unaccountable, over-privileged actions | Distinct agent identity with delegated scope (Chapter 52) |
| Inventory gaps | Identities created outside the IdP (cloud consoles, SaaS) | Unknown credentials | Discovery from cloud and SaaS APIs feeding the inventory |

*Table 3.5 — How identity typing fails in practice.*

### 3.6.2 Common mistakes and anti-patterns

- Calling every non-human identity a "service account", and governing them all the same way.
- Treating platform-issued workload tokens as if they could not be stolen.
- Creating a directory account with a password for a workload that runs on a platform able to issue it a short-lived identity.
- Sharing one non-human identity across services, environments or teams.
- Letting administrators sign in as service accounts to "fix things".
- Granting administrative privilege to everyday workforce accounts.
- Treating an application registration and its runtime workload as the same identity.
- Registering an AI agent as an ordinary service account, losing the fact that it acts for someone, or giving it a user's credentials.
- Running consumer identities in the workforce directory, or workforce identities in the customer platform.
- Treating "decentralized identity" as a separate user population instead of a way existing populations present credentials.

## 3.7 Trade-offs

### 3.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| One directory or several | Single directory with types · separate planes per population | Separate planes for workforce, customer and workload; shared governance | Integration and correlation effort |
| Partner access | Federate from partner IdP · local partner accounts | Federation when the partner has an IdP and joiner/leaver discipline | Trust in the partner's lifecycle |
| Privileged identity model | Separate admin accounts · elevation of normal accounts | Separate accounts plus just-in-time elevation | Users juggle two accounts |
| Workload credentials | Static secrets · workload identity federation · SPIFFE | Federation or SPIFFE wherever the platform supports it | Platform dependency |
| AI agent identity | User token pass-through · own identity with delegation | Own identity with delegation, always | New issuance and audit plumbing |

*Table 3.6 — Design decisions — Types of Digital Identity.*

### 3.7.2 When not to use it

A twelve-type taxonomy is a tool for governance: it decides which lifecycle, owner and controls apply to an identity. It is the wrong tool in some places:

- **As the authorization model.** "Is a workload" or "is a partner" is a poor permission. Two workloads of the same type need different access; a type check grants all of them the union. Authorize on the specific identity and its entitlements (Part IV); use the type only to choose which policies and lifecycle apply.
- **Forcing every identity into exactly one box when the entity is the unit you manage.** For a small estate with a handful of services, keeping a separate record for a service's SPIFFE ID, its OAuth client and its API audience is bookkeeping with little return. Record the entity with its credentials listed, and split into separate identity records when the credentials start to have different owners or lifecycles — typically when a second team or a second environment appears.
- **"Non-human identity" as one category with one policy.** The NHI label is useful for risk reporting (OWASP NHI Top 10) but hides opposite cases: a platform-attested workload with a one-hour SVID and a ten-year API key in a SaaS tenant need opposite treatments. Classify to the specific type of Section 3.4 before choosing controls.
- **Treating "decentralized identity" or "AI agent" as a separate population with its own IdP.** A wallet credential is a way an existing customer presents evidence (Chapter 50); an agent is a principal acting for someone in an existing population (Chapter 52). Building parallel identity silos for them recreates the integration problems the planes of AP-02 were meant to bound.

The taxonomy has no safe "skip it" case once non-human identities outnumber people, which at Enterprise One they do by an order of magnitude; the honest cost is the inventory effort of Listing 3.1, which must be fed from cloud, SaaS and cluster APIs or it will describe only what was already known.

## 3.8 Production reality

### 3.8.1 Enterprise architecture patterns

- **Separate planes for separate human populations.** Workforce, customer and partner identities are issued by separate systems (AP-02); privileged identities are separate accounts within the workforce plane, protected by stronger authentication and elevation.
- **Platform-issued identity for software.** Workloads, pipelines and agents obtain short-lived credentials from the platform after attestation, rather than reading stored secrets (AP-04). Service accounts are the exception that must be justified.
- **One identity per workload, per environment.** Each workload has its own identity in each trust domain; identities are not shared between services or between production and non-production.
- **Owner of record for everything non-human.** Every non-human identity links to an accountable person and to the record in its authoritative source.
- **Agents as their own identity plus delegation.** Agents never hold user credentials. Enterprise One's agents combine a workload identity with a scoped, short-lived delegated token; partner-operated agents act under the partner's client identity and an organization-level delegation set by contract (AP-11).

### 3.8.2 Operations and monitoring

The inventory is an operational system, not a one-off spreadsheet. At Enterprise One it is refreshed from authoritative sources daily and on events (HR leaver, undeployment, agent retirement); findings like those of Listing 3.1 feed the governance queue (Chapter 42) and detections (Chapter 53). Useful operational measures, by type, include: the proportion of non-human identities with an active owner; the number of static secrets older than policy; the number of identities used in more than one environment; interactive sign-ins to non-human identities; and, for workloads, the share of service-to-service calls authenticated with platform-issued credentials rather than secrets.

## 3.9 Security

### 3.9.1 Security threat model

*Table 3.7 — Threats that differ by identity type*

| Type | Dominant threat | Primary controls | Chapters |
|---|---|---|---|
| Workforce | Phishing and social engineering of authentication and recovery | Phishing-resistant authenticators; recovery at enrollment assurance | 8, 11 |
| Consumer | Account takeover at scale; registration fraud | Passkeys; risk-based authentication; fraud detection | 7, 8, 53 |
| Partner | Lifecycle gap between organizations | Federation with SCIM deprovisioning; contractual offboarding; access reviews | 17, 19, 48 |
| Privileged | Theft or misuse of standing administrative power | Separate accounts; AAL3; just-in-time elevation; session recording | 43 |
| Application | Leaked client credentials; abandoned registrations | Asymmetric client authentication; owners; registration reviews | 13, 14, 29 |
| Service account | Long-lived shared secrets; human use | Replacement by workload identity; managed passwords; owners | 29, 35 |
| Machine | Stolen or unrevoked host keys; expiry outages | Hardware-protected keys; automated renewal; revocation on decommission | 31, 35 |
| Device | Key extraction; lost devices | Hardware-bound keys; attestation; revocation on loss | 31A |
| Workload | Theft and replay of platform-issued tokens (metadata-service abuse, tokens in logs); bypass with stored secrets; coarse identity mapping | Short enforced lifetimes; audience restriction; sender-constraint where supported; metadata-service hardening; per-workload identities; no static secrets | 14, 30–33 |
| API | Tokens accepted for the wrong audience | Audience validation; resource indicators; catalogue | 45 |
| AI agent | Confused deputy via injected instructions; over-broad delegation; partner agents with organization-wide client permissions | Delegation intersected with policy; per-tool authorization; human approval for high-risk actions; narrow partner client scopes | 52, 52A |
| Decentralized | Untrusted issuers; revoked credentials accepted | Issuer trust frameworks; status checking; holder binding | 49–51 |

### 3.9.2 Attack scenarios

**The forgotten integration account.** A reporting integration was set up years ago with a SaaS service account whose password never expires. The project ended, the owner moved teams, and the account stayed active with read access to customer data. An attacker finds the password in an old configuration repository. *Weaknesses:* no owner (NHI1), long-lived secret (NHI7), secret stored in code (NHI2). *Defences:* owner of record with leaver-triggered review; managed or platform-issued credentials; secret scanning (Chapters 29 and 35).

**The shared deployment identity.** One cloud role is used by the deployment pipelines of every application, in both test and production. A compromised test pipeline obtains credentials for the production role. *Weaknesses:* reuse (NHI9), missing environment isolation (NHI8) and a cloud trust policy that accepts any pipeline's OIDC token (insecure cloud deployment configuration, NHI6). *Defences:* one identity per workload per environment; trust policies that bind the role to a specific pipeline and branch (Chapter 33).

**The administrator's everyday account.** An engineer's workforce account holds standing administrative rights in the cloud console. A phishing page relays a one-time code and captures the session. *Weakness:* privilege on an everyday account (INV-09). *Defences:* a separate privileged identity with hardware-key AAL3 authentication and just-in-time elevation (Chapter 43).

**The agent with a user's token.** An internal agent is given an employee's refresh token "to save time". When the employee leaves, the leaver process revokes her sessions and the tokens it knows about, but not the copy in the agent's configuration; the agent keeps acting, and its logs show only the employee as the actor. *Weaknesses:* agent holding user credentials (AP-11), no actor in the audit trail (Chapter 2, Section 2.5.2). *Defences:* agent workload identity plus short-lived delegated tokens naming both principals (Chapters 15 and 52).

## 3.10 Practice

### 3.10.1 Practical implementation: an inventory that knows about types

An identity inventory joins records from many sources — HR, IGA, cloud IAM, the service catalogue, SPIRE, the application and agent registries — into one view with a type, an owner and the credentials each identity holds. Listing 3.1 shows the core of a teaching checker that applies type-aware hygiene rules to such records. It is **teaching code**: in-memory and standard library only. Its thresholds (a 90-day maximum lifetime for static secrets, and dormancy limits of 30 to 90 days by type) are illustrative Enterprise One policy values, not values taken from a standard.

*Listing 3.1 — Status handling and four of the hygiene rules (excerpt of `code/python/e1_identity_inventory/inventory.py` v0.3.1, Python 3.13; `...` marks omitted rules)*

```python
def check(record: IdentityRecord, today: date) -> list[Finding]:
    f: list[Finding] = []
    rid, t = record.identity_id, record.type

    def add(rule: str, severity: str, risk: str, message: str) -> None:
        f.append(Finding(rule, rid, severity, risk, message))

    status = record.status.strip().lower()
    if status not in STATUSES:
        add("INV-00", "high", "Inventory data quality", f"unknown status {record.status!r}; record cannot be assessed")
        return f
    future = [c for c in record.credentials if c.issued > today]
    if future:
        add("INV-00", "medium", "Inventory data quality", f"{len(future)} credential(s) dated in the future; excluded from checks")
    creds = [c for c in record.credentials if c.issued <= today]
    if status != "active":
        # INV-13 Disabling a record does not revoke credentials that work without it (Table 3.4: "left valid").
        live = [c.kind for c in creds if _live(c, today) and c.kind in OUTLIVE_ACCOUNT]
        if live:
            risk = ("NHI1:2025 Improper Offboarding" if t in NON_HUMAN_CALLERS
                    else "Issuer revocation and status (Chapter 50)" if t is IdentityType.DECENTRALIZED
                    else "Leaver process (Chapter 41)")
            add("INV-13", "high", risk, f"{status} identity still holds credentials that work without it: {', '.join(sorted(live))}")
        return f

    live_creds = [c for c in creds if _live(c, today)]
    nhi = t in NON_HUMAN_CALLERS

    ...                                                   # INV-01, INV-02 omitted
    # INV-03 Long-lived static secrets: judged by lifetime, not by age.
    for c in live_creds:
        if nhi and c.kind in STATIC_SECRETS and (c.expires is None or c.expires - c.issued > MAX_STATIC_SECRET_LIFETIME):
            add("INV-03", "high", "NHI7:2025 Long-Lived Secrets",
                f"static {c.kind} " + ("never expires" if c.expires is None else f"is valid for {(c.expires - c.issued).days} days"))
    ...                                                   # INV-04 to INV-06 omitted
    # INV-07 Environment isolation.
    if nhi and {env_class(e) for e in record.environments} == {"prod", "nonprod"}:
        add("INV-07", "high", "NHI8:2025 Environment Isolation", "the same identity is used in production and non-production")
    # INV-08 Humans must not sign in as non-human identities. (Signing in *at* a laptop or server is a
    # human sign-in to the person's own account, not use of the device or host identity.)
    if t in NON_HUMAN_CALLERS - {IdentityType.MACHINE, IdentityType.DEVICE} and record.interactive_logins > 0:
        add("INV-08", "high", "NHI10:2025 Human Use of NHI",
            f"{record.interactive_logins} interactive sign-ins to a non-human identity")
    ...                                                   # INV-09 omitted
    # INV-10 Agents act with their own identity plus delegation, never with a user's credentials (AP-11).
    # A delegated token names the agent as actor and is allowed; a credential of another identity is not.
    if t is IdentityType.AGENT and any(c.subject not in (None, rid) and not (c.kind == "delegated_token" and c.actor == rid)
                                      for c in live_creds):
        add("INV-10", "high", "AP-11 Agents are principals, never proxies of unlimited user power",
            "agent holds another identity's credential instead of a delegated token naming the agent as actor")
    ...                                                   # INV-11, INV-12 omitted
    return f
```

The full module has fourteen rules, INV-00 to INV-13. Each applies only to the identity types for which it is meaningful: rules about secrets and reuse apply to non-human callers, not to API identities (which are audiences) or to wallet credentials (which their human holders present); dormancy thresholds differ by type, new identities get a grace period, and consumer inactivity is left to the customer platform's own policy. Besides those shown, the rules flag missing owners (INV-01), orphans whose authoritative source no longer lists them or whose owner has left (INV-02), stored secrets where the platform offers short-lived federation (INV-04, AP-04), dormant identities (INV-05), reuse across workloads (INV-06), privilege on everyday accounts (INV-09), privileged non-human identities that rest on stored secrets (INV-11; judging whether the privilege itself is excessive, OWASP's NHI5, needs entitlement analysis beyond this checker), and human accounts used by several people (INV-12). Disabling a record is not treated as the end of the matter: a suspended or disabled identity that still holds unexpired credentials that work without the account — certificates, client secrets, API and cloud access keys, SSH keys and refresh tokens — is flagged (INV-13), because they outlive the account record unless they are revoked, and a record whose status cannot be interpreted, or a credential dated in the future, is reported rather than silently skipped (INV-00). The module also records credential maturity for each credential, as its kind and its binding (`credential_maturity`), deriving the binding from the kind when none is given and rejecting impossible combinations such as a key-bound password. Enterprise One inventories each partner-operated agent arrangement as one agent record for the partner's OAuth client, holding the partner's own client credential; the INV-10 exemption applies only to delegated tokens that name the agent as actor. Each finding names the risk it addresses — an OWASP NHI Top 10 entry where one applies [OWASP-NHI-2025], otherwise the Enterprise One principle or chapter that sets the rule. The test suite (`test_inventory.py`) is table-driven: every rule has at least one record that triggers it and one similar record that does not, and every identity type appears in at least one case.

Two design points carry over to production inventories. **Type is a field, not an inference**: the inventory records what each identity is, so that rules can differ by type rather than guess from naming conventions. **Ownership is a link, not a text field**: the owner is a workforce subject identifier, so the owner's leaver event can be joined to everything they own (INV-02).

### 3.10.2 Exercises

1. **Run and extend the inventory checker.** Run the tests in `code/python/e1_identity_inventory/`. Add a rule that flags a device identity whose key is exportable rather than hardware-bound, and decide which existing risk entry, if any, it addresses.
2. **Classify an estate.** List twenty principals in a system you know. Classify each identity with Figure 3.3, and identify every entity that holds more than one identity.
3. **Find the owner.** Choose five non-human identities in an environment you know. For each, can you name an accountable person and the authoritative record that justifies its existence? What happens to it when that person leaves?
4. **Design an agent's identity.** For Enterprise One's customer-facing support agent, specify its workload identity, the delegation it receives from a customer, the actions it may never take, and what its audit records contain.

### 3.10.3 Investigation

Take a public incident involving a non-human credential (for example a leaked CI/CD or SaaS integration token). Classify the identity type, name its owner (or note that none existed), and identify which lifecycle stage — issuance, rotation, review or revocation — failed.

### 3.10.4 Architecture challenge

Enterprise One is about to give 200 AI agents access to customer-service and payment tools. Using the twelve types and Figure 3.3, decide how agents are classified, which plane issues their identities, how their actions are attributed to the delegating user, and what the inventory must record so that an auditor can answer "which agent did this, for whom, under whose authority?"

### 3.10.5 Review questions

1. Name the seven dimensions used in this chapter to distinguish identity types, and give the control each one drives.
2. Distinguish service account, machine identity, workload identity and device identity as this book uses the terms, and explain why credential maturity is recorded separately from type. How do Microsoft, Google Cloud and Kubernetes use "service account"?
3. Why does this book treat a privileged identity as a separate account rather than an attribute? What does NIST SP 800-53 AC-6(2) require, and why does Enterprise One go further?
4. What is the authoritative source for a partner identity, and what lifecycle failure is characteristic of partner identities?
5. Why does an OAuth application usually have two identities, and how do their lifecycles differ?
6. Describe the SPIFFE ID format and what its trust domain and path identify.
7. What changed for Kubernetes service account tokens in version 1.24?
8. How is an AI agent's identity modelled in this book, how does the model differ for partner-operated agents, and which Enterprise One principle forbids giving agents user credentials?
9. Why is decentralized identity described as a trust model rather than a population?
10. List four OWASP Non-Human Identities Top 10 (2025) risks and the inventory rule in Listing 3.1 that addresses each.
11. Why is a platform-issued workload token still a secret, and which controls limit its theft and replay?

## Key takeaways

- Identity types differ in nature, relationship, authoritative source, credential, assurance mechanism, lifecycle trigger and privilege; each difference drives a different control.
- Classify identities, not entities: one person or service usually holds several identities of different types.
- Human types live in separate planes; privileged identities are separate accounts with stronger authentication and no standing privilege.
- Types are defined by what an identity is; credential maturity is recorded separately. Prefer platform-issued, attested, short-lived workload credentials over administered secrets — and remember they are still bearer credentials within their lifetime.
- Every non-human identity needs an owner of record linked to HR, so that it is reviewed when the owner leaves.
- An AI agent is its own identity plus a bounded delegation, never a holder of user credentials; partner-operated agents arrive as the partner's OAuth clients.
- Decentralized identity changes who issues and holds credentials, not which populations exist.

## Further reading

- OWASP, *Non-Human Identities Top 10* (2025 edition) — ten NHI risks with attack scenarios and prevention guidance.
- IETF WIMSE working group, *Workload Identity in a Multi System Environment (WIMSE) Architecture* — the emerging standard vocabulary for workload identity.
- SPIFFE, *SPIFFE ID* specification — a short, precise definition of workload identifiers and trust domains.
- IEEE 802.1AR-2018, *Secure Device Identity* — available at no cost through the IEEE GET Program.
- NIST NCCoE, *Accelerating the Adoption of Software and Artificial Intelligence Agent Identity and Authorization* (concept paper, 2026).

## Official references

Status checked and sources accessed on 2026-11-12. Full entries, with URLs, are in the bibliography.

*Table 3.8 — Official references*

| Key | Reference | Status |
|---|---|---|
| [OWASP-NHI-2025] | OWASP, *Non-Human Identities Top 10*, 2025 edition (NHI1:2025 Improper Offboarding to NHI10:2025 Human Use of NHI) | Community project |
| [I-D.wimse-arch] | Workload Identity in a Multi System Environment (WIMSE) Architecture, draft-ietf-wimse-arch-08, 6 July 2026 | Internet-Draft (work in progress) |
| [SPIFFE-ID] | SPIFFE project, *SPIFFE ID* specification (github.com/spiffe/spiffe, standards/SPIFFE-ID.md) | Project specification (CNCF) |
| [K8S-SA] | Kubernetes documentation, *Service Accounts* and *Managing Service Accounts* (v1.37) | Project documentation |
| [K8S-APISERVER] | Kubernetes documentation, *kube-apiserver* command-line reference, `--service-account-extend-token-expiration` | Project documentation |
| [AWS-EKS-SA] | Amazon EKS User Guide, *Service accounts* (extended token expiry) | Vendor documentation |
| [IEEE-802.1AR-2018] | IEEE Std 802.1AR-2018, *Secure Device Identity*; ML-DSA amendment P802.1AReg approved, in pre-publication editing | IEEE standard |
| [RFC9334] | Remote ATtestation procedureS (RATS) Architecture, RFC 9334, January 2023 | Informational |
| [RFC9711] | The Entity Attestation Token (EAT), RFC 9711, April 2025 | Proposed Standard |
| [RFC6749] | The OAuth 2.0 Authorization Framework, RFC 6749, October 2012 | Proposed Standard |
| [RFC7591] | OAuth 2.0 Dynamic Client Registration Protocol, RFC 7591, July 2015 | Proposed Standard |
| [RFC7523] | JSON Web Token (JWT) Profile for OAuth 2.0 Client Authentication and Authorization Grants, RFC 7523, May 2015 | Proposed Standard (update in RFC Editor queue) |
| [RFC10070] | Updates to OAuth 2.0 JSON Web Token (JWT) Client Authentication and Assertion-Based Authorization Grants, RFC 10070, November 2026 (updates RFC 7521, 7522, 7523, 9126) | Proposed Standard |
| [OIDF-OIDC-CORE] | OpenID Connect Core 1.0 incorporating errata set 2 (§9, client authentication) | OpenID Final |
| [RFC8693] | OAuth 2.0 Token Exchange, RFC 8693, January 2020 | Proposed Standard |
| [RFC8705] | OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens, RFC 8705, February 2020 | Proposed Standard |
| [RFC8707] | Resource Indicators for OAuth 2.0, RFC 8707, February 2020 | Proposed Standard |
| [RFC9728] | OAuth 2.0 Protected Resource Metadata, RFC 9728, April 2025 | Proposed Standard |
| [MS-SVC-ACCOUNTS] | Microsoft Learn, *Understand service accounts* (Active Directory Domain Services) | Vendor documentation |
| [MS-GMSA] | Microsoft Learn, *Group Managed Service Accounts overview* | Vendor documentation |
| [NIST-SP-800-63-4] | NIST SP 800-63-4, *Digital Identity Guidelines*, July 2025 (Scope and Applicability) | NIST Final |
| [NIST-SP-800-53r5] | NIST SP 800-53 Rev. 5, *Security and Privacy Controls for Information Systems and Organizations*, control AC-6(2) | NIST Final |
| [PCI-DSS-4.0.1] | PCI Security Standards Council, *Payment Card Industry Data Security Standard (PCI DSS)* v4.0.1, June 2024, Requirement 8.6 | Industry standard (text confirmed through consistent secondary sources) |
| [GDPR] | Regulation (EU) 2016/679 (General Data Protection Regulation), Article 5 | EU law |
| [NIST-NCCOE-AGENT-2026] | NIST NCCoE, *Accelerating the Adoption of Software and Artificial Intelligence Agent Identity and Authorization*, concept paper, 5 February 2026 | Concept paper, initial public draft for comment (comments closed) |
| [MCP-2026-07-28] | Model Context Protocol specification, revision 2026-07-28 | Published protocol revision (not a standards-body specification) |
| [W3C-DID-1.0] | Decentralized Identifiers (DIDs) v1.0, W3C, 19 July 2022 | W3C Recommendation |
| [W3C-DID-1.1] | Decentralized Identifiers (DIDs) v1.1, W3C, 5 March 2026 | W3C Candidate Recommendation Snapshot |
| [W3C-VCDM-2] | Verifiable Credentials Data Model v2.0, W3C, May 2025 | W3C Recommendation |
| [EU-2024-2979] | Commission Implementing Regulations (EU) 2024/2979 (integrity and core functionalities of European Digital Identity Wallets) and 2024/2981 (certification of wallets), in force 24 December 2024 | EU law |
| [EU-2024-1183] | Regulation (EU) 2024/1183 amending Regulation (EU) No 910/2014 (European Digital Identity Framework), in force 20 May 2024, Article 5a | EU law |
