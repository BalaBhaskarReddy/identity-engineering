---
chapter: "17"
title: "Enterprise Federation and Single Sign-On"
part: "III"
status: COMPLETE
version: 0.2.3
standards_checked: 2026-11-21
depth: Focused
omitted_template_sections:
  - "OpenID Federation trust chains and trust marks: Chapter 20"
  - "Multi-tenant B2B SaaS identity design: Chapter 48"
  - "Directory synchronisation and hybrid identity: Chapters 18 and 44"
  - "Production scaling of brokers: Chapter 57"
enterprise_one_elements: [C-01, C-03, C-06, C-09, C-30, TB-2W, TB-2C, TB-7, AF-01, AF-02, AF-06, C-08, C-10, C-11, C-12, C-31, C-37, C-38, C-29, AZ-04]
labs: ["08"]
code: [labs/lab-08-federation-broker/src/broker_lab.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 17.2.1 Where this sits with Figure 17.0 (CD-4); new Section 17.5.3 flagship walkthrough FS-03 (accessing an enterprise SaaS application through federation) with an SSO-bypass and integration-token failure branch; Section 17.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch17-v0.1.1-rules/)"
---

# Chapter 17 — Enterprise Federation and Single Sign-On

## Chapter overview

Chapters 12 and 16 described the protocols; this chapter is about the relationships they serve. **Federation** is a trust relationship across administrative domains: one organisation accepts another's statements about who a user is. **Single sign-on** is a user experience: one authentication, many applications. They often coincide but are not the same: SSO inside one company needs no federation, and federation can be used without SSO.

Enterprises federate in every direction: the workforce IdP to hundreds of SaaS applications, partners' IdPs into partner portals, corporate customers' IdPs into B2B services, and the workforce IdP into cloud providers. The engineering is less about message formats than about trust: who is authoritative for which users, which attributes are accepted and how they map to local permissions, how assurance carries across, how keys and metadata are managed, and how a federation is ended. This chapter covers architectures (bilateral, hub-and-spoke, multilateral), identity brokering and gateways, home realm discovery, account linking, B2B federation and the federation lifecycle. Lab 08 builds a broker's decision logic.

## Learning objectives

After studying this chapter you will be able to:

1. Distinguish federation from SSO, and identify the trust decisions in any federated login.
2. Compare bilateral, brokered and multilateral federation topologies and their failure and compromise domains.
3. Design home realm discovery and account linking that cannot be abused for takeover.
4. Map upstream attributes and assurance safely to local roles and levels.
5. Run a federation lifecycle: onboarding, metadata and key management, monitoring and off-boarding.

## 17.1 Why

### 17.1.1 Historical background

Enterprise SSO began inside organisations — Kerberos and web access management products in the 1990s and 2000s (Chapter 18) — and crossed organisational boundaries with SAML, Shibboleth and Liberty Alliance federations in the 2000s (Chapter 12). Research and education built **multilateral federations** in which a federation operator publishes signed metadata aggregates listing hundreds of IdPs and SPs, and interfederation services such as eduGAIN, operated by GÉANT, connected national federations. The SaaS wave of the 2010s made the workforce IdP a federation hub with hundreds of SP relationships; OpenID Connect added mobile-friendly federation; and identity brokers emerged to translate protocols and normalise partner identities.

Federation's central risk became visible in 2023: in the **Storm-0558** intrusion, an actor used a Microsoft consumer-account signing key to forge tokens that Exchange Online accepted for enterprise mailboxes, because of a validation gap between key scopes; the US Cyber Safety Review Board reviewed the incident in 2024 [INC-2024-CSRB-M365] (Chapter 1 records the CSRB findings). Federation multiplies whatever a signing key or a validation rule gets wrong.

### 17.1.2 Problems being solved

- **One identity per person across organisations**, without duplicate accounts and passwords at every partner.
- **Joiner-mover-leaver at the source**: a partner's leaver loses access everywhere when their home IdP disables them.
- **Authentication at the party that knows the user best**, with that party's MFA and policies.
- **Scale**: hundreds of SaaS SPs and partners without bilateral negotiation of every detail.
- **Protocol diversity**: SAML partners, OIDC applications and legacy systems in one estate.

## 17.2 Foundations

### 17.2.1 Where this sits

