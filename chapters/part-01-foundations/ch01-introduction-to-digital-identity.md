---
chapter: "1"
title: "Introduction to Digital Identity"
part: "I"
status: COMPLETE
version: 0.5.3
independent_review: "passed 2026-11-21 (delta review of the ten-part restructure)"
standards_checked: 2026-11-12
depth: Focused
omitted_template_sections:
  - "9 Protocol operation, 10 Detailed message exchanges, 11 Data formats: no protocol is owned by this chapter; see Chapters 12-16"
  - "12 Cryptographic foundations: owned by Chapter 4A"
  - "14 Practical implementation, 19 Production deployment, 21 Performance and scalability: introduced as architecture only; implementation begins in Chapter 4 (Lab 01)"
  - "26 Hands-on laboratory: replaced by design exercises (Section 1.10.1); the laboratory environment is introduced in Section 1.2.3.3"
enterprise_one_elements: [AP-01, AP-02, AP-04, AP-08, AP-11, C-01, C-03, C-06, C-15, C-18, C-19, C-22, TB-0, TB-2W, TB-2C, TB-4, TB-7, C-08, C-26, C-38, C-29, AZ-13]
labs: []
revision_note: "0.5.0 retrofits the editorial rules of 2026-11-23 (Section 1.2.1 Where this sits with Figure 1.0 (CD-1); Section 1.5.1 expanded into a numbered walkthrough with a failure branch; Section 1.7.2 When not to use it; Foundations subsections renumbered (1.2.1 to 1.2.2, etc.); 0.4.2 archived in archive/ch01-v0.4.2-rules/); 0.4.2 adds Section 1.2.3 (canonical diagrams, editorial rules of 2026-11-23; 0.4.1 archived in archive/ch01-v0.4.1-pre-canonical/); 0.3.0 addresses the independent review (ch01-independent-review.md); 0.2.0 archived in archive/ch01-v0.2.0/"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 1 — Introduction to Digital Identity

## Chapter overview

Every request that reaches a modern enterprise system carries an answer, explicit or implicit, to three questions: *who or what is asking*, *how do we know*, and *what are they allowed to do*. For most of computing history those answers were supplied by the place a request came from — the terminal in the machine room, the workstation on the corporate network, the server inside the data centre. That proxy has collapsed. Employees work from anywhere, customers arrive through browsers and mobile apps, partners integrate through APIs, software calls software across clouds, and increasingly software *agents* act on behalf of people. The only property that travels with a request through all of these paths is identity.

This chapter explains how digital identity evolved from a password on a time-sharing system to the control plane of enterprise security, why that shift happened, and what a modern identity architecture consists of. It introduces Enterprise One, the regulated financial-services organization whose identity architecture we design, build and operate throughout the book, and it sets out how the remaining chapters are organized. No protocol is specified here; the chapter establishes the vocabulary, the historical context and the architectural frame on which every later chapter builds.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the five overlapping stages in the evolution of digital identity — host-based, network-based, web federation (including passwordless), cloud-native and agentic — and the problem each stage solved and created.
2. Explain why identity has become the *control plane* of enterprise security, and support that explanation with evidence used correctly (stating what each statistic actually measures).
3. Analyse a published identity incident and identify which part of the identity lifecycle — credential, session, token, signing key, recovery process or non-human credential — the attacker exploited.
4. Name the layers of a modern identity architecture and distinguish logical roles from the products that implement them.
5. Describe Enterprise One's populations, principles and trust boundaries at the level needed to follow later chapters.
6. Identify which emerging developments (passkeys, wallets, shared signals, workload identity standards, AI agents, post-quantum cryptography) are already standards and which are still drafts.

## 1.1 Why

### 1.1.1 The problem: trust has lost its anchor

A security architecture needs something to anchor trust. Historically the anchor was *location*: a request from inside the network perimeter was presumed legitimate enough to be served, and identity checks, where they existed, were performed once at the edge. Three changes removed that anchor.

First, **users left the network.** Remote work, mobile devices and software-as-a-service (SaaS) applications mean that many interactions between an employee and their tools never traverse a corporate network.

Second, **applications left the data centre.** Workloads run in public clouds across many accounts and regions, are composed of hundreds of services that call each other, and are rebuilt and redeployed many times a day. An IP address may identify a workload for only minutes.

Third, **the number of principals exploded, and most of them are not people.** Every service, pipeline, integration, device and, now, AI agent needs credentials. Vendor surveys report that machine identities outnumber human identities by very large factors: the 2026 *Identity Security Landscape* survey of 2,930 cybersecurity leaders, published by Palo Alto Networks (which acquired CyberArk), put the ratio of machine identities — including AI agents — to human identities at 109 to 1 [CYBERARK-2026]. Such ratios are survey estimates rather than measured inventories and should be treated as directional; the practical point is that service accounts, OAuth clients, certificates, API keys and agents must be counted and governed as principals in their own right.

When location stops meaning anything, the question "should this request be served?" can only be answered from the *identity* of the requester, the *strength of the evidence* for that identity, the *authority* it has been granted and the *context* of the request. Identity engineering is the discipline of designing, building and operating the systems that supply those answers — reliably, at scale, and under attack.

### 1.1.2 What the evidence says — and what it does not

It is common to read that "most breaches start with stolen credentials." The current data supports a more precise and more useful statement, and an identity engineer should be able to make it.

The Verizon Data Breach Investigations Report (DBIR) analyses confirmed breaches. In its 2026 edition, exploitation of vulnerabilities was the most frequent known initial access vector at 31 percent, followed by phishing at 16 percent and credential abuse at 13 percent [VZ-DBIR-2026]. The same edition reports pretexting as a separate category (6 percent of breaches), so its credential-abuse figure may not be directly comparable with earlier editions; readers comparing years should also check each edition's stated data period. Measured as *initial access in confirmed breaches*, credentials are therefore one of several leading vectors, not the single dominant one.

Other sources measure different things. Microsoft's Digital Defense Report 2025, which counts *attempted* attacks in its telemetry rather than confirmed breaches, reports that more than 97 percent of the identity attacks it observed were mass password-guessing attempts (password spray and brute force), and that *phishing-resistant* multi-factor authentication (MFA) prevents up to 99 percent of identity-based attacks [MS-MDDR-2025]. CrowdStrike's 2026 Global Threat Report, which counts *detections* in its customer base, reports that 82 percent of detections in 2025 were malware-free and that abuse of valid accounts accounted for 35 percent of cloud incidents [CS-GTR-2026].

These numbers cannot be added together or reduced to a single headline, because their units differ: confirmed breaches, attack attempts, and detections. Read correctly, they say three complementary things:

- Attackers attempt identity attacks at enormous volume, and strong controls — phishing-resistant MFA above all — stop nearly all of those attempts.
- Once inside, attackers increasingly avoid malware: most detections in CrowdStrike's data are malware-free, and abuse of valid accounts is a leading pattern in cloud incidents. Valid accounts, stolen sessions, forged or stolen tokens and abused service credentials let an intruder act with a legitimate identity's authority, which is exactly what identity controls must constrain.
- Defending identity therefore matters both at the front door and, critically, *after* authentication, across the whole life of sessions, tokens and keys.

That last point is the central argument of this book, and the incident record makes it concrete.

### 1.1.3 The incident record: attacks that outlived authentication

Table 1.1 summarizes identity-centric incidents from 2020 to 2025, each described from an official advisory, review or root-cause report. Each is analysed in depth in a later chapter; here they illustrate a pattern.

*Table 1.1 — Identity-centric incidents and the identity weakness exploited*

