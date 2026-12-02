---
chapter: "4"
title: "Identity Architecture and Ecosystem"
part: "I"
status: COMPLETE
version: 0.4.4
standards_checked: 2026-11-13
depth: Full
omitted_template_sections:
  - "10 Detailed message exchanges, 11 Data formats: protocol messages belong to Chapters 12-16; this chapter shows roles, not wire formats"
  - "12 Cryptographic foundations: Chapter 4A"
  - "Protocol operation and detailed attack scenarios: the protocol chapters (12-17) and Chapter 54 own them; this chapter keeps architecture-level attacks in Table 4.6"
  - "Production deployment: Chapter 57 (identity platform deployment); performance and scalability: Chapter 60 (availability, capacity)"
enterprise_one_elements: [C-01, C-02, C-03, C-04, C-05, C-06, C-07, C-08, C-09, C-10, C-11, C-12, C-13, C-14, C-15, C-16, C-17, C-18, C-19, C-21, C-22, C-23, C-24, C-25, C-26, C-30, C-33, C-34, C-36, C-37, AP-02, AP-03, AP-06, AP-07, AP-09, TB-2W, TB-2C, TB-5, TB-7, TB-8, TB-9, C-38, C-29, AF-01, TB-0, TB-3]
labs: ["01"]
code: [labs/lab-01-keycloak-idp/src/e1lab.py, labs/lab-01-keycloak-idp/tests/validate.py, labs/lab-01-keycloak-idp/tests/test_verifier.py]
independent_review: "passed 2026-11-21 and 2026-11-23 (rules retrofit); Lab 01 compose path executed by the author 2026-11-23 (15/15 live, 13/13 offline)"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.4.0 retrofits the editorial rules of 2026-11-23 (Section 4.2.1 Where this sits with Figure 4.0 (CD-1); Section 4.5.1 numbered walkthrough of Figure 4.3 with a signing-key failure branch; Section 4.7.3 When not to use it; Foundations subsections renumbered; 0.3.1 archived in archive/ch04-v0.3.1-rules/)"
---

# Chapter 4 — Identity Architecture and Ecosystem

## Chapter overview

An identity architecture is not a product. It is a set of **logical roles** — identity provider, relying party, authorization server, resource server, broker, directory, credential store, decision and enforcement points, trust authorities — connected by **trust relationships**: decisions, made once and then relied on continuously, about whose keys, assertions, policies and signals to accept. Products implement several roles at once, and that convenience hides the most consequential architectural choices: which roles share a failure domain, which share keys, and which trust each other.

This chapter names the roles precisely, with the terms each standard uses for them, and maps them onto Enterprise One's components. It then examines the trust relationships between the roles and how failures travel along them: a compromise travels along *trust* (whoever trusts a stolen key accepts what it signs), an outage travels along *runtime dependency* (whoever needs a live answer stops when it is unavailable), and staleness travels along *caches* (whoever holds an old answer keeps using it). Those three propagation paths shape most of the design decisions in the rest of the book.

The chapter's laboratory (Lab 01) builds the first piece of Enterprise One's identity estate: a Keycloak identity provider with separate workforce and customer realms, a confidential client that authenticates with a private key, a browser client that must use Proof Key for Code Exchange (PKCE), and a token check that a resource server can rely on.

## Learning objectives

After studying this chapter you will be able to:

1. Name the logical roles of an identity architecture, the terms each major standard uses for them, and the responsibility of each.
2. Map any identity product onto the roles it plays, and explain why the mapping, not the product, is the architecture.
3. Identify the trust relationships between roles — key trust, configuration trust, transitive trust and runtime dependency — and draw them for a system you know.
4. Predict how a compromise, an outage or stale data at one component propagates, and what bounds the propagation.
5. Compare centralized, federated, brokered and decentralized identity architectures.
6. Build a Keycloak identity provider with realm-as-code and verify, with positive and negative tests, the role separation it provides (Lab 01).

## 4.1 Why

### 4.1.1 Historical background

The roles of today's identity architectures were named one protocol at a time. Before them, each application was its own identity system: it kept a user table, verified passwords itself and decided access in its own code. That arrangement had three limits that every later role was invented to remove — a copy of every credential in every application (one breach exposed them all), no single place to disable a person or a key (revocation meant visiting every application), and no way for one system to rely on another's verification without sharing secrets.

**Kerberos** (1988; Chapter 18) named the first widely deployed trusted third party: a Key Distribution Center made up of an *authentication server*, which verifies the user once, and a *ticket-granting service*, which issues tickets for individual services. The separation of "authenticate once" from "issue many tickets" is the ancestor of the split between an identity provider and an authorization server.

**Security Assertion Markup Language (SAML) 2.0** (OASIS Standard, 2005) named the *identity provider* (IdP), which authenticates the user and issues a signed assertion, and the *service provider* (SP), which consumes the assertion and creates its own session. Federation metadata — signed documents describing each party's endpoints and keys — made the trust between them explicit and configurable.

**Authorization roles** were named in two steps. The IETF's policy framework (RFC 2753, January 2000) defined the *policy enforcement point* (PEP), where decisions are enforced, and the *policy decision point* (PDP), where they are made [RFC2753]. The eXtensible Access Control Markup Language (**XACML**; OASIS, version 1.0 in 2003, version 3.0 in January 2013) adopted them and added the *policy information point* (PIP) that supplies attributes and the *policy administration point* (PAP) that manages policy [OASIS-XACML-3]. The vocabulary outlived the XML policy language: NIST SP 800-207 describes Zero Trust architectures with a *policy engine* and *policy administrator*, which together form the policy decision point, and a *policy enforcement point* [NIST-SP-800-207], and the OpenID AuthZEN Authorization API 1.0 (OpenID Final, January 2026) standardizes the call from PEP to PDP [OIDF-AUTHZEN] (Chapters 26 and 27).

**OAuth 2.0** (RFC 6749, 2012) named four roles: *resource owner*, *client*, *authorization server* and *resource server* [RFC6749]. **OpenID Connect** (OIDC, 2014) layered authentication on top, calling the authorization server that authenticates users an *OpenID Provider* (OP) and the client that relies on it a *Relying Party* (RP) [OIDF-OIDC-CORE]. Later specifications let each role describe itself in metadata: authorization servers (RFC 8414), clients (RFC 7591) and protected resources (RFC 9728) [RFC8414][RFC7591][RFC9728].

Two newer specifications address the *relationships* between roles rather than the roles themselves. The **OpenID Shared Signals Framework (SSF) 1.0** (OpenID Final, August 2025) defines *transmitters* and *receivers* of security events, so that a change at one role reaches the others (Chapter 40A). **OpenID Federation** defines *trust anchors*, *intermediate entities* and *leaf entities* that publish signed statements about themselves and their subordinates, so that trust can be established by following a chain of statements rather than by configuring every pair of parties by hand (Chapter 20). Version 1.0 became an OpenID Final specification on 17 February 2026 [OIDF-FED-1.0]; version 1.1, approved as Final in May 2026, separates the protocol-independent trust framework from *OpenID Federation for OpenID Connect 1.1* [OIDF-FED-1.1].

NIST SP 800-63-4 uses a parallel vocabulary for human digital identity — credential service provider, verifier, identity provider and relying party — which Chapter 2 introduced.

### 4.1.2 Problems being solved

- **Products hide roles.** A single identity platform can be directory, credential store, verifier, identity provider (IdP), authorization server, decision point and risk engine at once. Without the role map, architects cannot see which of those functions share keys, administrators and failure domains.
- **Trust relationships are implicit.** Every relying party that accepts an IdP's tokens has made a trust decision, but few organizations can list them. When a signing key is stolen, the question "who trusts this key?" has to be answerable in minutes.
- **Failures propagate further than expected.** A compromised broker can impersonate users at every application behind it; an unavailable decision point can stop every payment; a key rotation that relying parties do not pick up can lock everyone out. Each follows from a relationship that was designed without considering failure.
- **Architecture styles are chosen by default.** Whether to centralize, federate, broker or decentralize identity is a decision with consequences for blast radius, privacy and operability, but it is often inherited from whichever product was bought first.

## 4.2 Foundations

### 4.2.1 Where this sits

<!-- html-figure: ch04-where -->
<!-- static-only -->
![Figure 4.0 — Where the logical roles of identity architecture sit in the Enterprise One ecosystem (CD-1)](../../diagrams/canonical/CD-1.svg)