<!-- html-figure: ch17-where -->
<!-- static-only -->
![Figure 17.0 — Where enterprise federation and single sign-on sit in the federation trust architecture (CD-4)](../../diagrams/canonical/CD-4.svg)

Highlighted in the interactive edition: Employee; Partner user; Partner IdP; Federation trust anchor; Vendor key custody; Workforce IdP (C-01); Federation broker (C-06); Customer IdP / OP (C-03); SaaS applications; Internal apps; Partner portals; Identity Center (C-09); AWS IAM / STS (C-10).
<!-- /static-only -->

*Figure 17.0 — Where enterprise federation and single sign-on sit in the federation trust architecture (CD-4).*

Figure 17.0 is the whole federation trust architecture, and this chapter is about its shape rather than any one protocol. On the workforce side, the workforce IdP C-01 is a hub federating bilaterally with SaaS applications (SAML, Chapter 12, or OIDC, Chapter 16), internal applications and AWS IAM Identity Center C-09, which in turn federates into AWS accounts through AWS IAM/STS C-10 across TB-5 (Chapters 33, 58); its signing keys are vendor-held. On the partner side, across TB-7, partner IdPs assert their users to the federation broker C-06, which applies home-realm discovery, domain authority, account linking, attribute and assurance policy, and re-issues OIDC tokens to partner portals — or, for specific cases, into the customer and workforce planes (AF-06). A federation trust anchor (OpenID Federation, Chapter 20) can replace pairwise metadata with signed trust chains. What crosses each edge is an assertion or ID token signed by a key the receiver learned from metadata; what must travel alongside it is provisioning — SCIM accounts and deprovisioning from the IGA platform C-11 through C-37 (Chapter 19) — and, where supported, CAEP events through C-30 (Chapter 40A). Upstream is authentication (Part II); downstream, each application's own session (Chapter 10) and authorization (Part IV).

### 17.2.2 Before you read

- **Chapter 4** — Enterprise One's identity planes and trust boundaries.
- **Chapter 12** — SAML (metadata, SP- and IdP-initiated SSO).
- **Chapter 16** — OpenID Connect (ID tokens, (`iss`, `sub`) account keys, logout).

### 17.2.3 Key terms

| Term | Meaning |
|---|---|
| Federation | Trust relationship in which one domain accepts another's identity assertions |
| Single sign-on (SSO) | User experience of one authentication for many applications |
| Identity broker | An intermediary that is an RP/SP to upstream IdPs and an IdP/OP to downstream applications |
| Federation gateway | A broker at a network or organisational edge, often translating protocols |
| Home realm discovery (HRD) | Choosing which IdP should authenticate a user |
| Account linking | Associating a federated identity (IdP, subject) with a local account |
| Metadata aggregate | Signed document listing many federation members' entity metadata |
| Federation assurance level (FAL) | NIST SP 800-63C level for the strength of the assertion protocol |
| Attribute release policy | Which attributes an IdP sends to which RP, by agreement |

*Table 17.1 — Key terms — Enterprise Federation and Single Sign-On.*

## 17.3 Mental models

### 17.3.1 Federation is outsourced authentication, not outsourced authorization

The relying side accepts *who* the user is from the partner; *what* the user may do stays a local decision, informed but not dictated by partner attributes.

**Rule:** map partner attributes through local allowlists; never let a partner's group name become a local permission directly.

### 17.3.2 Every IdP is authoritative for some users and none of the others

A partner IdP may speak for `@acme.example`; it may not speak for `@globex.example` or for Enterprise One's own employees.

**Rule:** bind each IdP to the namespaces it is authoritative for, and reject assertions outside them.

### 17.3.3 A broker concentrates trust and risk

A broker simplifies applications — they trust one issuer — but the broker's compromise or misconfiguration affects every downstream application and every upstream relationship.

**Rule:** treat the broker as a tier-0 system: hardened, monitored, with its own key custody and change control.

### 17.3.4 Federations end

Partners are acquired, contracts expire, IdPs are breached. A federation without an off-boarding path is a standing door.

**Rule:** design off-boarding — disable, end sessions, revoke tokens, remove metadata — before onboarding the first partner.

## 17.4 Mechanics

### 17.4.1 Federation architectures