| Incident (year) | What the attacker obtained | Identity weakness exploited | Official source | Analysed in |
|---|---|---|---|---|
| SolarWinds supply-chain intrusion, "Golden SAML" (2020) | Control of on-premises federation servers | Forged SAML tokens accepted by cloud services; abuse of application and service-principal credentials | CISA AA21-008A [CISA-AA21-008A] | 12, 54, 56 |
| Uber (2022) | A contractor's password | Repeated push-MFA prompts until one was accepted ("MFA fatigue") | Uber disclosure [UBER-2022] | 7, 54 |
| Storm-0558 (2023) | A 2016 consumer-account signing key (how it was obtained remains undetermined) | Key accepted for enterprise tokens because of a validation flaw; forged tokens for cloud email | Cyber Safety Review Board [INC-2024-CSRB-M365] | 4A, 12A, 56 |
| Okta support system (2023) | Service-account credentials saved in a personal browser profile (Okta's "most likely" avenue) | Session tokens in uploaded diagnostic files: files of 134 customers accessed, sessions of 5 hijacked | Okta root-cause analysis [OKTA-2023] | 10, 29, 56 |
| Scattered Spider (2023) | Help-desk cooperation via phone | Password and MFA resets granted on social engineering | CISA/FBI AA23-320A [CISA-AA23-320A] | 11, 54 |
| Midnight Blizzard against Microsoft (detected January 2024) | A legacy test-tenant account without MFA, via password spray | A legacy OAuth application with elevated permissions; malicious OAuth applications created | Microsoft Threat Intelligence [MS-MIDNIGHT-2024] | 15, 29, 54 |
| Snowflake customer tenants, UNC5537 (2024) | Passwords harvested by infostealer malware, some years old | No MFA, no rotation, no network restrictions on customer accounts | Mandiant [MANDIANT-UNC5537] | 6, 7, 53 |
| Salesloft Drift integration, UNC6395 (2025) | OAuth access and refresh tokens of a third-party SaaS integration | Integration tokens used to export data from many customers' SaaS tenants, which the actor then searched for further secrets such as cloud access keys | Google Threat Intelligence Group / Mandiant [GTIG-UNC6395] | 15, 28, 29, 48 |

<!-- html-figure: ch01-incidents -->
<!-- static-only -->
*Figure 1.1 — Identity lifecycle steps (Section 1.3.5.3) exploited in each incident of Table 1.1. Step 5 is marked wherever the attacker authenticated with stolen or weakly protected credentials. Interactive in the HTML edition.*

| Incident | Lifecycle steps exploited |
|---|---|
| SolarWinds / Golden SAML | 4 credential issuance; 7 delegation |
| Uber | 5 authentication |
| Storm-0558 | 4 credential issuance; 8 access evaluation |
| Okta support system | 5 authentication; 8 access evaluation; 11 revocation |
| Scattered Spider | 3 enrollment; 4 credential issuance |
| Midnight Blizzard | 5 authentication; 7 delegation; 13 termination |
| Snowflake (UNC5537) | 5 authentication; 10 rotation |
| Salesloft Drift (UNC6395) | 7 delegation; 11 revocation |
<!-- /static-only -->

Read down the third column. Four of these incidents involved logging in with stolen or weakly protected credentials, and only one — Uber — was won at the login alone. The others succeeded *after* or *around* authentication: a stolen signing key that let an attacker mint tokens; session tokens lifted from diagnostic files; a help desk that reset the very factors MFA relies on; OAuth applications and integration tokens that carried standing access long after anyone had authenticated. The authentication event is not the security boundary. The boundary is the entire lifecycle of identities, credentials, sessions, tokens and keys — and the trust relationships between the systems that issue and accept them.

> **Key idea.** An identity architecture is only as strong as the weakest path by which a principal's authority can be obtained, extended or impersonated. That path is frequently not the login page.

### 1.1.4 The evolution of digital identity

Identity systems have evolved in five overlapping stages: host-based, network-based, web federation (with passwordless authentication as its latest phase), cloud-native, and agentic. Each stage solved the dominant problem of its time and created the problems the next stage had to solve. Figure 1.2 places the main milestones on a timeline; dates are given with their sources in the text.

```mermaid
timeline
    title Milestones in digital identity
    section Host-based
        Early 1960s : Login passwords on MIT CTSS
        1979 : Salted, deliberately slow Unix password hashing
    section Network-based
        1983 : MIT Project Athena begins
        1988 : X.500 and X.509 published - Kerberos v4 described
        1993 : Kerberos v5 RFC 1510 - LDAP RFC 1487
        1997-2000 : RADIUS RFC 2058 then RFC 2865 - Active Directory ships
    section Web federation and passwordless
        2002-2005 : SAML 1.0 then SAML 2.0
        2012 : OAuth 2.0 RFC 6749
        2014 : OpenID Connect Core 1.0 final
        2019 : WebAuthn Level 1 Recommendation
        2022 : Passkeys commitment by major platforms
        2025 : NIST SP 800-63-4 final - SSF CAEP RISC final
        2026 : WebAuthn Level 3 Recommendation
    section Cloud-native
        2010-2011 : AWS IAM and temporary credentials
        2019 : IAM Roles for Service Accounts on EKS
        2022 : SPIFFE and SPIRE graduate in CNCF
        2023 : EKS Pod Identity
    section Agentic
        2026 : MCP revision 2026-07-28
```
<!-- html-figure: ch01-timeline -->
<!-- static-only -->
| When | Stage | Milestone | What changed | Chapter |
|---|---|---|---|---|
| Early 1960s | Host-based | Login passwords on MIT CTSS | Several users shared one machine; passwords protected private files and fair shares of computing time. They began as an accounting control as much as a security one. | 1.4.1 |
| 1979 | Host-based | Salted, deliberately slow Unix password hashing | Morris and Thompson introduce the two ideas every password store still uses: a slow one-way function and a random per-password salt. | 6 |
| 1983 | Network-based | MIT Project Athena begins | The campus distributed-computing project that produced Kerberos. | 18 |
| 1988 | Network-based | X.500 and X.509 published; Kerberos v4 described | Directories and certificates get international standards; Kerberos introduces time-limited tickets issued by a trusted third party. | 18, 31 |
| 1993 | Network-based | Kerberos v5 (RFC 1510), LDAP (RFC 1487) | Network authentication and directory access protocols; Kerberos v5 still underpins enterprise Windows domains. | 18 |
| 1997–2000 | Network-based | RADIUS (RFC 2058, then RFC 2865 in 2000); Active Directory ships (2000) | Authentication, authorization and accounting for network access; Windows 2000 combines an LDAP directory, Kerberos and group-based authorization. | 18, 44 |
| 2002–2005 | Web federation and passwordless | SAML 1.0, then SAML 2.0 (OASIS Standard, 2005) | Signed assertions let one organization rely on another's authentication: federation and cross-domain single sign-on. | 12 |
| 2010–2011 | Cloud-native | AWS IAM (preview 2010, GA 2011) and temporary credentials | Infrastructure becomes an API. Every call needs an identity and a policy, and long-lived access keys begin to leak. | 33 |
| 2012 | Web federation and passwordless | OAuth 2.0 (RFC 6749) | Delegated access with access tokens. An authorization framework: it does not by itself authenticate the user to the client. | 13 |
| 2014 | Web federation and passwordless | OpenID Connect Core 1.0 final | The ID token adds a standard authentication result on top of OAuth 2.0. | 16 |
| 2019 | Web federation and passwordless | WebAuthn Level 1 (W3C Recommendation) | Origin-bound public-key credentials make phishing-resistant login a web standard. | 8 |
| 2019 | Cloud-native | IAM Roles for Service Accounts on EKS | Pods exchange audience-bound service-account tokens for temporary AWS credentials. | 33 |
| 2022 | Web federation and passwordless | Passkeys commitment by major platforms | Multi-device FIDO credentials become mainstream; account recovery becomes the new weak link. | 8, 11 |
| 2022 | Cloud-native | SPIFFE and SPIRE graduate in CNCF | Attested, short-lived workload identities become an established cloud-native practice. | 32 |
| 2023 | Cloud-native | EKS Pod Identity | A simpler pod-to-AWS credential exchange on EKS. | 33 |
| 2025 | Web federation and passwordless | NIST SP 800-63-4 final | Updated assurance model: syncable authenticators permitted up to AAL2 but not AAL3; salted, costly password hashing still required. | 5, 6 |
| 2025 | Web federation and passwordless | Shared Signals, CAEP and RISC final | Open standards for sending session-revocation and account-risk events across organizations. | 40A |
| 2026 | Web federation and passwordless | WebAuthn Level 3 (W3C Recommendation) | Level 3 of the Web Authentication standard becomes a W3C Recommendation. | 8 |
| 2026 | Agentic | MCP revision 2026-07-28 | A widely used agent-to-tool protocol, OAuth-authorized since 2025, becomes stateless and refines its authorization. A protocol revision, not a standards-body specification. | 52A |
<!-- /static-only -->

*Figure 1.2 — Selected milestones in the five stages of digital identity. The stages overlap in time: cloud-native milestones begin in 2010, while web federation was still developing. Zero Trust milestones are in Section 1.3.5.1 and post-quantum milestones in Section 1.1.5. Sources for each milestone are given in Sections 1.1.4.1–1.1.4.5.*

#### 1.1.4.1 Identity in traditional computing

The first widely cited computer password system was introduced on the Compatible Time-Sharing System (CTSS) at MIT in the early 1960s, so that several users sharing one machine could each have private files and a fair share of computing time. The motivation is instructive: passwords were introduced as an *accounting and resource-allocation* control as much as a security one. Oral histories of CTSS also record the first password-file mishaps — a user printing the password file, and an editor's temporary-file collision that displayed the master password list to everyone who logged in. These accounts come from participants' recollections rather than formal reports, but the lesson they illustrate has never expired: a credential store is a high-value asset, and its protection fails through mundane operational errors as often as through clever attacks.

In 1979, Robert Morris and Ken Thompson published "Password Security: A Case History," describing how Unix protected stored passwords [Morris1979Password]. Two ideas from that paper underpin every password system today. Passwords were not stored but transformed by a deliberately *slow* one-way function, so that guessing became expensive; and each stored value was combined with a random *salt*, so that identical passwords produced different stored values and precomputed tables became impractical. In 2025 the US National Institute of Standards and Technology (NIST), in SP 800-63B-4, still requires that stored passwords be salted and hashed with a suitable password-hashing scheme, and recommends a cost factor as high as practical [NIST-SP-800-63B-4 §3.1.1.2]. Chapter 6 explains the modern schemes (Argon2id, scrypt, bcrypt, PBKDF2) and their parameters.

Host-based identity had a simple shape: one system held the accounts, verified the passwords and enforced the permissions (typically through access control lists on files). Identity, authentication and authorization lived in one place and trusted no one else. The problem this created was *repetition*: every system maintained its own accounts, and every user had a password for each.

#### 1.1.4.2 Identity in distributed computing

Networks of machines required a way for a user to prove their identity to a service on another machine without sending a reusable password across the network. MIT's Project Athena, launched in 1983, produced Kerberos: a trusted third party, the Key Distribution Center (KDC), issues time-limited, encrypted *tickets* that a client presents to services [Steiner1988Kerberos]. Version 5 was published as RFC 1510 in 1993 and revised as RFC 4120 in 2005, which remains its specification [RFC4120]. Kerberos introduced concepts that recur throughout this book: a trusted issuer, short-lived credentials derived from a long-term secret, and a ticket that a service can validate without contacting the issuer on every request. Chapter 18 dissects it.

Directories emerged in parallel to answer "who exists, and what are their attributes?" The International Telecommunication Union's standardization sector (ITU-T) X.500 directory series and its X.509 certificate format were published in 1988 [ITU-X509]; X.509 became the foundation of public key infrastructure (PKI, Chapter 31). The Lightweight Directory Access Protocol (LDAP) began as a simpler access protocol for X.500 directories in RFC 1487 (1993) and is specified today by the RFC 4510–4519 series (2006) [RFC4511].

In enterprise computing these strands were consolidated by Microsoft. NT LAN Manager (NTLM) authentication arrived with Windows NT in the early 1990s ([MS-NLMP] specifies the protocol); Active Directory arrived with Windows 2000 in 2000, combining an LDAP-accessible directory, Kerberos v5 as the default domain authentication protocol, and group-based authorization [MS-ADTS]. Network access control evolved its own lineage: the Remote Authentication Dial In User Service (RADIUS) was published as RFC 2058 in 1997 and stabilized as RFC 2865 in 2000 [RFC2865], with accounting specified separately in RFC 2866 [RFC2866]; together they embodied for network access the *authentication, authorization and accounting* (AAA) triad that Chapter 2 examines.

Distributed identity solved repetition *inside* an organization: one directory, one sign-in, many services. It did so by assuming a shared administrative domain and, in practice, a shared network. The problems it created were the *domain boundary* — how could a user of one organization access a service run by another? — and an implicit reliance on network location that the next decades would expose.

#### 1.1.4.3 Identity on the web: federation and delegation

The web multiplied the services a person used and placed most of them in other organizations. Two distinct problems had to be solved, and it is important to keep them separate.

**Federation** answers: *how can one organization rely on another to authenticate a user?* The Liberty Alliance (founded 2001) and the Shibboleth project in higher education developed federation practice, and the Security Assertion Markup Language (SAML), developed at the standards consortium OASIS (Organization for the Advancement of Structured Information Standards), standardized it, culminating in SAML 2.0 as an OASIS Standard in March 2005 [OASIS-SAML2]. In SAML, an *identity provider* authenticates the user and issues a signed *assertion*; a *service provider* validates it and establishes a session. SAML remains pervasive in enterprise single sign-on (Chapter 12).

**Delegation** answers a different question: *how can a user allow an application to access their data at another service without giving that application their password?* OAuth 1.0 emerged from community work in 2007 and was published as RFC 5849 in 2010; OAuth 2.0 (RFC 6749 and RFC 6750, October 2012) replaced it with a framework of roles — resource owner, client, authorization server, resource server — and access tokens [RFC6749]. OAuth 2.0 is an *authorization* framework: it lets a client obtain limited access on someone's behalf. It does not, by itself, tell the client who the user is. Treating it as an authentication protocol was a widespread and costly mistake.

OpenID Connect (OIDC), finalized by the OpenID Foundation on 26 February 2014, closed that gap by layering a standard identity assertion, the *ID token*, and a user information endpoint on top of OAuth 2.0 [OIDF-OIDC-CORE]. With OIDC, a single protocol family serves login for web, mobile and API-centric applications, and OAuth's security extensions apply to both. Chapters 13 to 16 specify these protocols; ADR-002 records why Enterprise One uses OIDC by default and SAML by exception.

Federation removed passwords from relying parties but not from users. The next step was to remove the shared secret altogether. The FIDO (Fast IDentity Online) Alliance, formed in 2012 and launched publicly in 2013, developed public-key authentication in which an authenticator holds a private key and signs a challenge bound to the website's origin. In the original, device-bound model the private key never leaves the authenticator; in the *synced* passkeys introduced later, the key is copied, encrypted, between a user's devices by a credential provider — a difference that matters for assurance (Chapters 5 and 8). The World Wide Web Consortium (W3C) published Web Authentication (WebAuthn) Level 1 as a Recommendation in March 2019 [W3C-WEBAUTHN-1], and on 5 May 2022 Apple, Google and Microsoft jointly committed to support multi-device FIDO credentials; the term *passkey* now covers both these synced credentials and device-bound ones. WebAuthn Level 3 became a W3C Recommendation on 25 August 2026 [W3C-WEBAUTHN-3]. The FIDO Alliance estimated in October 2026 that about seven billion passkeys were in use, and its separate Passkey Index, drawn from fifteen large relying parties, reported that 36 percent of sign-ins at those services used passkeys [FIDO-2026]. These figures are the Alliance's own estimates with limited published methodology, and the number of passkeys in use is a different measure from the number of accounts that *could* use one; but the direction is unambiguous. Chapter 8 explains the cryptography and the ceremonies, and why passkeys resist phishing in a way that one-time passwords do not.

#### 1.1.4.4 Identity in cloud-native environments

Cloud computing turned infrastructure into an API, and every API call needed an identity. Amazon Web Services introduced Identity and Access Management (IAM) as a preview in 2010 and made it generally available in 2011, with temporary federated credentials issued by its Security Token Service (STS) following later that year; cloud IAM made identity-based policy the primary access-control mechanism for infrastructure itself. Two consequences matter for identity engineers. First, cloud control planes made *every* configuration change an identity-authorized action, so a compromised cloud credential can be equivalent to physical access to an entire data centre. Second, the early pattern of distributing long-lived access keys to software produced a durable class of leaks: keys in source code, container images, build logs and configuration files.

The response has been to give *workloads* their own identities, established by the platform rather than by a stored secret. On Amazon Elastic Kubernetes Service (EKS), IAM Roles for Service Accounts (IRSA, 2019) allowed a Kubernetes pod to exchange a projected, audience-bound service account token for temporary AWS credentials, and EKS Pod Identity (November 2023) simplified that exchange further. Kubernetes itself moved from long-lived service account secrets to bound, time-limited tokens (Chapter 33 traces the releases). Across platforms, the Secure Production Identity Framework for Everyone (SPIFFE) and its reference implementation, the SPIFFE Runtime Environment (SPIRE), defined a platform-neutral way to *attest* a workload's runtime environment and issue it a short-lived, cryptographically verifiable identity document; the projects graduated in the Cloud Native Computing Foundation in 2022. The Internet Engineering Task Force's (IETF) Workload Identity in Multi System Environments (WIMSE) working group is now standardizing workload identifiers and credentials across platforms; its architecture document remains an Internet-Draft [I-D.wimse-arch]. Part V of this book is devoted to these mechanisms.

#### 1.1.4.5 Identity for autonomous software

The newest stage is still forming. Software agents built on large language models now take actions — reading mail, filing expenses, calling APIs, querying databases — on behalf of people and organizations. Each such action raises identity questions that earlier stages answered separately: *who* is the agent (a workload identity), *on whose behalf* is it acting (a delegated user or organizational authority), *what* may it do (an authorization policy over tools and data), and *how* will its actions be attributed afterwards (accountability across a delegation chain).

Standards are emerging but are mostly not yet final. The Model Context Protocol (MCP), a widely adopted protocol connecting AI applications to tools and data, has specified optional, OAuth-based authorization since 2025; its 2026-07-28 revision mainly makes the protocol stateless and also refines that authorization model [MCP-2026-07-28]. NIST's National Cybersecurity Center of Excellence (NCCoE) published a concept paper on software and AI agent identity and authorization, as an initial public draft for comment, in February 2026 [NIST-NCCOE-AGENT-2026]. These are, respectively, a non-standards-body protocol revision and a concept paper, not standards; Chapters 52 and 52A treat them with the status labels they warrant. What is already clear is that agents do not need a new kind of identity so much as a disciplined combination of existing ones: workload identity for the agent, delegated tokens that show both the agent and the person it acts for, fine-grained authorization for each tool call, and complete audit trails.

#### 1.1.4.6 What each stage left behind

No stage replaced its predecessor; each was layered on top. A typical enterprise today runs Kerberos and NTLM inside its Windows estate, LDAP-integrated legacy applications, SAML for older SaaS applications, OIDC and OAuth for modern applications and APIs, cloud IAM in several clouds, workload identity in Kubernetes, and the first AI agents. Table 1.2 summarizes the problem each stage solved and the problem it left for its successors.

*Table 1.2 — Problems solved and created by each stage*

| Stage | Problem solved | Characteristic credential | Problem created |
|---|---|---|---|
| Host-based | Separating users on a shared machine | Password verified locally | Every system has its own accounts and passwords |
| Network-based | One identity across an organization's network | Kerberos ticket; directory account | Organizational boundary; implicit trust in the internal network |
| Web federation and delegation | Identity and delegated access across organizations | SAML assertion; OAuth access token; ID token | Bearer tokens that can be stolen and replayed; consent abuse; sprawling trust relationships |
| Web: passwordless (latest phase of the web stage) | Phishable shared secrets | FIDO public-key credential (passkey) | Account recovery becomes the weakest link; device and provider dependencies |
| Cloud-native | Identity for infrastructure and workloads at scale | Temporary cloud credentials; workload identity documents | Explosion of non-human identities; entitlement sprawl across accounts |
| Agentic | Software acting autonomously on behalf of people | Workload identity plus delegated tokens | Delegation chains, confused-deputy risk, accountability across autonomous actions |

### 1.1.5 The future of digital identity

The remaining chapters treat each development in detail, with status checked at the time of writing. As of November 2026 the landscape looks like this:

- **Passwordless is mainstream, recovery is the frontier.** Passkeys are standardized (WebAuthn Level 3, W3C Recommendation, August 2026) and widely deployed; the hard problems are account recovery, cross-provider portability and assurance policy. NIST SP 800-63B-4 permits syncable authenticators up to authentication assurance level 2 (AAL2) but not at AAL3, which requires non-exportable keys [NIST-SP-800-63B-4 §2.3.2]. (Chapters 8, 11.)
- **Wallets and verifiable credentials are largely standardized.** OpenID for Verifiable Credential Issuance and for Verifiable Presentations, and the High Assurance Interoperability Profile, are OpenID Final specifications; Selective Disclosure for JSON Web Tokens (SD-JWT) is RFC 9901, a Proposed Standard [RFC9901]; the W3C Verifiable Credentials Data Model 2.0 is a Recommendation. The SD-JWT-based credential format itself (SD-JWT VC) and the Token Status List remain Internet-Drafts. (Chapters 49–51.)
- **Continuous evaluation has open standards.** The OpenID Shared Signals Framework (SSF), the Continuous Access Evaluation Profile (CAEP) and the Risk Incident Sharing and Coordination (RISC) profile became Final in 2025, allowing session revocation and risk events to cross organizational boundaries [OIDF-SSF]. (Chapters 40, 40A.)
- **OAuth itself is being consolidated.** OAuth 2.1, which folds a decade of security practice into the core framework, remains an Internet-Draft; the OAuth 2.0 Security Best Current Practice (RFC 9700, BCP 240) is the published reference in the meantime [RFC9700]. (Chapters 13, 14.)
- **Workload identity is moving from projects to standards.** SPIFFE is widely deployed; IETF WIMSE drafts and transaction tokens are progressing but are not yet RFCs. (Part V.)
- **Agent identity is converging on existing building blocks** — workload identity, OAuth token exchange, fine-grained authorization — profiled by protocols such as MCP and examined in government concept papers, but without a settled standard. (Chapters 52, 52A.)
- **The post-quantum transition has a timetable.** NIST's final Internal Report (IR) 8547 (October 2026) deprecates quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035 [NIST-IR-8547]. Two migrations are involved. For confidentiality, hybrid post-quantum key agreement for Transport Layer Security (TLS) 1.3 is now a standards-track RFC (RFC 10024) [RFC10024], protecting traffic against later decryption. For identity, the harder task is replacing *signatures* — in long-lived signing keys, tokens and certificate hierarchies — with post-quantum algorithms such as the Module-Lattice-Based Digital Signature Algorithm (ML-DSA, FIPS 204), which key agreement does not address. (Chapters 4A, 60A, 63.)

## 1.2 Foundations

### 1.2.1 Where this sits

<!-- html-figure: ch01-where -->
<!-- static-only -->
![Figure 1.0 — Where the subject of this book sits: the Enterprise One identity ecosystem (CD-1)](../../diagrams/canonical/CD-1.svg)

Highlighted in the interactive edition: Employees; Customers; Partners; AI agents; Workloads; Workforce IdP (C-01); Customer IdP / AS (C-03); Federation broker (C-06); Policy decision (C-15); API gateway (C-18); Access proxy (C-19); SPIRE (C-22); HSM / KMS (C-26); Logging pipeline (C-38); SIEM / ITDR (C-29).
<!-- /static-only -->

*Figure 1.0 — Where the subject of this book sits: the Enterprise One identity ecosystem (CD-1).*

This chapter is the only one whose subject is the whole of Figure 1.0. It names the five populations of principals at the left of the diagram — employees, customers, partners, AI agents and workloads — and the identity control plane that serves them: the workforce IdP C-01 (Chapters 16, 17), the customer IdP and authorization server C-03 (Chapters 13–16), the partner federation broker C-06 across TB-7 (Chapter 17), and SPIRE C-22 for workload identity inside TB-4 (Chapter 32). What crosses from that control plane into the data plane is always an artefact — an ID token or access token, a SAML assertion, an X.509-SVID — and it is checked at an enforcement point: the API gateway C-18 at TB-0 (Chapter 45), the access proxy C-19 for workforce web access (Chapter 39), the mesh and the services themselves (Chapters 27, 36), with decisions from the policy decision service C-15 (Chapters 26, 27). Beneath everything, signing keys sit in HSM/KMS C-26 (Chapters 4A, 35), and every component emits telemetry through the logging pipeline C-38 to SIEM/ITDR C-29 (Chapters 53, 55). Chapter 4 maps each of these components to its logical role; the rest of the book zooms into one region of this diagram at a time, and each chapter's Figure NN.0 shows which.

### 1.2.2 Before you read

This is the first chapter; it assumes general familiarity with web applications, APIs and cloud platforms, but no prior identity knowledge. Terms are defined where they first appear and collected in the glossary. Every later chapter has a note like this one in its Foundations part, after its "Where this sits" figure, naming the chapters it builds on.

### 1.2.3 How this book is organized

#### 1.2.3.1 Parts

The book has twelve parts. Part I establishes foundations: terminology (Chapter 2), types of identity (Chapter 3), architecture roles (Chapter 4) and cryptography (Chapter 4A). Parts II and III cover authentication and the federation protocols. Part IV covers authorization models, engines and enforcement. Part V covers machine and workload identity. Part VI covers Zero Trust. Part VII covers enterprise identity management and governance. Part VIII applies the material to applications, APIs and distributed systems. Part IX covers decentralized identity, privacy and AI agents. Part X covers threats, detection and incident response. Part XI assembles everything into a reference implementation. Part XII covers standards, governance and the future, ending with Chapter 64's complete enterprise identity blueprint for Enterprise One.

#### 1.2.3.2 Reading paths

The chapters are written to be read in order, but readers with specific goals can follow one of the paths in Table 1.3, reading the prerequisite chapters listed at the start of each chapter as needed.

*Table 1.3 — Suggested reading paths*

| Reader | Suggested path |
|---|---|
| Identity or enterprise architect | 1–4A, 13–17, 21, 27, 29, 37–38, 57, 62, 64 |
| Application or API engineer | 1–2, 4A, 5, 8, 10, 12A–16, 21, 26–27, 45–46 |
| Platform or cloud engineer | 1–4A, 13, 29–36, 47, 58–60 |
| Security operations engineer | 1–3, 5, 10, 12A, 40A, 53–56 |
| Governance, risk and compliance lead | 1–3, 5, 11, 22, 41–43, 61–62 |
| Technology leader | 1, 2, 3, 37, 57, 62, 63, 64 |

#### 1.2.3.3 Conventions and laboratories

Every specification is cited with its identifier and status — published RFC, Best Current Practice, OpenID Final, W3C Recommendation, NIST final publication, or Internet-Draft as work in progress — together with the date on which its status was checked. Every example credential, key and token in the book is illustrative and labelled as such. Laboratory domains use the reserved `.test` top-level domain (`*.enterprise-one.test`). Supplementary chapters carry a letter (4A, 12A, 31A, 40A, 52A, 60A): each extends the chapter before it, and the letters keep chapter numbers stable across editions.

The 51 laboratories run on a single workstation and need no cloud account: most are Python teaching models with automated tests, and some run real engines — Keycloak, OPA, OpenFGA, OpenLDAP, and Kubernetes and Istio on a local kind cluster. Chapter 4's laboratory builds a Keycloak identity provider. How to use this book and the companion repository (<https://github.com/BalaBhaskarReddy/identity-engineering>, `labs/README.md`) describe the environment.

### 1.2.4 The canonical diagrams used in this book

Identity technologies are easiest to understand in place. Rather than drawing a new architecture picture for every protocol, the book uses nine canonical diagrams of Enterprise One, each drawn once with the component, trust-boundary and flow identifiers of Chapter 4. Every chapter opens its Foundations part with one of them — its "Where this sits" figure, numbered Figure NN.0 — with the chapter's region highlighted. The nine diagrams are collected on the Canonical diagrams reference page of the interactive edition (Appendix B, where each also has a print form):

- **CD-1 Enterprise identity ecosystem** — every identity component, trust boundary and population of principals on one page.
- **CD-2 Human identity lifecycle** — the fourteen lifecycle steps of Section 1.3.5.3 and the systems that perform them.
- **CD-3 Authentication architecture** — from a person and an authenticator to a session and tokens.
- **CD-4 Federation trust architecture** — who trusts whose assertions, and on what keys.
- **CD-5 Authorization decision and enforcement architecture** — policy administration, decision, information and enforcement points.
- **CD-6 Machine identity architecture** — how devices, workloads, pipelines and partner systems obtain credentials.
- **CD-7 Zero Trust reference architecture** — NIST SP 800-207's components mapped to Enterprise One.
- **CD-8 Enterprise identity platform** — the identity platform as layered capabilities.
- **CD-9 Identity attack surface** — where identity attacks enter, and what they target.

## 1.3 Mental models

Four ideas recur in every part of the book. Section 1.3.5 develops the first in depth.

### 1.3.1 Identity is a control plane

Identity systems decide who may act; the rest of the estate enforces those decisions later and elsewhere.

**Rule:** protect the systems that mint tokens, sign assertions and issue certificates as the highest-value assets you run.

### 1.3.2 Every principal is an identity — not only people

Services, devices, workloads, API clients and AI agents authenticate and act. They outnumber people and fail in the same ways.

**Rule:** put human and non-human identities through the same lifecycle discipline: owner, issuance, rotation, revocation, audit.

### 1.3.3 Authentication is a moment; access is a continuing decision

A login proves something at one instant. Tokens, sessions and keys carry that proof forward until they expire or are revoked.

**Rule:** for every credential, know how long it lives and how quickly you can kill it.

### 1.3.4 Roles, not products

An identity provider product bundles several logical roles (verifier, token issuer, directory, policy). Architecture is about separating and trusting those roles deliberately.

**Rule:** design with logical roles first and map products onto them, so that replacing or splitting a product does not change the architecture.

### 1.3.5 Identity as a security control plane

#### 1.3.5.1 From perimeter to identity

The idea that identity, not network location, should anchor security has a traceable lineage. The Jericho Forum, which began its work around 2003 and launched in 2004 under The Open Group [JERICHO-2004], argued for "de-perimeterisation" — the recognition that the network perimeter was eroding and that protection must move to data and identities. Forrester analyst John Kindervag named the "Zero Trust" model in 2010 [Kindervag2010]. Google's BeyondCorp papers, beginning in 2014, described a production architecture in which access to internal applications depended on the user and device, not on whether the request came from the corporate network [Ward2014BeyondCorp]. NIST codified the model in SP 800-207, *Zero Trust Architecture*, in August 2020 [NIST-SP-800-207]. In January 2022 the US Office of Management and Budget memorandum M-22-09 directed federal agencies toward Zero Trust and required phishing-resistant MFA for agency staff [OMB-M-22-09], and in April 2023 the Cybersecurity and Infrastructure Security Agency (CISA) listed identity among the five pillars of its Zero Trust Maturity Model, version 2.0 — Identity, Devices, Networks, Applications and Workloads, and Data [CISA-ZTMM-2]. Part VI treats Zero Trust in depth.

#### 1.3.5.2 What "control plane" means here

Networking engineers distinguish the *data plane*, which forwards packets, from the *control plane*, which decides how they should be forwarded and distributes that decision. The distinction maps cleanly onto identity:

- The **identity control plane** establishes who principals are, issues and revokes their credentials, defines what they may do, evaluates those definitions, and distributes the results — as tokens, certificates, policies and signals.
- The **data plane** — API gateways, service meshes, applications, cloud provider APIs, databases — *enforces* those results on every request, usually without consulting a human and often without consulting the control plane in real time.

Two properties follow, and both shape the rest of the book.

First, **the control plane is the highest-value target in the enterprise.** Whoever can mint a token, sign an assertion, issue a certificate, register a workload or alter a policy can impersonate anyone the data plane trusts. Storm-0558 and Golden SAML were attacks on the identity control plane's keys; their blast radius was every system that trusted those keys. Key custody (Chapters 4A, 31, 35) and control-plane hardening (Chapters 43, 57, 60) are therefore first-order concerns, not operational details.

Second, **decisions made in the control plane are enforced later and elsewhere.** A token issued at 09:00 is accepted at 09:45 by a service that never saw the authentication. Everything that changes in between — a revoked account, a stolen device, a changed role, a detected compromise — must reach the enforcement points, or the decision goes stale. This is why the book spends as much time on token lifetimes, sender-constraining, revocation, continuous access evaluation and shared signals (Chapters 14, 40, 40A, 47) as on login. Figure 1.3 makes the point with illustrative timings: an account is disabled at 09:22, and the question is how long requests carrying an already-issued token continue to succeed.

<!-- html-figure: ch01-staleness -->
<!-- static-only -->
*Figure 1.3 — Exposure after revocation under three designs (illustrative). The third design assumes the API is a signal receiver that can map the event to the tokens it holds; if delivery fails, token lifetime remains the backstop. Real exposure also depends on caches at each enforcement point, and shorter tokens increase refresh load on the authorization server. Interactive in the HTML edition.*

| Design | Requests after 09:22 still accepted | Exposure after revocation |
|---|---|---|
| 60-minute bearer token, no signals | 09:24, 09:30, 09:45, 09:55 | 38 minutes |
| 5-minute access tokens with refresh | 09:24 | Up to 5 minutes (3 in this example) |
| Shared signals: the API receives a Continuous Access Evaluation Profile (CAEP) session-revoked or RISC (Risk Incident Sharing and Coordination) account-disabled event over the Shared Signals Framework (SSF) | None | Seconds (event delivery time), if the event is delivered |
<!-- /static-only -->

#### 1.3.5.3 The identity lifecycle as the security boundary

If the boundary is not the login page, what is it? The authoring principle of this book is that the boundary is the *complete lifecycle* of every identity, applied uniformly to human and non-human principals:

1. creation, 2. identity proofing or registration, 3. enrollment, 4. credential issuance, 5. authentication, 6. authorization, 7. delegation, 8. access evaluation, 9. monitoring, 10. rotation (of credentials and keys), 11. revocation (of credentials, sessions, tokens and delegations), 12. suspension, 13. termination, and 14. audit and accountability.

Mapped onto these steps (Figure 1.1, which marks step 5 wherever the attacker logged in with stolen or weakly protected credentials), only one incident in Table 1.1, Uber, was won at authentication alone. Three more began with such a login but turned on other steps: session tokens still accepted after exposure (Okta, steps 8 and 11), a legacy OAuth application that should have been terminated (Midnight Blizzard, steps 7 and 13) and passwords that were never rotated (Snowflake, step 10). The remaining four exploited no login weakness at all: account recovery — in effect, re-enrollment and credential issuance (steps 3 and 4) — in the help-desk attacks; key custody underlying issuance (step 4) in Storm-0558 and Golden SAML; and delegation (step 7) in the Salesloft Drift integration-token incident. Chapter 2 defines each step precisely; every chapter that introduces an identity type addresses its lifecycle.

## 1.4 Mechanics

This chapter introduces the mechanics only at the level of architecture layers; Parts II to V take each layer apart.

### 1.4.1 Layers of an identity architecture

A modern identity architecture can be described in eight layers. They are logical: one product may implement several layers, and one layer may be implemented by several products. Figure 1.4 shows the layers and how they relate.

```mermaid
flowchart TB
    P["Principals<br/>people, workloads, devices, agents"]
    subgraph CP["Identity control plane"]
        L1["1. Lifecycle and governance<br/>sources of truth, provisioning, certification"]
        L2["2. Credentials and authentication<br/>authenticators, proofing, recovery, attestation"]
        L3["3. Federation and token services<br/>IdPs, authorization servers, brokers, token exchange"]
        L4["4. Authorization decisions<br/>policies, policy decision points, relationship data"]
        L8["8. Key and trust custody<br/>HSM, KMS, PKI, trust anchors"]
    end
    subgraph DP["Data plane"]
        L5["5. Enforcement<br/>gateways, meshes, applications, cloud APIs"]
    end
    subgraph OBS["Assurance loop"]
        L6["6. Signals and continuous evaluation<br/>risk, posture, shared security events"]
        L7["7. Telemetry, detection and audit<br/>logs, ITDR, evidence"]
    end
    P --> L2
    L1 --> L2
    L2 --> L3
    L3 -- "tokens, assertions, certificates" --> L5
    L4 -- "decisions" --> L5
    L8 -. "signs and anchors" .-> L3
    L8 -. "anchors" .-> L2
    L5 --> L7
    L3 --> L7
    L7 --> L6
    L6 --> L3
    L6 --> L4
    L1 --> L4
```
<!-- html-figure: ch01-layers -->
<!-- static-only -->
The control plane issues and decides (layers 1–4 and 8); the data plane enforces (layer 5); the assurance loop observes and feeds changes back (layers 6 and 7). One request through the layers:

1. **Authenticate.** An employee signs in with a passkey; a workload presents platform attestation. Layer 2 verifies that the principal controls a credential bound to an identity.
2. **Consult lifecycle data.** Is this account active, and what attributes and entitlements does it hold? Governance (layer 1) is the source of truth that authentication and authorization decisions both rely on.
3. **Issue a token.** Token services (layer 3) issue an ID token to the client and an access token for the API, each signed with a key held in custody by layer 8. Whoever controls that key can mint any identity.
4. **Present and enforce.** The request reaches a gateway or service (layer 5) with the access token, never the ID token. The enforcement point validates it and applies a decision from layer 4. This may happen long after step 1.
5. **Record.** Every authentication, token issuance and access decision is logged with a common schema, so it can be detected, investigated and proven later (layer 7).
6. **Detect and feed back.** An anomaly or a change (account disabled, device non-compliant) becomes a signal (layer 6). It revokes sessions and tightens policy, so stale decisions stop being enforced.
<!-- /static-only -->

*Figure 1.4 — Layers of a modern identity architecture. The control plane issues and decides; the data plane enforces; the assurance loop feeds what happens back into decisions.*

*Table 1.4 — The eight layers, the question each answers, and the chapters that own them*

| Layer | Question it answers | Typical components | Owning chapters |
|---|---|---|---|
| 1. Lifecycle and governance | Who should exist, with what attributes and entitlements, and are those entitlements still right? | HR system, directories, provisioning (System for Cross-domain Identity Management, SCIM), identity governance and administration (IGA), privileged access management (PAM) | 19, 41–44 |
| 2. Credentials and authentication | How is a principal's claim to an identity verified? | Authenticators, passkeys, MFA, identity proofing, device and workload attestation | 5–11, 31A, 32 |
| 3. Federation and token services | How is a verified identity conveyed to systems that must rely on it? | Identity providers, authorization servers, federation brokers, token exchange | 12–20, 33, 34 |
| 4. Authorization decisions | What may this principal do, here and now? | Policy decision points, policy languages, relationship stores | 21–28 |
| 5. Enforcement | Is this specific request allowed through? | API gateways, service meshes, applications, cloud IAM | 27, 36, 39, 45 |
| 6. Signals and continuous evaluation | Has anything changed since the decision was made? | Risk engines, device posture, shared signals (SSF with CAEP and RISC events) | 40, 40A |
| 7. Telemetry, detection and audit | What happened, was it legitimate, and can we prove it? | Identity logs, security information and event management (SIEM), identity threat detection and response (ITDR) | 53–56 |
| 8. Key and trust custody | Which keys and anchors make everything above trustworthy? | Hardware security modules (HSM), key management services (KMS), PKI | 4A, 31, 35, 60A |

### 1.4.2 Logical roles versus products

Identity products are usually bundles of roles. A single cloud identity platform may be an identity provider, an OpenID Provider, a SAML identity provider, an OAuth authorization server, a policy decision point for conditional access, a provisioning engine and a risk engine at once. That convenience hides architectural decisions — for example, whether the system that authenticates customers should be the same system that authenticates administrators, or whether authorization policy should live inside the identity provider at all. The book therefore always draws *roles* first and maps *products* onto them second. Chapter 4 defines the roles precisely; Chapter 57 assembles them into a platform.

### 1.4.3 Human and non-human identities in one architecture

Historically, workforce identity, customer identity and machine identity were built by different teams with different tools. They now share protocols (OAuth tokens are issued to people and to workloads), share infrastructure (the same gateway validates both) and share failure modes (a leaked OAuth refresh token of an integration is as dangerous as a stolen employee session). A modern architecture applies the same lifecycle discipline, the same token hygiene and the same monitoring to every principal, while keeping their administrative and breach domains separate where the risk profiles differ.

## 1.5 End-to-end flows

### 1.5.1 One request through the layers

A treasury user at Enterprise One approves a payment. The workforce IdP authenticates her with a passkey (credentials and authentication layer) and issues tokens (federation and token services); the payments API's gateway asks the policy engine whether she may approve this amount (authorization decisions) and enforces the answer (enforcement); the signing keys behind every token sit in an HSM (key and trust custody); and the whole exchange is logged, correlated and watched for anomalies (telemetry and detection). Interactive Figure 1.4 lets you trace this request layer by layer; Chapter 4 follows the same request through Enterprise One's actual components.

The same request, step by step, with the Enterprise One component that acts at each step (the flow is AZ-13, workforce payment approval; every mechanism named here is owned by a later chapter, given in brackets):

1. **Lifecycle (before the day begins).** The HR system C-12 records the user as an active treasury employee; the IGA platform C-11 has granted her the payment-approver role after an approval workflow; the role reaches C-01 as a group membership, provisioned through SCIM services C-37, and appears in her tokens (AZ-04; Chapters 19, 22). Nothing in the later steps works if this step is wrong: every decision below trusts the attributes established here.
2. **Access request.** She opens the operations console in a browser. The identity-aware access proxy C-19 at the edge (TB-0) finds no session and redirects her to the workforce IdP C-01 with an OpenID Connect authorization request (Chapters 16, 39).
3. **Authentication.** C-01 runs a WebAuthn ceremony with MFA and passkey services C-08; her device-bound passkey signs C-01's challenge, and C-01 verifies the signature against the public key registered at enrollment (Chapter 8). C-01 records the authentication event and its assurance level (AAL2).
4. **Token issuance.** C-01 issues an ID token and an access token for the console, signed with a key whose private part never leaves key custody (Chapters 4A, 12A). The access proxy validates the tokens and establishes a session (Chapter 10).
5. **The request.** She approves payment `pay-889` for 25,000 EUR. The console calls the payments service with her access token across TB-3; the service validates signature, issuer, audience and lifetime before reading anything (Chapter 12A).
6. **Decision.** The payments service asks the policy decision service C-15: may this subject approve this payment? C-15 evaluates the policy — approver role, separation of duties from the initiator, and AAL3 for amounts at or above the illustrative 25,000 EUR threshold — using the payment record and HR status as attribute sources, not the request body (Chapters 23, 27). Her session is AAL2, so C-15 denies with an obligation to step up.
7. **Step-up and enforcement.** The console sends her back to C-01 for a hardware security key ceremony; with an AAL3 token the service asks again, C-15 permits, and the service executes the approval. The decision, the policy version and the token identifiers are logged.
8. **Audit and detection.** The access proxy, C-01, C-15 and the payments service all emit records to the logging pipeline C-38; SIEM/ITDR C-29 correlates them into one trace, so that an auditor can later show who approved what, under which policy, with which authentication (Chapters 2, 55).

**Failure branch — the leaver.** Suppose the user resigned yesterday. The HR system marks her terminated at 09:00 and C-11 disables her account at C-01 at 09:05 — but she still holds a console session and an access token issued at 08:50. Whether step 5 succeeds now depends on design, not on the disablement: with a one-hour bearer token and no signals the payments service accepts the token until 09:50; with the attribute check of step 6, C-15 denies as soon as its HR-status attribute reflects the termination — at once if it reads the source or receives the change event, only after its freshness limit if it relies on a cached copy (Chapter 23); with Shared Signals (C-30) the console receives a session-revoked event and ends the session within seconds of delivery (Figure 1.3; Chapters 40, 40A). The attack surface is not the login, which she passed legitimately, but the gap between a change in the control plane and its arrival at every enforcement point — the theme of Section 1.3.5.

## 1.6 Failure modes

### 1.6.1 How identity programmes fail

Identity failures are rarely exotic cryptography. They are stale access that nobody revoked, a service account with a password set in 2016, a recovery path weaker than the login, a token that outlived the employee, a signing key in the wrong place. Section 1.1.3 shows the incident record; the misconceptions below explain why these failures persist.

### 1.6.2 Common misconceptions and anti-patterns

The beliefs in Table 1.5 recur in identity programmes. Each is addressed in depth later; naming them early helps the reader recognize them.

*Table 1.5 — Common misconceptions*

| Misconception | Why it is wrong | Where it is addressed |
|---|---|---|
| "Login is the perimeter." | Many of the most damaging recent identity attacks used sessions, tokens, keys or recovery paths after or around login (Table 1.1). | 10, 14, 40, 56 |
| "MFA solves identity security." | Phishing-resistant MFA stops nearly all automated password attacks, but one-time codes and push approvals can be phished or socially engineered, and MFA does nothing for stolen tokens or non-human credentials. | 7, 8, 54 |
| "OAuth is an authentication protocol." | OAuth delegates access to a client; it does not by itself authenticate the user to the client. OpenID Connect does. | 13, 16 |
| "Our identity provider is our identity architecture." | Products bundle roles; architecture decides how roles are separated, trusted, enforced and monitored. | 4, 57 |
| "Non-human identities are an operations concern." | Service accounts, OAuth clients, certificates and integration tokens far outnumber people in most surveys, and several incidents in Table 1.1 turned on them. | 29, 35, 42 |
| "Credentials are the number-one way attackers get in." | Initial access varies by year and dataset. What the datasets do support is that identity attacks are attempted at enormous volume, and that intruders frequently act through valid accounts, sessions and tokens rather than malware. | 1.3.2, 53 |
| "A valid signature proves who acted." | A signature proves possession of a key; if the key is stolen or mis-scoped, valid signatures prove nothing about the signer's intent. | 2, 4A, 56 |
| "Agents can just use the user's token." | Passing a user's token to an agent creates an unaccountable, over-privileged deputy. Agents need their own identity plus bounded delegation. | 52, 52A |

## 1.7 Trade-offs

### 1.7.1 The decisions this book equips you to make

| Decision | Typical options | Where it is treated |
|---|---|---|
| Centralise or federate identity | One IdP · brokered federation · many IdPs | Chapters 4, 17 |
| How strong authentication must be | AAL1–3, phishing-resistant or not | Chapters 5–8 |
| Where tokens and sessions live | Browser · BFF · device-bound | Chapters 10, 14 |
| Which authorization model | RBAC · ABAC · ReBAC · policy engines | Part IV |
| How workloads authenticate | Static secrets · workload identity federation · SPIFFE | Part V |
| How much to build versus buy | Products configured as code · in-house services | Chapters 4, 57 |

*Table 1.6 — The decisions this book equips you to make.*

Later chapters end their Trade-offs part with a fuller decision table for their own subject: the options, when to choose each, and what each costs.

### 1.7.2 When not to use it

The argument of this chapter — treat identity as the control plane, and build an architecture of separate roles around it — is the right default for an organization like Enterprise One. It is not free, and it is not the answer to every question:

- **A single application with a few hundred users, no partners, no APIs consumed by others and no regulator asking for evidence.** An identity architecture of separate IdPs, a broker, a policy decision service and token exchange is mostly cost here: every component is another outage, another key to protect and another team skill. Use one managed identity service (or the application framework's built-in authentication with passkeys) and adopt the separate roles of Chapter 4 when the second application, the first partner or the first audit arrives. The signal to change is not size but the appearance of *trust relationships* between systems.
- **Identity as the only control.** Identity-centric access does not remove the need for edge filtering, DDoS protection, network segmentation, rate limiting or encryption at rest (Chapter 37 makes the correction in full). An authenticated, authorized request can still be a volumetric attack, and a stolen database backup does not ask for a token. Keep perimeter and data controls; identity decides *who may do what*, not *whether the network survives*.
- **One identity system for every population.** Putting workforce, customer and partner identities in one tenant to save licences or operations merges their breach domains: a compromised customer-plane administrator could then reach employees. Keep the planes separate (AP-02, TB-2W/TB-2C) unless the organization is too small to staff two, and record that decision as an accepted risk.
- **Business correctness.** Authorization answers whether a principal may attempt an action; it does not check that a payment is well formed, within the account balance or not a duplicate. Those checks belong in the business service and the ledger. An architecture that pushes business rules into identity policy produces policies nobody can test against business outcomes (Chapter 25).

There is no situation in which *ignoring* identity is right; the honest trade-off is how much separate machinery the organization can afford to build, operate and monitor well. Machinery that is deployed but not monitored is a liability, not a control.

## 1.8 Production reality

### 1.8.1 Profile

Enterprise One is a fictional but realistic regulated financial-services organization offering retail payments and lending. Its identity estate is deliberately broad, so that every chapter has a concrete place to land:

*Table 1.7 — Enterprise One at a glance*

| Dimension | Enterprise One |
|---|---|
| People | 10,000 employees (including contractors); about 300 privileged administrators |
| Customers | 2,000,000 retail customers using web and mobile channels |
| Partners | 500 business partners: partner staff use Enterprise One portals; partner systems call Enterprise One APIs |
| Applications and APIs | 300 internal applications; 100 externally exposed APIs |
| Runtime | 200 microservices on several Amazon EKS clusters across multiple AWS accounts and two Regions |
| On-premises | Two data centres; Active Directory; legacy Kerberos-, LDAP- and SAML-integrated applications; a hardware security module pair |
| Automation | Continuous integration and delivery (CI/CD) pipelines deploying to every environment; hundreds of third-party integrations |
| AI | Internal assistant agents, a customer-facing support agent, and partner-operated agents calling Enterprise One APIs |
| Regulation | Card data in scope of the Payment Card Industry Data Security Standard (PCI DSS); strong customer authentication and operational-resilience obligations |

### 1.8.2 Principles

Eleven architecture principles, recorded in the reference architecture (Appendix A), govern every design decision in the book. Five of them follow directly from this chapter:

- **AP-01 — Identity is the control plane.** Every access path, human or non-human, is authenticated and authorized explicitly; no request is trusted because of where it came from.
- **AP-02 — Separate identity planes for separate populations.** Workforce, customer and partner identities live in separate administrative and breach domains.
- **AP-04 — No long-lived credentials for workloads** where a platform-attested, short-lived alternative exists.
- **AP-08 — Everything emits identity telemetry,** and relevant security events are shared across systems.
- **AP-11 — Agents are principals, never proxies of unlimited user power.** An agent acts with its own identity plus a bounded, auditable delegation.

### 1.8.3 Context

Figure 1.5 is the simplest useful view of Enterprise One. Later chapters refine it; Appendix A contains the complete architecture.

```mermaid
flowchart LR
    subgraph EXT["Principals"]
        EMP["Employees"]
        CUST["Customers"]
        PART["Partners"]
        AGT["AI agents"]
        WL["Workloads and pipelines"]
    end
    subgraph IDP["Identity control plane - TB-2W workforce, TB-2C customer, TB-7 partner"]
        WIDP["Workforce identity plane"]
        CIAM["Customer identity plane"]
        BRK["Partner federation broker"]
        WID["Workload identity"]
        PDP["Authorization decisions"]
    end
    subgraph RUN["Data plane - TB-0 edge, TB-4 runtime"]
        GW["API gateway and access proxy"]
        SVC["Applications, APIs and microservices"]
        CLOUD["AWS accounts"]
    end
    SOC["Security operations: telemetry, detection, response"]
    EMP --> WIDP
    CUST --> CIAM
    PART --> BRK
    AGT --> WID
    WL --> WID
    BRK --> WIDP
    BRK --> CIAM
    WIDP -- "tokens" --> GW
    CIAM -- "tokens" --> GW
    WIDP -. "delegated tokens" .-> AGT
    CIAM -. "delegated tokens" .-> AGT
    WID -- "workload credentials" --> SVC
    WID -- "temporary credentials" --> CLOUD
    GW --> SVC
    SVC --> PDP
    GW --> PDP
    IDP --> SOC
    RUN --> SOC
```
<!-- html-figure: ch01-mmd-3 -->

*Figure 1.5 — Enterprise One context (a population-level simplification of canonical diagram CD-1, Figure 1.0, which is the authoritative component view): five populations of principals, a control plane split by population (workforce IdP C-01, customer identity C-03, partner broker C-06, workload identity C-22, authorization C-15), and a data plane that enforces decisions (API gateway C-18, access proxy C-19). Agents hold their own workload identity plus delegated tokens from the workforce or customer plane (AP-11). TB labels refer to the trust boundaries in Appendix A.*

The diagram already encodes the chapter's argument. Every arrow into the data plane carries an identity artefact — a token, a workload credential, temporary cloud credentials — and every one of those artefacts has a lifecycle that must be governed, protected, monitored and, when necessary, revoked.

## 1.9 Security

### 1.9.1 The identity attack surface

Attackers target every stage of the identity lifecycle: proofing (synthetic identities), enrollment and recovery (help-desk social engineering), authentication (phishing, MFA fatigue), sessions and tokens (cookie theft), the control plane itself (stolen signing keys, Golden SAML), and non-human credentials (leaked integration tokens). Table 1.1 in Section 1.1.3 lists incidents for most of these stages. From Chapter 2 onwards every chapter has a Security part with a threat model for its own subject; Part X brings them together in detection and incident response.

## 1.10 Practice

### 1.10.1 Exercises

These design exercises replace a hands-on laboratory for this chapter.

1. **Inventory exercise.** For an organization you know, list every category of principal it has (people, workloads, devices, integrations, agents; Chapter 3 gives a full taxonomy), using Table 1.2's "characteristic credential" column as a prompt. For each, estimate the count, who owns it, how it is created and how it is terminated. Which category could you not count?
2. **Incident analysis.** Choose one incident from Table 1.1. Using the official source, identify the lifecycle step (Section 1.3.5.3) that failed, the trust relationship that was abused, and one control from Section 1.4.1 that would have limited the blast radius.
3. **Statistics literacy.** Find one published claim that "X percent of breaches involve credentials." Determine what the source actually measured (breaches, attempts, detections or survey responses), the period, and whether the claim is about initial access or any stage of the attack.
4. **Roles versus products.** Take the identity products used by an organization you know and map them onto the eight layers of Figure 1.4. Which layers are served by more than one product? Which product spans the most layers, and what single failure would therefore have the widest impact?

### 1.10.2 Investigation

Choose one incident from Table 1.1. From public reporting, reconstruct which identity lifecycle stage the attacker exploited first, which credential type was involved (human or non-human), and how long the stolen credential or session remained valid. Identify the part of this book that addresses each failure.

### 1.10.3 Architecture challenge

Sketch Enterprise One's identity architecture on one page using the layers of Section 1.4.1: for each layer, name the component (from Section 1.8.3), who owns it, and the single failure that would hurt most. Keep the sketch; you will revise it at the end of Part I and again in Chapter 64.

### 1.10.4 Review questions

1. What problem did host-based identity solve, and what problem did it create for its successors?
2. Explain the difference between federation and delegation, and name the protocol most associated with each.
3. Why is OAuth 2.0 alone insufficient for user authentication, and how does OpenID Connect address this?
4. The 2026 DBIR, the Microsoft Digital Defense Report 2025 and the CrowdStrike 2026 Global Threat Report each produce identity-related statistics. What does each measure, and why can their figures not be combined?
5. Define the identity control plane and the data plane. Give two reasons why the control plane is the highest-value target in an enterprise.
6. Using Storm-0558 as an example, explain why a cryptographically valid signature does not prove that the legitimate key holder authorized an action.
7. List the fourteen steps of the identity lifecycle and identify which steps were exploited in the Okta support-system and Scattered Spider incidents.
8. Why does this book draw logical roles before mapping products onto them?
9. State Enterprise One's principle AP-11 and explain the risk it addresses.
10. Which of the following are published standards and which are drafts, as of November 2026: WebAuthn Level 3, SD-JWT, SD-JWT VC, OAuth 2.1, Shared Signals Framework 1.0, WIMSE architecture?

## Key takeaways

- Identity replaced network location as the anchor of trust because users, applications and principals all left the perimeter; surveys report that non-human principals now far outnumber people.
- Each stage of identity's evolution — host, network, web federation, cloud-native, agentic — solved one problem and created the next. Enterprises run all of them at once.
- Use attack statistics precisely: initial-access shares vary by year and dataset, and each source measures something different. What they support together is high-volume identity attacks before entry and frequent use of valid accounts, sessions and tokens after it.
- The most consequential identity incidents of recent years exploited tokens, signing keys, recovery processes and non-human credentials — the lifecycle around authentication, not the login itself.
- The identity control plane issues and decides; the data plane enforces. Protect the control plane's keys as the enterprise's most valuable asset, and make sure changed decisions reach enforcement points quickly.
- Draw roles first, then map products. Apply the same lifecycle discipline to every principal, human or not.
- Enterprise One — a regulated payments and lending organization with workforce, customers, partners, workloads and AI agents — is the case study through which every chapter makes these ideas concrete.

## Further reading

- R. Morris and K. Thompson, "Password Security: A Case History" (1979) — the origin of salted, deliberately slow password storage; short and still worth reading.
- R. Ward and B. Beyer, "BeyondCorp: A New Approach to Enterprise Security" (2014), and its successor papers — how one large organization removed network-location trust.
- NIST SP 800-207, *Zero Trust Architecture* (2020) — the reference model used in Part VI.
- Cyber Safety Review Board, *Review of the Summer 2023 Microsoft Exchange Online Intrusion* (2024) — the most detailed public analysis of an identity control-plane compromise.
- NIST SP 800-63-4, *Digital Identity Guidelines* (2025) — the definitions and assurance model used throughout Parts I and II.

## Official references

Status checked and sources accessed on 2026-11-12. Full entries are in the bibliography, which records each official URL (a few report URLs are still being confirmed).

*Table 1.8 — Official references*

| Key | Reference | Status |
|---|---|---|
| [Morris1979Password] | R. Morris, K. Thompson, "Password Security: A Case History," *Communications of the ACM* 22(11), November 1979 | Peer-reviewed article |
| [Steiner1988Kerberos] | J. Steiner, C. Neuman, J. Schiller, "Kerberos: An Authentication Service for Open Network Systems," USENIX Winter Conference, 1988 | Conference paper |
| [RFC4120] | The Kerberos Network Authentication Service (V5), RFC 4120, July 2005 | Proposed Standard (obsoletes RFC 1510) |
| [ITU-X509] | ITU-T Recommendation X.509 (first edition 1988; current edition per ITU-T) | International standard |
| [RFC4511] | LDAP: The Protocol, RFC 4511, June 2006 (RFC 4510–4519 series) | Proposed Standard |
| [MS-ADTS] | Microsoft, [MS-ADTS]: Active Directory Technical Specification | Vendor open specification |
| [RFC2865] | Remote Authentication Dial In User Service (RADIUS), RFC 2865, June 2000 (obsoletes RFC 2138, which obsoleted RFC 2058, 1997) | Draft Standard |
| [RFC2866] | RADIUS Accounting, RFC 2866, June 2000 | Informational |
| [MS-NLMP] | Microsoft, [MS-NLMP]: NT LAN Manager (NTLM) Authentication Protocol | Vendor open specification |
| [RFC1510] / [RFC1487] | Kerberos V5, RFC 1510 (1993; obsoleted by RFC 4120, Historic per RFC 6649); X.500 Lightweight Directory Access Protocol, RFC 1487 (1993; obsoleted by RFC 1777) | Historic / obsoleted |
| [OASIS-SAML2] | Security Assertion Markup Language (SAML) V2.0, OASIS, March 2005 | OASIS Standard |
| [RFC5849] | The OAuth 1.0 Protocol, RFC 5849, April 2010 | Informational |
| [RFC6749] | The OAuth 2.0 Authorization Framework, RFC 6749, October 2012 | Proposed Standard |
| [RFC9700] | Best Current Practice for OAuth 2.0 Security, RFC 9700 (BCP 240), January 2025 | Best Current Practice |
| [RFC6750] | OAuth 2.0 Bearer Token Usage, RFC 6750, October 2012 | Proposed Standard |
| [OIDF-OIDC-CORE] | OpenID Connect Core 1.0 incorporating errata set 2 | OpenID Final (first final 26 February 2014) |
| [W3C-WEBAUTHN-1] | Web Authentication Level 1, W3C, 4 March 2019 | W3C Recommendation (superseded) |
| [W3C-WEBAUTHN-3] | Web Authentication Level 3, W3C, 25 August 2026 | W3C Recommendation |
| [FIDO-2026] | FIDO Alliance, "7 billion passkeys and counting" (15 October 2026) and the separate Passkey Index 2026 | Industry estimates |
| [I-D.wimse-arch] | Workload Identity in a Multi System Environment (WIMSE) Architecture, draft-ietf-wimse-arch-08, July 2026 (IETF WIMSE working group) | Internet-Draft (work in progress) |
| [RFC9901] | Selective Disclosure for JSON Web Tokens (SD-JWT), RFC 9901, November 2025 | Proposed Standard |
| [OIDF-OID4VCI] / [OIDF-OID4VP] / [OIDF-HAIP] | OpenID for Verifiable Credential Issuance 1.0 (September 2025); OpenID for Verifiable Presentations 1.0 (July 2025); OpenID4VC High Assurance Interoperability Profile 1.0 (December 2025) | OpenID Final |
| [W3C-VCDM-2] | Verifiable Credentials Data Model v2.0, W3C, May 2025 | W3C Recommendation |
| [OIDF-SSF] | OpenID Shared Signals Framework 1.0, CAEP 1.0 and RISC 1.0, August 2025 | OpenID Final |
| [RFC10024] | RFC 10024, post-quantum/traditional hybrid (ML-KEM) key agreement for TLS 1.3, August 2026 | Proposed Standard |
| [MCP-2026-07-28] | Model Context Protocol specification, revision 2026-07-28 | Published protocol revision (not a standards-body specification) |
| [NIST-NCCOE-AGENT-2026] | NIST NCCoE, *Accelerating the Adoption of Software and AI Agent Identity and Authorization*, concept paper, 5 February 2026 | Concept paper, initial public draft for comment (not guidance) |
| [JERICHO-2004] | The Open Group, Jericho Forum, founded 2004 ("de-perimeterisation") | Industry forum (historical) |
| [Kindervag2010] | J. Kindervag, *No More Chewy Centers: Introducing the Zero Trust Model of Information Security*, Forrester Research, 2010 | Analyst report |
| [Ward2014BeyondCorp] | R. Ward, B. Beyer, "BeyondCorp: A New Approach to Enterprise Security," *;login:* 39(6), December 2014 | Practitioner article |
| [NIST-SP-800-207] | NIST SP 800-207, *Zero Trust Architecture*, August 2020 | NIST Final |
| [OMB-M-22-09] | OMB M-22-09, *Moving the U.S. Government Toward Zero Trust Cybersecurity Principles*, 26 January 2022 | US federal policy memorandum |
| [CISA-ZTMM-2] | CISA, *Zero Trust Maturity Model*, Version 2.0, April 2023 | US federal guidance |
| [NIST-SP-800-63B-4] | NIST SP 800-63B-4, *Authentication and Authenticator Management*, July 2025 | NIST Final |
| [NIST-IR-8547] | NIST IR 8547, *Transition to Post-Quantum Cryptography Standards*, 27 October 2026 | NIST Final |
| [VZ-DBIR-2026] | Verizon, *2026 Data Breach Investigations Report* | Industry report (confirmed breaches) |
| [MS-MDDR-2025] | Microsoft, *Digital Defense Report 2025* (July 2024–June 2025) and its release announcement | Industry report (attack telemetry) |
| [CS-GTR-2026] | CrowdStrike, *2026 Global Threat Report* (calendar 2025) | Industry report (detections) |
| [CYBERARK-2026] | Palo Alto Networks (which acquired CyberArk in February 2026), *2026 Identity Security Landscape* (n = 2,930 cybersecurity leaders; ratio includes AI agents) | Vendor survey |
| [CISA-AA21-008A] | CISA, *Detecting Post-Compromise Threat Activity in Microsoft Cloud Environments*, AA21-008A, 8 January 2021 | Government advisory |
| [UBER-2022] | Uber Technologies, security update of 19 September 2022 (filed as Exhibit 99.1 to Form 8-K) | Company disclosure |
| [INC-2024-CSRB-M365] | Cyber Safety Review Board, *Review of the Summer 2023 Microsoft Exchange Online Intrusion*, dated 20 March 2024, released 2 April 2024 | Government review |
| [OKTA-2023] | Okta, *Unauthorized Access to Okta's Support Case Management System: Root Cause and Remediation*, 3 November 2023 | Company root-cause analysis |
| [CISA-AA23-320A] | CISA/FBI, *Scattered Spider*, AA23-320A, November 2023 (updated July 2025) | Government advisory |
| [MS-MIDNIGHT-2024] | Microsoft Threat Intelligence, *Midnight Blizzard: Guidance for responders on nation-state attack*, 25 January 2024 (detection on 12 January 2024) | Company report |
| [MANDIANT-UNC5537] | Mandiant, *UNC5537 Targets Snowflake Customer Instances for Data Theft and Extortion*, 10 June 2024 | Threat intelligence report |
| [GTIG-UNC6395] | Google Threat Intelligence Group, *Widespread Data Theft Targets Salesforce Instances via Salesloft Drift*, 26 August 2025 (updated 28 August 2025) | Threat intelligence report |
