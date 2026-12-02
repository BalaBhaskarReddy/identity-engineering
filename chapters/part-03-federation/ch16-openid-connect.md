---
chapter: "16"
title: "OpenID Connect"
part: "III"
status: COMPLETE
version: 0.2.3
standards_checked: 2026-11-21
depth: Focused
omitted_template_sections:
  - "OpenID Connect for Identity Assurance schema in depth: Chapter 11 (proofing) and Chapter 50"
  - "Native and browser RP architectures: Chapter 46"
  - "OpenID Federation and FAPI: Chapter 20"
  - "Production deployment of OPs: Chapters 57 and 60"
enterprise_one_elements: [C-01, C-03, C-06, C-19, C-30, TB-2W, TB-2C, AF-01, AF-04, C-08, C-38, C-29, TB-0]
labs: ["06"]
code: [labs/lab-06-oidc-rp/src/oidc_lab.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 16.2.1 Where this sits with Figure 16.0 (CD-4); new Section 16.5.3 walkthrough of a workforce OIDC sign-in to an internal application, extending FS-02, with an nOAuth-style failure branch; Section 16.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch16-v0.1.1-rules/)"
---

# Chapter 16 — OpenID Connect

## Chapter overview

OAuth 2.0 tells an API that a client may act; it does not tell the client who the user is (Chapter 13). OpenID Connect (OIDC) adds exactly that: an **ID token**, a signed JWT in which an OpenID Provider (OP) asserts to a relying party (RP) that a user authenticated, when, how, and with which identifier. On top of it OIDC standardises discovery, key publication, a UserInfo endpoint, standard claims, dynamic registration and logout. It is the default protocol for new web, mobile and workforce single sign-on, and the identity layer beneath FAPI, OpenID Federation and verifiable-credential issuance.

This chapter covers the architecture, the authentication request and its parameters, ID token validation, claims and UserInfo, the history of the implicit and hybrid flows, discovery and registration, session management and the three logout mechanisms, and the security mistakes that recur. Lab 06 builds a hardened RP.

## Learning objectives

After studying this chapter you will be able to:

1. Explain what OIDC adds to OAuth and the roles of OP, RP, ID token and UserInfo.
2. Construct an authentication request and explain `nonce`, `state`, `prompt`, `max_age` and `acr_values`.
3. Validate an ID token in the order of OIDC Core §3.1.3.7, including `azp` and `at_hash`.
4. Use (`iss`, `sub`) as the account key and explain why e-mail is not an identifier.
5. Compare RP-initiated, front-channel and back-channel logout and choose for a deployment.
6. Explain why ID tokens must never be used as API credentials.

## 16.1 Why

### 16.1.1 Historical background

OpenID 1.0 and 2.0 (2005–2007) let users sign in with a URL they controlled, but used their own message format and never fitted mobile apps or APIs. Many sites instead used OAuth 2.0 access tokens as "login", which is insecure (Section 16.3.1). OpenID Connect 1.0, built on OAuth 2.0 and JWT drafts, became final in February 2014; errata set 2 was approved in December 2023, and the OpenID Foundation reported in 2024 that the core specifications had been adopted as ISO/IEC standards (ISO/IEC 26131:2024 is OpenID Connect Core 1.0 incorporating errata set 2, with companion standards for the other specifications). The logout specifications — RP-Initiated, Front-Channel and Back-Channel Logout, and Session Management — became Final in September 2022; Back-Channel Logout now incorporates errata set 1 (December 2023). OpenID Connect for Identity Assurance 1.0, with its claims registration and schema, is Final, letting OPs assert *verified* claims with evidence of how they were verified.

The most instructive recent failure is **nOAuth** (2023): applications using Microsoft Entra ID's multi-tenant sign-in identified users by the `email` claim, which tenant administrators could set to any value, so an attacker could sign in as a victim (Section 16.10.3).

### 16.1.2 Problems being solved

- **Authentication across domains for web, mobile and SPAs** with a JSON/JWT format and no XML.
- **A verifiable statement of authentication** — who, when, how strongly — bound to one RP and one request.
- **Standard user attributes** and a way to fetch them.
- **Zero-configuration interoperability** through discovery and dynamic registration.
- **Session and logout coordination** across RPs sharing an OP session.

## 16.2 Foundations

### 16.2.1 Where this sits

<!-- html-figure: ch16-where -->
<!-- static-only -->
![Figure 16.0 — Where OpenID Connect sits in the federation trust architecture (CD-4)](../../diagrams/canonical/CD-4.svg)

