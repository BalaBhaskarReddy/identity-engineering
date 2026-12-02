---
chapter: "45"
title: "API Authentication and Authorization"
part: "VIII"
status: COMPLETE
version: 1.0.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "OAuth grant mechanics, PKCE, DPoP and mTLS binding: Chapters 13, 14 and 34 (applied here at the resource server)"
  - "JWT and JOSE validation in depth: Chapter 12A"
  - "Token exchange and identity chaining: Chapter 15; across services and clouds: Chapter 47"
  - "Policy engines and AuthZEN: Chapters 26 and 27"
enterprise_one_elements: [C-03, C-07, C-15, C-16, C-17, C-18, C-19, C-21, C-29, C-38, SVC, TB-0, TB-3, TB-4, TB-7, AF-04, AF-05, AF-13, AZ-01, AZ-02, AZ-03, AZ-11]
labs: ["16"]
code: [labs/lab-16-api-authorization/src/gateway.py, labs/lab-16-api-authorization/policy/api.rego]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 45 — API Authentication and Authorization

## Chapter overview

Most of Enterprise One's business now happens through APIs: 100 externally exposed APIs behind one gateway, called by a mobile app, a web application, 500 partners and, increasingly, agents. Every one of those calls carries a token and asks for something specific — this account, this payment, this field. An API is secure only if two questions are answered for every call: *is this caller who the token says, and is the token meant for me?* (authentication of the request), and *may this caller do this to this object?* (authorization). The first question is answered well by mature standards; the second is where APIs fail, and the OWASP API Security Top 10 has put broken object-level authorization first in both of its editions.

This chapter assembles the pieces owned by earlier chapters — OAuth tokens (Chapters 13–15), JWT validation (Chapter 12A), sender-constraining (Chapters 14, 34), policy engines (Chapters 26–27) — into an API security architecture: what the gateway decides, what the service must still decide, how protected resource metadata (RFC 9728) tells clients what an API needs, when opaque tokens beat JWTs, why API keys are not authorization, and how rate limits and monitoring complete the picture. Lab 16 builds the gateway and the service decision with the real OPA engine. The investigation analyses the 2022 Optus breach, in which an internet-facing API endpoint with a broken access control exposed the records of millions of customers.

## Learning objectives

After studying this chapter you will be able to:

1. Place API authentication and authorization in Enterprise One's enforcement architecture and divide responsibilities between gateway and service.
2. Validate access tokens correctly — JWT and opaque — including audience, type, algorithm and expiry.
3. Use RFC 9728 protected resource metadata and the RFC 6750, RFC 9470 and RFC 9728 challenges.
4. Prevent object-, function- and property-level authorization failures (OWASP API1, API3, API5).
5. Choose between JWT and opaque tokens per API class, and explain the limits of API keys.
6. Design rate limiting and API security monitoring that feed detection.

## 45.1 Why

### 45.1.1 Historical background

APIs inherited the web's habits and then outgrew them. The first web APIs were authenticated like web pages — a session cookie — or not at all, because "only our app calls them". When third parties arrived, **API keys** appeared: a static string issued to a developer, sent in a header or a query parameter. API keys identified the *application*, not the user, never expired, were shared across environments and ended up in mobile app binaries and public repositories. **HTTP Basic** with a service account did the same with more privilege. Each step solved the previous problem — who is calling at all — and left the real one untouched: on whose behalf, and for what.

OAuth 2.0 (RFC 6749, 2012) and bearer tokens (RFC 6750) separated the client from the user and gave APIs a token with a subject, a client, scopes and an expiry. The next decade fixed the token's weaknesses: audience restriction with resource indicators (RFC 8707), a standard JWT access-token profile (RFC 9068), sender-constrained tokens (mTLS, RFC 8705; DPoP, RFC 9449), and a security BCP (RFC 9700). Protected resource metadata (RFC 9728, April 2025) finally let an API describe itself: which authorization servers it trusts and which scopes it understands.

What the standards did not and cannot fix is the decision inside the API. A perfectly validated token for customer A asking for customer B's account is still a valid token. OWASP's API Security Top 10 2023 lists Broken Object Level Authorization as API1, Broken Object Property Level Authorization as API3 and Broken Function Level Authorization as API5; Broken Authentication is API2. Three of the top five are authorization failures inside the service, not token failures at the edge.

### 45.1.2 Problems being solved

- **Unauthenticated or weakly authenticated API calls**: endpoints reachable without a token, or with an API key that proves only which app is calling.
- **Tokens accepted by the wrong API**: a token minted for one service replayed against another because audience was not checked.
- **Object, function and property authorization failures**: the token is valid; the request is not.
- **Abuse at volume**: enumeration, credential stuffing through APIs, scraping and denial of wallet.
- **Invisible misuse**: no decision log that ties a call to a subject, client, token and reason.

## 45.2 Foundations

### 45.2.1 Where this sits

