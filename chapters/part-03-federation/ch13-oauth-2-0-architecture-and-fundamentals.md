---
chapter: "13"
title: "OAuth 2.0 Architecture and Fundamentals"
part: "III"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-21
depth: Focused
omitted_template_sections:
  - "Strong client authentication, PKCE internals, PAR, JAR, JARM, DPoP, mTLS and the Security BCP: Chapter 14"
  - "Token exchange, introspection, revocation, RAR, dynamic registration: Chapter 15"
  - "Native-app and browser-app specifics (RFC 8252, RFC 10017): Chapter 46"
  - "Machine-to-machine OAuth at scale: Chapter 34"
enterprise_one_elements: [C-03, C-07, C-17, C-18, TB-1, TB-3, TB-7, AF-04, AF-13, C-15, C-38, C-29, AZ-01, AZ-02]
labs: ["05"]
code: [labs/lab-05-oauth-code-pkce/src/oauth_lab.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 13.2.1 Where this sits with Figure 13.0 (CD-5); new Section 13.5.3 walkthrough of the web BFF's authorization code flow with PKCE and refresh rotation, with a stolen-code failure branch; Section 13.7.3 When not to use it (OAuth is not authentication, not universal for machines, JWT not automatically better); Foundations subsections renumbered; 0.1.1 archived in archive/ch13-v0.1.1-rules/)"
---

# Chapter 13 — OAuth 2.0 Architecture and Fundamentals

## Chapter overview

OAuth 2.0 answers one question: how can a piece of software obtain limited access to an API on behalf of someone, without being given that person's password? Its answer — an authorization server that issues access tokens to clients, which present them to resource servers — now underpins API security, mobile apps, single-page applications, partner integrations, machine-to-machine calls and, in 2026, AI agents calling tools. It is a *framework* for delegated authorization, not an authentication protocol; OpenID Connect (Chapter 16) adds authentication on top.

This chapter explains the four roles, the grants (authorization code, client credentials, device authorization, refresh), scopes and resources, access and refresh tokens, client registration and client authentication, authorization server metadata, and the token lifecycle. Chapter 14 hardens what is built here; Chapter 15 adds the advanced capabilities. Lab 05 implements an authorization server, a resource server and a client in-process.

## Learning objectives

After studying this chapter you will be able to:

1. Name OAuth's four roles and the trust each places in the others.
2. Trace the authorization code flow with PKCE message by message, and say what each parameter protects.
3. Choose the right grant for a client: authorization code, client credentials, device authorization, or an extension grant.
4. Distinguish public from confidential clients and explain how each authenticates (or cannot).
5. Explain access and refresh token lifecycles, including rotation and reuse detection.
6. Explain why OAuth is delegation, not authentication.

## 13.1 Why

### 13.1.1 Historical background

In the mid-2000s, web applications that wanted a user's data elsewhere — contacts, photos — asked for the user's password and logged in as them (the "password anti-pattern"). OAuth 1.0 emerged from a 2007 community effort and was published by the IETF as RFC 5849 (Informational, April 2010). It worked, but required clients to sign every request with a bespoke canonicalization, which developers found error-prone.

OAuth 2.0 (RFC 6749, with bearer token usage in RFC 6750, both Proposed Standards, October 2012) replaced per-request signatures with TLS and bearer tokens and separated the authorization server from the resource server. It traded cryptographic simplicity for flexibility: many grants, optional features and few mandatory security mechanisms. A decade of attacks followed, and the security guidance accumulated in separate documents — PKCE (RFC 7636, 2015), the OAuth Security Best Current Practice (RFC 9700, BCP 240, January 2025), and OAuth 2.1, an Internet-Draft that consolidates them; revision -17 was dated 31 October 2026 and was still a working-group document, not yet sent to the IESG. Chapter 14 covers that history.

### 13.1.2 Problems being solved

- **Delegation without password sharing**: the user authenticates only to the authorization server; the client receives a token, never the password.
- **Limited access**: scopes and resource indicators restrict what a token allows; tokens expire.
- **Revocable access**: the user or the organisation can withdraw a client's access without changing the password.
- **Separation of concerns**: one authorization server serves many APIs; APIs validate tokens instead of handling credentials.
- **Non-browser and non-human clients**: devices without keyboards and services without users obtain tokens through dedicated grants.

## 13.2 Foundations

### 13.2.1 Where this sits

<!-- html-figure: ch13-where -->
<!-- static-only -->
![Figure 13.0 — Where OAuth 2.0 sits in the authorization decision and enforcement architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: Authorization server (C-03); Caller; Token exchange / TTS (C-17); API gateway (C-18); Service; Policy decision (C-15).
<!-- /static-only -->

*Figure 13.0 — Where OAuth 2.0 sits in the authorization decision and enforcement architecture (CD-5).*

Figure 13.0 places OAuth where it belongs: at the entrance to the authorization architecture, not inside it. The authorization server — the customer IdP C-03 for customer apps, the M2M authorization server C-07 for partner systems across TB-7 — issues access tokens to a client (the caller) after the resource owner's consent or the client's own authentication, across TB-1 (Chapter 14 hardens that boundary). The client presents the token across TB-3 to the API gateway C-18, which validates it (Chapter 12A) and enforces the coarse decision AZ-01: valid token, right audience, right scope, known client (Chapter 45). The fine-grained decision — may this customer pay from this account — is not OAuth's: the service asks the policy decision service C-15 (AZ-02, Chapters 26, 27), using the token's claims only as inputs. Upstream, the user's authentication is Part II and OpenID Connect (Chapter 16) adds the identity layer OAuth lacks; sideways, token exchange at C-17 (Chapter 15) re-issues tokens for agents and service chains. Workload-to-workload calls inside TB-4 mostly do not use OAuth at all (Part V).

### 13.2.2 Before you read

- **Chapter 2** — authentication versus authorization, and the principal acting versus the principal on whose behalf.
- **Chapter 10** — sessions, cookies and the browser as an untrusted courier.
- **Chapter 12A** — JWT access tokens and their validation (Section 12A.4.6).

### 13.2.3 Key terms

| Term | Meaning |
|---|---|
| Resource owner | The entity that can grant access to a protected resource, usually the end user |
| Client | Software requesting access on the resource owner's behalf (or its own) |
| Authorization server (AS) | Authenticates the resource owner, obtains consent, issues tokens |
| Resource server (RS) | Hosts the protected API; accepts and validates access tokens |
| Grant | The credential a client exchanges for tokens (code, client credentials, device code, refresh token) |
| Scope | A string naming a permission the client requests (`accounts:read`) |
| Access token / refresh token | Credential for the RS / credential for obtaining new access tokens from the AS |
| Public / confidential client | Cannot keep a credential secret (mobile, SPA) / can (server-side) |
| Redirect URI | Where the AS sends the browser back with the authorization response |
| PKCE | Proof Key for Code Exchange: binds the code to the client instance that requested it |

*Table 13.1 — Key terms — OAuth 2.0 Architecture and Fundamentals.*

## 13.3 Mental models

### 13.3.1 A valet key, not a master key

OAuth gives the client a key that opens some doors for some time — not the owner's identity. The client can do what the token allows; it cannot become the user.

**Rule:** request the narrowest scope and audience, and expire tokens quickly.

### 13.3.2 Front channel for consent, back channel for tokens

The browser carries only short-lived, single-use artifacts (the authorization request and the code). Tokens travel on a direct TLS connection between client and AS.

**Rule:** nothing in the front channel should be valuable to whoever steals it; anything valuable travels in the back channel.

### 13.3.3 The authorization server is the only party that knows everything

The RS sees a token, the client sees a code and tokens, the user sees a consent screen. Only the AS knows which user, which client, which consent and which grant produced a token.

**Rule:** decisions about issuing, refreshing and revoking belong at the AS; resource servers validate and authorize requests, nothing more.

### 13.3.4 OAuth is delegation, not authentication

An access token tells an API that *a client* may act; it is not proof to the client of *who the user is*. A client that logs users in with an access token can be fooled by a token issued to another client.

**Rule:** to authenticate users, use OpenID Connect and validate an ID token (Chapter 16).

## 13.4 Mechanics

### 13.4.1 Architecture and roles

Figure 13.1 shows the four roles and the channels between them, with Enterprise One's components.

```mermaid
flowchart LR
    subgraph TB0["TB-0 / TB-1 edge"]
        U["Resource owner<br/>(customer)"]
        B["Browser or app<br/>(front channel)"]
    end
    subgraph TB2C["TB-2C customer identity plane"]
        AS["Authorization server<br/>C-03 Keycloak"]
    end
    subgraph RT["Runtime plane (tokens cross TB-3)"]
        GW["C-18 API gateway"]
        RS["Resource server<br/>accounts API"]
    end
    C["Client<br/>mobile app"]
    U -- "authenticates, consents" --> AS
    C -- "authorization request via browser" --> B --> AS
    AS -- "code via redirect" --> B --> C
    C -- "back channel: code + PKCE verifier" --> AS
    AS -- "access + refresh token" --> C
    C -- "Authorization: Bearer or DPoP" --> GW --> RS
    GW -. "JWKS (cached)" .-> AS
```
<!-- html-figure: ch13-mmd-1 -->

*Figure 13.1 — OAuth roles and channels at Enterprise One (AF-04): a protocol view of the components highlighted in Figure 13.0 (CD-5), which remains the architecture view. The browser is the front channel; the token request is a direct back channel; the gateway validates JWT access tokens with keys from the AS (Chapter 12A).*

### 13.4.2 Client types and registration

RFC 6749 distinguishes **confidential** clients, which run on servers and can hold a credential, from **public** clients — native apps and browser applications — whose code and storage the user (or an attacker) can inspect. A mobile app's embedded secret is not a secret.

Before using an AS, a client is **registered**: it receives a `client_id` and records its client type, redirect URIs, allowed grants and scopes, authentication method and keys. Registration is manual (an admin console or a partner onboarding process), via Dynamic Client Registration (RFC 7591, Chapter 15), or, in emerging deployments, through client ID metadata documents (Chapter 15). The registered redirect URIs are the AS's most important security setting: the AS sends codes only to URIs that match a registered value exactly.

### 13.4.3 Client authentication

Confidential clients authenticate at the token endpoint. RFC 6749 defines `client_secret_basic` (HTTP Basic) and `client_secret_post`; OpenID Connect added `client_secret_jwt` and `private_key_jwt` (a JWT signed with the client's private key, RFC 7523 as updated by RFC 10070); RFC 8705 added mutual-TLS methods. Public clients do not authenticate; they rely on PKCE and exact redirect URIs. Chapter 14 explains why asymmetric methods (`private_key_jwt`, mTLS) are preferred: the AS stores only public keys, and a leaked log or database does not leak a usable credential.

### 13.4.4 The authorization code grant with PKCE

The authorization code grant is the default for any client acting for a user. Lab 05 implements it; Figure 13.2 animates it along with the other grants.

1. **Authorization request (front channel).** The client generates a random `state` and a random **code verifier**, computes the **code challenge** `BASE64URL(SHA-256(verifier))`, and redirects the browser to the authorization endpoint with `response_type=code`, `client_id`, `redirect_uri`, `scope`, `state`, `code_challenge` and `code_challenge_method=S256`.
2. **Authentication and consent.** The AS authenticates the user (Part II) and, where required, asks for consent to the requested scopes.
3. **Authorization response (front channel).** The AS redirects to the registered `redirect_uri` with a short-lived, single-use `code`, the `state`, and the issuer `iss` (RFC 9207, Chapter 14).
4. **Token request (back channel).** The client checks `state` and `iss`, then POSTs `grant_type=authorization_code`, `code`, `redirect_uri` and `code_verifier` to the token endpoint, authenticating if confidential.
5. **Token response.** The AS checks that the code exists, is unexpired and unused, was issued to this client and redirect URI, and that the verifier hashes to the stored challenge. It returns an access token, its type and lifetime, and usually a refresh token.

▲ **Attack points.** Step 1: an unregistered or loosely matched redirect URI sends the code to an attacker. Step 3: the code can leak through logs, `Referer` headers or a malicious app on the same device — PKCE makes a stolen code useless without the verifier. Step 4: a missing `state` check permits login CSRF. Chapter 14 consolidates these.

```http
GET /authorize?response_type=code&client_id=mobile-app
  &redirect_uri=https%3A%2F%2Fapp.enterprise-one.test%2Fcallback
  &scope=accounts%3Aread&state=Jb4X…&resource=https%3A%2F%2Fapi.enterprise-one.test%2Faccounts
  &code_challenge=E9Mel…&code_challenge_method=S256 HTTP/1.1
Host: login.enterprise-one.test

HTTP/1.1 302 Found
Location: https://app.enterprise-one.test/callback?code=SplxlO…&state=Jb4X…
  &iss=https%3A%2F%2Flogin.enterprise-one.test
```

*(line breaks for display only; all values illustrative — not real credentials)*

| Parameter | Purpose |
|---|---|
| `client_id`, `redirect_uri` | Which registered client; where the response may go (exact match) |
| `scope`, `resource` | What access, at which API (resource indicators, RFC 8707) |
| `state` | Client-side CSRF protection: ties the response to the browser session that started the request |
| `code_challenge`, `code_challenge_method` | PKCE: ties the code to the client instance holding the verifier |
| `code` | Single-use, short-lived (Lab 05: 60 seconds, illustrative) |
| `iss` | Which AS produced the response (RFC 9207 mix-up defence) |

*Table 13.2 — The authorization code grant with PKCE.*

Listing 13.1 is Lab 05's token-endpoint handling of a code. Note the order: the code is marked used *before* any other check, so a second attempt fails even if the first was malformed, and a replay revokes the refresh-token family the code produced.

*Listing 13.1 — Redeeming an authorization code (excerpt of `labs/lab-05-oauth-code-pkce/src/oauth_lab.py`; Python 3.13; teaching code)*

```python
def _code_grant(self, form, client, now, jkt):
    code = self.codes.get(form.get("code"))
    if code is None or code["exp"] < now:
        raise OAuthError("invalid_grant", "unknown or expired code", redirect=False)
    if code["used"]:                                          # replay: revoke what the code produced
        self.revoked_families.add(code.get("family"))
        raise OAuthError("invalid_grant", "code already used; tokens from it revoked", redirect=False)
    code["used"] = True
    if code["client_id"] != client.client_id or code["redirect_uri"] != form.get("redirect_uri"):
        raise OAuthError("invalid_grant", "code was issued to another client or redirect_uri", redirect=False)
    if not hmac.compare_digest(s256(form.get("code_verifier", "")), code["challenge"]):
        raise OAuthError("invalid_grant", "PKCE verification failed", redirect=False)
    return self._issue(client, code["user"], code["scope"], code["resource"], now, jkt, code)
```

### 13.4.5 Other grants

- **Client credentials.** A confidential client authenticates and receives a token for itself; there is no user. Used for machine-to-machine calls (AF-13, Chapter 34).
- **Device authorization grant** (RFC 8628). A device without a browser or keyboard (a TV, a CLI) requests a `device_code` and a short `user_code`; the user enters the code on another device at a `verification_uri`; the device polls the token endpoint, receiving `authorization_pending` and, if it polls faster than the `interval`, `slow_down`. ▲ **Attack point:** an attacker can start a device flow and persuade a victim to enter the code ("device code phishing"); restrict the grant to clients that need it and show the client's identity clearly on the verification page.
- **Refresh token grant.** The client exchanges a refresh token for a new access token, optionally with a narrower scope, never a wider one.
- **Extension grants.** JWT and SAML bearer assertions (RFC 7523, RFC 7522), token exchange (RFC 8693) and CIBA use the same token endpoint with their own `grant_type` URIs (Chapters 15 and 20).
- **Deprecated grants.** The implicit grant returned tokens in the URL fragment; the resource owner password credentials grant gave the client the user's password. RFC 9700 says clients SHOULD NOT use the implicit grant (§2.1.2) and the password grant MUST NOT be used (§2.4); OAuth 2.1 removes both (Chapter 14).

### 13.4.6 Scopes, resources and access tokens

A **scope** is a space-separated list of strings whose meaning is defined by the AS and the APIs, not by OAuth. The AS may grant fewer scopes than requested and must then say so in the token response. Scopes describe *kinds* of access; they are poor at expressing *specific* access ("pay 120 EUR to this payee"), which is what Rich Authorization Requests address (Chapter 15). The `resource` parameter (RFC 8707) names the API the token is for, so the AS can set `aud` and the RS can refuse tokens meant for others.

An **access token** is either a JWT (RFC 9068, Chapter 12A) or an opaque reference that the RS resolves by introspection (RFC 7662). RFC 6750 defines how to present a bearer token — `Authorization: Bearer <token>` — and the RS's error responses in a `WWW-Authenticate` header: `invalid_request`, `invalid_token` and `insufficient_scope`. Bearer means whoever holds the token may use it; Chapter 14 adds sender-constraining.

### 13.4.7 Refresh tokens

A **refresh token** is presented only to the AS. It lets the client keep access after the short-lived access token expires, without involving the user again. Because it is long-lived and powerful, RFC 9700 §2.2.2 requires refresh tokens for public clients to be either sender-constrained or **rotated**: each use returns a new refresh token and invalidates the old one, and if an old one is ever presented again — by the client or by a thief — the AS revokes the whole family (RFC 9700 §4.14). Refresh tokens also end when the user's session or consent ends, when the user is disabled, or after an absolute lifetime.

### 13.4.8 Authorization server metadata

Clients discover an AS's endpoints and capabilities from its metadata document at `/.well-known/oauth-authorization-server` (RFC 8414): `issuer`, `authorization_endpoint`, `token_endpoint`, `jwks_uri`, supported grants, scopes, PKCE methods and client authentication methods, and extensions such as `pushed_authorization_request_endpoint`. The `issuer` value must be identical to the issuer identifier from which the metadata URL was built — RFC 8414 inserts the well-known string between the host and any path component — which prevents one AS from impersonating another in metadata. OpenID Connect discovery (Chapter 16) is the same idea at `/.well-known/openid-configuration`; protected resources publish their own metadata (RFC 9728, Chapter 15).

## 13.5 End-to-end flows

### 13.5.1 The grants step by step

Figure 13.2 plays the authorization code flow with PKCE, the device authorization grant and the client credentials grant. Attack points are marked in the panel.

<!-- html-figure: ch13-grants -->
<!-- static-only -->
*Figure 13.2 — OAuth grants: authorization code with PKCE, device authorization and client credentials. Interactive in the HTML edition.*

| Grant | Front channel | Back channel | User present | Client authenticates |
|---|---|---|---|---|
| Authorization code + PKCE | Authorization request; code returned to redirect URI | Code + verifier → tokens | Yes, same device | Confidential: yes; public: no (PKCE) |
| Device authorization | User enters `user_code` on a second device | Device polls with `device_code` | Yes, second device | Usually public |
| Client credentials | None | Client authenticates → token | No | Always |
| Refresh | None | Refresh token → new tokens | No | As for the original grant |
<!-- /static-only -->

### 13.5.2 Token lifecycle

Figure 13.3 shows the life of a refresh-token family at Enterprise One: issued with the first access token, rotated on every use, and revoked as a whole on reuse, logout, user disablement or administrative action.

```mermaid
stateDiagram-v2
    [*] --> Active: code redeemed (family created)
    Active --> Rotated: refresh used, new token issued
    Rotated --> Active: new token in family is current
    Rotated --> Revoked: old token presented again (reuse)
    Active --> Revoked: logout, user disabled, consent withdrawn, RFC 7009 revocation
    Active --> Expired: absolute lifetime reached
    Revoked --> [*]
    Expired --> [*]
```
<!-- html-figure: ch13-mmd-2 -->

*Figure 13.3 — Refresh-token family lifecycle (Lab 05 implements rotation and reuse detection). Access tokens already issued stay valid until they expire, which is why their lifetime is short.*

### 13.5.3 The web banking BFF calls an API: a complete walkthrough

Section 13.4.4 gave the code grant's steps in isolation. Here the same grant runs between Enterprise One's components, for the web banking backend-for-frontend — a confidential client — calling the accounts API (flows AF-04, AZ-01, AZ-02). The mobile app's version, with PAR and DPoP, is flagship scenario FS-04 in Chapter 14; refresh-token *compromise* is FS-09 in Chapter 10.

1. **Start.** A customer opens web banking. The BFF (client `web-banking-bff`, registered as code with one exact HTTPS redirect URI, Section 13.8.1) generates `state` and a PKCE verifier, stores both in its server-side session, and redirects the browser to the customer authorization server C-03 with `response_type=code`, its `client_id`, `redirect_uri`, `scope=accounts:read payments:write`, `resource` naming the accounts API, `state` and the S256 code challenge.
2. **Authentication and consent.** C-03 authenticates the customer with her passkey (Chapter 8, FS-02). The BFF is a pre-approved first-party client, so no consent screen is shown (Section 13.7.1); for a third-party client C-03 would ask, and record the grant.
3. **Code.** C-03 redirects to the registered URI with a single-use code valid for seconds, the `state` and its `iss` (RFC 9207).
4. **Redemption.** The BFF checks `state` against its session and `iss` against C-03's issuer, then calls the token endpoint over the back channel with the code, redirect URI and verifier, authenticating itself with `private_key_jwt` (Chapter 14). C-03 marks the code used *first*, then checks client, redirect URI, expiry and that the verifier hashes to the challenge (Listing 13.1). It returns a five-minute access token for the accounts API and refresh token RT-1, creating token family F.
5. **The call.** The browser asks the BFF for the account list; the BFF, holding the tokens server-side (the browser holds only its `__Host-` cookie, Chapter 10), calls the API with the access token.
6. **Coarse enforcement.** The API gateway C-18 validates the token (Chapter 12A) and enforces AZ-01: audience is the accounts API, scope includes `accounts:read`, the client is known and enabled.
7. **Fine-grained decision.** The accounts service asks the policy decision service C-15 whether subject `sub` may read account `ac-7731`; C-15 permits because she owns it (AZ-02, Chapter 27). OAuth's scope said the *client* may read accounts; only C-15 says *which* accounts this *user* may read.
8. **Refresh.** Five minutes later the BFF presents RT-1 with its client authentication; C-03 issues a new access token and RT-2 in family F and marks RT-1 used (Figure 13.3).
9. **End.** The customer signs out. The BFF deletes its session and calls C-03's revocation endpoint for RT-2 (RFC 7009, Chapter 15); family F moves to *Revoked*. The last access token expires within its five minutes.
10. **Records.** C-03 logs code issuance, redemption, each rotation and the revocation with family and client identifiers; C-18 and the service log validations and decisions; all reach SIEM/ITDR C-29 through the logging pipeline C-38 (Section 13.8.2).

**Failure branch — a stolen code.** The code from step 3 leaks: an analytics script on the callback page sends the full URL, code included, to a third party. An attacker tries to redeem it. Without the BFF's verifier and its private key for `private_key_jwt`, the request fails client authentication and the PKCE check. Suppose instead the attacker is faster than the BFF and, against a weaker configuration, succeeds: when the BFF then redeems the same code, C-03 finds it already used, refuses, and — as RFC 6749 recommends and Listing 13.1 implements — revokes the token family the first redemption produced, so the attacker's tokens die too. The customer sees a failed sign-in and retries; C-29 sees a code-replay event, which is never a client bug for a confidential client and is investigated (Section 13.8.2). The fix for the root cause is outside OAuth: no third-party script on the callback page.

## 13.6 Failure modes

### 13.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Redirect URI mismatch after a deployment | App moved to a new domain or path | Users cannot sign in | Register new URIs before release; staged rollout |
| Rotation race | Two app threads refresh concurrently; the second uses a rotated token | Family revoked, user signed out | Serialise refresh in the client; short grace period for exact duplicates |
| Clock skew | AS and RS clocks differ | Fresh tokens rejected | NTP; leeway |
| AS outage | Single region or database failure | No new tokens; refresh fails; APIs survive until tokens expire | Multi-zone AS; cached JWKS at RS; graceful client retry |
| Consent or scope drift | APIs add scopes clients do not request | `insufficient_scope` errors | Versioned scope catalogue; client onboarding checks |
| Device grant polling floods | Clients ignore `interval` | AS load | `slow_down`, rate limiting per client |
| Token bloat | Scopes and claims grow | Header limits exceeded | Coarse scopes, claims by reference, RAR for detail |

*Table 13.3 — Operational failure modes — OAuth 2.0 Architecture and Fundamentals.*

### 13.6.2 Common mistakes

- Using OAuth access tokens as proof of login (Section 13.3.4).
- Prefix or wildcard redirect URI matching.
- Shipping a client secret in a mobile or browser app.
- Skipping PKCE for confidential clients (RFC 9700 §2.1.1: public clients MUST use it; it is RECOMMENDED for confidential clients).
- Long-lived bearer access tokens and non-rotating refresh tokens for public clients.
- One scope for everything ("api").
- Resource servers that do not check audience.
- Treating a refresh token as an API credential, or sending it to resource servers.

## 13.7 Trade-offs

### 13.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Grant for a user-facing client | Authorization code + PKCE · device grant | Code + PKCE whenever a browser is available on the device; device grant only for input-constrained devices | Device grant phishing exposure |
| Browser application architecture | Tokens in the browser · backend-for-frontend | BFF for sensitive data (RFC 10017, Chapter 46) | Server component |
| Token format | JWT · opaque | See Section 12A.7.1 | Revocation versus latency |
| Access-token lifetime | 5 · 15 · 60 minutes | Short for payments and partners; longer only with sender-constraining | Refresh traffic |
| Refresh tokens for public clients | Rotation · sender-constrained (DPoP) · none | Both rotation and DPoP for Enterprise One's mobile app | Client complexity |
| Consent | Always · first use · pre-approved (first-party) | Pre-approve first-party apps; always ask for third parties | Consent fatigue |
| Scope granularity | Coarse · fine · RAR | Coarse scopes plus RAR for transactions | Catalogue governance |

*Table 13.4 — Design decisions — OAuth 2.0 Architecture and Fundamentals.*

### 13.7.2 Comparison with alternatives

API keys identify an application but carry no user, no scope negotiation and no expiry; they remain common for server-to-server calls and are replaced by client credentials or workload identity (Part V). SAML bearer assertions (Chapter 12) authenticate users to web applications but do not delegate API access. The Grant Negotiation and Authorization Protocol (GNAP, RFC 9635) redesigns delegation with key-bound requests from the start; it is a Proposed Standard with little deployment (Chapter 15). OAuth's advantage is ecosystem: every platform, gateway and library speaks it.

### 13.7.3 When not to use it

OAuth 2.0 is the default for delegated API access. It is regularly used where it does not belong:

- **As an authentication protocol.** An access token tells an API that a client may act; it does not tell the client who the user is, for which audience the token was meant, or when the user authenticated. Signing users in with "whatever the userinfo endpoint returned for this token" is how token-substitution attacks work. Use OpenID Connect, whose ID token is addressed to the client (Chapter 16).
- **For every machine-to-machine call.** OAuth is not universal for machines; Chapter 34 makes the full correction. Inside a trust domain, mutual TLS with SPIFFE identities authenticates both ends without a token service in the path (Chapters 30–32); for cloud APIs, native workload federation (EKS Pod Identity, IAM Roles Anywhere) issues the cloud's own credentials (Chapter 33); for request integrity across intermediaries, HTTP Message Signatures (RFC 9421) may fit better. Client credentials earn their place at organisational boundaries such as partner APIs (AF-13).
- **For a first-party, server-rendered application talking to its own backend.** If the browser only ever talks to one server that renders pages and holds the data, a hardened session cookie is the whole answer; adding an authorization server, tokens and refresh flows adds moving parts without adding a trust boundary (Chapter 10).
- **The device authorization grant where a browser is available.** It exists for input-constrained devices; elsewhere it invites device-code phishing, in which a victim is talked into entering an attacker's `user_code` (Section 13.7.1). Use the code flow with PKCE.
- **The implicit grant and the resource owner password credentials grant.** RFC 9700 says clients should not use the implicit grant and the password grant must not be used (Section 13.4.5); neither has a remaining legitimate use at Enterprise One.
- **JWT access tokens by reflex.** Self-contained tokens trade revocation, size and claim privacy for local validation; for third-party clients and sensitive claims, opaque tokens with introspection are often better (Section 12A.7.3 makes the full argument).

## 13.8 Production reality

### 13.8.1 Architecture at Enterprise One

- **Customer apps (AF-04, C-03, TB-1).** The mobile app is a public client using the authorization code flow with PKCE, PAR and DPoP (Chapter 14); the web banking front end uses a BFF with a confidential client. Access tokens last five minutes; refresh tokens rotate, are DPoP-bound for the mobile app and have an absolute lifetime of 30 days (illustrative).
- **Partner systems (AF-13, C-07, TB-7).** Partners use client credentials with `private_key_jwt` or mTLS client authentication and receive sender-constrained tokens (AP-05).
- **APIs (C-18, TB-3).** The gateway validates tokens (Chapter 12A) and enforces coarse scope and audience (AZ-01); services make fine-grained decisions (Part IV).
- **Registration.** Clients are registered as code: a reviewed configuration per client with redirect URIs, grants, scopes and keys; production redirect URIs must be HTTPS or claimed app links.
- **Delegation for agents.** Agents acting for employees or customers obtain tokens through token exchange at C-17 (Chapter 15), never by reusing the user's tokens.

### 13.8.2 Operations and monitoring

Monitor token issuance per client and grant, authorization errors by code (`invalid_grant`, `invalid_client`), refresh-token reuse events (each is either a client bug or theft), device-grant starts per client, consent grants and withdrawals, and token-endpoint latency. Third-party integrations need an inventory: which client holds which scopes for which users, and who owns it — the Salesloft Drift incident (Section 13.10.3) shows why.

## 13.9 Security

| Category | Content |
|---|---|
| Assets | Authorization codes, access and refresh tokens, client credentials, users' consent decisions |
| Threat actors | Malicious websites and apps; network attackers on the client side; compromised third-party integrations; malicious clients |
| Entry points | Authorization endpoint (redirect URI, parameters), redirect handlers, token endpoint, resource server APIs, client token storage |
| Trust boundaries | TB-1 (edge to identity endpoints), TB-3 (identity plane to runtime), TB-7 (partners) |
| Attack scenarios | Code interception (Spoofing); open redirect to steal codes (Spoofing); login CSRF (Tampering); token theft from storage or third parties (Spoofing); scope escalation on refresh (Elevation of privilege); device code phishing (Spoofing) |
| Preventive controls | Exact redirect URIs; PKCE S256; `state`; one-time short codes; refresh rotation; short access tokens; audience restriction; client authentication; least-scope consent |
| Detective controls | Refresh reuse events; anomalous token use (new IP ranges, volume); per-integration data-access baselines (Chapter 53) |
| Recovery | Revoke tokens per client or per user (RFC 7009); disable client; rotate client credentials (Chapter 56) |

*Table 13.5 — Security considerations — OAuth 2.0 Architecture and Fundamentals.*

Chapter 14 turns these controls into a hardened profile and adds the attacks that motivated each.

## 13.10 Practice

### 13.10.1 Practical implementation: Lab 05

Lab 05 (`labs/lab-05-oauth-code-pkce/`) contains an in-process AS, an RS and a public client. Its 13 core tests (`tests/test_core.py`) cover the authorization code flow with PKCE, exact redirect matching (including a path-traversal variant), refusal of `plain` PKCE and unregistered scopes, a stolen code without its verifier, one-time codes with family revocation on replay, `state` checking, refresh rotation and reuse detection, scope narrowing on refresh, audience, scope and expiry at the RS, client credentials for confidential clients only, and the device grant's `authorization_pending` and `slow_down` responses. Chapter 14 adds the hardening tests. The recorded deviation: the plan used Spring Authorization Server or Keycloak with Java clients; this version is Python so every check is visible. Run `make test`.

### 13.10.2 Exercises

1. Draw the authorization code flow for Enterprise One's web banking BFF (a confidential client). What changes compared with the mobile app?
2. Add an `expires_at` absolute lifetime to refresh-token families in Lab 05 and a test that a 31-day-old family is refused.
3. Design the scope catalogue for Enterprise One's customer APIs (accounts, cards, payments, statements). Which actions need RAR rather than scopes?
4. Write the AS metadata document Enterprise One's C-03 should publish, and explain each capability it advertises.
5. A partner asks for the password grant "because our batch job has no browser". What do you offer instead?

### 13.10.3 Investigation

Between 8 and 18 August 2025, the threat actor tracked as UNC6395 used OAuth access and refresh tokens stolen from the Salesloft Drift integration to query and export data from many organisations' Salesforce instances, then searched the data for credentials such as AWS access keys; on 20 August Salesloft and Salesforce revoked all of the integration's tokens (Google Threat Intelligence Group). Using Google's report, answer: which party held the tokens and why the customers' own MFA did not help; which OAuth properties (bearer, long-lived refresh tokens, broad scopes) made the theft valuable; which controls from this chapter and Chapter 14 (sender-constraining, scope minimisation, IP restrictions, per-integration monitoring) would have limited it; and what an inventory of third-party OAuth grants at Enterprise One must contain.

### 13.10.4 Architecture challenge

Enterprise One wants to open its account-information APIs to licensed third-party providers (aggregators), as required by open-banking regulation in several of its markets. Design the OAuth architecture: client onboarding and registration, the grant and client authentication methods, consent capture and storage, scope or RAR design for account access, token lifetimes and refresh policy, the user's dashboard for withdrawing consent, and the revocation path when a provider is compromised. Chapter 20 revisits the design with FAPI 2.0.

### 13.10.5 Review questions

1. What are the four OAuth roles, and which of them does the user authenticate to?
2. What does PKCE protect against that `state` does not, and vice versa?
3. Why must redirect URIs match exactly?
4. Why are refresh tokens rotated for public clients, and what does reuse detection achieve?
5. Why is an access token not proof of the user's identity to the client?
6. When is the device authorization grant appropriate, and what is its main risk?

## Key takeaways

- OAuth delegates limited API access to clients; it does not authenticate users — that is OpenID Connect's job.
- Use the authorization code flow with PKCE for every user-facing client, with exact redirect URIs and `state`.
- Keep valuable artifacts in the back channel; front-channel artifacts must be short-lived and single-use.
- Access tokens are short-lived and audience-restricted; refresh tokens go only to the AS and rotate.
- Inventory third-party grants: every token is a standing delegation someone must own.

## Further reading

- RFC 6749 §4.1 and §10 — the code grant and the original security considerations, still worth reading alongside RFC 9700.
- RFC 9700, *Best Current Practice for OAuth 2.0 Security* — §2 is a one-page checklist of what is now required.
- draft-ietf-oauth-v2-1 — how the pieces consolidate into a single framework.

## Official references

- IETF, RFC 6749 *The OAuth 2.0 Authorization Framework* [RFC6749]; RFC 6750 *Bearer Token Usage* [RFC6750] — Proposed Standards, October 2012.
- IETF, RFC 7636 *Proof Key for Code Exchange (PKCE)* [RFC7636]; RFC 8628 *OAuth 2.0 Device Authorization Grant* [RFC8628]; RFC 8414 *Authorization Server Metadata* [RFC8414]; RFC 8707 *Resource Indicators* [RFC8707].
- IETF, RFC 9700 *Best Current Practice for OAuth 2.0 Security*, BCP 240 [RFC9700]; draft-ietf-oauth-v2-1-17, *The OAuth 2.1 Authorization Framework*, Internet-Draft (WG), work in progress [I-D.oauth-v2-1].
- IETF, RFC 5849 *The OAuth 1.0 Protocol*, Informational [RFC5849].
- Google Threat Intelligence Group, *Widespread Data Theft Targets Salesforce Instances via Salesloft Drift*, August 2025 [GTIG-UNC6395].