Highlighted in the interactive edition: Employee; Customer; Workforce IdP (C-01); Customer IdP / OP (C-03); Federation broker (C-06); Internal apps; Customer apps; SaaS applications; Vendor key custody; HSM / KMS (C-26).
<!-- /static-only -->

*Figure 16.0 — Where OpenID Connect sits in the federation trust architecture (CD-4).*

Figure 16.0 highlights OpenID Connect's place in the federation picture: two OpenID Providers, one per population, and their relying parties. The workforce IdP C-01 (Entra ID, vendor-held keys) is the OP for internal web applications — directly, or through the identity-aware access proxy C-19 — and for SaaS that supports OIDC (AF-01, TB-2W); the customer IdP C-03 (Keycloak, keys in its key provider) is the OP for web banking's BFF, the mobile app and third-party relying parties (AF-04, TB-2C). The federation broker C-06 is both: an RP to partner OPs and an OP to Enterprise One's partner portals (Chapter 17). What crosses each edge is an ID token — a JWS (Chapter 12A) addressed to one RP, carrying `iss`, `sub`, `aud`, `nonce`, `acr`, `amr` and `auth_time` — obtained with the OAuth authorization code flow (Chapters 13, 14), and trusted because the RP fetched the OP's discovery document and JWKS from a configured issuer URL. Upstream is the authentication itself (Part II, with the passkey ceremony of FS-02 in Chapter 8, which this chapter extends); downstream are the RP's own session (Chapter 10), logout tokens and CAEP events through C-30 (Section 16.5.2, Chapter 40A), and the authorization decisions that use the ID token's subject as input (Part IV). SAML (Chapter 12) is the older alternative on the same edges.

### 16.2.2 Before you read

- **Chapter 5** — assurance levels; `acr` and `amr` express them.
- **Chapter 10** — sessions after login; the OP session and RP sessions are separate.
- **Chapter 12A** — JWT validation; **Chapters 13–14** — the authorization code flow, PKCE, `state`, `iss`.

### 16.2.3 Key terms

| Term | Meaning |
|---|---|
| OpenID Provider (OP) | An OAuth authorization server that also authenticates users and issues ID tokens |
| Relying party (RP) | An OAuth client that uses the ID token to sign users in |
| ID token | JWT for the RP: `iss`, `sub`, `aud`, `exp`, `iat`, `nonce`, `auth_time`, `acr`, `amr`, `azp` |
| UserInfo | OAuth-protected endpoint returning claims about the user |
| `nonce` | RP-generated value echoed in the ID token, binding it to the request |
| `acr` / `amr` | Authentication context class (assurance) / methods used (RFC 8176 values) |
| `sid` | OP session identifier, used by logout |
| Pairwise subject | A different `sub` for the same user at each RP (sector) |
| Discovery | `/.well-known/openid-configuration` metadata document |

*Table 16.1 — Key terms — OpenID Connect.*

## 16.3 Mental models

### 16.3.1 Access token for the API, ID token for the client

The access token is addressed to a resource server; the ID token is addressed to the RP (`aud` = its `client_id`). A client that "logs in" with an access token accepts tokens issued to other clients; an API that accepts ID tokens accepts credentials not meant for it.

**Rule:** the RP authenticates users with ID tokens only; APIs accept access tokens only.

### 16.3.2 The ID token answers four questions

Who (`iss`, `sub`), for whom (`aud`, `azp`), for which request (`nonce`), and how and when (`acr`, `amr`, `auth_time`). An RP that does not check all four has not authenticated anyone.

**Rule:** validate every ID token fully, in order, before creating a session.

### 16.3.3 Identity is (issuer, subject)

`sub` is unique only within an issuer and is stable; `email`, `preferred_username` and `name` are attributes that change and, in multi-tenant OPs, may be set by people you do not trust.

**Rule:** key accounts by (`iss`, `sub`); use e-mail for contact, never for identity or authorization.

### 16.3.4 There are two sessions, and logout must reach both

After sign-in, the OP has a session and each RP has its own (Chapter 10). Ending one does not end the other.

**Rule:** design logout explicitly — what ends where, by which channel — and keep RP sessions short where logout cannot be guaranteed.

## 16.4 Mechanics

### 16.4.1 Architecture

