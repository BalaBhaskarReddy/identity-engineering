---
chapter: "48"
title: "Multi-Tenant Identity and B2B Security"
part: "VIII"
status: COMPLETE
version: 1.0.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Federation protocols, brokering, home-realm discovery and account linking: Chapters 12, 16 and 17"
  - "OpenID Federation for partner trust at scale: Chapter 20"
  - "Relationship-based authorization engines: Chapter 24"
  - "Partner machine-to-machine access (client credentials): Chapter 34"
enterprise_one_elements: [C-01, C-03, C-06, C-07, C-11, C-15, C-16, C-18, C-29, C-30, C-38, PORTAL, SAAS, TB-2W, TB-2C, TB-7, AF-06, AF-13, AZ-10, AP-02]
labs: ["51"]
code: [labs/lab-51-multi-tenant/src/tenancy.py, labs/lab-51-multi-tenant/model/tenants.fga]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 48 — Multi-Tenant Identity and B2B Security

## Chapter overview

Enterprise One sits on both sides of multi-tenancy. As a **customer**, it is one tenant among thousands in the SaaS applications its employees use — mail, CRM, HR, ticketing — and its data is safe only if those vendors keep tenants apart and Enterprise One controls what crosses its tenant's edge. As a **provider**, it runs a partner portal and partner APIs for 500 business partners, each an organisation with its own employees, identity provider, administrators and contracts. In both roles the central question is the same: *which tenant does this request belong to, and how do we know?* Get it wrong, and a user from one organisation reads another's data — not through a clever exploit, but because an application accepted a valid token from the wrong directory.

This chapter covers multi-tenant identity architecture and tenant isolation; tenant-specific identity providers and authorization; B2B federation and cross-organisation trust; delegated administration; tenant onboarding and lifecycle; data isolation; and enterprise partner access. It builds on federation (Chapters 12, 16, 17, 20) and relationship-based authorization (Chapter 24). Lab 51 builds tenant resolution, per-tenant issuer validation and data isolation, with tenant-scoped authorization in the real OpenFGA engine. The investigation analyses "BingBang" (2023): multi-tenant Microsoft Entra applications that accepted sign-ins from any tenant, including an administrative application that controlled Bing search results.

## Learning objectives

After studying this chapter you will be able to:

1. Choose a tenancy model for identity (shared, pooled with tenant context, or isolated) and state its isolation guarantees.
2. Derive the tenant from verified data and validate tokens per tenant issuer.
3. Design tenant-scoped authorization, including delegated administration and support access.
4. Onboard, suspend and terminate tenants without leaving access behind.
5. Isolate tenant data in every layer and test the isolation.
6. Govern Enterprise One's own tenants in SaaS applications and partner access to Enterprise One.

## 48.1 Why

### 48.1.1 Historical background

Business-to-business access began with **accounts for outsiders**: a partner's employees got user names in the company's directory, managed by the company's help desk. They outlived the partner's employment records, multiplied with each partner and could not be governed by the partner who actually knew who had left. **Federation** (SAML, then OIDC; Chapters 12, 16) let partners authenticate their own people, with the host trusting assertions — but early federation was bilateral and manual: each partner was a separate configuration, and the host still had to decide what each federated user could do.

**Multi-tenant SaaS** turned this inside out: one application serving thousands of organisations, each with its own users and administrators. Vendors had to solve tenant resolution, per-tenant identity providers and administration as product features, and the failures moved from configuration to code: a missing tenant check in one query exposes every tenant. Identity providers added multi-tenant application models (a single application registration usable from any customer directory), which shifted a validation burden onto every developer who registered one — the BingBang failures (Section 48.10.3) are what happens when that burden is not carried. Products now offer organisation features natively: Keycloak, for example, made its Organizations feature fully supported in version 26.0 (October 2024), with members, organisation-linked identity providers and organisation claims in tokens.

### 48.1.2 Problems being solved

- **Cross-tenant access**: a user or token from tenant A reaching tenant B's data.
- **Wrong-tenant resolution**: a tenant inferred from an e-mail domain, a URL or an unverified claim.
- **Unmanaged partner identities**: outsider accounts that nobody removes.
- **Administration that leaks**: tenant administrators able to act outside their tenant, or provider staff with standing access to all tenants.
- **Tenant lifecycle gaps**: suspended or terminated tenants whose users, tokens and API clients keep working.

## 48.2 Foundations

### 48.2.1 Where this sits