Highlighted in the interactive edition: Workforce IdP (C-01); Directory (AD) (C-02); Customer IdP / AS (C-03); Risk engine (C-05); Federation broker (C-06); M2M auth server (C-07); MFA and passkeys (C-08); IGA / CIEM (C-11); Policy admin (C-14); Policy decision (C-15); ReBAC store (C-16); Token exchange (C-17); API gateway (C-18); Access proxy (C-19); SPIRE (C-22); Private PKI (C-25); HSM / KMS (C-26); Shared Signals (C-30).
<!-- /static-only -->

*Figure 4.0 — Where the logical roles of identity architecture sit in the Enterprise One ecosystem (CD-1).*

Figure 4.0 highlights the components that this chapter maps to logical roles (Section 4.4.8): the identity providers per population — the workforce IdP C-01, the customer IdP and authorization server C-03, the partner broker C-06 and the M2M authorization server C-07 — with their verifiers (MFA and passkey services C-08, risk engine C-05) and the directory C-02; the decision side — policy administration C-14, the policy decision service C-15 and the relationship store C-16; the token services C-17; the enforcement points at the edge, the API gateway C-18 and the access proxy C-19; the workload identity issuer SPIRE C-22; and the trust authorities, private PKI C-25 and HSM/KMS C-26. What connects them is the subject of Section 4.4.10: every edge is a trust relationship carried by a signed artefact (an ID token, an access token, a SAML assertion, an SVID, a policy bundle) or a runtime call (a decision request, a JWKS fetch, a signal through the Shared Signals hub C-30). Each region is taken apart later: authentication in Part II (CD-3), federation in Part III (CD-4), authorization in Part IV (CD-5), machine identity in Part V (CD-6). Governance through the IGA platform C-11 is Part VII.

### 4.2.2 Before you read

- **Chapter 2** — the five functions of the access chain; this chapter assigns them to components.
- **Chapter 3** — identity types and the planes that issue them.
- **Chapter 4A** (read alongside) — keys and signatures, which every trust relationship here depends on.

### 4.2.3 Key terms

*Table 4.1 — Logical roles and the names standards give them*

| Book role | Responsibility | Names in standards |
|---|---|---|
| Authoritative source | Says which identities should exist and with what core attributes | HR or registry ("source of truth"); not a protocol role |
| Directory | Stores identities and attributes; answers lookups | Lightweight Directory Access Protocol (LDAP) directory server; System for Cross-domain Identity Management (SCIM) service provider (RFC 7643/7644) |
| Credential store | Holds authenticator records: password hashes, passkey public keys, client keys | Part of the CSP (NIST SP 800-63-4) |
| Verifier (authenticator) | Checks authenticators presented by a claimant | Verifier (NIST SP 800-63B-4); Kerberos authentication server. Not the OpenID4VP *verifier* of a presented credential (Chapter 50) |
| Identity provider | Authenticates subjects and issues assertions or ID tokens about them | IdP (SAML, NIST SP 800-63C-4); OpenID Provider (OIDC) |
| Relying party | Accepts assertions or ID tokens and creates its own session | Service provider (SAML); Relying Party (OIDC, NIST) |
| Authorization server / token service | Issues access tokens; exchanges tokens | Authorization server (OAuth); security token service; Kerberos ticket-granting service |
| Resource server | Accepts access tokens and serves protected resources | Resource server / protected resource (OAuth, RFC 9728) |
| Federation broker | Is a relying party to upstream IdPs and an IdP to downstream relying parties | "Identity broker", "proxy IdP"; no single standard term |
| Policy enforcement point | Applies decisions in the request path | PEP (XACML, NIST SP 800-207, AuthZEN) |
| Policy decision point | Evaluates policy and returns decisions | PDP (XACML, AuthZEN); in NIST SP 800-207 the policy engine and policy administrator together form the PDP |
| Policy information point | Supplies attributes to decisions | PIP (XACML) |
| Policy administration point | Authors, reviews and publishes policy | PAP (XACML). NIST SP 800-207's *policy administrator* is not a PAP: it acts on the policy engine's decisions |
| Trust authority | Issues the certificates, keys or statements that others anchor trust on | Certificate authority; Trust Anchor (OpenID Federation — an entity, not a key); the signing authority of a SPIFFE trust domain, published in its SPIFFE bundle |
| Key custody | Protects private keys and performs operations with them | Hardware security module (HSM); key management service (KMS) |
| Signal transmitter / receiver | Sends or receives security events about sessions and accounts | Transmitter, receiver (OpenID SSF) |

Two terms need care. **Relying party** in NIST and OIDC means the party that relies on an *authentication* result; an OAuth *resource server* relies on an *authorization* grant. One application is often both — it signs users in with OIDC and calls APIs with access tokens — but the roles have different trust decisions (Chapter 16). **Identity provider** is often used for whole products; this book uses it only for the role of issuing assertions or ID tokens.

## 4.3 Mental models

### 4.3.1 Roles, not products

A product such as Entra ID or Keycloak plays several logical roles at once: verifier, IdP, authorization server, directory, policy administration point. Reasoning about roles shows what a product failure or misconfiguration actually breaks.

**Rule:** draw the architecture in roles first and map products onto it second.

### 4.3.2 Trust is a directed graph with keys on the edges

Every "A trusts B" is concretely "A accepts something signed by a key B controls". Following the keys shows how a single compromise propagates.

**Rule:** for every trust edge, name the key, where it lives and how fast it can be rotated.

### 4.3.3 Decide in the control plane, enforce in the data plane

Policy decision points decide; enforcement points apply decisions on every request, often long after the decision was made.

**Rule:** keep enforcement close to the resource and decisions short-lived.

### 4.3.4 Design for bounded failure

Identity components fail — outages, bad configuration, stolen keys. Good architecture limits how far each failure spreads.

**Rule:** for each component, know its blast radius and the failure domain that contains it (Figure 4.4).

## 4.4 Mechanics

### 4.4.1 Sources, directories and credential stores

The **authoritative source** answers "should this identity exist?" — HR for employees, the service catalogue for workloads, the partner for partner users (Chapter 3). The **directory** answers "what are this identity's attributes now?" and is usually a replica or projection of the authoritative source, kept current by provisioning (Chapters 19 and 41). The **credential store** holds what is needed to verify authenticators: salted password hashes, passkey public keys, registered client keys. Separating them matters because they fail differently. A compromised directory leaks attributes; a compromised credential store can enable offline guessing of passwords (Chapter 6); a compromised authoritative source creates identities that every downstream system will provision faithfully.

At Enterprise One, the HR system (C-12) and identity governance (C-11) are authoritative for the workforce; Active Directory (C-02) is a directory, credential store and Kerberos key distribution center for the on-premises estate; and the customer identity platform keeps its directory and credentials in a dedicated store (C-04).

### 4.4.2 Verifiers and identity providers

A **verifier** checks an authenticator — a password, a passkey assertion, a client's signed assertion. An **identity provider** turns a successful verification into a portable statement: a SAML assertion or an OIDC ID token, signed with the IdP's key, saying who the subject is, how and when they authenticated, and for which relying party. The relying party then trusts the IdP's *signing key* and *metadata* rather than verifying the user itself.