**Bilateral** federation connects one IdP and one SP by exchanging metadata directly: simple, explicit, but O(n×m) relationships. **Hub-and-spoke** puts a broker between many IdPs and many SPs: each side configures one relationship with the hub, and the hub applies policy. **Multilateral** federation relies on a federation operator that vets members and publishes a signed metadata aggregate; members trust the operator's signature and per-entity metadata, and entity categories govern attribute release. **OpenID Federation** (Chapter 20) replaces aggregates with dynamically resolved trust chains. Figure 17.2 compares the topologies.

### 17.4.2 Trust establishment

Every federation answers the same questions, whatever the protocol:

| Question | Mechanism |
|---|---|
| Who is the other party? | Entity ID or issuer, verified through metadata exchanged out of band, a signed aggregate or a trust chain |
| Which keys may sign? | Certificates or JWKS from that metadata, pinned or refreshed from a verified source |
| Which users may it assert? | Domains, tenants or identifier namespaces bound to the IdP |
| Which attributes, with which meaning? | Attribute release and mapping agreements; schemas such as eduPerson or standard OIDC claims |
| How strong is its authentication? | Contracts and trust frameworks; `acr`/`AuthnContextClassRef` values with agreed meanings; caps |
| How is it ended or suspended? | Off-boarding procedure, emergency disable, metadata removal |

*Table 17.2 — Trust establishment.*

**Federation assurance levels** (NIST SP 800-63C-4) grade the federation transaction: at FAL1 the IdP signs a bearer assertion and injection protection is recommended; FAL2 requires strong protection against assertion injection (in practice, a transaction started by the RP and tied to its request) and a trust agreement established before the transaction; FAL3 additionally requires the RP to verify that the subscriber controls an authenticator besides the assertion — a holder-of-key assertion or a bound authenticator. Enterprise One targets FAL2 for partner sign-in (AF-06).

### 17.4.3 Cross-domain authentication: SP-initiated and IdP-initiated

The flows of Chapters 12 and 16 apply. **SP-initiated** sign-in starts at the application, which must first find the right IdP (home realm discovery); the response is solicited and can be tied to the request (`InResponseTo`, `nonce`, `state`), which is what FAL2's injection protection needs. **IdP-initiated** sign-in starts at a portal; the response is unsolicited, which enables login CSRF and makes replay harder to detect. OIDC has no native IdP-initiated flow; portals use *third-party-initiated login*, in which the IdP sends the user to the RP's `initiate_login_uri` and the RP starts a normal, solicited request (OIDC Core §4, *Initiating Login from a Third Party*). Enterprise One converts IdP-initiated SAML into SP-initiated flows wherever the partner allows.

### 17.4.4 Identity brokering and federation gateways