<!-- html-figure: ch48-where -->
<!-- static-only -->
![Figure 48.0 — Where multi-tenant identity and B2B security sit in the federation trust architecture (CD-4)](../../diagrams/canonical/CD-4.svg)

Highlighted in the interactive edition: Partner user; Partner IdP; Federation trust anchor; Workforce IdP (C-01); Federation broker (C-06); Customer IdP / OP (C-03); SaaS applications; Partner portals.
<!-- /static-only -->

*Figure 48.0 — Where multi-tenant identity and B2B security sit in the federation trust architecture (CD-4).*

In canonical diagram CD-4, multi-tenancy appears twice. On the provider side, partner users authenticate at their own organisation's IdP; the federation broker C-06 in trust boundary TB-7 accepts their assertions (AF-06; Chapter 17), optionally under an OpenID Federation trust anchor (Chapter 20), and issues OIDC tokens to the partner portals. The portal resolves each user's **tenant** from the verified issuer, and makes tenant-scoped decisions (AZ-10) through the policy decision service C-15 and the relationship store C-16 (Chapter 24). Partner systems call partner APIs through the API gateway C-18 with client credentials from the M2M AS C-07 (AF-13; Chapter 34). Tenant lifecycle events — onboarding, suspension, termination — come from the partner-management process and are governed in IGA C-11 (Chapter 42). On the customer side, the workforce IdP C-01 federates employees into SaaS applications (FS-03, Chapter 17), where Enterprise One is one tenant among many and must govern what its tenant trusts. Workforce, customer and partner identities stay in separate administrative domains (AP-02, TB-2W/TB-2C/TB-7): the broker's edges to C-01 and to the customer IdP C-03 are the only controlled paths by which a partner user could reach a workforce or customer resource, and partner identities never enter those planes directly (Chapter 17). Sign-ins, administrative actions and cross-tenant denials go to C-38 and C-29; tenant suspension is signalled through C-30.

### 48.2.2 Before you read

- **Chapter 17** — federation brokers, home-realm discovery, account linking.
- **Chapter 24** — relationship-based authorization and OpenFGA.
- **Chapter 16** — OIDC claims, issuer and `sub` semantics.

### 48.2.3 Key terms

| Term | Meaning |
|---|---|
| Tenant | An isolated customer organisation within a shared service, with its own users, data, configuration and administrators. |
| Tenant context | The verified tenant identifier attached to a request and used in every authorization and data access. |
| Tenant resolution | Determining the tenant of a request from verified data (issuer, client registration, signed claim). |
| Home-realm discovery (HRD) | Routing a sign-in to the tenant's IdP, usually from an e-mail domain or hint. |
| Tenant-specific IdP | The identity provider a tenant has configured for its users. |
| Delegated administration | Tenant administrators managing their own users and settings within their tenant only. |
| Pooled / siloed tenancy | Tenants sharing infrastructure with logical isolation / having dedicated instances. |
| Multi-tenant application (IdP sense) | One application registration that users from many directories can sign in to. |

*Table 48.1 — Multi-tenancy terms.*

## 48.3 Mental models

### 48.3.1 The tenant is a security principal, not a column

Every request is made by a user *in a tenant*. The tenant is part of the identity, as fundamental as the user, and must be established with the same rigour — not filled in later from a URL or a form field.

**Rule:** establish the tenant from verified data at authentication, carry it as tenant context, and check it at every decision and every query.

### 48.3.2 Trust the issuer you configured, not the issuer that signed

A multi-tenant application's token may be validly signed by a large IdP that hosts millions of directories. A valid signature says the IdP issued the token; it does not say the token's directory is one of your tenants.

**Rule:** map each tenant to its configured issuer (and tenant identifier); refuse tokens from issuers you have not onboarded.

### 48.3.3 Mutable claims are display data

E-mail addresses and display names can be set, changed or reused by tenant administrators and sometimes users. Linking accounts or granting access by e-mail lets one tenant's administrator become another tenant's user.

**Rule:** key accounts on `(iss, sub)` — or the IdP's immutable tenant and object identifiers — and treat e-mail as an attribute, never as a key.

### 48.3.4 Administration is a tenant-scoped permission

A tenant administrator is an administrator *of that tenant*. Provider staff are outsiders to every tenant and get access only when, and as long as, a tenant grants it.

**Rule:** derive every administrative permission from the tenant relationship; give provider support time-boxed, logged, tenant-granted access.

### 48.3.5 A tenant has a lifecycle

Tenants are onboarded, change administrators, get suspended for non-payment or incident, and leave. Each transition changes what every user, token and API client of the tenant may do.