An OP is an OAuth authorization server with an extra job. The RP sends an OAuth authorization request with `scope` containing `openid`; the OP authenticates the user and returns, at the token endpoint, an **ID token** alongside the access token. The access token can be used at the **UserInfo** endpoint and at APIs; the ID token is consumed by the RP itself. Enterprise One runs two OP planes: Entra ID for the workforce (C-01, TB-2W) and Keycloak for customers (C-03, TB-2C), with the Keycloak broker (C-06) acting as RP to partner OPs (Chapter 17).

### 16.4.2 The authentication request

The authentication request is an OAuth authorization request (Chapter 13) with OIDC parameters:

| Parameter | Purpose |
|---|---|
| `scope=openid …` | Makes it an OIDC request; `profile`, `email`, `address`, `phone` request standard claim groups |
| `nonce` | Random per request; must come back in the ID token (replay and injection defence) |
| `state` | CSRF defence for the redirect (OAuth) |
| `prompt` | `none` (no UI; fail if interaction needed), `login` (force re-authentication), `consent`, `select_account` |
| `max_age` | Maximum seconds since the user last actively authenticated; the ID token must carry `auth_time` |
| `acr_values` | Requested assurance classes (for example AAL2/AAL3 profiles, Chapter 5) |
| `login_hint`, `id_token_hint` | Who is expected; the previous ID token |
| `claims` | Request individual claims, as essential or voluntary, in the ID token or UserInfo |

*Table 16.2 — The authentication request.*

Enterprise One's RPs also send PKCE and use PAR (Chapter 14); OIDC adds no exemption from OAuth hardening.

### 16.4.3 The ID token and its validation

An ID token is a JWS (Chapter 12A), usually RS256 — the algorithm every OP must support — or ES256 where the RP registers it. Its claims: `iss`, `sub`, `aud` (the client ID, possibly with others), `exp`, `iat`; `auth_time` when requested or when `max_age` is used; `nonce` when sent; `acr`, `amr`; `azp` (authorized party) when there are several audiences; `at_hash` and `c_hash` binding the access token or code; and `sid` for logout.

The RP validates in this order (OIDC Core §3.1.3.7, summarised): decrypt if encrypted; `iss` exactly equals the OP's issuer from discovery; `aud` contains the RP's `client_id`; with several audiences, `azp` SHOULD be present and, when present, SHOULD equal the `client_id` (Enterprise One and Lab 06 make both a MUST); the signature verifies with a key from the OP's JWKS and an algorithm the RP expects; `exp` is in the future; `iat` is acceptable; `nonce` equals the value sent; `acr` and `auth_time` meet requirements. `at_hash` — the base64url left half of the hash of the access token, using the ID token's hash algorithm — binds the access token to the ID token. Listing 16.1 is Lab 06's implementation.

*Listing 16.1 — ID token validation (excerpt of `labs/lab-06-oidc-rp/src/oidc_lab.py`; Python 3.13; teaching code)*

```python
def validate_id_token(self, id_token: str, nonce: str, now: float, access_token: str | None = None) -> dict:
    """OpenID Connect Core 1.0 §3.1.3.7 checks, in order, for the authorization code flow."""
    if jwt.get_unverified_header(id_token).get("typ") == "logout+jwt":
        raise OidcError("a logout token is not an ID token")
    c = self._verify(id_token, now, typ=None)
    aud = c["aud"] if isinstance(c["aud"], list) else [c["aud"]]
    if len(aud) > 1 and c.get("azp") != self.client_id:
        raise OidcError("multiple audiences require azp equal to this client")
    if "exp" not in c or now > c["exp"] + self.LEEWAY:
        raise OidcError("ID token expired")
    if c["iat"] > now + self.LEEWAY:
        raise OidcError("ID token issued in the future")
    if not nonce or c.get("nonce") != nonce:
        raise OidcError("nonce missing or does not match this authentication request")
    if self.max_age is not None and now - c.get("auth_time", 0) > self.max_age + self.LEEWAY:
        raise OidcError("authentication too old for max_age")
    if self.required_acr:
        if c.get("acr") not in self.ACR_ORDER:                 # unknown or missing: refuse, do not guess
            raise OidcError("acr not recognised")
        if self.ACR_ORDER.index(c["acr"]) < self.ACR_ORDER.index(self.required_acr):
            raise OidcError("acr below requirement")           # a stronger acr than required is accepted
    if access_token is not None and c.get("at_hash") != half_hash(access_token):
        raise OidcError("at_hash does not match the access token")
    return c
```

The `acr` check compares positions in `ACR_ORDER`, the RP's own list of the `acr` values it recognises, weakest first: an ID token with a stronger `acr` than required is accepted, and an unknown or missing `acr` is refused. `acr` values are deployment-specific, so string equality against one required value would wrongly refuse a stronger authentication.