That shift is the central bargain of federation. It removes passwords from relying parties and concentrates authentication where it can be done well (Enterprise One's AP-02 and AP-03), at the price of making the IdP's signing key a target whose compromise affects every relying party at once (Section 4.5.2; Chapter 1, Storm-0558 and Golden SAML). Who holds that key is itself an architectural fact. Enterprise One's workforce IdP (C-01) is Microsoft Entra ID, a cloud service whose signing keys Microsoft generates, holds and rolls; trusting it means trusting the vendor's key custody, as Storm-0558 showed. Its self-hosted issuers — the Keycloak-based customer IdP (C-03), broker (C-06) and machine-to-machine (M2M) authorization server (C-07) — keep keys Enterprise One manages itself (Chapter 4A, Table 4A.6).

### 4.4.3 Authorization servers and resource servers

An **authorization server** issues access tokens that let a client call a **resource server** within limits — scopes, audience, lifetime — and, in OAuth, on behalf of a resource owner (Chapter 13). The authorization server decides *whether to issue* a token; the resource server decides *whether this token permits this request* and enforces the answer. The resource server's checks — signature, algorithm, issuer, audience, lifetime — are where many vulnerabilities live, which is why Lab 01 builds a verifier and attacks it (Section 4.10.1).

In practice the IdP and the authorization server are usually one product: Enterprise One's customer identity platform (C-03) is both OpenID Provider and authorization server. They remain separate *roles*: the same product authenticates the customer and issues ID tokens to the mobile app (IdP role), and issues access tokens for the payments API (authorization server role), with different keys, lifetimes and audiences. Token exchange services (C-17) are authorization servers too: they issue new tokens in exchange for existing ones (Chapter 15).

### 4.4.4 Brokers

A **federation broker** sits between upstream identity providers and downstream relying parties. To each partner's IdP it is a relying party; to Enterprise One's applications it is an identity provider. Brokers simplify integration — one federation per partner instead of one per partner per application — and allow consistent policy, attribute mapping and step-up. They also introduce **transitive trust**: downstream applications trust whatever the broker asserts, so the broker must bind each upstream issuer to the subjects it may assert (Section 4.6.2). Enterprise One's partner broker (C-06) feeds partner portals *and*, for specific partner cases, both identity planes — the only sanctioned path across TB-2W and TB-2C — so each plane must in turn map brokered users to partner-only identities and roles. AWS Identity and Access Management (IAM) Identity Center (C-09) plays the broker role between the workforce IdP and AWS accounts (Chapter 17).

### 4.4.5 Decision and enforcement points

The PEP, PDP, PIP and PAP of Chapter 2 complete the picture. Identity products often embed a decision point — conditional-access policies inside a workforce IdP, scopes evaluated by an authorization server — while applications embed enforcement. Enterprise One externalizes fine-grained business decisions to a policy decision service (C-15) with an AuthZEN interface, governed through a policy administration pipeline (C-14), with enforcement at the gateway (C-18), proxy (C-19), mesh (C-21) and services (AP-06; Chapters 26 and 27).

### 4.4.6 Trust authorities and key custody

A **trust authority** issues what others anchor on: a certificate authority (CA) issues certificates (C-25); SPIRE, the reference implementation of the Secure Production Identity Framework for Everyone (SPIFFE), issues workload identities — SPIFFE Verifiable Identity Documents (SVIDs) — for its trust domain and publishes the trust domain's signing keys in a SPIFFE bundle (C-22); an OpenID Federation trust anchor signs statements about subordinate entities. **Key custody** protects private keys and performs operations with them: a hardware security module (HSM) or key management service (KMS) (C-26) signs without releasing the key. Enterprise One treats key custody as its own trust boundary (TB-9, AP-09), administered separately from the systems that request signatures (Chapters 31 and 35). Not every key can live there: vendor-operated services hold their own keys, and some self-hosted products keep keys in their own key stores — an exception that must be recorded with its compensating controls (Chapter 4A, Section 4A.8.1). Keycloak is an example: it has no native HSM key provider, although HSM vendors supply key-provider plugins through its extension interface.

### 4.4.7 Signals

Decisions made in one role must reach others when facts change: an account disabled in HR, a session revoked at the IdP, a device found non-compliant. **Transmitters** and **receivers** of the OpenID Shared Signals Framework carry such events between roles and organizations (Chapter 40A). Enterprise One's Shared Signals hub (C-30) is a transmitter and receiver: it relays session and account events from the identity planes to relying parties that can receive them (Chapter 40A covers which events each product can send and receive).

### 4.4.8 Mapping Enterprise One's components to roles

Interactive Figure 4.1 maps Enterprise One's identity-plane components to the roles they play. Selecting a component shows its roles; selecting a role shows which components play it. Components with no identity role of their own (the clusters, secrets manager, certificate automation, SIEM, device management, network access control, agent runtime and logging pipeline) are omitted.

<!-- html-figure: ch04-roles -->
<!-- static-only -->
*Figure 4.1 — Logical roles played by Enterprise One's identity-plane components (selection). Interactive in the HTML edition.*

| Component | Logical roles |
|---|---|
| C-12 HR system | Authoritative source |
| C-11 Identity governance (IGA) | Authoritative source; Policy information point (PIP); Policy administration point (PAP) |
| C-37 SCIM services | Directory |
| C-02 Active Directory | Directory; Credential store; Verifier (authenticator); Identity provider / OpenID Provider; Authorization server / token service; Policy information point (PIP) |
| C-01 Workforce IdP (Entra ID) | Directory; Verifier (authenticator); Identity provider / OpenID Provider; Authorization server / token service; Policy decision point (PDP); Signal transmitter / receiver |
| C-08 MFA and passkey services | Verifier (authenticator) |
| C-03 Customer IdP (Keycloak) | Verifier (authenticator); Identity provider / OpenID Provider; Authorization server / token service; Signal transmitter / receiver |
| C-04 Customer identity store | Directory; Credential store |
| C-05 Risk engine | Policy information point (PIP); Signal transmitter / receiver |
| C-06 Partner federation broker | Federation broker; Relying party / service provider; Identity provider / OpenID Provider |
| C-09 AWS IAM Identity Center | Federation broker; Relying party / service provider; Identity provider / OpenID Provider |
| C-10 AWS IAM / STS | Authorization server / token service; Policy decision point (PDP) |
| C-07 M2M authorization server | Authorization server / token service; Verifier (authenticator) |
| C-17 Token exchange service | Authorization server / token service |
| C-33 CI/CD platform (pipeline OIDC tokens) | Identity provider / OpenID Provider |
| C-23 EKS Pod Identity / IRSA | Relying party / service provider |
| C-24 IAM Roles Anywhere | Relying party / service provider |
| C-13 PAM platform | Credential store; Policy enforcement point (PEP); Policy decision point (PDP) |
| C-14 Policy administration | Policy administration point (PAP) |
| C-15 Policy decision service | Policy decision point (PDP) |
| C-16 Relationship store | Policy decision point (PDP); Policy information point (PIP) |
| C-18 API gateway | Policy enforcement point (PEP); Resource server |
| C-19 Identity-aware proxy | Policy enforcement point (PEP); Relying party / service provider |
| C-21 Service mesh | Policy enforcement point (PEP) |
| C-34 MCP gateway | Policy enforcement point (PEP); Resource server |
| C-22 SPIRE | Verifier (authenticator); Trust authority |
| C-25 Private PKI | Trust authority |
| C-26 HSM / KMS | Key custody |
| C-30 Shared Signals hub | Signal transmitter / receiver |
| C-36 Verifiable credential issuer / verifier | Credential issuer / presentation verifier |
<!-- /static-only -->

Three observations follow from the map.

**Some components play many roles.** The workforce IdP is directory, verifier, identity provider, authorization server, decision point (conditional access) and signal transmitter. That is normal, but it means a compromise of its administration plane affects all six roles, and its availability is a dependency of every workforce sign-in — including federation into AWS (C-09) and privileged elevation (C-13). Because C-01 is a vendor service, Enterprise One accepts this concentration on the strength of the vendor's assurance and compensates with administrative separation in its own tenant (TB-8), relying-party-side key controls and tested break-glass access (Chapters 43, 57 and 60).

**Some roles are played by many components.** Enforcement is distributed — gateway, proxy, mesh, privileged access management (PAM), every service — because only the component in the request path can enforce (Chapter 2, Section 2.4.6). Verification of authenticators is distributed — workforce IdP, multi-factor authentication (MFA) services, customer IdP, M2M authorization server, SPIRE — because each population and credential type needs its own.

**Roles that should not share a product, do not.** The customer IdP is not the workforce IdP (AP-02); policy decisions are not made inside the gateway's configuration; key custody is a separate service. Each separation is a deliberate limit on blast radius.

### 4.4.9 Deployable services and failure domains

A logical role is a responsibility; a **deployable service** is something that runs, scales and fails. Deciding which roles share a deployable service is deciding which roles share a failure domain. Enterprise One applies three rules:

- **Separate by population.** Workforce, customer and partner identity run as separate deployments with separate administrators and keys (AP-02, TB-2W, TB-2C, TB-7). In Lab 01 they are separate Keycloak realms, which separate issuers, keys and configuration but share a server and a master-realm administrator; production deploys them separately, with separate administrators (Chapter 57).
- **Separate decision from enforcement, but place decisions close to enforcement.** Policy is authored once and evaluated by replicas near each enforcement point, so a central outage does not stop every service (AP-06, Chapter 27).
- **Separate key custody from key use where the product allows it.** Signing services request signatures from C-26 rather than holding exportable keys (AP-09). Where they cannot — a vendor-held key, or a product whose keys live in its own key store — the exception is recorded with compensating controls (Chapter 4A, Section 4A.8.1).

### 4.4.10 Kinds of trust relationship

Most arrows in an identity architecture are one of four kinds of relationship, and each fails differently. Certificate and federation-metadata trust are forms of key trust; provisioning feeds (HR to governance to directories) are configuration trust, because downstream systems faithfully create what the feed says should exist.

*Table 4.2 — Kinds of trust relationship*

| Relationship | Example | What it means | How failure travels |
|---|---|---|---|
| Key trust | A relying party accepts tokens signed by the keys in an IdP's JSON Web Key Set (JWKS); a workload accepts certificates that chain to a CA | "Anything signed by this key is from that party" | A stolen or misused key lets an attacker speak as the party to everyone who trusts it |
| Configuration trust | A PDP loads the policy bundle it is given; a broker accepts the partners configured in it; a directory provisions the users an HR feed lists | "Whatever this configuration says is what we intend" | Tampered configuration is applied faithfully everywhere it is loaded |
| Transitive trust | Applications behind a broker trust the broker's assertions about partner users | "We trust the parties our trusted party trusts" | A compromise upstream reaches every party downstream of the intermediary |
| Runtime dependency | A resource server needs a decision from the PDP; a workload needs a new certificate from SPIRE | "We need a live answer to proceed" | An outage stops every dependent once its cached answers expire |

A fifth effect, **staleness**, is the shadow of every cache. Relying parties cache keys, decisions, sessions and tokens so that they can survive outages and stay fast; the same caches keep acting on old facts after a revocation (Chapter 1, Figure 1.3). Every cache in the architecture is a trade between availability and freshness, and should be chosen per path (AP-07).

Figure 4.2 shows Enterprise One's principal trust relationships.

```mermaid
flowchart LR
    subgraph EXT["Outside Enterprise One"]
        MSFT["IdP vendor key custody"]
        PIDP["Partner IdPs"]
    end
    subgraph TB9["TB-9 key custody"]
        HSM["Key custody C-26"]
        PKI["Private PKI C-25 (CA keys)"]
    end
    subgraph TB7["TB-7 partner boundary"]
        BRK["Partner broker C-06"]
        PORT["Partner portals"]
    end
    subgraph TB2W["TB-2W workforce plane"]
        WIDP["Workforce IdP C-01"]
        APPS["Workforce apps and SaaS"]
    end
    subgraph TB0["TB-0 edge"]
        PROXY["Identity-aware proxy C-19"]
        GW["API gateway C-18"]
    end
    subgraph TB5["TB-5 AWS accounts"]
        AWSIC["AWS IAM Identity Center C-09"]
    end
    subgraph TB8["TB-8 privileged administration"]
        PAM["PAM C-13"]
    end
    subgraph TB2C["TB-2C customer plane"]
        CIAM["Customer IdP C-03"]
        CAPI["Customer APIs"]
    end
    subgraph AUTHZ["Authorization services"]
        PAP["Policy administration and bundle distribution C-14"]
        PDP["PDP replicas C-15"]
    end
    subgraph TB4["TB-4 runtime trust domain"]
        SPIRE["SPIRE C-22"]
        MESH["Service mesh C-21"]
    end
    MSFT -- "key trust (vendor-held key)" --> WIDP
    HSM -- "runtime dependency (signing)" --> PKI
    WIDP -- "key trust" --> PROXY
    WIDP -- "key trust" --> APPS
    WIDP -- "key trust" --> AWSIC
    WIDP -- "key trust" --> PAM
    CIAM -- "key trust" --> GW
    PIDP -- "key trust (metadata)" --> BRK
    BRK -- "transitive trust" --> PORT
    BRK -- "transitive trust" --> WIDP
    BRK -- "transitive trust" --> CIAM
    PAP -- "configuration trust" --> PDP
    PDP -- "runtime dependency" --> GW
    PDP -- "runtime dependency" --> MESH
    GW -- "transitive trust (gateway-validated requests)" --> CAPI
    PKI -- "key trust (certificates)" --> SPIRE
    SPIRE -- "key trust (SVIDs)" --> MESH
```
<!-- html-figure: ch04-mmd-1 -->

*Figure 4.2 — Principal trust relationships at Enterprise One (simplified): an overlay of relationship kinds on the components of canonical diagram CD-1 (Figure 4.0), which remains the authoritative component view; components are grouped by the trust boundary each component sits behind (Appendix A). The identity-aware proxy and API gateway are shown at the edge (TB-0) although they serve the workforce and customer planes respectively. Arrows point from the party trusted to the party that relies on it, and each is labelled with one of the kinds in Table 4.2. The partner broker feeds partner portals and, for specific partner cases, both identity planes. The workforce IdP's signing key is held by its vendor; the private public key infrastructure (PKI) signs through key custody. The upstream CA for SPIRE is shown as the private PKI; Chapter 32 discusses the alternatives.*

## 4.5 End-to-end flows

### 4.5.1 One request, many roles

Figure 4.3 follows one workforce request through the roles it touches: a person signs in to the HR portal, which then calls an API.

```mermaid
sequenceDiagram
    autonumber
    participant U as Person (subject)
    participant P as HR portal (client and relying party)
    participant I as Workforce IdP C-01 (verifier, IdP, authorization server)
    participant A as HR API (resource server, PEP)
    participant D as Policy decision service C-15 (PDP)
    U->>P: Open the portal
    P-->>U: Redirect to the IdP (authorization request with PKCE challenge)
    U->>I: Authorization request (via the browser)
    I->>U: Authenticate (passkey)
    Note over I: Signs with the vendor-held signing key
    I-->>U: Redirect back with authorization code
    U->>P: Authorization code
    P->>I: Token request (code, PKCE verifier)
    alt verifier matches and code is valid
        I-->>P: ID token and access token
    else
        I-->>P: invalid_grant - no tokens
    end
    Note over P: Relying party role - validates the ID token, creates a session
    P->>A: Call the API with the access token
    Note over A: Resource server role - validates signature, issuer, audience, lifetime
    A->>D: Decision request (subject, action, resource, context)
    D-->>A: Permit
    A-->>P: Response
```
<!-- html-figure: ch04-mmd-2 -->

*Figure 4.3 — Roles touched by one workforce sign-in and one API call (C-01, C-15; TB-2W). The IdP and authorization server are one product but two roles; the portal is both a relying party (for the ID token) and an OAuth client (for the access token); the API is a resource server and an enforcement point. The PKCE verifier travels on the back-channel token request, which is why an intercepted code alone is useless (Chapter 13).*

The same flow in numbered steps (AF-01), with the role each component plays at each step and the trust relationship it relies on:

1. **Client, starting the flow.** The HR portal, an OAuth client registered at the workforce IdP C-01, finds no session. It generates a PKCE verifier, keeps it, and redirects the browser to C-01 with an authorization request carrying the challenge, its client identifier and a registered redirect URI. *Relies on:* configuration trust — C-01 will only redirect to URIs registered for this client.
2. **Verifier.** C-01 authenticates the person with a device-bound passkey through MFA and passkey services C-08 (Chapter 8). *Relies on:* the public key bound at enrollment.
3. **Identity provider and authorization server.** C-01 issues an authorization code to the registered redirect URI. The code is worth nothing without the verifier from step 1.
4. **Token service.** The portal sends the code and the verifier on the back channel; C-01 checks that the verifier hashes to the challenge and that the code is fresh and bound to this client, and returns an ID token and an access token signed with its signing key — vendor-held for Entra ID (Section 4.4.6). If the check fails, C-01 returns `invalid_grant` and no tokens (the `alt` branch of Figure 4.3).
5. **Relying party.** The portal validates the ID token — signature against C-01's published keys, issuer, audience (its own client identifier), lifetime, nonce — and creates its own session. *Relies on:* key trust in C-01's signing key, learned from its metadata.
6. **Resource server and enforcement point.** The portal calls the HR API with the access token. The API validates signature, issuer, audience (the API, not the portal) and lifetime; a token for another audience is refused even though C-01 signed it.
7. **Policy decision point.** The API asks the policy decision service C-15 for a decision on subject, action, resource and context, and receives *permit*. *Relies on:* runtime trust — if C-15 is unreachable, the API's fail mode decides (Section 4.6.1).
8. **Accountability.** C-01 logs the authentication and issuance, C-15 the decision with its policy version, the API the access — all to the logging pipeline C-38 and SIEM/ITDR C-29 with a shared correlation identifier (Chapter 55).

Eight steps, four components and eight roles — client and relying party (the portal), verifier, identity provider and authorization server (C-01), resource server and enforcement point (the API), decision point (C-15) — resting on three kinds of trust (configuration, key, runtime), with one product, C-01, playing three of the roles. That is the point of Section 4.3.1: an outage of C-01 stops steps 2–4 for every application, and a misconfiguration of one role (a wildcard redirect URI) does not show up in any other.

**Failure branch — the signing key.** An attacker obtains the key C-01 uses to sign tokens (in a vendor-held estate this is the vendor's incident; Chapter 1's Storm-0558 entry is the precedent). Steps 1–4 are no longer needed: the attacker mints an access token for the HR API directly. Step 6 *accepts* it — signature, issuer, audience and lifetime are all valid — because key trust is exactly what step 6 checks. Step 7 permits it if the forged token names a subject with the right entitlements. Audience restriction does not help, because the attacker can mint a token for any audience; what bounds the damage is how many relying parties trust that one key (every relying party of C-01 — the reason TB-2W and TB-2C use different keys) and detection at step 8, where C-29 can notice tokens with no matching authentication event at C-01. Recovery is a trust reset: rotate the key, remove the old one from every cache and revoke what it signed (Section 4.6.1, Chapter 56). Compromise travels along trust; Figure 4.4 shows how far.

### 4.5.2 Following a failure

Interactive Figure 4.4 lets the reader choose a failure and see which components it reaches, by which relationship, and what bounds it.

<!-- html-figure: ch04-blast -->
<!-- static-only -->
*Figure 4.4 — Failure propagation for ten failures at Enterprise One. Interactive in the HTML edition.*

| Failure | Mode | Origin | Affected | Propagates via | Bounded by | Mitigations | Chapters |
|---|---|---|---|---|---|---|---|
| Workforce IdP signing key stolen | Compromise | C-01 Workforce IdP (Entra ID) | C-19 Identity-aware proxy, Workforce apps and SaaS, C-09 AWS IAM Identity Center, AWS accounts, C-13 PAM, C-18 API gateway | Key trust: every relying party accepts any token signed with the key, whoever signed it — including the federation into AWS (C-09) and privileged elevation (C-13). | Not bounded by token lifetime: the attacker mints new tokens. The key is held by the IdP vendor, so the bound is the vendor's detection and key roll plus how fast relying parties drop the old key from their caches. | Vendor custody is a trust decision: rely on the vendor's assurance and incident commitments. On Enterprise One's side: accept only keys currently published in the issuer's metadata and flush key caches on demand; tenant- and audience-restricted validation; detect tokens with no matching sign-in event; rehearsed distrust runbook. | 4A, 12A, 56 |
| Workforce IdP unavailable | Outage | C-01 Workforce IdP (Entra ID) | C-19 Identity-aware proxy, Workforce apps and SaaS, C-09 AWS IAM Identity Center, AWS accounts, C-13 PAM | Runtime dependency: new sign-ins, token refreshes, AWS console federation and privileged elevation need the IdP. | Existing sessions and unexpired tokens keep working while relying parties validate locally with cached keys — until those caches expire and a refetch also fails; impact grows as sessions expire. | The vendor's availability commitments; session and token lifetimes chosen with outage tolerance in mind; tested break-glass access for AWS and PAM (Chapter 43). | 43, 60 |
| Partner broker compromised | Compromise | C-06 Partner broker | Partner portals, C-01 Workforce IdP (Entra ID), C-03 Customer IdP, Workforce apps and SaaS, Customer APIs, C-18 API gateway | Transitive trust: the partner portals and both identity planes accept what the broker asserts about partner users, and pass it on to their own relying parties. | Bounded to the brokered accounts and the access granted to them in each plane — provided each plane binds the broker's issuer to partner-only identities and roles. Without that binding, the broker can assert any user. | The broker's own signing keys (self-hosted Keycloak; a recorded custody exception, Chapter 4A) under administrative separation and signing-log reconciliation; each plane maps brokered users to partner-only identities and roles; per-partner policies; monitoring of broker administration; broker kill switch. | 17, 48 |
| One partner's IdP compromised | Compromise | A partner's IdP | C-06 Partner broker, Partner portals | Key trust: the broker accepts assertions signed with that partner's key, as configured in federation metadata. | Bounded to that partner's tenant only if the broker binds each partner issuer to its own tenant and attribute namespace; otherwise the partner can assert users of other partners. | Issuer-to-tenant binding at the broker; reject assertions about subjects outside the partner's namespace; downstream assertions carry the original partner issuer; partner-level kill switch. | 17, 48 |
| Policy bundle distribution unavailable | Outage | C-14 Policy administration | C-15 PDP, C-18 API gateway, C-21 Service mesh | Runtime dependency: PDP replicas near each enforcement point (AP-06) depend on the bundle service for new policy, and act on stale policy without it. | Decisions continue on the last bundle; staleness grows until distribution recovers, and urgent policy changes (such as a revoked entitlement) do not take effect. | Bundle age monitoring with a maximum staleness per path; emergency deny lists that can be pushed by another route; redundant distribution. | 27, 60 |
| Local PDP replica unavailable (payments) | Outage | C-15 PDP | C-18 API gateway, Customer APIs | Runtime dependency: the payment API's enforcement point needs a decision for each request from its local replica. | Bounded to the paths that replica serves: payment and privileged paths fail closed (AP-07) and stop; other paths behave according to their declared fail mode. | More than one replica per enforcement point; explicit fail modes per path; capacity and latency budgets. | 27, 60 |
| Policy store tampered with | Compromise | C-14 Policy administration | C-15 PDP, C-18 API gateway, C-21 Service mesh, Customer APIs, Microservices | Configuration trust: every decision point loads the policy bundle it is given. | Not bounded by enforcement: the enforcement points faithfully apply the wrong policy. | Policy as code with review; signed policy bundles verified by the PDP; alerts on policy changes outside the pipeline. | 25, 27 |
| Issuing CA key compromised | Compromise | C-25 Private PKI | C-22 SPIRE, C-21 Service mesh, Microservices, C-24 IAM Roles Anywhere, C-18 API gateway | Key trust (certificates): anything whose trust anchor is the compromised CA or its root accepts certificates the attacker issues. | Every relying party anchored on the compromised CA or its root, until the CA is removed from trust bundles or revoked and relying parties check revocation (many mesh and workload validators do not). Short certificate lifetimes limit how long issued certificates live, not how long the attacker can issue. | Issuing CA keys in HSM; name constraints on issuing CAs; anchor on the issuing CA rather than the root where the platform allows; revocation checking where feasible; rehearsed trust-bundle replacement; the offline root allows a replacement CA (recovery). | 31, 56 |
| SPIRE server unavailable | Outage | C-22 SPIRE | C-21 Service mesh, Microservices | Runtime dependency: agents need new SVIDs as old ones near expiry; new nodes and new registration entries need the server. | Running workloads keep valid SVIDs up to the SVID lifetime (SPIRE defaults: 1 hour for X.509-SVIDs, 5 minutes for JWT-SVIDs; Enterprise One's values are set in Chapter 32). New nodes and new registration entries fail first; new pods on existing nodes may still be served from the agent's cache. | Highly available SPIRE servers; SVID lifetimes longer than the target recovery time; alerts on issuance failures. | 32, 60 |
| Key custody misused (signing on demand) | Compromise | C-26 HSM / KMS | C-25 Private PKI, C-22 SPIRE, C-21 Service mesh, Microservices, C-24 IAM Roles Anywhere, C-15 PDP, C-18 API gateway | Key trust: everything that trusts a key the custody service holds — CA certificates and signed policy bundles. (The workforce IdP's keys are vendor-held, and the Keycloak issuers' keys sit in their own key providers; Chapter 4A, Table 4A.6.) | Key extraction is prevented by hardware, but a principal allowed to request signatures can still sign; bounded by key-usage permissions and logging. | Separate key administrators from key users (AP-09); per-key usage policies; signing logs reconciled with issuance logs; dual control for roots. | 4A, 31, 35 |
<!-- /static-only -->

Three lessons recur across the scenarios.

**Compromise of an issuer is not bounded by token lifetime.** Short-lived tokens limit how long a *stolen token* is useful. They do nothing against a stolen *signing key*, because the attacker issues fresh tokens. The bounds are key custody, detection and how quickly relying parties stop trusting the key — which is why Chapter 56 treats key compromise as its own incident class. For a vendor-held key, custody and detection are largely the vendor's, so the customer's levers are its relying parties' key handling and its own detection of tokens without a matching sign-in.

**Outages are bounded by caches; compromises are amplified by them.** Cached keys let relying parties keep validating tokens while the IdP is down; the same caching delays the removal of a compromised key. Each cache needs both a freshness bound and a way to flush it on demand.

**Transitive trust needs explicit limits.** A broker is only as safe as its binding of each upstream issuer to the subjects that issuer may assert. Without that binding, the weakest partner's IdP can assert identities belonging to other partners — the federation equivalent of the confused deputy (Chapter 17). The same applies one level down: because Enterprise One's broker feeds both identity planes, each plane must treat the broker as an issuer of partner identities only, or a broker compromise becomes a compromise of both planes.

## 4.6 Failure modes

### 4.6.1 Operational failure modes

*Table 4.3 — Failure modes of identity architecture components*

| Failure | Effect | Mitigation |
|---|---|---|
| Signing key rotated without overlap | Relying parties with cached keys reject new tokens | Publish the new key before using it; keep the old key until caches expire (Chapter 12A) |
| JWKS endpoint unreachable | New keys cannot be fetched; tokens signed with unknown keys are rejected | Cache with bounded lifetime; high availability for metadata endpoints |
| Clock skew between issuer and relying party | Valid tokens rejected or expired tokens accepted | Time synchronization; small, explicit leeway (Lab 01 uses 30 seconds) |
| Broker misconfigured for a new partner | Partner users rejected, or worse, accepted for the wrong tenant | Issuer-to-tenant binding tested at onboarding |
| Decision point overloaded | Latency or errors at every enforcement point | Local replicas; per-path fail modes; capacity tests (Chapter 60) |

### 4.6.2 Designing for bounded failure

The scenarios translate into design rules applied throughout the book:

1. **Inventory trust.** For each IdP, authorization server, CA and broker, record who trusts it and how the trust is configured (metadata URL, pinned keys, trust bundle). Enterprise One keeps this inventory with the application registry (Chapter 29).
2. **Constrain what each trusted party may assert.** Relying parties check issuer *and* audience; brokers bind issuers to namespaces; mesh policies bind SPIFFE IDs to services.
3. **Separate the key from the service, or record why not.** Self-hosted signing keys live in custody and the issuer requests signatures, so key-use logs can be reconciled with issuance logs. Vendor-held keys and products that cannot use external custody are recorded as exceptions with their compensating controls.
4. **Choose fail modes and cache lifetimes per path.** Payment and privileged paths fail closed and accept less staleness; read paths may fail open within bounds (AP-07).
5. **Rehearse rotation.** Key and trust-bundle rotation are routine operations, tested before they are needed (Chapters 31 and 60).

### 4.6.3 Common mistakes and anti-patterns

- Describing the architecture by product names instead of roles.
- Running workforce and customer identities in one tenant or realm "to save effort".
- Letting each application verify passwords itself instead of relying on an IdP.
- Treating "the IdP" and "the authorization server" as one trust decision, with one key, lifetime and audience for everything.
- Trusting a broker's assertions without checking which upstream issuer they came from.
- Keeping signing keys exportable on the IdP's own hosts — or assuming a vendor-operated IdP's keys are under your own custody.
- Linking an upstream identity to a local account by matching an unverified email address.
- Using one cache lifetime for keys, decisions and sessions everywhere, without considering revocation.
- Accepting product defaults for scopes, audiences and token lifetimes without review.

## 4.7 Trade-offs

### 4.7.1 Comparison: products versus roles

Every identity product in Enterprise One's estate can be described by its role map, and products should be compared on the roles they play *and how well they separate them*. When evaluating a product, ask: which roles does it play; can its keys be held in external custody; can each role's configuration be managed as code; can its administrative plane be separated from the data it serves; which standards does each role implement; and how does it behave when its dependencies fail. ADR-001 records why Keycloak is the reference identity provider for labs and the customer plane, and ADR-002 why OpenID Connect is the default federation protocol.

### 4.7.2 Architecture decision guidance

When adding a component to the identity architecture, answer and record:

1. Which logical roles does it play?
2. Which existing roles does it trust, and by which kind of relationship (key, configuration, transitive, runtime)?
3. Who trusts it, and what may it assert to them?
4. Where are its keys held, and who can request signatures?
5. What happens to its dependents if it is compromised, unavailable or stale, and what bounds each case?
6. Which of its roles could share a failure domain with an existing component, and should they?

The recurring choices behind those answers are:

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Architecture style for a population | Centralized · federated hub per population · brokered · decentralized (holder-held) credentials | A hub per population for workforce and customers (AP-02); a broker where many upstream IdPs serve the same applications (partners, AWS accounts); holder-held credentials where the subject brings issuer-signed evidence (customer onboarding) | More IdPs to operate; a broker adds transitive trust and becomes a high-value target; issuer trust lists and revocation to manage (Table 4.5) |
| Where an issuer's signing key lives | External custody, the issuer requesting signatures (HSM/KMS) · the product's own key store · vendor-held | External custody wherever the product supports it (AP-09); vendor-held when the issuer is a vendor service | Integration effort and signing latency; a recorded exception with compensating controls; reliance on the vendor's custody and detection (Section 4.4.6) |
| Fail mode and cache lifetime of a runtime dependency | Fail closed with short caches · fail open within a staleness bound | Fail closed on payment and privileged paths (AP-07); bounded fail-open on read paths | Lost availability during outages; for the bound, exposure to stale permits, revoked keys or removed entitlements |
| How relying parties learn that facts changed | Wait for expiry · poll the source · receive signals (SSF) | Signals where the relying party can act on them (Section 4.4.7), with short lifetimes as the backstop | Expiry: exposure equals lifetime. Polling: load and latency. Signals: receiver implementation and delivery monitoring |

*Table 4.4 — Architecture decision guidance.*

### 4.7.3 When not to use it

The role-first architecture of this chapter is the right way to *reason* about any identity estate. Several of its design choices, applied mechanically, are wrong:

- **A federation broker in front of a single upstream IdP.** A broker earns its place when many IdPs serve the same applications (partners, AWS accounts). With one upstream, it adds a transitive trust edge, a second set of keys and a high-value target, and buys nothing. Federate the applications directly with the IdP and introduce the broker when the second upstream arrives (Chapter 17).
- **One deployable service per logical role.** Splitting roles that a protocol binds together — an OpenID Provider and the authorization server issuing its access tokens — into separate products adds integration and outage surface without isolating much: the roles can and should use different keys, lifetimes and audiences inside one product (Section 4.4.3), but they share one administrative plane and one deployment, and splitting the product does not change what a compromise of the issuing side can sign. Separate *failure domains* where the risk differs (TB-2W from TB-2C, administration from runtime), and use realms, tenants and separate keys inside one product where it does not (Section 4.4.9).
- **External key custody for every issuer.** AP-09 prefers it, but a vendor-operated IdP such as Entra ID holds its own signing keys, and a development environment does not justify an HSM. Accept vendor-held keys as a recorded exception with compensating controls — fast detection of anomalous tokens and a rehearsed trust-reset procedure — rather than building a custody layer the product cannot use (Section 4.4.6).
- **Shared Signals for relying parties that cannot act on them.** A SAML application with no back channel cannot receive a session-revoked event. Signals there are monitoring theatre; use short sessions, forced reauthentication at the IdP and, for high-value legacy applications, an access proxy (C-19) that *can* act on the signal (Chapter 39).
- **Holder-held (decentralized) credentials as the workforce sign-in.** Wallet credentials suit onboarding evidence; for daily sign-in they add issuer trust lists, status checking and wallet support to a problem a workforce IdP already solves (Chapters 49, 50).

The strongest honest statement about this architecture is that it trades *simplicity* for *bounded failure*: more components, more keys and more relationships to operate, in return for compromises and outages that stop at a known boundary. For an estate too small to operate the components well, fewer components operated well is the better trade.

## 4.8 Production reality

### 4.8.1 Architecture patterns

*Table 4.5 — Identity architecture styles*

| Style | Description | Strengths | Weaknesses | Enterprise One use |
|---|---|---|---|---|
| Centralized | One identity system authenticates everyone for every application | Simple; consistent policy | One failure and breach domain; poor fit for partners and customers | Rejected for the enterprise as a whole (AP-02) |
| Federated, hub per population | One IdP per population; applications federate to the relevant hub. Trust is either *bilateral* (pairwise metadata exchange) or *multilateral* (established through a federation operator's signed statements — long-standing SAML metadata aggregates in research and education, and OpenID Federation trust chains) | Separate breach domains; strong authentication concentrated; multilateral trust scales to many parties | More IdPs to operate; cross-population cases need care; multilateral trust depends on the federation operator's governance, and OpenID Federation deployments are still maturing | Workforce (C-01) and customer (C-03) planes, bilateral; OpenID Federation optional for partners (Chapter 20) |
| Brokered | A broker federates many upstream IdPs to many applications | One integration per upstream IdP; consistent policy | Transitive trust; broker becomes a high-value target | Partners (C-06); AWS account access (C-09) |
| Decentralized (holder-held credentials) | Subjects present issuer-signed credentials from their wallets; verifiers check issuers | Data minimization; no IdP in the presentation path | Issuer trust management; revocation; wallet ecosystem dependence | Optional customer onboarding (C-36, Chapter 50) |

**Centralized and decentralized identity** are often presented as opposites. In practice enterprises combine them: a centralized workforce IdP for employees, federation for partners, and decentralized credentials accepted at the edge for customer onboarding. The architectural question is not which style to adopt but **where each one's trust decisions sit**: in a centralized model, with the IdP; in a federated model, in the metadata each relying party accepts; in a decentralized model, in the list of issuers each verifier trusts.

### 4.8.2 Operations and monitoring

The role map gives operations its checklist. For each **issuer** (IdP, authorization server, CA, SPIRE): key-rotation schedule and last rotation, JWKS or trust-bundle publication health, signing-log volume compared with issuance-log volume. For each **relying party and resource server**: which issuers and audiences it accepts, how it caches keys, and its behaviour when an issuer is unreachable. For each **decision point**: latency, error rate and the fail mode of each dependent path. For each **broker**: the upstream issuers it accepts and the namespaces bound to them. Changes to any of these — a new trusted issuer, a new signing key, a new partner, a policy change outside the pipeline — are security events (Chapters 53 and 55).

## 4.9 Security

*Table 4.6 — Threats to the identity architecture as a whole*

| Category | Content |
|---|---|
| **Assets** | Signing keys of IdPs, authorization servers and CAs; federation metadata and trust bundles; policy bundles; administrative access to identity products; the inventory of trust relationships |
| **Threat actors** | Attackers seeking to impersonate any user (key theft, metadata tampering); insiders with administrative access to identity products; compromised partners; compromised build pipelines that deploy identity configuration |
| **Entry points** | Administrative consoles and APIs of identity products; metadata and JWKS endpoints; configuration pipelines; broker federation onboarding; key-custody signing APIs |
| **Trust boundaries** | TB-2W and TB-2C (separate planes), TB-7 (partners), TB-8 (privileged administration), TB-9 (key custody) |
| **Attack scenarios** (STRIDE; MITRE ATT&CK where one applies) | Signing-key theft or misuse — forged tokens everywhere (Spoofing; T1606.002 *Forge Web Credentials: SAML Tokens* for Golden SAML); malicious metadata, federation or trust-bundle change — attacker's key trusted (Tampering, Spoofing; T1484.002 *Trust Modification*); broker issuer confusion — one partner asserts another partner's users (Spoofing, Elevation of privilege); broker account linking by unverified email — an upstream IdP's email claim takes over a local account (Spoofing; Chapters 17 and 48); pre-account hijacking where email is the username and is not verified (Spoofing; Chapters 11 and 48); mix-up across authorization servers — a client sends a code or token to the wrong server, mitigated by issuer identification in authorization responses (RFC 9207) [RFC9207] (Spoofing, Information disclosure); decision-point outage forcing fail-open (Denial of service, Elevation of privilege); policy tampering (Tampering) |
| **Preventive controls** | Key custody with separated administration, or vendor assurance for vendor-held keys; signed metadata and pinned issuers; issuer-to-namespace binding at brokers and partner-only roles for brokered users in each plane; account linking by (issuer, subject), never by unverified email; email verification before an email becomes a username; issuer identification in authorization responses; per-path fail modes; policy as code with signed bundles |
| **Detective controls** | Reconciliation of signing logs with issuance logs; alerts on metadata, federation, trust-bundle and policy changes; tokens with no matching authentication event; new account links (Chapter 53) |
| **Recovery** | Key rotation and relying-party cache flush; trust-bundle replacement; partner kill switch at the broker; policy rollback (Chapters 56 and 60) |

## 4.10 Practice

### 4.10.1 Practical implementation: Lab 01

Lab 01 (`labs/lab-01-keycloak-idp/`) builds the first identity provider of the book with Keycloak 26.8, the reference IdP chosen in ADR-001. Keycloak organizes configuration into **realms**, each with its own users, clients, signing keys and issuer. The lab creates two realms to model Enterprise One's separate planes, and keeps their configuration as code: JSON realm templates rendered by `make init` and imported when Keycloak starts.

*Table 4.7 — What Lab 01 builds and the role each element plays*

| Element | Role | Configuration that matters |
|---|---|---|
| Realm `e1-workforce` | Workforce IdP and authorization server | Own issuer and signing keys; 300-second access tokens; no self-registration |
| Realm `e1-customers` | Customer IdP and authorization server | Own issuer and signing keys; self-registration with email as username (email verification is off only because the lab has no mail server — see Table 4.6, pre-account hijacking) |
| Client `e1-hr-portal` | Public browser client and relying party | Authorization code with PKCE (S256) required; exact redirect URI; password grant disabled |
| Client `e1-reporting-service` | Confidential client | `private_key_jwt` with an ES256 key; client credentials only; default scopes reduced to `basic` (Keycloak adds `service_account` itself); full scope disabled; audience mapper for the reports API |
| `tests/validate.py`, `tests/test_verifier.py` | Play the resource server | Verify tokens and run the negative tests, live against Keycloak and offline with throw-away keys |

The resource-server check is the part most often implemented badly, so the lab writes it out (Listing 4.1). It is teaching code: production services use a maintained library, configured to perform the same checks (Chapter 12A).

*Listing 4.1 — The resource server's token check in Lab 01 (excerpt of `labs/lab-01-keycloak-idp/src/e1lab.py`; Python 3.13 with `cryptography` 50.0.1). Teaching code: it shows every check, but it is not a complete JOSE implementation.*

```python
def _key_algorithm(jwk: dict) -> str:
    """The one algorithm this key may be used with: its JWK `alg`, else the default for its key type."""
    if jwk.get("alg"):
        return jwk["alg"]
    return {"RSA": "RS256", "EC": "ES256"}.get(jwk.get("kty"), "")

def verify_access_token(token: str, jwks: dict, issuer: str, audience: str, leeway: int = 30,
                        allowed_algs: frozenset = frozenset({"RS256"}), token_type: str = "Bearer") -> dict:
    """Verify algorithm (bound to the key), signature, token type, issuer, audience and lifetime.

    allowed_algs is configured per issuer (Lab 01's realms sign with RS256). token_type is the
    issuer's access-token marker: Keycloak puts typ="Bearer" in the payload; an RFC 9068 issuer
    sets the header typ to "at+jwt" instead. Raises TokenRejected with the reason.
    """
    try:
        h64, p64, s64 = token.split(".")
        header, claims, sig = json.loads(b64u_dec(h64)), json.loads(b64u_dec(p64)), b64u_dec(s64)
        alg = header.get("alg")
        if alg not in allowed_algs:                  # never "none", never an algorithm this issuer does not use
            raise TokenRejected(f"algorithm {alg!r} not allowed for this issuer")
        if header.get("crit"):                       # RFC 7515 4.1.11: no critical extensions are understood here
            raise TokenRejected(f"unsupported critical header parameters {header['crit']!r}")
        keys = [k for k in jwks.get("keys", []) if k.get("kid") == header.get("kid") and k.get("use", "sig") == "sig"]
        if not keys:
            raise TokenRejected("signing key not found in the issuer's JWKS")
        if _key_algorithm(keys[0]) != alg:           # the key, not the token, decides the algorithm
            raise TokenRejected(f"algorithm {alg!r} does not match the key's algorithm {_key_algorithm(keys[0])!r}")
        key, signing_input = _public_key(keys[0]), f"{h64}.{p64}".encode()
        try:
            if alg == "RS256":
                key.verify(sig, signing_input, padding.PKCS1v15(), hashes.SHA256())
            elif alg == "PS256":
                key.verify(sig, signing_input, padding.PSS(padding.MGF1(hashes.SHA256()), 32), hashes.SHA256())
            elif alg == "ES256" and len(sig) == 64:
                key.verify(encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")),
                           signing_input, ec.ECDSA(hashes.SHA256()))
            else:
                raise ValueError("bad signature length")
        except Exception as exc:
            raise TokenRejected("signature invalid") from exc
        if claims.get("typ") != token_type and header.get("typ") != "at+jwt":
            raise TokenRejected(f"not an access token (typ {claims.get('typ')!r})")
        if claims.get("iss") != issuer:
            raise TokenRejected(f"issuer {claims.get('iss')!r} is not {issuer!r}")
        aud = claims.get("aud")
        if audience not in (aud if isinstance(aud, list) else [aud]):
            raise TokenRejected(f"audience {aud!r} does not include {audience!r}")
        exp, nbf = claims.get("exp"), claims.get("nbf", 0)
        if not isinstance(exp, (int, float)) or not isinstance(nbf, (int, float)):
            raise TokenRejected("exp missing or not numeric")
        now = time.time()
        if exp < now - leeway:
            raise TokenRejected("token expired")
        if nbf > now + leeway:
            raise TokenRejected("token not yet valid")
        return claims
    except TokenRejected:
        raise
    except Exception as exc:                         # malformed input of any kind is a rejection
        raise TokenRejected("malformed token") from exc
```

The lab's validation was run on 2026-11-13 against Keycloak 26.8.2 on OpenJDK 21: all 15 live checks and 13 offline verifier tests pass. Its **security checks** demonstrate the relationships of this chapter as failures that must not happen, and each asserts the *reason* for rejection, so deleting any of the main checks from the verifier makes a test fail:

- a token issued for the reports API is rejected for another audience;
- it is rejected with the customer realm's keys (key lookup), and — separately — for the customer issuer even with the correct workforce keys (the issuer check);
- a payload edited after signing is rejected (the signature check);
- an unsigned token with `alg` set to `none` is rejected;
- offline, with throw-away keys: an expired or not-yet-valid token, an unknown `crit` header, an ID token presented as an access token, an algorithm that does not match the key, and a malformed claim are all rejected;
- a replayed client assertion is refused;
- the private-key client is refused even when it presents **the secret Keycloak actually stores for it** — read through the admin API — because the authenticator type, not the absence of a secret, is the control;
- the browser client cannot use the password grant or start a flow without PKCE, and an unregistered redirect URI is refused without a redirect.

The client assertion follows RFC 10070 (November 2026), which updates RFC 7523: the issuer identifier is its only audience and its header is typed `client-authentication+jwt`. Keycloak 26.8.2 accepts that — and still accepts the token endpoint URL as the audience too, which RFC 10070 now says MUST NOT be used [RFC10070]. Servers should be checked against it as they are upgraded. The lab runs Keycloak in a container (`make up`) or from the distribution, and serves plain HTTP on the loopback interface only; later labs add TLS and the `*.enterprise-one.test` names.

One result is worth noticing. With Keycloak's default client scopes, the reporting service's token also carried an `account` audience: the `roles` scope adds the audience of every client whose roles the subject holds, and Keycloak gives every service-account user the `account` client's default roles. Reducing the client's default scopes to `basic` left exactly one audience, and disabling full scope keeps unrequested roles out of the token. Defaults are part of the architecture, and every default scope is a statement about who should accept the token.

### 4.10.2 Exercises

1. **Lab 01.** Complete Lab 01. Then add a second confidential client in the *workforce* realm without the reports-API audience mapper, and extend `validate.py` to prove that its token — signed with the right key by the right issuer — is rejected by the reports API, and that the rejection reason is the audience.
2. **Role map.** Draw the role map for an identity product you know: list every role it plays and the keys and administrators each role uses.
3. **Trust inventory.** For one application you know, list every issuer, key set and trust bundle it trusts, how each is configured, and how quickly you could remove one.
4. **Blast radius.** Choose one scenario from Figure 4.4 and design a change to Enterprise One that halves its blast radius. What does the change cost in availability or operations?

### 4.10.3 Investigation

Read the US Cyber Safety Review Board's 2024 report on the Storm-0558 compromise of a Microsoft signing key. Map the attack onto this chapter's roles and trust graph: which key, which trust edges it was accepted on, and which rule in Section 4.3, and which design rule in Section 4.6.2, would have bounded the damage.

### 4.10.4 Architecture challenge

Enterprise One plans to replace its Keycloak customer IdP (C-03) with a managed service without downtime for its 2 million customers. Using the roles and trust relationships of this chapter, design the migration: which roles move first, how relying parties are moved, how signing keys are trusted across both issuers during the transition, and how you would roll back.

### 4.10.5 Review questions

1. Name the four OAuth 2.0 roles and the corresponding OpenID Connect and SAML terms for the parties that issue and consume authentication results.
2. What is the difference between a verifier and an identity provider?
3. Why are the identity provider and authorization server separate roles even when one product plays both?
4. What does a federation broker add, and what new trust relationship does it create?
5. Name the four kinds of trust relationship in Table 4.2 and how failure travels along each.
6. Why does a short access-token lifetime not limit the impact of a stolen signing key?
7. Why do caches bound outages but amplify compromises?
8. What do OpenID Federation trust anchors and trust chains change about how trust is established?
9. What attack does RFC 9207 address, and which role's response carries the fix?
10. In Lab 01, why was the reporting service's token audience reduced, and what default caused the extra audience?
11. Enterprise One federates its workforce, brokers its partners and may accept verifiable credentials from customers. For each, where does the trust decision sit, and what would change if the workforce plane were centralized with the customer plane?

## Key takeaways

- An identity architecture is a set of logical roles and the trust relationships between them; products are bundles of roles.
- Identity provider and authorization server, relying party and resource server, decision and enforcement point are distinct roles with distinct trust decisions, even when one product plays several.
- Failures travel by four relationships: key trust, configuration trust, transitive trust and runtime dependency; caches turn outages into delays and compromises into longer exposures.
- A stolen signing key is not bounded by token lifetime; key custody, detection and fast distrust are the bounds — and for a vendor-operated IdP, custody is the vendor's.
- Brokers need issuer-to-namespace binding; resource servers need issuer, audience and algorithm checks; every default is a trust decision.
- Lab 01 makes these properties testable: separate realms, private-key client authentication, PKCE, audience restriction and the negative tests that prove them.

## Further reading

- RFC 2753, *A Framework for Policy-based Admission Control*, and OASIS, *eXtensible Access Control Markup Language (XACML) Version 3.0* — where the PEP/PDP and PIP/PAP vocabulary comes from.
- OpenID Foundation, *OpenID Federation 1.1* — trust anchors and trust chains as an alternative to pairwise configuration.
- RFC 9207, *OAuth 2.0 Authorization Server Issuer Identification* — a short specification that shows how a missing identity check between roles becomes an attack.
- Keycloak documentation, *Server Administration Guide* — realms, clients, identity brokering and user federation as implemented in the lab's IdP.

## Official references

Status checked on 2026-11-13. Full entries are in the bibliography.

*Table 4.8 — Official references*

| Key | Reference | Status |
|---|---|---|
| [RFC6749] | The OAuth 2.0 Authorization Framework, RFC 6749, October 2012 | Proposed Standard |
| [OIDF-OIDC-CORE] | OpenID Connect Core 1.0 incorporating errata set 2 | OpenID Final |
| [OASIS-SAML2] | Security Assertion Markup Language (SAML) V2.0, March 2005 | OASIS Standard |
| [OASIS-XACML-3] | eXtensible Access Control Markup Language (XACML) Version 3.0, approved January 2013 | OASIS Standard |
| [NIST-SP-800-207] | NIST SP 800-207, *Zero Trust Architecture*, August 2020 | NIST Final |
| [OIDF-AUTHZEN] | OpenID AuthZEN Authorization API 1.0, January 2026 | OpenID Final |
| [OIDF-FED-1.0] | OpenID Federation 1.0, 17 February 2026 | OpenID Final |
| [OIDF-FED-1.1] | OpenID Federation 1.1 and OpenID Federation for OpenID Connect 1.1, May 2026 | OpenID Final |
| [RFC2753] | A Framework for Policy-based Admission Control, RFC 2753, January 2000 | Informational |
| [RFC7523] | JSON Web Token (JWT) Profile for OAuth 2.0 Client Authentication and Authorization Grants, May 2015 | Proposed Standard |
| [RFC10070] | Updates to OAuth 2.0 JWT Client Authentication and Assertion-Based Authorization Grants, November 2026 (updates RFC 7521, 7522, 7523, 9126) | Proposed Standard |
| [RFC7636] | Proof Key for Code Exchange by OAuth Public Clients, RFC 7636, September 2015 | Proposed Standard |
| [OIDF-SSF] | OpenID Shared Signals Framework Specification 1.0, August 2025 | OpenID Final |
| [RFC8414] | OAuth 2.0 Authorization Server Metadata, RFC 8414, June 2018 | Proposed Standard |
| [RFC7591] | OAuth 2.0 Dynamic Client Registration Protocol, RFC 7591, July 2015 | Proposed Standard |
| [RFC9728] | OAuth 2.0 Protected Resource Metadata, RFC 9728, April 2025 | Proposed Standard |
| [RFC9207] | OAuth 2.0 Authorization Server Issuer Identification, RFC 9207, March 2022 | Proposed Standard |
| [RFC7643] / [RFC7644] | System for Cross-domain Identity Management: Core Schema and Protocol, RFC 7643 and RFC 7644, September 2015 | Proposed Standard |
| [RFC4511] | LDAP: The Protocol, RFC 4511, June 2006 | Proposed Standard |
| [NIST-SP-800-63-4] | NIST SP 800-63-4, *Digital Identity Guidelines*, July 2025 | NIST Final |
| [KEYCLOAK-26.8] | Keycloak 26.8 documentation and release notes (26.8.2, 5 November 2026) | Project documentation |