**Rule:** model tenant state explicitly and enforce it at sign-in, at token issuance and at every API call.

## 48.4 Mechanics

### 48.4.1 Multi-tenant identity architecture

Three architectures dominate:

| Model | Identity layout | Isolation | Cost | Enterprise One use |
|---|---|---|---|---|
| Shared identity, tenant as attribute | One user store; tenant ID on users and data | Logical: depends on every check | Lowest | Never for partner data |
| Pooled: broker + per-tenant IdPs + tenant context | Each tenant's IdP federated via the broker; tenant derived from issuer | Logical with a single enforcement design | Moderate | Partner portal (500 partners) |
| Siloed: per-tenant realm or instance | Separate realm, keys, configuration per tenant | Strong; blast radius per tenant | Highest operational cost | Large strategic partners with contractual isolation; workforce vs customer planes (AP-02) |

*Table 48.2 — Tenancy models for identity.*

Enterprise One's partner portal uses the pooled model: one broker realm (C-06) with one identity-provider configuration per partner, one portal application, and tenant context in every token and decision. The separation of workforce, customer and partner planes is a siloed decision at a higher level (AP-02).

### 48.4.2 Tenant isolation and resolution

Tenant resolution answers "which tenant?" before anything else. Acceptable sources, in order of strength: (1) the **verified issuer** of the user's token, mapped one-to-one to a tenant at onboarding; (2) a **signed tenant claim** from an IdP that hosts many tenants (for example Entra's `tid`), checked against the tenant's configured identifier; (3) the **client registration** for machine access (one OAuth client per partner and contract; Chapter 34). Unacceptable sources: the e-mail domain the user typed, the subdomain in the URL, a tenant parameter in the request body. These are useful *hints* — home-realm discovery uses the e-mail domain to route the sign-in (Chapter 17) — but the token decides.

Microsoft's guidance for APIs that receive tokens from many tenants is explicit: always check that the `tid` in a token matches the tenant ID under which data is stored, never allow data in one tenant to be accessed from another, use the immutable `tid` and `oid` together as the key for application data, and never use `email`, `preferred_username`, `unique_name` or `upn` for authorization decisions; it also warns that checking only `tid` and the presence of `oid` could authorize all service principals in that tenant.

*Listing 48.1 — Sign-in validation in the partner portal: the tenant comes from the configured issuer and the account key is (iss, sub) (excerpt of `labs/lab-51-multi-tenant/src/tenancy.py`; Python 3.13, PyJWT 2.15; teaching code).*

```python
def authenticate(self, token: str, now: float) -> dict:
    """Tenant comes from the verified issuer; the stable key is (iss, sub); never email."""
    unverified = jwt.decode(token, options={"verify_signature": False})
    tenant_id = self.by_issuer.get(unverified.get("iss"))
    if tenant_id is None:
        raise TenancyError("issuer is not a configured tenant IdP")         # the any-tenant mistake
    t = self.tenants[tenant_id]
    try:
        claims = jwt.decode(token, t.public_key, algorithms=["ES256"], audience=self.portal_audience, issuer=t.issuer,
                            options={"require": ["sub", "exp", "iat"], "verify_exp": False, "verify_iat": False})
    except jwt.PyJWTError as exc:
        raise TenancyError(f"token invalid: {exc}") from exc
    if claims["exp"] <= now:
        raise TenancyError("token expired")
    if t.state != "active":
        raise TenancyError(f"tenant is {t.state}")
    if "tenant" in claims and claims["tenant"] != tenant_id:
        raise TenancyError("tenant claim does not match the issuer's tenant")
    if t.mfa_asserted_required and "mfa" not in claims.get("amr", []):
        raise TenancyError("partner IdP did not assert MFA")
    key = (t.issuer, claims["sub"])
    account = self.accounts.setdefault(key, {"tenant": tenant_id, "user": f"{claims['sub']}@{tenant_id}",
                                             "email": claims.get("email")})
    return {"tenant": tenant_id, "user": account["user"]}
```

The issuer is read before verification only to select the tenant and its key; the token is then verified against *that tenant's* key and issuer, so a token signed by one tenant's IdP but claiming another's issuer fails (Lab 51).

### 48.4.3 Tenant-specific identity providers