▲ **Attack points.** A missing `nonce` check allows a captured ID token to be injected into another login. A missing `aud` or `azp` check accepts tokens issued to other clients of the same OP. A missing `iss` check in multi-tenant setups accepts tokens from any tenant.

### 16.4.4 Claims, scopes and UserInfo

OIDC Core defines **standard claims**: `name`, `given_name`, `family_name`, `preferred_username`, `email`, `email_verified`, `phone_number`, `phone_number_verified`, `address`, `birthdate`, `locale`, `picture`, `updated_at` and others. Scopes request groups (`profile`, `email`, `address`, `phone`); the `claims` parameter requests individual ones. Claims can appear in the ID token or be fetched from **UserInfo** with the access token. The RP must check that the UserInfo `sub` equals the ID token `sub` (OIDC Core §5.3.2), otherwise a substituted access token yields someone else's claims. **Pairwise subjects** give each RP (or sector of RPs) a different `sub`, preventing correlation across RPs; Enterprise One's customer OP uses pairwise identifiers for third-party RPs.

**Verified claims** (OpenID Connect for Identity Assurance) wrap claims with verification metadata — trust framework, evidence and time — so an RP can distinguish "the user typed this" from "this was checked against a passport under trust framework X" (Chapter 11).

### 16.4.5 Flows: code, and the history of implicit and hybrid

The `response_type` selects the flow. **Authorization code** (`code`) returns everything from the token endpoint and is the only flow Enterprise One uses. The **implicit** flow (`id_token`, `id_token token`) returned tokens in the URL fragment for browser applications that could not make cross-origin token requests; it exposed tokens to browser history, referrers and scripts and is now discouraged (RFC 9700; RFC 10017 for browser apps). The **hybrid** flows (`code id_token`, `code token`, `code id_token token`) return an ID token in the front channel for early validation plus a code; FAPI 1.0 Advanced used `code id_token` as a detached signature of the response, a role JARM and RFC 9207 now fill. `c_hash` binds the code to a front-channel ID token.

### 16.4.6 Discovery, JWKS and dynamic registration

**Discovery** publishes OP metadata at `{issuer}/.well-known/openid-configuration`: `issuer`, endpoints, `jwks_uri`, supported scopes, claims, response types, signing algorithms, subject types and logout capabilities. The RP must check that the document's `issuer` exactly equals the issuer it intended, and every ID token's `iss` must equal that value. The OP's **JWKS** is cached by the RP and refreshed when an unknown `kid` appears, at most once per interval (Lab 06). **Dynamic Client Registration 1.0** lets RPs register themselves, the OIDC precursor of RFC 7591 (Chapter 15).

### 16.4.7 Session management and logout

OIDC provides four specifications:

| Mechanism | How it works | Reliability in 2026 |
|---|---|---|
| RP-Initiated Logout | RP redirects the browser to the OP's `end_session_endpoint` with `id_token_hint`, `post_logout_redirect_uri`, `state` | Reliable for ending the OP session from one RP |
| Session Management | RP polls an OP `check_session_iframe` via `postMessage` | Broken by third-party cookie restrictions; avoid |
| Front-Channel Logout | OP renders iframes to each RP's `frontchannel_logout_uri` with `iss` and `sid` | Unreliable: needs third-party cookies and an open browser |
| Back-Channel Logout | OP POSTs a signed **logout token** to each RP's `backchannel_logout_uri` | Reliable server-to-server; requires RPs to index sessions by `sid` |

*Table 16.3 — Session management and logout.*

A **logout token** is a signed JWT — explicitly typed `logout+jwt` (RECOMMENDED) — with the required claims `iss`, `aud`, `iat`, `exp`, `jti` and an `events` claim containing `http://schemas.openid.net/event/backchannel-logout`, at least one of `sid` and `sub`, and **no** `nonce` (MUST NOT), the rule that keeps it from being used as an ID token (Back-Channel Logout 1.0 §2.4). Figure 16.2 shows back-channel logout fanning out.

## 16.5 End-to-end flows

### 16.5.1 Signing in

Figure 16.1 steps through an OIDC sign-in with the authorization code flow and, for comparison, the historical implicit flow.

<!-- html-figure: ch16-signin -->
<!-- static-only -->
*Figure 16.1 — OpenID Connect sign-in: authorization code flow, and the historical implicit flow. Interactive in the HTML edition.*