<!-- html-figure: ch45-where -->
<!-- static-only -->
![Figure 45.0 — Where API authentication and authorization sit in the authorization architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: Authorization server (C-03); Caller; Token exchange / TTS (C-17); API gateway (C-18); Service mesh (C-21); Service; Policy decision (C-15); ReBAC store (C-16); Systems of record; Decision log (C-38); SIEM / ITDR (C-29).
<!-- /static-only -->

*Figure 45.0 — Where API authentication and authorization sit in the authorization architecture (CD-5).*

In canonical diagram CD-5, an API call crosses two enforcement points. The caller — the mobile app (AF-04), a partner system (AF-13) or an agent — obtains an access token from the customer authorization server C-03 or the M2M authorization server C-07 (Chapters 13–16, 34) and presents it at the API gateway C-18 at the internet edge (TB-0). C-18 performs **coarse admission** (AZ-01): it validates the token's signature or introspects it, checks issuer, audience, expiry, type, sender-constraint and scope, applies rate limits and strips anything the caller must not inject. The request then reaches the service over the mesh C-21 (TB-4; Chapter 36), which re-validates the token or reads a transaction token from C-17 (Chapter 30) and makes the **fine-grained decision** (AZ-02) by asking the policy decision service C-15 through AuthZEN (Chapter 27), with relationships from the ReBAC store C-16 for shared accounts (AZ-03; Chapter 24) and object data from systems of record. Payment APIs add transaction-bound authorization (AZ-11; Chapter 15). Every decision goes to the decision log C-38 and from there to SIEM/ITDR C-29 (Chapter 53). The token itself was minted across TB-3 (identity plane to runtime plane), which is why audience restriction and short lifetimes matter here.

### 45.2.2 Before you read

- **Chapter 12A** — JWT validation rules.
- **Chapters 13–15** — OAuth roles, tokens, sender-constraining, introspection, token exchange.
- **Chapter 21** — object, function and property authorization; PEP and PDP.
- **Chapter 27** — authorization architecture and AuthZEN.

### 45.2.3 Key terms

| Term | Meaning |
|---|---|
| Resource server (RS) | The API that accepts access tokens (RFC 6749). |
| Resource identifier | The URI that names an RS for audience restriction and metadata (RFC 8707, RFC 9728). |
| Coarse admission | Gateway checks that need no business data: token, audience, scope, client, rate (AZ-01). |
| Fine-grained authorization | Service-level decision over subject, action, object and context (AZ-02). |
| BOLA / BFLA / BOPLA | Broken object-, function- and object-property-level authorization (OWASP API1, API5, API3 of 2023). |
| Protected resource metadata | JSON document describing an RS: trusted authorization servers, scopes, token methods (RFC 9728). |
| Introspection | Asking the AS whether an opaque token is active and what it carries (RFC 7662). |
| API key | A static client identifier-secret sent with requests; identifies an application, not a user. |
| Decision log | A record of each authorization decision: who, what, which token, which policy version, why. |

*Table 45.1 — API security terms.*

## 45.3 Mental models

### 45.3.1 The token answers "who"; only the API can answer "may"

A token states who the subject is, which client acts, for which audience, with which scopes. It cannot know whether account 7731 belongs to the subject: that fact lives in the service's data. Gateways that "authorize" with scopes alone produce exactly the BOLA failures OWASP ranks first.

**Rule:** scopes bound what a client may ask for; the service decides each object, function and property against its own data.

### 45.3.2 Every API validates as if it were the only check

The gateway validates the token, and then the service is reached over a network that someone may bypass — an internal load balancer, a forgotten route, a debug port. If the service trusts the gateway's word blindly, the gateway is the only control.

**Rule:** the service re-validates the token (or a gateway-signed transaction token) and never accepts identity from plain headers.

### 45.3.3 Audience is the API's name tag

A bearer token is accepted by whoever it is shown to. Audience restriction is what stops a token minted for the statements API being replayed at the payments API, or by a malicious API at its neighbour.

**Rule:** every API has one resource identifier; tokens without it in `aud` are refused, and clients request tokens per resource.

### 45.3.4 An API key is a password for an application

An API key identifies which application is calling and nothing else. It does not say which user, cannot be scoped to one object, rarely expires and leaks with the app binary.

**Rule:** use API keys only for low-risk client identification (quotas, telemetry); never let them authorize access to personal or financial data.

### 45.3.5 Deny decisions are data

A deny is a security event with a reason. Logged with subject, client, token identifier, object and policy version, deny patterns show enumeration and abuse long before a breach.

**Rule:** log every decision with its reason and policy version; never log the token.

## 45.4 Mechanics

### 45.4.1 API security architecture

Enterprise One's API security has four layers, each with a fail mode stated in its policy:

1. **Edge** (TB-0): DDoS protection, TLS termination, WAF and IP-level rate limits. It knows nothing about identity and is not a control for authorization (Chapter 37 keeps it anyway).
2. **Gateway C-18** (AZ-01): token validation, audience, scope, client policy, per-client rate limits, header sanitisation, RFC 9728 metadata and challenges. Fail closed.
3. **Service** (AZ-02, AZ-03, AZ-11): token or transaction-token validation, object/function/property decision through C-15 and C-16, response filtering. Fail closed for writes; configurable for low-risk reads (Chapter 27).
4. **Observation**: decision logs to C-38 and C-29; API inventory reconciled against the gateway's routes.

### 45.4.2 Gateway identity and OAuth-protected APIs

The gateway is itself a principal: it terminates client TLS, then calls services over the mesh with its own SVID (Chapter 32). It never forwards client-supplied identity headers (`X-User-Id`, `X-Forwarded-User`); it strips them and forwards either the original access token or a transaction token that C-17 mints for the request (Chapter 30). Partner APIs (AF-13) additionally require sender-constrained tokens — mTLS-bound per RFC 8705 or DPoP per RFC 9449 — and the gateway checks the binding (`cnf.x5t#S256` against the client certificate, or `cnf.jkt` against the DPoP proof; Chapters 14 and 34).

### 45.4.3 JWT validation at the resource server

Chapter 12A owns the rules; at an API they reduce to an ordered list that Lab 16 implements: (1) the token is a JWT access token — RFC 9068 §4 requires the resource server to accept only the `typ` values `at+jwt` or `application/at+jwt` and to reject any other, which stops an ID token or any other signed JWT being accepted as an access token; (2) the algorithm comes from the API's allow-list, never from the header; (3) the signature verifies with a key from the issuer's JWKS, selected by `kid`; (4) `iss` is the expected issuer; (5) `aud` contains this API's resource identifier; (6) `exp` (and `nbf`) with a small leeway; (7) required claims — `sub`, `client_id`, `jti`; (8) sender-constraint if `cnf` is present; (9) scope for the route.

*Listing 45.1 — Token validation at the gateway: JWTs locally, opaque tokens by introspection with a bounded cache (excerpt of `labs/lab-16-api-authorization/src/gateway.py`; Python 3.13, PyJWT 2.15; teaching code).*

```python
def validate(self, token: str, now: float) -> dict:
    """AZ-01 token validation. JWTs locally; anything else by introspection with a bounded cache."""
    if token.count(".") == 2:
        header = jwt.get_unverified_header(token)
        if header.get("typ") not in ("at+jwt", "application/at+jwt"):   # RFC 9068 §4: refuse ID tokens, other JWTs
            raise ValueError("typ is not at+jwt")
        claims = jwt.decode(token, self.AS.key.public_key(), algorithms=["ES256"],   # allow-list, never from header
                            audience=RESOURCE, issuer=ISSUER,
                            options={"require": ["exp", "iat", "sub", "client_id", "jti"],
                                     "verify_exp": False, "verify_iat": False, "verify_nbf": False})
        if claims["exp"] + 30 <= now:                       # explicit clock (30 s leeway) for deterministic tests
            raise ValueError("token has expired")
        return claims
    cached = self.cache.get(token)
    if cached and cached[0] > now:
        return cached[1]
    result = self.AS.introspect(token, now)
    if not result.get("active") or result.get("aud") != RESOURCE:
        raise ValueError("inactive or wrong audience")
    self.cache[token] = (min(now + self.INTROSPECTION_CACHE, result["exp"]), result)
    return result
```

### 45.4.4 Opaque tokens and introspection

An opaque token is a random handle; the API learns its content by calling the AS's introspection endpoint (RFC 7662), authenticating as a protected resource. Inactive tokens return only `{"active": false}`. Introspection gives immediate revocation and keeps claims out of the client's hands, at the price of a network call and a dependency on the AS for every uncached request. Caching restores performance and reintroduces a revocation window: Lab 16 caches for at most 30 seconds and never beyond `exp` (Enterprise One's payment and administrative APIs use five seconds), so a revoked token keeps working for up to the cache period — a bounded, stated delay rather than a silent one. RFC 9701 lets the AS return a signed JWT introspection response where the answer must be non-repudiable (Chapter 15).

### 45.4.5 API scopes and audience validation

Scopes are coarse, client-facing permissions: `accounts:read`, `payments:initiate`. Enterprise One designs them per API and per sensitivity, not per endpoint (scope explosion makes consent screens meaningless), and never encodes object identifiers or amounts in scopes — rich authorization requests carry transaction details (RFC 9396, AZ-11; Chapter 15). Audience is checked against one resource identifier per API, which the client sent as `resource` (RFC 8707); the AS refuses resources the client may not obtain. A token with several audiences is accepted by each of them and is avoided for anything sensitive.

### 45.4.6 Protected resource metadata (RFC 9728)

An API publishes a JSON document at `/.well-known/oauth-protected-resource` (inserted before any path component of the resource identifier). `resource` is REQUIRED and MUST be identical to the resource identifier the client used; `authorization_servers`, `jwks_uri`, `bearer_methods_supported`, `scopes_supported` (RECOMMENDED), `resource_name` (RECOMMENDED), `dpop_bound_access_tokens_required`, `tls_client_certificate_bound_access_tokens` and `authorization_details_types_supported` are among the optional fields, and `signed_metadata` can carry them as a signed JWT. When a request lacks a valid token, the API answers `401` with `WWW-Authenticate: Bearer resource_metadata="…"` (RFC 9728 §5.1), so a client that knows only the API's URL can discover which AS to use. The same mechanism is mandatory for MCP servers (Chapter 52A). The client must check that the `resource` value matches; otherwise an attacker who controls the metadata could send it to the attacker's authorization server.

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer resource_metadata="https://api.enterprise-one.example/.well-known/oauth-protected-resource/accounts",
                  error="invalid_token", error_description="token has expired"
```

(Line breaks for display only. Illustrative values.)

The same header family carries the other challenges: `403` with `error="insufficient_scope"` and the needed `scope` (RFC 6750 §3.1), and `401` with `error="insufficient_user_authentication"` and `acr_values` or `max_age` when the user must step up (RFC 9470; Chapter 7).

### 45.4.7 API authorization: object, function and property

Table 45.2 maps the OWASP API Security Top 10 2023 to Enterprise One's controls and owner chapters.

| OWASP 2023 | Failure | Control in Enterprise One | Where |
|---|---|---|---|
| API1 Broken Object Level Authorization | Valid token, someone else's object | Service-level decision per object; ownership and sharing from data (C-15, C-16) | 45.4.7, Ch 24, 27 |
| API2 Broken Authentication | Weak or missing token checks | Gateway validation; sender-constraint for partners | 45.4.3, Ch 14, 34 |
| API3 Broken Object Property Level Authorization | Mass assignment; excessive data exposure | Writable-property allow-lists; response filtering | 45.4.7 |
| API4 Unrestricted Resource Consumption | Unbounded requests or payloads | Rate limits, quotas, payload limits | 45.4.9 |
| API5 Broken Function Level Authorization | Customer reaches an admin function | Separate admin APIs and audiences; role checks in policy | 45.4.7 |
| API6 Unrestricted Access to Sensitive Business Flows | Automated abuse of a legitimate flow | Business-flow limits, step-up, bot defence | 45.4.9 |
| API7 Server Side Request Forgery | API fetches attacker-chosen URLs | Egress allow-lists; metadata fetch hardening | Ch 52A |
| API8 Security Misconfiguration | Default settings, verbose errors | Hardened gateway configuration; generic errors | 45.8.1 |
| API9 Improper Inventory Management | Forgotten or shadow endpoints | Gateway route inventory reconciled with deployments | 45.8.2, 45.10.3 |
| API10 Unsafe Consumption of APIs | Trusting third-party API responses | Validate upstream data; token audience for outbound calls | Ch 47 |

*Table 45.2 — OWASP API Security Top 10 2023 mapped to Enterprise One.*

**Object level.** The service loads the object and asks: is the subject the owner, or does a relationship grant access (a family member or adviser, AZ-03)? The answer depends on data the gateway does not have. Lab 16's policy states it directly:

*Listing 45.2 — The object-level rule (excerpt of `labs/lab-16-api-authorization/policy/api.rego`; OPA 1.22.4, Rego v1; teaching policy).*

```rego
# Access is stated as positive facts, so a missing owner (or subject) grants nothing and the denial below fires.
object_access if input.resource.owner == input.token.sub

object_access if input.token.sub in input.resource.delegates

deny contains "object not owned by or shared with the subject (BOLA)" if {
	not routes[input.route].admin
	not object_access
}
```

Enterprise One returns `404`, not `403`, for a denied object request, so that enumeration does not learn which identifiers exist; this is a design choice that HTTP permits (an origin server may answer `404` to hide a resource's existence), not a requirement of any API security standard. Identifiers should be unguessable, but unguessability is not authorization.

**Function level.** Administrative functions live on a separate API with its own audience, reachable only through the workforce access proxy (C-19) for operators, so a customer token can never carry the right audience. The policy still requires the operator role, because routing mistakes happen.

**Property level.** Writes accept only an allow-list of properties (here `nickname` and `statement_language`); anything else, such as `overdraft_limit`, is refused rather than silently ignored, because silent ignoring hides attacks. Reads return only fields the caller may see: the internal `risk_score` never leaves the service.

### 45.4.8 Token exchange at API boundaries

When an API must call another API, it does not forward the user's token (the downstream audience is wrong) and it does not use its own all-powerful client credentials (a confused deputy). It exchanges the incoming token at C-17 for one scoped to the downstream audience, carrying the original subject and, where the API acts as a delegate, an `act` claim (RFC 8693; Chapter 15). Inside one trust domain a transaction token carries the context instead (Chapter 30). Chapter 47 develops both across clouds and regions.

### 45.4.9 Rate limiting and API security policies

Rate limits are an authorization control for volume. Enterprise One applies three: per IP at the edge (unauthenticated traffic), per client and route at the gateway (a stolen client credential cannot exhaust an API), and per subject and business flow in the service (a customer may initiate at most a number of payee changes per day — API6). Limits answer `429` with `Retry-After`. Lab 16 uses a token bucket keyed by client and route. Gateway policies also cap payload sizes, refuse tokens in URLs (RFC 6750 §5.3: bearer tokens SHOULD NOT be passed in page URLs, for example as query string parameters), and return generic errors without stack traces.

### 45.4.10 API security monitoring

Monitoring correlates four streams: gateway access logs (client, route, status, latency), decision logs (subject, object, decision, reasons, policy revision), AS events (token issuance, refresh, revocation) and inventory changes. Useful detections: one subject or client walking sequential object identifiers with `404` responses (BOLA probing); a token used from two networks at once (theft; Chapter 53); `401` storms with `invalid_token` from one client (credential stuffing through the API); calls to routes not in the inventory; and `insufficient_scope` from first-party apps (a release that asks for more than it should).

## 45.5 End-to-end flows

### 45.5.1 The request in one figure

Figure 45.1 is interactive in the HTML edition: a permitted request, a BOLA attempt and a token replayed at the wrong API.

<!-- html-figure: ch45-request -->
<!-- static-only -->
*Figure 45.1 — An API request through gateway and service: permit, BOLA attempt and wrong-audience replay. Interactive in the HTML edition.*

| Step | Permit | BOLA attempt | Wrong-audience replay |
|---|---|---|---|
| 1 | App sends DPoP-bound token for the accounts API | Same token, account `acc-2` | Token minted for the statements API |
| 2 | Gateway: signature, `typ`, `iss`, `aud`, `exp`, DPoP, scope | Passes | `aud` mismatch → 401 `invalid_token` |
| 3 | Service re-validates; loads `acc-1` | Loads `acc-2` (owner `cust-2`) | — |
| 4 | PDP: owner = subject → permit | PDP: not owner, not delegate → deny | — |
| 5 | Filtered response; decision logged | 404; deny logged with reason | 401 logged |
<!-- /static-only -->

### 45.5.2 Gateway and service, side by side

Figure 45.2 compares three designs against six OWASP failures.

<!-- html-figure: ch45-owasp -->
<!-- static-only -->
*Figure 45.2 — Gateway-only, gateway plus service decisions, and the full design against six API failures. Interactive in the HTML edition.*

| Failure | Gateway only (scopes) | + service decision | + property rules, inventory, flow limits |
|---|---|---|---|
| BOLA (API1) | Exposed | Blocked | Blocked |
| Token for another API (API2) | Blocked | Blocked | Blocked |
| Mass assignment (API3) | Exposed | Exposed | Blocked |
| Admin function (API5) | Limited | Blocked | Blocked |
| Payee-change abuse (API6) | Exposed | Limited | Blocked |
| Forgotten endpoint (API9) | Exposed | Exposed | Blocked |
<!-- /static-only -->

### 45.5.3 A mobile app reads an account and pays: a complete walkthrough

This walkthrough extends flagship scenario FS-04 (owned by Chapter 14, Section 14.5.3) at the API side, and FS-07 (owned by Chapter 27, Section 27.5.3) at the service. A customer, `cust-1`, opens the Enterprise One app, views her current account and pays a 4,900 EUR invoice (flows AF-04 and AF-05; decisions AZ-01, AZ-02, AZ-11).

1. **Token (C-03).** The app already holds a DPoP-bound access token from C-03 for the resource `https://api.enterprise-one.example/accounts`, obtained with code flow, PKCE and PAR (FS-04). Its claims: `sub` `cust-1`, `client_id` `mobile-app`, `aud` the accounts resource, `scope` `accounts:read payments:initiate`, `acr` `aal2` from her passkey sign-in 40 minutes earlier (its `auth_time`), `cnf.jkt`, five-minute `exp`.
2. **Discovery (C-18).** A new app version calls a new endpoint without a token, receives `401` with `resource_metadata`, and fetches the RFC 9728 document; `resource` matches the URL it asked for, and `authorization_servers` names C-03. The production app is pre-configured and skips this step.
3. **Admission (C-18, AZ-01).** `GET /accounts/acc-1` arrives with `Authorization: DPoP …` and a DPoP proof. The gateway verifies the proof (method, URL, `ath`, freshness) and that its key matches `cnf.jkt`; validates `typ`, algorithm, signature, `iss`, `aud`, `exp`; checks `accounts:read`; takes a token from the client-and-route bucket; strips identity headers; and forwards the request over the mesh with a transaction token from C-17 carrying `sub`, `client_id` and the request context (Chapter 30).
4. **Decision (accounts service → C-15, AZ-02).** The service validates the transaction token, loads `acc-1` and sends an AuthZEN request: subject `cust-1`, action `read`, resource `account:acc-1` with its owner and delegates. C-15 evaluates the policy (Lab 16's rules), permits, and returns its policy revision.
5. **Response and log.** The service returns the account without internal fields (`risk_score` stays inside). The decision — `jti`, `sub`, client, route, permit, policy revision — goes to C-38.
6. **Payment request (AZ-11).** She initiates the 4,900 EUR payment. The gateway admits the call (`payments:initiate`); the payments service asks C-15, which denies: every payment needs an AAL2 authentication no older than five minutes (Section 7.8.1), and hers is 40 minutes old. The service answers `401` with `error="insufficient_user_authentication"`, `acr_values="aal2"`, `max_age="300"` (RFC 9470).
7. **Step-up (C-03, AF-05).** The app starts a new authorization request with a `payment_initiation` `authorization_details` object for this invoice; she approves with her passkey (Chapter 8). The new token carries `acr` `aal2`, a fresh `auth_time` and the RAR object.
8. **Execution.** The payments service introspects the new token at C-03 to confirm it is still active (Table 45.5: an online check at the moment that matters), compares the payment field by field with the token's `authorization_details`, C-15 permits, the payment executes, and the decision and payment are logged with the same correlation identifier.
9. **Final state.** One read and one payment, each explained by a logged decision; the step-up token expires in minutes and authorizes only this payment.

**Attack branch — a scraper walks account identifiers.** A malicious app holding a stolen but valid token for `cust-1` iterates `GET /accounts/acc-2`, `acc-3`, … At step 4 each request is denied as BOLA and returned as `404`; the decision log records a run of denies with sequential identifiers from one `jti`. At step 3 the client-and-route bucket begins answering `429` after five requests, slowing enumeration. C-29's detection for "one token, many denied objects" fires within minutes; the response revokes the token family at C-03 (FS-09, Chapter 10), and the resulting CAEP `session-revoked` event lets the gateway refuse the still-unexpired JWT (Chapter 40; Chapter 47, Table 47.3). Revocation ended the attack; the deny path at step 4 is what had already protected the other customers.

**Failure branch — the PDP is down.** If C-15 is unreachable at step 4, the service fails closed for the payment and for account details (Lab 16 returns `503`), while a cached public product catalogue continues to load (Chapter 27, fail modes). The customer sees an error rather than someone else's data.

## 45.6 Failure modes

### 45.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| JWKS fetch fails | AS or network outage | Valid tokens refused after key rotation | Cache keys with refresh-ahead; refetch once on unknown `kid` |
| Introspection outage | AS down | Opaque-token APIs fail | Bounded cache; JWTs for high-volume reads |
| Clock skew | Unsynchronised hosts | `exp`/`nbf` failures | NTP; small leeway (30 s) |
| Audience drift | Resource identifier renamed | All tokens refused | Accept old and new identifiers during migration, with an end date |
| PDP latency | Policy or data lookups slow | API latency, timeouts | Co-located PDP; decision cache with short TTL; fail closed for writes |
| Inventory gap | Endpoint deployed outside the gateway | Unprotected API | Admission control rejects services not registered with the gateway |

*Table 45.3 — Operational failure modes of API security.*

### 45.6.2 Common mistakes

- Treating scopes as authorization for objects.
- Accepting any JWT signed by the IdP — including ID tokens — as an access token.
- Reading the algorithm from the token header.
- Services trusting `X-User-Id` headers set by "the gateway".
- One audience for all APIs; tokens that are valid everywhere.
- Returning `403` for other customers' objects, confirming they exist.
- Ignoring unknown properties on write instead of refusing them.
- Logging full tokens in access logs.

## 45.7 Trade-offs

### 45.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Token format | JWT · opaque + introspection | JWT for high-volume internal and first-party reads; opaque for partner APIs and where claims must not leak or revocation must be immediate | JWT: revocation lag; opaque: AS dependency |
| Where to authorize | Gateway · service · both | Both: gateway for AZ-01, service for AZ-02 | Two policies to keep consistent |
| PDP placement | Central · sidecar · library | Sidecar or co-located for latency; central for audit and shared data | Distribution of policy and data |
| Sender-constraining | Bearer · DPoP · mTLS | DPoP for the mobile app; mTLS for partners and FAPI APIs | Client key management |
| Introspection cache | None · short · until `exp` | 5 s for payment and administrative APIs; ≤ 30 s for other opaque-token APIs | Revocation window |
| Rate limiting key | IP · client · subject · flow | All four at different layers | Tuning and false positives |

*Table 45.4 — API security decisions.*

Enterprise One's open item "JWT versus opaque access tokens per API class" (Appendix A, §12) is decided here as Table 45.5 shows, consistent with the correction in Chapter 12A that JWTs are not automatically better.

| API class | Token | Why |
|---|---|---|
| Customer reads (accounts, statements) via the app | JWT, DPoP-bound, 5 min | Volume (about 8,000 requests per second at peak, illustrative); local validation |
| Customer payments | JWT with RAR, DPoP-bound, introspection on execute | Transaction binding plus an online revocation check at the moment that matters |
| Partner APIs (AF-13) | Opaque, mTLS-bound | No claims leak to partners; immediate revocation per contract |
| Internal service-to-service | Transaction tokens (Chapter 30) | Request context without user tokens crossing services |
| Agent tool calls | Exchanged, audience-bound JWT (Chapters 52, 52A) | Delegation chain in `act`; short life |

*Table 45.5 — Token format per API class at Enterprise One.*

### 45.7.2 Comparison with alternatives

Signed HTTP requests (HTTP Message Signatures, RFC 9421) authenticate each message rather than a bearer token, and suit high-value M2M APIs where the request body must be bound (FAPI message signing, Chapter 20). Mutual TLS alone authenticates the client but not the user or the operation (Chapter 31). Cloud-native API authorizers (for example, IAM authorization on cloud API gateways) are excellent inside one cloud and awkward across them (Chapter 47). GraphQL APIs need the same object and property checks per resolver; a single gateway scope cannot express them.

### 45.7.3 When not to use it

- **OAuth access tokens for purely internal service-to-service calls inside one trust domain.** Use workload identity (SVIDs over mTLS) for the caller and transaction tokens for request context (Chapters 30, 32); minting OAuth tokens for every hop adds an AS dependency without adding information.
- **JWT access tokens for partner APIs where revocation must be immediate or claims are sensitive.** Use opaque tokens with introspection; a partner's terminated contract should end access in seconds, not at `exp`.
- **API keys as authorization for user data.** Use OAuth with a user subject; keep API keys for quotas and client identification of public, non-personal data.
- **Gateway-only authorization for object-level decisions.** The gateway lacks the data; put the decision in the service with C-15, and use the gateway for coarse admission only.
- **A central PDP call on every read of high-volume, low-risk data.** Use local policy evaluation (sidecar or library) with signed bundles (Chapter 26), or a short decision cache; a network hop per read costs latency and availability for little risk reduction.
- **Rate limiting as the defence against BOLA.** Limits slow enumeration but do not stop a patient attacker; the object-level decision does.

## 45.8 Production reality

### 45.8.1 Architecture at Enterprise One

- **C-18**: Envoy-based gateway in each Region; JWT validation with JWKS cached from C-03 and C-07; `ext_authz` calls to a local policy agent for AZ-01 route policy; DPoP and mTLS binding checks; RFC 9728 documents per API; header sanitisation; per-client and per-route limits.
- **Services**: re-validate tokens or transaction tokens; call C-15 via AuthZEN for AZ-02 with a co-located policy agent (signed bundles, Chapter 26); C-16 for shared accounts; response filtering in a shared library.
- **Admin APIs**: separate audiences and hostnames, reachable only through C-19 with workforce tokens (Chapter 38).
- **Errors**: generic bodies; RFC 6750/9470/9728 challenges in headers.

### 45.8.2 Operations and monitoring

Metrics: decisions per second and PDP latency (p99 under 5 ms co-located, illustrative); deny rate by reason; BOLA-probe detections; `401` by error code; tokens without `cnf` where binding is required (should be zero); routes in production not in the gateway inventory (target zero); time from contract termination to partner token refusal. The inventory is reconciled daily: every deployed service route must appear in the gateway configuration and every gateway route must map to a deployed service with an owner.

## 45.9 Security

| Category | Content |
|---|---|
| Assets | Customer account and payment data; access tokens; policy and its data; API inventory |
| Threat actors | Fraudsters with stolen tokens; scrapers; malicious or compromised partner clients; insiders with direct network access |
| Entry points | Public API routes; forgotten or shadow endpoints; internal paths that bypass the gateway; metadata documents |
| Trust boundaries | TB-0 edge; TB-3 identity plane to runtime; TB-4 inside the runtime; TB-7 partners |
| Attack scenarios | BOLA enumeration (Elevation of privilege, Information disclosure); token replay at another API (Spoofing); mass assignment (Tampering); admin-function access (Elevation); gateway bypass with forged headers (Spoofing); scraping and flow abuse (Denial of service, Information disclosure) |
| Preventive controls | Audience-restricted, sender-constrained tokens; RFC 9068 `typ` checks; service-level decisions; property allow-lists; separate admin audiences; header stripping; rate limits; inventory reconciliation |
| Detective controls | Decision logs with reasons; sequential-identifier deny patterns; tokens used from two networks; unknown routes (Chapter 53) |
| Recovery | Revoke token families; rotate partner credentials; close shadow endpoints; notify affected customers (Chapter 56) |

*Table 45.6 — API security threat model.*

## 45.10 Practice

### 45.10.1 Practical implementation: Lab 16

Lab 16 (`labs/lab-16-api-authorization/`) builds the gateway PEP (JWT and opaque validation with a bounded introspection cache, RFC 9728 metadata, RFC 6750/9470/9728 challenges, API-key limits, token-bucket rate limits, decision log) and the service decision as a Rego v1 policy evaluated by the real OPA 1.22.4 (object, function and property level; step-up for payments). 9 Rego tests and 17 Python tests assert the reasons, not only the status codes. The gateway is a Python teaching gateway rather than Envoy with `ext_authz`. Run `make tools && make test`.

### 45.10.2 Exercises

1. Add DPoP verification to Lab 16's gateway, reusing Lab 05's `_check_dpop`, and make the payments route require it.
2. Extend the policy with a ReBAC check (Lab 12's model) for advisers who may read but not pay.
3. Write a detection rule over Lab 16's decision log that flags one `jti` with more than ten BOLA denies in a minute.
4. Add `signed_metadata` to the RFC 9728 document and make the client verify it.
5. Inventory an API you know against Table 45.2: which rows have no control?

### 45.10.3 Investigation

On 22 September 2022 Optus disclosed a cyberattack; the Australian Information Commissioner's civil penalty proceedings (filed August 2025) allege that Optus interfered with the privacy of approximately 9.5 million Australians by failing to take reasonable steps to protect their personal information between October 2019 and September 2022. The Australian Communications and Media Authority's statement of claim (June 2024) alleges that a code change around 2018 weakened an access control on an API endpoint so that it could be bypassed; that Optus noticed and fixed the error for its main website in August 2021 but not for the API endpoint, which sat on an internet-facing subdomain that was dormant and not in use; and that the endpoint was taken offline on 21 September 2022 (these are allegations Optus contested). Analyse: which OWASP 2023 entries apply (API9 for the forgotten endpoint, API1/API2 for the bypassed control); why a fix "for the website" did not reach "the API" — what inventory would have linked them; which Enterprise One controls in Sections 45.4.7 and 45.8.2 (service-level object decisions, inventory reconciliation, admission control for unregistered routes, BOLA-probe detection) would each have broken the chain; and what the attacker's reported rotation through many IP addresses means for IP-based rate limiting.

### 45.10.4 Architecture challenge

Enterprise One will open account-information APIs to 50 fintech partners under open-banking rules. Design the API security: client registration and authentication (mTLS or Private Key JWT), token format and lifetime per API, consent and `authorization_details`, RFC 9728 metadata, object-level authorization when a partner acts for many customers, rate limits per partner and per customer, monitoring, and the procedure that ends a partner's access within one minute of contract termination.

### 45.10.5 Review questions

1. Why can a gateway not prevent BOLA on its own?
2. What does RFC 9068's `typ` value protect against?
3. What does an RFC 9728 document contain, and what must the client check?
4. When is an opaque token the better choice, and what does caching it cost?
5. Why return `404` rather than `403` for another customer's object?
6. Why is an API key not authorization?

## Key takeaways

- The token says who; only the service, with its data, can decide may — object, function and property.
- Validate tokens completely: `typ`, algorithm allow-list, signature, issuer, audience, expiry, binding, scope.
- Publish RFC 9728 metadata and use the standard challenges: `resource_metadata`, `insufficient_scope`, `insufficient_user_authentication`.
- Choose JWT or opaque per API class; state the revocation window either way.
- API keys identify applications, not users; rate limits slow attacks but do not authorize.
- Log every decision with its reason; reconcile the API inventory daily.

## Further reading

- OWASP API Security Project, *OWASP API Security Top 10 — 2023*.
- RFC 9728, *OAuth 2.0 Protected Resource Metadata* — §2 fields, §3.3 validation, §5.1 `WWW-Authenticate`.
- RFC 9068, *JWT Profile for OAuth 2.0 Access Tokens*; RFC 8707, *Resource Indicators*.
- RFC 9700, *Best Current Practice for OAuth 2.0 Security*, on audience restriction and sender-constraining.

## Official references

- OWASP, *API Security Top 10 2023*, api-security.owasp.org, accessed 2026-11-23 [OWASP-API-2023].
- RFC 6750, *The OAuth 2.0 Authorization Framework: Bearer Token Usage*, October 2012 [RFC6750].
- RFC 7662, *OAuth 2.0 Token Introspection*, October 2015 [RFC7662].
- RFC 8707, *Resource Indicators for OAuth 2.0*, February 2020 [RFC8707].
- RFC 9068, *JSON Web Token (JWT) Profile for OAuth 2.0 Access Tokens*, October 2021 [RFC9068].
- RFC 9470, *OAuth 2.0 Step Up Authentication Challenge Protocol*, September 2023 [RFC9470].
- RFC 9728, *OAuth 2.0 Protected Resource Metadata*, April 2025 [RFC9728].
- Office of the Australian Information Commissioner, *Australian Information Commissioner takes civil penalty action against Optus*, accessed 2026-11-23 [OAIC-OPTUS-2025].
- iTnews, *Optus breach allegedly enabled by access control coding error*, 20 June 2024 [ITNEWS-OPTUS-2024].