Each partner configures its own IdP at onboarding: SAML metadata or OIDC discovery, signing keys, the claims it will send, and the assurance it asserts (`amr`/`acr`, or SAML `AuthnContextClassRef`). The broker caps the assurance it passes on (Chapter 17) and Enterprise One's contract requires partners to assert MFA; the portal refuses sign-ins whose token does not (Lab 51). Small partners without an IdP get accounts in a partner realm with passkeys, administered by the partner's own administrator — never by Enterprise One's help desk. Products model this directly: Keycloak's Organizations link identity providers and domains to an organisation and can include organisation information in tokens.

### 48.4.4 Tenant-specific authorization

Inside a tenant, authorization is relationship-shaped: users are members or administrators of a tenant; objects belong to a tenant; tenants may have parents (a holding company administering subsidiaries). OpenFGA expresses this naturally (Chapter 24), and Lab 51's model derives every permission through the tenant:

```text
type tenant
  relations
    define parent: [tenant]
    define admin: [user] or admin from parent
    define member: [user] or admin
    define suspended: [user]
    define support: [user with within_window]
    define can_manage_members: admin
    define can_use_portal: member but not suspended
```

(Excerpt of `labs/lab-51-multi-tenant/model/tenants.fga`; one comment line omitted.) Because a `settlement_report` grants `can_view` only through its tenant — `can_use_portal from tenant`, or `support from tenant` while a tenant-granted support window is open — no tuple can give a user of one tenant access to another tenant's report except by making that user a member of the other tenant or a support grantee of it — a visible, auditable act. Downloads are narrower still: `can_download` has no support path. Tenant-specific *policy* (for example "Acme requires its users to sign in from managed devices") is data attached to the tenant and evaluated by C-15, not code forked per tenant.

### 48.4.5 B2B federation and cross-organisation trust