| Step | Authorization code flow | Implicit flow (historical) |
|---|---|---|
| 1 | Discovery and JWKS fetched once, cached | Same |
| 2 | Authentication request: `scope=openid`, `nonce`, `state`, PKCE | `response_type=id_token token`, `nonce` |
| 3 | OP authenticates user; returns `code` (+ `iss`) | OP returns tokens in the URL fragment |
| 4 | RP redeems code at token endpoint: ID token + access token | — (tokens exposed to browser history and scripts) |
| 5 | RP validates ID token (Listing 16.1), creates session keyed by (`iss`, `sub`) | Browser app validates in JavaScript |
| 6 | Optional UserInfo with access token; `sub` must match | Same |
<!-- /static-only -->

### 16.5.2 Logging out everywhere

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser
    participant RP1 as RP 1 web banking
    participant OP as OP C-03
    participant RP2 as RP 2 statements portal
    participant RP3 as RP 3 (offline)
    B->>RP1: click Sign out
    RP1->>RP1: end local session
    RP1-->>B: redirect to end_session_endpoint (id_token_hint, post_logout_redirect_uri, state)
    B->>OP: GET end_session
    OP->>OP: end OP session sid-1, find RPs in session
    OP->>RP2: POST backchannel_logout_uri (logout_token typ logout+jwt, sid-1)
    RP2->>RP2: validate token, end sessions with sid-1
    RP2-->>OP: 200 OK
    OP->>RP3: POST logout_token
    RP3--xOP: timeout
    OP->>OP: retry with backoff, record failure
    OP-->>B: redirect to post_logout_redirect_uri with state
    Note over RP3: short RP session lifetime and CAEP (Ch 40A) bound the exposure