A broker (Enterprise One's C-06) is an RP or SP to each upstream IdP and an OP to internal applications. Per login it: discovers the home realm; runs the upstream protocol and validates the response (Labs 06 and 07); checks that the IdP is authoritative for the asserted user; links the federated identity to a local account; maps attributes and assurance through allowlists; and issues its own token to the application. Applications see one issuer and one claim schema regardless of the partner's protocol. A **federation gateway** is the same pattern at an edge — for example, translating a SAML partner federation into OIDC for internal microservices, or exposing a workforce IdP to a cloud provider. Listing 17.1 is Lab 08's acceptance logic.

*Listing 17.1 — A broker accepting an upstream assertion (excerpt of `labs/lab-08-federation-broker/src/broker_lab.py`; Python 3.13; teaching code)*

```python
def accept(self, alias: str, assertion: str, now: float) -> str:
    up = self.upstreams.get(alias)
    if up is None or not up.enabled:
        raise FederationError("upstream IdP unknown or disabled")
    try:
        c = jwt.decode(assertion, up.public_key, algorithms=["ES256"], audience=self.issuer, issuer=up.issuer,
                       options={"verify_exp": False, "require": ["iss", "sub", "aud", "exp"]})
    except jwt.PyJWTError as exc:
        raise FederationError(f"assertion invalid for {alias}: {exc}") from exc
    if c["exp"] < now:
        raise FederationError("assertion expired")
    email = c.get("email", "")
    if email and email.rsplit("@", 1)[-1].lower() not in up.domains:
        raise FederationError(f"{alias} is not authoritative for {email.rsplit('@', 1)[-1]}")
    link = (alias, c["sub"])                                    # federated identity: (IdP, upstream subject)
    user_id = self.links.get(link)
    if user_id is None:                                          # just-in-time provisioning, never e-mail matching
        user_id = "u-" + secrets.token_hex(6)
        self.links[link] = user_id
        self.users[user_id] = {"idp": alias}
    profile = {k: v for k, v in c.items() if k in up.released_claims}   # attribute release by agreement
    roles = sorted({up.role_map[g] for g in c.get("groups", []) if g in up.role_map})
    acr = c.get("acr", "aal1") if c.get("acr") in ASSURANCE else "aal1"
    acr = min(acr, up.max_acr, key=ASSURANCE.index)              # cap at the partner's trust level
    self.users[user_id].update(profile=profile, roles=roles)
    session = secrets.token_urlsafe(12)
    self.sessions[session] = {"user": user_id, "idp": alias, "acr": acr}
    return session
```

▲ **Attack points.** Without the domain-authority check, any partner IdP can assert any e-mail address, including another partner's executives. Without the role allowlist, a partner administrator who creates a group called `treasury-approvers` grants Enterprise One permissions. Without the assurance cap, a partner's self-declared AAL3 unlocks payment approvals.

### 17.4.5 Home realm discovery and multiple identity providers

**Home realm discovery** picks the IdP. Options: ask the user for an e-mail address and route by verified domain (the most common); use an IdP-specific URL or application (partner-specific portal links); remember the last choice in a cookie; show an IdP chooser (large federations); or use network or device context (workforce on managed devices). Rules: map each domain to exactly one IdP, and verify domain ownership at onboarding (for example a DNS TXT challenge); never let the choice of IdP be decided by a parameter the attacker controls without checking the result against the domain; and avoid user enumeration by responding uniformly for unknown addresses.

### 17.4.6 Account linking

When a federated user arrives, the broker must find or create the local account. The safe key is (IdP, upstream subject) — the federation analogue of (`iss`, `sub`). **Just-in-time (JIT) provisioning** creates an account on first login; **pre-provisioning** (SCIM, Chapter 19) creates it in advance with the federated identifier. **Linking to an existing local account** — a customer who later signs in with a partner IdP — must require the user to authenticate to *both* identities in one session, never matching by e-mail: addresses are recycled, attacker-settable in some IdPs, and identical across unrelated IdPs (Chapter 16's nOAuth lesson).

### 17.4.7 B2B federation

Business customers bring their own IdPs: Enterprise One's corporate treasury portal accepts sign-in from 60 customers' Entra ID, Okta, Ping or Google tenants over SAML or OIDC. B2B adds requirements: per-customer onboarding and self-service metadata upload with validation; tenant isolation (a token from customer A's IdP must never reach customer B's data); delegated administration (the customer's admin manages their users' roles within limits); and contractual attribute and assurance agreements. Multi-tenant SaaS design is covered in Chapter 48.

### 17.4.8 Federation lifecycle and trust management

| Phase | Activities |
|---|---|
| Onboarding | Due diligence and contract; domain verification; metadata exchange and validation; attribute and assurance agreement; test logins; approval |
| Operation | Automated metadata refresh with signature checks; key rollover with overlap; monitoring of logins, failures and attribute changes; periodic recertification of the relationship |
| Change | New endpoints, keys or attributes go through change control on both sides |
| Incident | Emergency disable, session and token revocation, communication |
| Off-boarding | Disable, end sessions (Lab 08), revoke tokens and grants, remove metadata, deprovision linked accounts or convert them |

*Table 17.3 — Federation lifecycle and trust management.*

Shared Signals (Chapter 40A) let partners exchange session-revoked and credential-change events, so that a partner's incident reaches Enterprise One within minutes rather than at the next login.

## 17.5 End-to-end flows

### 17.5.1 A partner user signs in through the broker

Figure 17.1 follows a treasury user at Acme (a corporate customer using SAML) into Enterprise One's treasury portal, which speaks OIDC to the broker.

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser
    participant App as Treasury portal (OIDC RP)
    participant Br as C-06 broker
    participant IdP as Acme IdP (SAML)
    B->>App: GET /treasury
    App-->>B: 302 to broker /authorize (nonce, state, PKCE)
    B->>Br: authorize, login_hint ada@acme.example
    Br->>Br: home realm discovery: acme.example is Acme (verified domain)
    Br-->>B: SAML AuthnRequest (HTTP-Redirect)
    B->>IdP: AuthnRequest
    IdP->>IdP: authenticate with Acme's MFA
    IdP-->>B: signed SAML Response (HTTP-POST)
    B->>Br: POST /saml/acs
    Br->>Br: validate (Ch 12), Acme authoritative for acme.example, link (acme, NameID)
    Br->>Br: map groups by allowlist, cap acr at Acme's trust level
    Br-->>B: 302 to portal with code
    B->>App: callback
    App->>Br: POST /token
    Br-->>App: ID token (iss broker, sub local, idp acme, acr aal2, roles)
    App->>App: validate (Ch 16), session, local authorization
```
<!-- html-figure: ch17-mmd-1 -->

*Figure 17.1 — Brokered SP-initiated sign-in with protocol translation (AF-06; C-06 across TB-7). The application trusts one issuer; the broker carries the trust decisions about Acme.*

### 17.5.2 Trust topologies compared

<!-- html-figure: ch17-topologies -->
<!-- static-only -->
*Figure 17.2 — Bilateral, brokered and multilateral federation compared on six operational and security properties. Interactive in the HTML edition.*

| Property | Bilateral | Broker (hub and spoke) | Multilateral (metadata aggregate) |
|---|---|---|---|
| Onboarding a new partner | Every SP configures it | One configuration at the hub | Operator registers it once |
| Compromise of the central element | No central element | All downstream apps exposed | Forged aggregate affects all members |
| Key rollover | Per relationship | Per relationship at the hub | Through aggregate refresh |
| Ending one partner | Remove at every SP | Disable at the hub | Operator removes; members refresh |
| Per-partner policy | Each SP | Central, consistent | Entity categories; limited |
| Protocol translation | None | Yes | None |
<!-- /static-only -->

### 17.5.3 Flagship scenario FS-03 — accessing an enterprise SaaS application through federation: a complete walkthrough

This is the book's reference walkthrough of federated access to a SaaS application (flagship scenario FS-03); Chapter 12 gives the SAML message-level checks and Chapter 48 extends the scenario to multi-tenant B2B. An Enterprise One relationship manager opens the bank's SaaS customer-relationship-management (CRM) application, federated by SAML with the workforce IdP C-01 (flows AF-02, AF-01). The partner variant of the same journey, through the broker, is Section 17.5.1 (AF-06).

1. **Before the first sign-in — provisioning.** When she joined the relationship-management team, the IGA platform C-11 granted her the CRM entitlement through an approved access request (AZ-04). C-01's SCIM connector, provisioning through SCIM services C-37, created her account in Enterprise One's CRM tenant with her immutable identifier, name and team (Chapter 19). The CRM tenant is configured for SSO only: local password sign-in is disabled for Enterprise One's domain.
2. **Home-realm discovery at the SaaS.** She browses to the CRM and enters her work email. The CRM maps `enterprise-one.example` to Enterprise One's tenant and its configured IdP, and sends a SAML `AuthnRequest` to C-01 (HTTP-Redirect), with its entity ID and ACS URL.
3. **IdP checks.** C-01 finds the CRM's enterprise-application registration, checks the ACS URL against it, and checks that she is assigned to the application — an unassigned employee is refused here, before any assertion is made.
4. **Authentication and conditional access.** C-01 reuses her session or runs the passkey ceremony (Chapter 8, FS-02), and evaluates Conditional Access: the device must be compliant according to device management C-31 (Chapter 31A), and sign-in risk must be low (Chapter 39).
5. **Assertion.** C-01 issues a SAML assertion signed with its vendor-held key: audience = the CRM's entity ID, recipient = its ACS URL, a NameID equal to the immutable identifier used at provisioning, an authentication context, and only the attributes agreed for this application (Section 17.8.1, attribute release).
6. **SaaS validation and session.** The CRM validates the response (Chapter 12, Section 12.5.3, step 5), finds the account provisioned in step 1 by NameID, maps her group attribute to its own role, and creates a session under its own session policy.
7. **Records.** C-01 logs the sign-in, Conditional Access result and assertion issuance; the CRM's audit log, exported through the logging pipeline C-38 where the vendor supports export, records the session and her actions; SIEM/ITDR C-29 correlates the two by user and time.
8. **Leaving.** When she leaves the bank, the HR system C-12 triggers the leaver process: C-11 removes the entitlement, C-01 disables her account, and SCIM deactivates the CRM account (flagship scenario FS-08, Chapter 19). An open CRM session ends at the CRM's own session limit or earlier where the CRM receives revocation events (Chapter 40A).

**Failure branch — the side doors federation does not close.** Two weeks after she leaves, CRM data is exported to an unknown address. Her federated sign-in is dead — C-01 refuses her at step 3 — so the investigation looks for paths that SSO never saw, and finds two. The export came through the first: months earlier she had granted a third-party email-sync integration an OAuth grant inside the CRM tenant, and that grant's refresh token belongs to the integration, not to her session, so it survived her departure — the pattern of the Salesloft Drift incident (Chapter 1, Table 1.1). The second was a near miss: the tenant had once allowed local passwords for "break-glass" use and her local password was never removed; it failed only because the CRM honours SCIM's `active=false`, and a SaaS without SCIM deprovisioning would have left it usable. Enterprise One's controls follow from both: SSO-only sign-in enforced and tested per SaaS, SCIM deprovisioning as a condition of onboarding a SaaS, an inventory of OAuth grants inside SaaS tenants reviewed through IGA (Chapters 15, 42), revocation of a leaver's grants as part of FS-08, and alerts at C-29 on access by integrations whose granting user has left.

## 17.6 Failure modes

### 17.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Partner certificate rollover | New key used before Enterprise One refreshed metadata | Partner users locked out | Automated, verified metadata refresh; accept next key early; alert on new keys |
| Broker outage | Single broker instance or database | All federated apps unavailable | Active-active broker; health-based failover; tested runbooks |
| Upstream IdP outage | Partner IdP down | Partner users cannot sign in | Communicate; no local fallback passwords (they become shadow credentials) |
| Attribute change upstream | Partner renames groups or changes NameID format | Roles lost or accounts duplicated | Contractual change notice; mapping tests; persistent identifiers |
| Domain transfer | Partner sells a domain | New owner could claim the domain | Periodic domain re-verification |
| HRD misrouting | Overlapping domains or stale cookies | Users sent to the wrong IdP | One IdP per domain; clear "use another account" path |
| Orphaned accounts | Off-boarding not executed | Dormant access | Lifecycle procedure; access reviews (Chapter 42) |

*Table 17.4 — Operational failure modes — Enterprise Federation and Single Sign-On.*

### 17.6.2 Common mistakes

- Treating SSO as federation (or the reverse) in risk assessments.
- Accepting assertions from any configured IdP for any user.
- Linking accounts by e-mail.
- Passing partner group names straight into application roles.
- Trusting a partner's `acr` without a contractual meaning and a cap.
- IdP-initiated SSO enabled everywhere "for convenience".
- No tested off-boarding or emergency disable.
- Broker administrators with standing privileges and no change control.

## 17.7 Trade-offs

### 17.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Topology | Bilateral · broker · multilateral · OpenID Federation | Broker for many partners into many apps; bilateral for a few strategic SaaS; multilateral or OpenID Federation in ecosystems with an operator | Broker: concentration risk; multilateral: operator dependency |
| Account creation | JIT · pre-provisioned (SCIM) | SCIM where deprovisioning must be immediate; JIT for low-risk portals | SCIM integration per partner |
| Linking existing accounts | Never · user-driven with dual authentication | User-driven, dual authentication only | Support effort |
| Initiation | SP-initiated · IdP-initiated | SP-initiated; IdP-initiated per partner on request | Login CSRF exposure |
| Assurance handling | Trust partner `acr` · cap · step-up locally | Cap per partner; step up locally for high-value actions | Second factor at Enterprise One |
| Protocol to applications | Pass through partner protocol · translate at broker | Translate to OIDC | Broker complexity |

*Table 17.5 — Design decisions — Enterprise Federation and Single Sign-On.*

### 17.7.2 Comparison with alternatives

Guest accounts in the workforce directory (B2B collaboration features of SaaS IdPs) avoid running a broker but put partner identities inside the workforce plane — against AP-02 for Enterprise One. Local accounts per partner user duplicate credentials and break leaver processes. Verifiable credentials (Chapter 50) let a partner issue employee credentials that users present without the partner's IdP being online, a model still emerging for workforce use.

### 17.7.3 When not to use it

Federation is the right way to give one identity access to many systems. Particular federation designs are wrong in these situations:

- **A broker for a handful of strategic SaaS applications.** Each SaaS federates well and directly with the workforce IdP; inserting a broker adds a transitive trust hop and a high-value target for no policy gain (Chapter 4, Section 4.7.3). Use bilateral federation from C-01 and keep the broker for many-partners-to-many-apps (Section 17.7.1).
- **Guest accounts in the workforce directory for partners.** Convenient, but they put partner identities inside the workforce plane and its breach domain (Section 17.7.2, AP-02). Use the broker, which keeps partners in their own namespace with capped assurance.
- **Just-in-time account creation where deprovisioning must be immediate.** JIT creates accounts at first sign-in but deletes nothing: a leaver's SaaS account, API tokens and data shares survive. Use SCIM provisioning and deprovisioning wherever the application supports it (Chapter 19), and JIT only for low-risk portals.
- **Linking accounts by email address.** An upstream IdP that can assert an email address it does not control takes over the matching local account — the federation form of nOAuth. Link by (issuer, subject) after authentication at both sides (Section 17.7.1).
- **Trusting a partner's `acr` as if it were your own.** You do not see the partner's authenticator lifecycle or recovery process. Cap partner assurance per partner and step up locally for high-value actions.
- **Federation as the whole of SaaS security.** SSO governs the sign-in; it does not govern OAuth grants that users or administrators give third-party integrations inside the SaaS tenant, nor local accounts that bypass SSO (Section 17.5.3, failure branch). Govern integrations and enforce SSO-only sign-in in each SaaS (Chapters 15, 48).
- **Multilateral federation without an operator you trust.** A metadata aggregate makes every member trust whatever the operator signs; join only where the operator's governance and key custody are themselves assured (Section 17.5.2).

## 17.8 Production reality

### 17.8.1 Architecture at Enterprise One

- **Workforce to SaaS and cloud (C-01, TB-2W, AF-01, AF-02).** Entra ID federates bilaterally with SaaS SPs (OIDC preferred, SAML where required, Chapter 12) and with AWS through IAM Identity Center (C-09). Application owners receive key-rollover notices; SCIM provisions accounts where the SaaS supports it (Chapter 19).
- **Partners and corporate customers (C-06, TB-7, AF-06).** The Keycloak broker realm is the only entry point for partner identities. Per-partner configuration as code: verified domains, metadata URL and signature checks, attribute release, role allowlist, `acr` cap, IdP-initiated policy, contacts. The broker issues OIDC tokens to internal applications; FAL2 is the target.
- **Separation.** Partner identities never enter the workforce (C-01) or customer (C-03) planes directly (AP-02, TB-2W/TB-2C); where a partner user needs a workforce resource, the broker is the controlled path.
- **Signals.** Partners that support it exchange CAEP session and credential events with C-30.

### 17.8.2 Operations and monitoring

Per partner: login volume and failures by reason, new upstream keys and metadata changes, role-mapping outputs (alert when a partner suddenly asserts a privileged role), `acr` distributions, HRD misroutes, JIT creations, and dormant linked accounts. The broker's admin actions are logged to the SIEM with change tickets; the broker is in the tier-0 asset list with the IdPs.

## 17.9 Security

| Category | Content |
|---|---|
| Assets | Broker and IdP signing keys; trust configuration; account links; partner attribute mappings |
| Threat actors | Compromised partner IdPs or admins; external attackers forging assertions; insiders changing broker configuration |
| Entry points | Broker endpoints (ACS, redirect, token); metadata sources; HRD input; admin console |
| Trust boundaries | TB-7 (partners), TB-2W and TB-2C (planes the broker must not bridge implicitly), TB-9 (keys) |
| Attack scenarios | Cross-partner impersonation (Spoofing); role injection via partner groups (Elevation of privilege); account takeover by e-mail linking (Spoofing); forged assertions with stolen or wrongly scoped keys (Spoofing — Storm-0558, Golden SAML); login CSRF via IdP-initiated SSO (Tampering); stale access after off-boarding (Elevation of privilege) |
| Preventive controls | Domain authority binding, allowlisted mapping, (IdP, sub) linking, assurance caps, verified metadata, SP-initiated flows, broker as tier-0 |
| Detective controls | Role-mapping anomaly alerts; assertion volume per partner; new key alerts; issuance logs at the broker (Chapter 53) |
| Recovery | Emergency disable per partner; session and token revocation; key rotation; re-verification (Chapter 56) |

*Table 17.6 — Security considerations — Enterprise Federation and Single Sign-On.*

## 17.10 Practice

### 17.10.1 Practical implementation: Lab 08

Lab 08 (`labs/lab-08-federation-broker/`) models the broker's decisions. Its 13 tests cover home realm discovery by domain, refusal of overlapping domains, an IdP asserting another domain's user, an assertion verified against the wrong IdP, stable JIT links by (IdP, `sub`), no linking by a recycled e-mail address, role mapping as an allowlist, attribute filtering, assurance caps per partner, the downstream token's issuer and `idp` claim, wrong audience and expiry, off-boarding that ends sessions and stops discovery, and key rollover. The lab models the broker's decision logic in Python; Keycloak's identity brokering implements the same decisions. Run `make test`.

### 17.10.2 Exercises

1. Add a DNS-TXT domain-verification step to Lab 08's `add_upstream` (simulated resolver) and a test that an unverified domain is refused.
2. Implement user-driven account linking that requires a fresh authentication at both the local account and the partner IdP in one session.
3. Write the per-partner configuration record for Acme as YAML: what fields, and which require approval to change?
4. Design HRD for a portal that serves both corporate customers (by domain) and individual customers (local passkeys) without user enumeration.
5. List the steps and owners of an emergency disable of a partner whose IdP has been breached, with target times.

### 17.10.3 Investigation

Read the Cyber Safety Review Board's review of the summer 2023 Microsoft Exchange Online intrusion by Storm-0558 [INC-2024-CSRB-M365] and Microsoft's technical write-ups. Explain: which signing key was used and what it was meant to sign; why Exchange Online accepted tokens signed with it for enterprise mailboxes; which trust-management controls of Section 17.4.8 (key scoping, issuer-to-key binding, monitoring of issuance) failed; and how the "every IdP is authoritative for some users and none of the others" rule (Section 17.3.2) applies to *keys* within one provider.

### 17.10.4 Architecture challenge

Enterprise One acquires a regional bank with its own Active Directory, ADFS federation to 40 SaaS applications and 300 corporate customers federated to its treasury portal. Design the 18-month federation integration: how the acquired workforce signs in to Enterprise One applications on day one, how the SaaS federations move to Entra ID without breaking users, how the 300 customer federations move to C-06 with their existing identifiers preserved, how account links survive, and how ADFS is decommissioned (with Chapter 18's legacy concerns).

### 17.10.5 Review questions

1. How do federation and SSO differ? Give an example of each without the other.
2. What questions must trust establishment answer, and where does each answer come from?
3. Why must each IdP be bound to the domains it is authoritative for?
4. What is the safe key for account linking, and why not e-mail?
5. What risks does a broker add, and how are they controlled?
6. What does off-boarding a federation involve?

## Key takeaways

- Federation is cross-domain trust; SSO is user experience. Assess them separately.
- Accept *who* from partners; decide *what* locally through allowlists and caps.
- Bind each IdP to its namespaces; link by (IdP, subject); never by e-mail.
- A broker centralises policy and risk: run it as tier-0.
- Plan the lifecycle, especially off-boarding and key rollover, before the first partner.

## Further reading

- NIST SP 800-63C-4 — federation assurance levels, trust agreements and the RP's obligations.
- Cyber Safety Review Board, *Review of the Summer 2023 Microsoft Exchange Online Intrusion* — what federation at cloud scale demands of key management.
- REFEDS and eduGAIN documentation — how a multilateral federation governs metadata and attribute release in practice.

## Official references

- OASIS, *SAML V2.0* (Metadata, Profiles) [OASIS-SAML2]; OpenID Foundation, *OpenID Connect Core 1.0* [OIDF-OIDC-CORE].
- NIST, SP 800-63C-4 *Digital Identity Guidelines: Federation and Assertions* [NIST-SP-800-63C-4].
- OpenID Foundation, *Shared Signals Framework 1.0*; *CAEP 1.0* [OIDF-SSF] [OIDF-CAEP].
- Cyber Safety Review Board, *Review of the Summer 2023 Microsoft Exchange Online Intrusion*, 2024 [INC-2024-CSRB-M365].