Cross-organisation trust has three layers: **technical trust** (metadata, keys, certificate chains, optionally OpenID Federation trust chains and trust marks; Chapter 20), **assurance trust** (what authentication strength and lifecycle discipline the partner commits to, by contract and audit) and **authorization trust** (what the partner's users may do, decided by Enterprise One). The first is automated; the second is legal and periodically re-verified; the third never moves to the partner. A partner IdP's statement "this user is in the finance department" is an input to Enterprise One's policy, not a grant.

### 48.4.6 Delegated administration

Partner administrators manage their own tenant: invite and remove users (when their IdP is not used), assign tenant roles, rotate their API clients' credentials and open support windows. They cannot see or affect other tenants, cannot raise their tenant's contractual limits, and their actions are logged with tenant context. Enterprise One's own staff hold no standing access to tenant data: a support engineer is granted a view-only, time-boxed `support` relation by the tenant's administrator, which expires by condition in the model (Lab 51's four-hour window) and is logged at grant, use and expiry. Holding companies administer subsidiaries through the `parent` relation, which is itself an administrative act recorded at onboarding.

### 48.4.7 Tenant onboarding

Onboarding a partner is an identity-proofing process for an organisation: verify the legal entity (contract, registry checks), designate the first administrator (proofed and contractually named), **verify domain ownership** (a DNS TXT record with a per-tenant token; a domain may belong to only one tenant), register the IdP configuration, issue API clients bound to the partner's keys, and set the tenant to *active* only after the first administrator has signed in with MFA. Lab 51 refuses unverified domains and duplicate claims; without that, home-realm discovery becomes a routing attack.

### 48.4.8 Tenant lifecycle

| State | Sign-in | Tokens and API clients | Data | Triggered by |
|---|---|---|---|---|
| Onboarding | First administrator only | Test clients only | Empty | Contract signature |
| Active | All members | Valid | Live | First admin MFA sign-in |
| Suspended | Refused | Refused at gateway; refresh tokens revoked | Retained, read-only for export on request | Non-payment, incident, contract dispute |
| Terminated | Refused | Clients deleted, keys removed | Exported to the partner, then purged after retention | Contract end |

*Table 48.3 — Tenant lifecycle states.*

Suspension is enforced at three points: the portal refuses sign-in (tenant state in Lab 51), C-07 refuses new tokens for the tenant's clients, and C-30 emits session-revocation events so that live sessions end. Termination additionally removes the IdP configuration and API clients, so nothing can be reactivated by accident.

### 48.4.9 Data isolation

Tenant context must reach the data layer. Options: separate databases or schemas per tenant (strong, costly), row-level security in the database keyed to a session variable set from the verified tenant context, or application-level filtering. Enterprise One uses database row-level security for partner data and an application guard as a second line: Lab 51's `TenantScopedStore` refuses any query without tenant context and any filter naming another tenant. Caches, search indexes, object-storage prefixes, background jobs, analytics exports and logs all need the same tenant key — cross-tenant leaks often come from the copy, not the primary store. Encryption with per-tenant keys (KMS, Chapter 35) adds crypto-shredding at termination.

### 48.4.10 Enterprise partner access and Enterprise One as a SaaS tenant

As a SaaS customer, Enterprise One governs its own tenants: single sign-on only through C-01 (no local passwords in SaaS), SCIM provisioning and de-provisioning (Chapter 19), admin consent required for third-party applications in its tenants (consent phishing, Chapter 28), and restrictions on which external tenants its users may sign in to from managed devices. Inbound, guests from partner organisations are invited only through the broker path, never as ad-hoc guest accounts in the workforce tenant (Chapter 17, 41). For the SaaS vendors themselves, Enterprise One's security questionnaire asks how tenant context is established, whether the vendor's support staff need tenant-granted access, and how multi-tenant application registrations validate tenants.

## 48.5 End-to-end flows

### 48.5.1 Tenant isolation in one figure

Figure 48.1 is interactive in the HTML edition: a partner user's sign-in and access, an any-tenant token, and Enterprise One support access.

<!-- html-figure: ch48-tenant -->
<!-- static-only -->
*Figure 48.1 — Tenant resolution, token validation and tenant-scoped authorization: partner sign-in, an any-tenant token, and time-boxed support access. Interactive in the HTML edition.*

| Step | Partner sign-in | Any-tenant token | Support access |
|---|---|---|---|
| 1 | HRD: `acme.example` → Acme's IdP | Attacker signs in at a large IdP in their own directory | Acme admin opens a 4-hour support window |
| 2 | Acme IdP authenticates (MFA) → broker C-06 | Token is validly signed by the IdP | Tuple `support` with time condition |
| 3 | Portal: issuer = Acme's configured issuer → tenant `acme` | Issuer/tenant not onboarded → refused | Engineer views Acme report (allowed, view-only) |
| 4 | OpenFGA: member of `acme` → can view Acme reports only | — | After 4 hours: denied by condition |
<!-- /static-only -->

### 48.5.2 A partner is onboarded, used, suspended and terminated: a complete walkthrough

Acme Payments Ltd (an illustrative merchant partner) joins Enterprise One's settlement programme, uses the portal and API for a year, is suspended after an incident, and later leaves (flows AF-06, AF-13; decision AZ-10). Each step names the component that acts.

1. **Contract and proofing (partner management, C-11).** Legal signs; the partner-onboarding workflow in IGA C-11 records Acme's legal entity, its first administrator (Nadia, proofed by video call against her passport, Chapter 11) and the contract's data scope.
2. **Domain verification (portal onboarding service).** Nadia publishes `e1-verify=acme` as a DNS TXT record for `acme.example`; the onboarding service verifies it and binds the domain to tenant `acme`. A competitor who tries to claim `acme.example` later is refused (Lab 51).
3. **IdP configuration (C-06).** Acme's OIDC discovery URL is registered in the broker; C-06 pins Acme's issuer, fetches its keys, maps `sub` and `amr`, and requires MFA. The portal registry maps Acme's issuer to tenant `acme` one-to-one.
4. **Activation.** Nadia signs in: home-realm discovery routes `nadia@acme.example` to Acme's IdP; Acme authenticates her with MFA; C-06 issues the portal token; the portal derives tenant `acme` from the issuer, creates her account keyed by `(iss, sub)` and, as the first administrator's MFA sign-in, sets the tenant to *active*.
5. **API client (C-07).** Nadia registers the settlement bot's public key; C-07 creates one OAuth client for Acme's settlement contract with `private_key_jwt` and mTLS-bound tokens (AF-13, Chapter 34). OpenFGA records `api_client:acme-settlement-bot` in tenant `acme`.
6. **Daily use (portal, C-15, C-16, C-18).** Bo, an Acme accountant, signs in the same way and opens November's settlement report. The portal asks OpenFGA `can_view` for `settlement_report:acme-2026-11` — permit via `member` of `acme`. A request for Globex's report is denied; the deny goes to C-38. The bot downloads reports through C-18 with its bound token; the API derives the tenant from the client registration and the database's row-level security filters by `acme`.
7. **Delegated administration.** Bo leaves Acme; Acme's IdP disables him, so his next sign-in fails at the source. Nadia also removes him from the tenant in the portal (Lab 51's `can_manage_members` is limited to her tenant). She opens a four-hour support window for an Enterprise One engineer to investigate a reconciliation error; the engineer can view, not download, and loses access at the end of the window.
8. **Suspension.** Months later Acme reports that its IdP was compromised. Enterprise One's partner-risk team sets tenant `acme` to *suspended*: the portal refuses sign-ins (tenant state), C-07 refuses new tokens for Acme's clients, the gateway C-18 refuses Acme's already-issued API tokens by tenant state (Table 48.3), C-30 emits session-revocation events, and the broker disables Acme's IdP configuration. Data stays read-only for Acme's exports via Enterprise One support.
9. **Reactivation or termination.** Acme rotates its IdP keys and passes a review; the tenant returns to *active* with a new key pin. A year later the contract ends: data is exported to Acme, the tenant becomes *terminated* (final), API clients and IdP configuration are deleted, per-tenant KMS keys are scheduled for deletion after retention, and reports are purged.
10. **Final state.** No Acme user, token or client works; all actions from onboarding to termination are in C-38 with tenant context; IGA C-11 holds the evidence for audit.

**Attack branch — an any-tenant token.** An attacker creates a free directory at the large IdP that also hosts Acme's IdP, and signs in to the portal with a token validly signed by that IdP for the portal's audience. At step 6's equivalent, the portal looks up the token's issuer (which encodes the attacker's directory) in its registry: not onboarded — refused (Lab 51, `test_unknown_issuer_refused`). Had the portal checked only the IdP's signature and the audience, the attacker would have been a user of *some* tenant — or, worse, of whichever tenant the code defaulted to. The deny is logged with the unknown issuer, and C-29 alerts on repeated sign-ins from unregistered issuers.

**Failure branch — same e-mail, two IdPs.** A Globex user whose IdP sends `email` = `cfo@acme.example` (Globex's administrator controls that attribute) signs in. Because accounts are keyed on `(iss, sub)`, she gets a Globex account; she is not linked to Acme's CFO (Lab 51, `test_email_never_links_accounts`). The broker additionally refuses e-mail claims for domains the issuing tenant has not verified (Chapter 17, domain authority).

### 48.5.3 Extending FS-03: Enterprise One as a tenant

Flagship scenario FS-03 (Chapter 17, Section 17.5.3) follows an employee into a SaaS application through federation. Seen from the SaaS vendor's multi-tenant side, the employee's SAML assertion or ID token arrives at an application that serves thousands of tenants. Three checks make FS-03 safe there: the vendor maps the assertion's issuer (Enterprise One's C-01 tenant) to Enterprise One's tenant only; the vendor keys the account on the IdP's immutable identifier, not the e-mail; and Enterprise One's tenant enforces SSO-only, SCIM de-provisioning and admin consent. If any of the three is missing, FS-03's leaver branch (removal everywhere) fails for that application.

## 48.6 Failure modes

### 48.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Partner IdP outage | Partner infrastructure | Partner users cannot sign in | Partner's responsibility; documented emergency accounts for named administrators only |
| Partner IdP key rotation | Unannounced rotation | Sign-ins fail | Fetch JWKS/metadata on schedule and on unknown `kid`; contract notice periods |
| Lost domain | Partner's domain expires or is transferred | Domain could route sign-ins | Re-verify domains periodically; release on loss |
| Orphaned tenant admin | Admin leaves without successor | Tenant cannot be administered | Require two administrators; proofed successor process |
| Noisy neighbour | One tenant's load | Others slowed | Per-tenant rate limits and quotas at C-18 |
| Cross-tenant cache key | Cache keyed without tenant | Data shown to wrong tenant | Tenant in every cache key; tests for isolation |

*Table 48.4 — Operational failure modes of multi-tenant identity.*

### 48.6.2 Common mistakes

- Registering a multi-tenant application in an IdP and accepting any tenant's tokens.
- Resolving the tenant from the URL, request body or e-mail domain.
- Linking accounts by e-mail across IdPs.
- Provider staff with standing access to all tenants "for support".
- Suspension that blocks the portal but not the API clients.
- Background jobs and exports that run without tenant context.

## 48.7 Trade-offs

### 48.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Tenancy model | Shared · pooled · siloed | Pooled with strict tenant context by default; siloed for contractual isolation or very large tenants | Siloed: per-tenant operations |
| Tenant resolution | Issuer · signed tenant claim · client registration | Issuer for users; client registration for machines; tenant claim only with a configured value | Onboarding effort |
| Partner IdP requirement | Require federation · allow local accounts | Federation for partners with an IdP; local passkey accounts administered by the partner otherwise | Two paths to maintain |
| Tenant authorization | Roles per tenant · ReBAC | ReBAC (OpenFGA) when hierarchies and sharing exist; tenant-scoped roles otherwise | Relationship data operations |
| Data isolation | Database per tenant · row-level security · application filter | RLS plus an application guard | Schema discipline; testing |
| Support access | Standing · break-glass · tenant-granted window | Tenant-granted, time-boxed, logged | Slower support |

*Table 48.5 — Multi-tenant identity decisions.*

### 48.7.2 Comparison with alternatives

Guest accounts in Enterprise One's workforce tenant are simpler for a handful of collaborators but mix partner identities into the workforce plane (AP-02) and inherit workforce defaults; Enterprise One allows them only for named, sponsored individuals (Chapter 41). OpenID Federation (Chapter 20) scales technical trust across hundreds of partners with trust chains and trust marks, but leaves tenant resolution and authorization exactly where this chapter puts them. A separate deployment per partner gives maximal isolation at a cost Enterprise One accepts only for its two largest partners.

### 48.7.3 When not to use it

- **A pooled multi-tenant identity design for a handful of partners with strict contractual isolation.** Use siloed realms or deployments per partner; the operational cost is small at that scale and the blast radius is contained.
- **Multi-tenant application registrations when you serve one organisation.** Register a single-tenant application; you remove the tenant-validation burden that caused BingBang.
- **Federation for partners without a managed IdP.** Accepting a "partner IdP" that is a consumer e-mail service gives no lifecycle; use partner-administered local accounts with passkeys instead.
- **ReBAC for flat tenants with three roles.** Tenant-scoped RBAC (Chapter 22) is simpler to reason about and audit; adopt OpenFGA when hierarchies, sharing or per-object grants appear.
- **Tenant context carried in a header set by the client.** Derive it from the token or client registration; a header the client controls is a tenant-switching parameter.

## 48.8 Production reality

### 48.8.1 Architecture at Enterprise One

- **Partner portal:** pooled tenancy; C-06 broker realm with one IdP configuration per partner (OIDC or SAML), pinned issuers, required MFA assertion; portal registry mapping issuer → tenant; OpenFGA model per Lab 51; database row-level security keyed on tenant; per-tenant KMS keys.
- **Partner APIs:** one OAuth client per partner and contract at C-07; mTLS-bound tokens; tenant from client registration; per-tenant quotas at C-18.
- **Strategic partners:** two siloed realms with dedicated keys and logs.
- **Enterprise One as a SaaS tenant:** SSO-only via C-01, SCIM, admin consent for apps, tenant restrictions on managed devices, annual vendor tenancy review.

### 48.8.2 Operations and monitoring

Metrics: sign-ins from unregistered issuers (target zero successful; every attempt logged); cross-tenant denies by tenant pair; support windows opened and used; tenants with fewer than two administrators; domains due for re-verification; suspended tenants with live tokens (target zero within one minute); background jobs without tenant context (detected by the data-layer guard).

## 48.9 Security

| Category | Content |
|---|---|
| Assets | Tenant data; tenant configuration (IdP, domains, keys); tenant administrator rights; API clients |
| Threat actors | Users of other tenants; attackers with free accounts at large IdPs; malicious tenant administrators; provider insiders; compromised partner IdPs |
| Entry points | Portal sign-in; home-realm discovery; tenant administration; partner APIs; support tooling; background jobs and exports |
| Trust boundaries | TB-7 partners; TB-2W/TB-2C plane separation; tenant boundaries inside shared services |
| Attack scenarios | Any-tenant token acceptance (Spoofing — Section 48.10.3); e-mail-based account linking (Spoofing); tenant switching by parameter (Elevation of privilege); domain hijack for HRD (Spoofing); provider-staff overreach (Information disclosure); suspended tenant still active via API (Elevation) |
| Preventive controls | Issuer-to-tenant mapping; `(iss, sub)` keys; verified domains; tenant-derived authorization; RLS plus application guard; tenant-granted support; lifecycle enforcement at portal, AS and gateway |
| Detective controls | Unregistered-issuer sign-ins; cross-tenant denies; admin actions outside working patterns; support-window use (Chapter 53) |
| Recovery | Suspend tenant; revoke sessions and clients; re-pin IdP keys; notify affected tenants (Chapter 56) |

*Table 48.6 — Multi-tenant identity threat model.*

## 48.10 Practice

### 48.10.1 Practical implementation: Lab 51

Lab 51 (`labs/lab-51-multi-tenant/`) builds the partner portal's identity core: onboarding with domain proof, lifecycle states, home-realm discovery for verified domains, sign-in that maps the verified issuer to the tenant and keys accounts on `(iss, sub)`, and a tenant-scoped store that refuses queries without tenant context. Tenant-scoped authorization — members, delegated administration, holding-company hierarchy, suspension and a time-boxed support window — is an OpenFGA model run by the real `fga` CLI (5 model tests, 18 checks). 12 Python tests. The lab is a Python teaching model of what Keycloak Organizations provides. Run `make tools && make test`.

### 48.10.2 Exercises

1. Add a `billing_admin` role to Lab 51's model that may view invoices but not manage members, with model tests.
2. Extend Lab 51's registry to support one IdP hosting many tenants (a `tid` claim): require an exact match between `tid` and the tenant's configured identifier.
3. Write PostgreSQL row-level-security policies for a `settlement_reports` table keyed on a session tenant variable, and a test that a missing variable returns no rows.
4. Design the offboarding checklist for a terminated partner and map each item to a component.
5. Review a SaaS application you use: how does it resolve tenants, and how would you verify its claims?

### 48.10.3 Investigation

Wiz disclosed on 29 March 2023 that multi-tenant applications registered in Azure Active Directory (now Microsoft Entra ID) were exposed because, as Wiz explained, multi-tenant applications allow any Azure tenant to issue an OAuth token for them, so without validation in the application any Azure user could log in; 25% of the multi-tenant applications Wiz scanned were vulnerable to this authentication bypass. Among them was "Bing Trivia", an administrative content system at `bingtrivia.azurewebsites.net`, where the researchers signed in with an account from their own tenant and could alter Bing search results and perform cross-site scripting against Bing users that could expose Office 365 data such as e-mail and SharePoint documents. Wiz reported the Bing issue to the Microsoft Security Response Center on 31 January 2023 (initial fix the same day), the other applications on 25 February, MSRC confirmed all fixes on 20 March, and awarded a 40,000 USD bounty on 28 March. Analyse: which check from Section 48.4.2 was missing (tenant/issuer allow-list) and why a valid signature and audience were not enough; which design choice would have removed the risk entirely (a single-tenant registration for an internal tool; Section 48.7.3); how Lab 51's `test_unknown_issuer_refused` maps to the fix; and what detection on the provider side would have shown sign-ins from unexpected tenants.

### 48.10.4 Architecture challenge

Enterprise One will offer a white-label payments portal to 40 smaller banks, each with its own customers, branding, IdP for staff and regulatory data-residency requirements. Design the tenancy: model per layer (identity, authorization, data, keys, logs); tenant resolution for bank staff and for bank customers; delegated administration and Enterprise One support access; onboarding and termination; and how you prove isolation to each bank's auditor.

### 48.10.5 Review questions

1. What may a tenant be derived from, and what may only be a hint?
2. Why is a valid signature from a large IdP not enough for a multi-tenant application?
3. Why key accounts on `(iss, sub)` rather than e-mail?
4. How does Lab 51 keep Enterprise One's support staff out of tenant data by default?
5. Where must suspension be enforced, and why in all those places?
6. Name four places tenant data is copied where isolation is often forgotten.

## Key takeaways

- The tenant is part of the identity: establish it from verified data and check it everywhere.
- Map each tenant to its configured issuer; refuse tokens from directories you have not onboarded.
- Key accounts on immutable identifiers; e-mail is display data.
- Derive every permission — including administration — from the tenant; give provider support only tenant-granted, time-boxed access.
- Model tenant lifecycle and enforce it at sign-in, token issuance and the API.
- Isolate data in every copy: database, caches, indexes, exports, logs.

## Further reading

- Microsoft Learn, *Secure applications and APIs by validating claims* — `tid`, `oid` and mutable claims.
- Keycloak, *Keycloak 26.0.0 released* — Organizations.
- Wiz, *BingBang: AAD misconfiguration led to Bing.com results manipulation and account takeover*, March 2023.
- OpenFGA documentation, multi-tenant modelling patterns.

## Official references

- Microsoft, *Secure applications and APIs by validating claims*, Microsoft Learn, accessed 2026-11-23 [MS-CLAIMS-VALIDATION].
- Keycloak, *Keycloak 26.0.0 released*, 4 October 2024 [KEYCLOAK-26].
- Wiz Research, *BingBang: AAD misconfiguration led to Bing.com results manipulation and account takeover*, 29 March 2023 [WIZ-BINGBANG-2023].