```
<!-- html-figure: ch16-mmd-1 -->

*Figure 16.2 — RP-initiated logout followed by back-channel logout at Enterprise One's customer OP (C-03). Unlike front-channel logout, delivery does not depend on the browser, but an unreachable RP still needs retries and a bounded session lifetime.*

### 16.5.3 A workforce sign-in with OpenID Connect: a complete walkthrough

Chapter 8's flagship scenario FS-02 ends when the IdP has verified a passkey. This walkthrough extends it into a full OpenID Connect sign-in for an employee opening the internal expense application, a Spring Security OAuth2 Client registered single-tenant at the workforce IdP C-01 (flow AF-01; Section 16.8.1).

1. **Discovery, once.** At start-up the application fetched C-01's discovery document from its configured issuer URL for Enterprise One's tenant, and the JWKS it names, over HTTPS; it caches both and refreshes the JWKS on an unknown `kid` (Chapter 12A).
2. **Authentication request.** The employee has no session. The application generates `state`, `nonce` and a PKCE verifier, stores them in a pre-session, and redirects the browser to C-01's authorization endpoint with `response_type=code`, `scope=openid profile`, its `client_id` and exact `redirect_uri`, `state`, `nonce` and the code challenge.
3. **Authentication at the OP.** C-01 runs the FS-02 ceremony with her device-bound passkey through MFA and passkey services C-08 (Chapter 8, Section 8.5.3), evaluates Conditional Access (device compliance from C-31, Chapter 39), and records the sign-in.
4. **Code.** C-01 redirects to the registered URI with `code` and `state`.
5. **Token request.** The application checks `state`, then redeems the code at C-01's token endpoint with the PKCE verifier and its client credential, receiving an ID token and an access token.
6. **ID token validation**, in the order of OIDC Core §3.1.3.7 (Listing 16.1): `iss` equals the tenant-specific issuer from discovery — a token from any other tenant fails here; `aud` contains its `client_id`, and `azp` equals it if there are several audiences; the signature verifies with a key from the cached JWKS and the expected algorithm; `exp` and `iat` are acceptable; `nonce` equals the stored value, which defeats replay of an ID token from another session; `acr` and `auth_time` meet the application's requirement.
7. **Account and session.** The application finds the employee's account by (`iss`, immutable object identifier) — never by email or UPN — and creates its own session, recording C-01's `sid` so that a back-channel logout can find it later (Section 16.4.7). Group claims become inputs to role mapping (Chapter 22); the ID token itself is discarded once validated.
8. **Logout and revocation.** When she signs out, the application ends its session and sends her to C-01's end-session endpoint. When her account is disabled by the leaver process, Entra ID's own session controls and the CAEP events Enterprise One publishes through C-30 end her sessions at relying parties that receive them (Section 16.8.1; Chapters 10, 19).
9. **Records.** C-01's sign-in log (with the authentication method and Conditional Access result) and the application's session-creation record share the `sid` and time, and both reach SIEM/ITDR C-29 through the logging pipeline C-38.

**Failure branch — nOAuth.** Suppose the application had been registered as multi-tenant and keyed accounts by the `email` claim. An attacker creates his own Entra ID tenant, sets a user's email attribute to the victim's address, and signs in. Steps 2–5 succeed in *his* tenant; at step 6 the token is genuinely signed by Microsoft, has the right `aud`, a valid `nonce` — and an `iss` naming his tenant. An application that accepts any tenant's issuer and then looks up the account by email at step 7 signs him in as the victim (Section 16.1.1). Enterprise One's configuration fails him twice: the single-tenant issuer check rejects the token at step 6, and the account lookup at step 7 uses the object identifier, which he cannot set. The refusal is logged with the foreign issuer — a signal worth alerting on, because nobody legitimately signs in from another tenant.

## 16.6 Failure modes

### 16.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| OP key rotation | RP caches JWKS too long or never refreshes on unknown `kid` | Sign-in fails | Refresh on unknown `kid`, rate-limited (Lab 06) |
| Issuer mismatch | Trailing slash, tenant-specific issuers, OP migration | All tokens rejected | Exact configured issuer; plan migrations with dual acceptance |
| Third-party cookie restrictions | Browsers block iframes' cookies | Session Management and front-channel logout silently fail | Back-channel logout; RP-initiated logout |
| Back-channel delivery failure | RP down or network policy | Sessions survive logout | Retries; short RP sessions; CAEP |
| `prompt=none` loops | Silent renewal fails under cookie restrictions | Users bounced or logged out | Refresh tokens via BFF instead of silent iframes |
| Clock skew | Device or server clocks | `iat`/`exp` rejections | NTP; small leeway |
| Claim size | Many groups in ID token | Cookie or header overflow | Groups by reference; filter claims per RP |

*Table 16.4 — Operational failure modes — OpenID Connect.*

### 16.6.2 Common mistakes

- Signing users in with an access token, or sending ID tokens to APIs.
- Skipping `nonce`, `aud`/`azp` or exact `iss` checks.
- Keying accounts by e-mail, or linking accounts by matching e-mail across issuers.
- Trusting `email` without `email_verified` — and trusting `email_verified` from an OP whose verification you do not know.
- Using the implicit flow for new browser applications.
- Relying on front-channel logout or Session Management iframes.
- Accepting any tenant's tokens from a multi-tenant OP without an allowlist of tenants (`iss` or `tid`).

## 16.7 Trade-offs

### 16.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Protocol for SSO | OIDC · SAML | OIDC for new, mobile and SPA integrations; SAML where the SP supports nothing else | Two protocols |
| Claims delivery | ID token · UserInfo | Minimal claims in the ID token; profile data from UserInfo when needed | Extra call |
| Subject type | Public · pairwise | Pairwise for third-party RPs; public for first-party RPs that share accounts | Account linking across RPs needs a mapping |
| Logout | RP-initiated · back-channel · front-channel | RP-initiated plus back-channel; never front-channel alone | RP session index by `sid` |
| Browser app | Code + PKCE in browser · BFF | BFF for banking (RFC 10017) | Server component |
| Signing algorithm | RS256 · ES256 | RS256 default; ES256 for RPs that register it | Interoperability |

*Table 16.5 — Design decisions — OpenID Connect.*

### 16.7.2 Comparison with alternatives

SAML (Chapter 12) carries the same assertion idea in XML, with mature federation metadata and attribute agreements but weaker mobile and API support. OAuth alone is not authentication. Passkeys (Chapter 8) authenticate the user to one RP directly, with no OP; many deployments combine both — passkeys at the OP, OIDC from the OP to many RPs. Verifiable credentials with OpenID4VP (Chapter 50) let a wallet present claims without the issuer being online.

### 16.7.3 When not to use it

OpenID Connect is Enterprise One's default federation protocol (ADR-002). It is still the wrong choice, or used wrongly, in these situations:

- **API authorization.** An ID token is addressed to the client that requested it, not to an API. Sending it to an API as a bearer credential confuses audience and purpose — the API would accept a token minted for someone else's front end. Use an access token with the API as audience (Chapters 13, 12A); Lab 38's validator refuses an ID token presented as one (Figure 12A.3).
- **Identifying users by email, username or display name.** Mutable, reassignable and, in multi-tenant setups, assertable by other tenants' administrators — the nOAuth failure (Section 16.1.1). Key accounts by (`iss`, `sub`), or for Entra ID the immutable object identifier plus `iss`.
- **Multi-tenant ("common") registrations for internal applications.** They accept tokens from any Entra ID tenant, so `iss` must be checked against an allow-list the application rarely maintains. Use single-tenant registrations unless the application genuinely serves other organisations (Section 16.8.1).
- **A SaaS or partner that supports only SAML.** Forcing OIDC through a translation gateway adds a component that sees and re-signs every assertion. Use SAML where it is the only option on the other side (Chapter 12), and translate only at the broker that already holds that trust (Chapter 17).
- **Front-channel logout or iframe session checks as the logout mechanism.** Third-party cookie blocking makes them unreliable; use RP-initiated plus back-channel logout and bounded RP sessions (Section 16.5.2, Chapter 10).
- **Direct sign-in to a single application that has its own users and no other federation need.** An OP in front of one RP adds a token hop and an outage dependency; passkeys at the application itself may be the whole answer (Section 16.7.2). The OP pays off once there are several relying parties or several upstream IdPs.
- **Putting profile and entitlement data in the ID token.** Every claim is visible to the browser and logs; keep the ID token minimal and fetch profile data from UserInfo when needed (Section 16.7.1), and decide entitlements in the authorization layer (Part IV).

## 16.8 Production reality

### 16.8.1 Architecture at Enterprise One

- **Workforce SSO (AF-01, C-01).** Entra ID as OP; internal web apps sit behind the identity-aware proxy (C-19) or use Spring Security OAuth2 Client directly; all validate `iss` per tenant (single-tenant registrations only) and key users by the immutable object identifier claim plus `iss`, never by UPN or e-mail.
- **Customer sign-in (AF-04, C-03).** Keycloak as OP; mobile app per Chapter 14; web banking via BFF; pairwise subjects for third-party RPs; `acr_values` request AAL2, with step-up to a fresh passkey assertion for payments (AF-05, Chapter 7).
- **Logout.** RP-initiated logout plus back-channel logout to every first-party RP; RP sessions bounded by the AAL limits of Chapter 10 (1 hour idle and 24 hours absolute for customer AAL2 sessions); session revocation also published as CAEP events through C-30.
- **Brokered partners (C-06).** The broker is an RP to partner OPs and an OP to internal apps (Chapter 17).

### 16.8.2 Operations and monitoring

Monitor ID token validation failures per RP and reason (`nonce`, `aud`, `iss`, signature), JWKS refresh rates, logout token deliveries and failures per RP, `prompt=none` failure rates, `acr` values achieved versus requested, and new `kid` values from upstream OPs. Inventory every RP with its redirect URIs, subject type, claims released and logout endpoints.

## 16.9 Security

| Category | Content |
|---|---|
| Assets | ID tokens, RP sessions, OP signing keys, user claims |
| Threat actors | Web attackers; malicious RPs at the same OP; malicious tenants in multi-tenant OPs; network attackers on clients |
| Entry points | Redirect handlers, token endpoint responses, UserInfo, logout endpoints, discovery and JWKS |
| Trust boundaries | TB-2W, TB-2C, TB-7 (partner OPs) |
| Attack scenarios | ID token injection or replay (Spoofing); token for another RP accepted (Spoofing); access-token login (Spoofing); account takeover via mutable claims (Spoofing / Elevation of privilege); forged logout (Denial of service); cross-tenant token acceptance (Spoofing) |
| Preventive controls | Full ID token validation; PKCE and `state`; exact issuer and tenant allowlists; (`iss`, `sub`) account keys; signed logout tokens with replay checks; code flow only |
| Detective controls | Validation-failure telemetry; anomalous `acr`; accounts linked or changed by e-mail (Chapter 53) |
| Recovery | Revoke sessions by `sid`/`sub`; rotate OP keys; disable RP registrations (Chapter 56) |

*Table 16.6 — Security considerations — OpenID Connect.*

## 16.10 Practice

### 16.10.1 Practical implementation: Lab 06

Lab 06 (`labs/lab-06-oidc-rp/`) has a minimal OP and a hardened RP. Its 16 tests cover a valid sign-in keyed by (`iss`, `sub`), missing and wrong `nonce`, another issuer, another client, multiple audiences without `azp`, expiry and future `iat`, access-token substitution caught by `at_hash`, `max_age` and `acr` requirements, discovery issuer mismatch, JWKS rotation with exactly one refresh, a flood of random `kid` values that triggers no extra fetch, UserInfo `sub` mismatch, an attacker-chosen e-mail claim that does not reach the victim's account, and back-channel logout: session ended by `sid`, logout tokens with `nonce`, without the event or without `sid`/`sub` refused, replay refused, and ID and logout tokens never accepted for each other. Run `make test`.

### 16.10.2 Exercises

1. Add `c_hash` validation to Lab 06 for a hybrid-flow response and explain what it binds.
2. Implement pairwise subject calculation for two RPs in the same sector and show that `sub` differs across sectors.
3. Write the discovery document for Enterprise One's customer OP and mark the values an RP must check.
4. Design the RP session index for back-channel logout when one OP session spans five RP instances behind a load balancer.
5. An internal team wants to call an API with the ID token "because it has the groups claim". Write the review comment.

### 16.10.3 Investigation

In June 2023 Descope disclosed **nOAuth**, and Microsoft published guidance on the risk of using the `email` claim for identification or authorization in Entra ID multi-tenant applications. Explain: why the `email` claim was attacker-controllable in that setting; which (`iss`, `sub`)-style identifier the affected applications should have used (Entra's immutable `oid` with the tenant `tid`); which test in Lab 06 captures the defence; and why "merge accounts with the same verified e-mail" across issuers is the same mistake at larger scale.

### 16.10.4 Architecture challenge

Enterprise One will let customers sign in to web banking with a bank-issued passkey or with a national eID OP (an OIDC provider operated by a government) for onboarding and high-assurance step-up. Design the RP side: how the two OPs' identities are linked to one customer record without using e-mail, how `acr` from the eID OP maps to Enterprise One's assurance levels, how verified claims are stored and refreshed, what happens when the eID OP rotates keys or is unavailable, and how logout and session lifetimes differ between the two paths.

### 16.10.5 Review questions

1. What does OIDC add to OAuth 2.0, and which token is for which party?
2. List the ID token validation steps and the attack each prevents.
3. Why is `nonce` needed in addition to `state` and PKCE?
4. Why must the UserInfo `sub` match the ID token `sub`?
5. Why do front-channel logout and Session Management fail in modern browsers, and what replaces them?
6. Why are (`iss`, `sub`) and not e-mail the account key?

## Key takeaways

- OIDC authenticates; OAuth authorizes. ID tokens go to RPs, access tokens to APIs.
- Validate every ID token fully: issuer, audience and `azp`, signature, time, `nonce`, assurance.
- Identity is (`iss`, `sub`); e-mail is an attribute, sometimes controlled by others.
- Use the code flow with PKCE; the implicit flow is history.
- Plan logout: RP-initiated plus back-channel, short RP sessions, and revocation signals for the rest.

## Further reading

- OpenID Connect Core 1.0 §3.1 (authorization code flow) and §16 (security considerations) — the source of the validation rules in Section 16.4.3.
- OpenID Connect Back-Channel Logout 1.0 — short, and the only logout mechanism that does not depend on the browser.
- Microsoft, *Migrate away from using email claims for user identification or authorization* — the nOAuth lesson in vendor guidance.

## Official references

- OpenID Foundation, *OpenID Connect Core 1.0 incorporating errata set 2*, OpenID Final [OIDF-OIDC-CORE].
- OpenID Foundation, *OpenID Connect Discovery 1.0*; *Dynamic Client Registration 1.0* [OIDF-OIDC-DISCOVERY] [OIDF-OIDC-REGISTRATION].
- OpenID Foundation, *RP-Initiated Logout 1.0*, *Front-Channel Logout 1.0*, *Back-Channel Logout 1.0* (incorporating errata set 1, December 2023), *Session Management 1.0*, OpenID Final, September 2022 [OIDC-LOGOUT].
- ISO/IEC 26131:2024, *OpenID Connect Core 1.0 incorporating errata set 2* [ISO-26131].
- OpenID Foundation, *OpenID Connect for Identity Assurance 1.0*, OpenID Final [OIDF-OIDC4IDA].
- IETF, RFC 8176 *Authentication Method Reference Values* [RFC8176]; RFC 9700 [RFC9700].
- Descope, nOAuth disclosure (blog post), June 2023 [DESCOPE-NOAUTH-2023]; Microsoft Security Response Center, *Potential Risk of Privilege Escalation in Azure AD Applications*, June 2023 [MSRC-NOAUTH-2023]; Microsoft, *Migrate away from using email claims for user identification or authorization* [MS-EMAIL-CLAIM].
