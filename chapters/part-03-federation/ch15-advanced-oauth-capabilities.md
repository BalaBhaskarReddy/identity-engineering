---
chapter: "15"
title: "Advanced OAuth Capabilities"
part: "III"
status: COMPLETE
version: 0.2.3
standards_checked: 2026-11-21
depth: Focused
omitted_template_sections:
  - "PAR mechanics: Chapter 14 (this chapter covers PAR with RAR only)"
  - "Sender-constrained tokens: Chapter 14 (cross-referenced)"
  - "Transaction tokens inside a trust domain: Chapter 30"
  - "Agent delegation and MCP authorization in depth: Chapters 52 and 52A"
enterprise_one_elements: [C-03, C-07, C-17, C-18, C-35, TB-3, TB-7, TB-10, AF-05, AF-15, AF-16, AF-17, C-15, C-22, C-34, C-38, C-29, AZ-02, AZ-11]
labs: ["50"]
code: [labs/lab-50-token-exchange/src/exchange_lab.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 15.2.1 Where this sits with Figure 15.0 (CD-5); Section 15.5.1 now points to FS-10 (Chapter 28); new Section 15.5.2 walkthrough of identity chaining to a partner bank with a replayed-grant and subject-mapping failure branch; Section 15.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch15-v0.1.1-rules/)"
---

# Chapter 15 — Advanced OAuth Capabilities

## Chapter overview

The core of OAuth gives one client one token for one user. Real systems need more: a service that must call another service on the user's behalf; an agent that acts for a customer and must be visible as the actor; a payment authorized for exactly 120 EUR to one payee rather than "payments:write"; a resource server that must know *now* whether a token was revoked; thousands of clients that register themselves; and calls that cross from one organisation's trust domain into another's.

This chapter covers the specifications that answer those needs: token exchange (RFC 8693) with delegation and impersonation, resource indicators (RFC 8707), Rich Authorization Requests (RFC 9396), introspection (RFC 7662, with JWT responses in RFC 9701) and revocation (RFC 7009), dynamic client registration and client ID metadata documents, assertion-based and attestation-based client authentication, protected resource metadata (RFC 9728), cross-domain identity chaining, and GNAP as an alternative design. Lab 50 implements exchange, introspection, revocation and chaining across two authorization servers.

## Learning objectives

After studying this chapter you will be able to:

1. Use token exchange to implement delegation (`act`) and explain when impersonation is acceptable.
2. Write a Rich Authorization Request and say where `authorization_details` appears in the flow.
3. Choose between local JWT validation, introspection and JWT introspection responses.
4. Explain dynamic client registration, client ID metadata documents and their risks.
5. Design cross-domain authorization with the identity-chaining pattern.
6. Recognise when on-behalf-of and actor tokens become confused-deputy risks.

## 15.1 Why

### 15.1.1 Historical background

Early OAuth deployments propagated user tokens through backends by forwarding them — every downstream service received a token with the user's full scope and an audience that did not name it. Vendors built proprietary fixes: Microsoft's on-behalf-of flow for Entra ID, for example, uses the JWT bearer grant with the vendor-specific parameter `requested_token_use=on_behalf_of` (vendor feature). The IETF standardised the general mechanism as **OAuth 2.0 Token Exchange** (RFC 8693, January 2020), along with **Resource Indicators** (RFC 8707, February 2020).

Open banking showed that scopes cannot express "this payment": the PSD2 era produced per-ecosystem conventions, unified by **Rich Authorization Requests** (RAR, RFC 9396, May 2023). Revocation and introspection had been standardised early (RFC 7009, 2013; RFC 7662, 2015); RFC 9701 (January 2025) added signed introspection responses. In 2025 and 2026 two new pressures shaped the work: AI agents calling tools on users' behalf, which made **Protected Resource Metadata** (RFC 9728, 2025) and client ID metadata documents central to the Model Context Protocol (Chapter 52A); and cross-organisation calls, addressed by **OAuth Identity and Authorization Chaining Across Domains**, which was approved by the IESG and in the RFC Editor queue on 21 November 2026, revision -17, without an RFC number.

The cost of getting delegation wrong was shown in September 2025, when Microsoft assigned CVE-2025-55241 to a flaw in which undocumented service-to-service "actor tokens" were accepted across Entra ID tenants by a legacy API (Section 15.10.3).

### 15.1.2 Problems being solved

- **Delegation through service chains** without forwarding powerful user tokens.
- **Visible actors**: knowing that an agent or service acted, not just whose authority it used.
- **Fine-grained, transaction-specific authorization** beyond scopes.
- **Real-time token state** for resource servers that need it.
- **Client onboarding at scale**, including clients the AS has never seen before.
- **Authorization across trust domains** without sharing user databases.

## 15.2 Foundations

### 15.2.1 Where this sits

<!-- html-figure: ch15-where -->
<!-- static-only -->
![Figure 15.0 — Where token exchange, RAR, introspection and identity chaining sit in the authorization architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: Authorization server (C-03); Caller; Token exchange / TTS (C-17); API gateway (C-18); Service; MCP gateway (C-34); Policy decision (C-15).
<!-- /static-only -->

*Figure 15.0 — Where token exchange, RAR, introspection and identity chaining sit in the authorization architecture (CD-5).*

Figure 15.0 highlights the token services around the authorization architecture. The customer authorization server C-03 issues tokens carrying Rich Authorization Requests (`authorization_details`) and answers introspection and revocation calls; the token exchange service C-17 is the only component that changes a token's audience — for agents acting for people (AF-15, AF-16, with actor identities from SPIRE C-22 inside TB-10), for services crossing a boundary, and, as authorization server A of the identity-chaining pattern, for calls to partner banks across TB-7 (Section 15.4.8). The caller presents the resulting token to the API gateway C-18 and the service, which check audience, `act` and the RAR object before the policy decision service C-15 decides (AZ-02, AZ-11; Chapter 27); agent tool calls reach the MCP gateway C-34 (AF-17, Chapter 52A). Upstream are the hardened client flows of Chapter 14; downstream, the delegation and authorization designs of Chapter 28 (which owns flagship scenario FS-10, an AI agent under delegated permissions) and, inside TB-4, Transaction Tokens (Chapter 30). Chapter 12A's JWT-versus-opaque trade-off is where introspection earns its cost.

### 15.2.2 Before you read

- **Chapter 2** — delegation and the confused deputy.
- **Chapter 12A** — JWT claims, `act` and `cnf` live in tokens.
- **Chapters 13 and 14** — grants, client authentication, PAR, sender-constraining.

### 15.2.3 Key terms

| Term | Meaning |
|---|---|
| Subject token / actor token | Token representing the principal on whose behalf / the party that acts |
| Delegation | New token for the subject that records the actor (`act` claim) |
| Impersonation | New token for the subject with no record of the actor |
| `may_act` | Claim in a subject token naming who may act for the subject |
| Resource indicator | `resource` parameter naming the target API (RFC 8707) |
| `authorization_details` | RAR's array of typed authorization objects |
| Introspection | Asking the AS for a token's state and metadata (RFC 7662) |
| Revocation | Telling the AS a token is no longer needed (RFC 7009) |
| Protected resource metadata | A resource server's published description, including its authorization servers (RFC 9728) |
| Identity chaining | Token exchange at domain A producing a JWT grant for domain B's AS |

*Table 15.1 — Key terms — Advanced OAuth Capabilities.*

## 15.3 Mental models

### 15.3.1 Exchange, never forward

Each hop in a call chain should receive a token minted for it: its audience, the scopes it needs, and a record of who is acting. A forwarded token is a key copied to everyone it passes.

**Rule:** a service presents the token it received only to the authorization server, never to another service.

### 15.3.2 Authority narrows as it travels

A downstream token can carry the same or less authority than the token it was exchanged from — never more. The AS enforces this, because services are where compromise happens.

**Rule:** every exchange intersects the subject token's authority with policy for the requesting client and target.

### 15.3.3 Scopes name kinds of access, RAR names the transaction

`payments:write` says what a client may do in general; `authorization_details` says what the user approved: this amount, this payee, this account.

**Rule:** bind consent for a transaction to a RAR object, and make the resource server enforce it.

### 15.3.4 The domain that owns the resource decides

In cross-domain calls, domain B's authorization server — not domain A — decides whether and how much access to grant, based on a statement from A that it trusts.

**Rule:** foreign assertions are input to local policy, mapped to local subjects and capped by local scope ceilings.

## 15.4 Mechanics

### 15.4.1 Token exchange (RFC 8693)

A client POSTs to the token endpoint with `grant_type=urn:ietf:params:oauth:grant-type:token-exchange` and:

| Parameter | Meaning |
|---|---|
| `subject_token`, `subject_token_type` | The token representing the subject; type URIs such as `urn:ietf:params:oauth:token-type:access_token`, `...:jwt`, `...:id_token`, `...:saml2` |
| `actor_token`, `actor_token_type` | Optional: the acting party's token (delegation) |
| `audience`, `resource` | The target service, by logical name or URI |
| `scope` | Requested scope, which policy may narrow |
| `requested_token_type` | What the client wants back |

*Table 15.2 — Token exchange (RFC 8693).*

The response carries `access_token` (the issued token, whatever its type), `issued_token_type` and `token_type` (`N_A` when the result is not an access token). **Delegation** is expressed with the `act` claim, `{"sub": "<actor>"}`, nested when there are several hops: the outermost `act` is the current actor, inner ones are prior actors. A subject token may carry `may_act` to restrict who may act for its subject. RFC 8693 leaves the choice between delegation and impersonation to the AS; in Lab 50, as in most deployments, an exchange without an actor token produces **impersonation**: the new token is indistinguishable from one issued to the subject directly, which is acceptable only within a single service's trust boundary.

The specification leaves policy to the AS. Lab 50's policy is a sensible minimum: accept only subject tokens whose audience is the exchanging client (so a captured token cannot be laundered), allow only configured targets, intersect scopes, carry RAR objects unchanged, and enforce `may_act`. Listing 15.1 shows it.

*Listing 15.1 — Token exchange policy (excerpt of `labs/lab-50-token-exchange/src/exchange_lab.py`; Python 3.13; teaching code)*

```python
def token_exchange(self, client_id, form, now) -> dict:
    if form.get("grant_type") != TE:
        raise OAuthError("unsupported_grant_type", form.get("grant_type", ""))
    if form.get("subject_token_type") != AT_TYPE:                   # RFC 8693 §2.2.2: invalid_request
        raise OAuthError("invalid_request", "this server exchanges access-token subjects only")
    if client_id not in self.exchange_policy:
        raise OAuthError("unauthorized_client", "client may not exchange tokens")
    own_aud, targets = self.exchange_policy[client_id]
    subject = self.verify_own(form["subject_token"], own_aud, now)   # only tokens issued TO the exchanging service
    target = form.get("audience") or form.get("resource")
    if target not in targets:
        raise OAuthError("invalid_target", f"{target} not allowed for {client_id}")
    allowed = set(subject["scope"].split()) & targets[target]     # never more than the subject token or policy
    requested = set(form.get("scope", "").split()) or allowed
    granted = requested & allowed
    if requested - granted:
        raise OAuthError("invalid_scope", f"cannot obtain {sorted(requested - granted)}")
    extra = {}
    if "authorization_details" in subject:
        extra["authorization_details"] = subject["authorization_details"]   # passed on, never widened
    if "actor_token" in form:                                       # delegation: record who is acting
        if form.get("actor_token_type") != AT_TYPE:                 # REQUIRED with actor_token (RFC 8693 §2.1)
            raise OAuthError("invalid_request", "actor_token_type missing or unsupported")
        actor = self.verify_own(form["actor_token"], self.issuer, now)
        if actor.get("client_id") != client_id:                     # the actor is the authenticated client's own token
            raise OAuthError("invalid_request", "actor token was not issued to the authenticated client")
        may_act = subject.get("may_act")
        if may_act is not None and may_act.get("sub") != actor["sub"]:
            raise OAuthError("invalid_grant", "subject token does not allow this actor (may_act)")
        act = {"sub": actor["sub"]}
        if "act" in subject:
            act["act"] = subject["act"]                             # nested: the chain of prior actors
        extra["act"] = act
    elif "act" in subject:
        extra["act"] = subject["act"]
    sub = subject["sub"]
    # client_id names the client that requested THIS token (RFC 9068 §2.2): the exchanging client, not the original.
    token = self.issue(sub, client_id, target, granted, now, **extra)
    return {"access_token": token, "issued_token_type": AT_TYPE, "token_type": "Bearer", "expires_in": self.TTL,
            "scope": " ".join(sorted(granted))}
```

▲ **Attack point.** An exchange endpoint that accepts any valid token and returns any requested audience is a privilege-escalation service. The three checks that matter are: who is asking (client authentication and policy), what was presented (audience of the subject token), and what may be issued (target and scope ceilings).

### 15.4.2 On-behalf-of and delegation patterns

"On-behalf-of" (OBO) names the common case: an API that received a user's token calls a downstream API as that user. With RFC 8693 it is an exchange with the incoming token as subject token, the API authenticating as the client, and optionally its own token as actor token. Vendor OBO flows predate RFC 8693 and differ in parameters (for Entra ID, the JWT bearer grant with `requested_token_use=on_behalf_of`). Inside one trust domain, **transaction tokens** (a working-group draft) carry user and request context through microservices without exchanging at every hop (Chapter 30). Agents acting for users (AF-15, AF-16) use delegation with the agent as actor, so that every downstream decision and audit record names both the user and the agent (AP-11, Chapter 52).

### 15.4.3 Resource indicators and Rich Authorization Requests

The `resource` parameter (RFC 8707) names the API a token is for, in authorization and token requests; the AS sets `aud` accordingly and can issue different tokens for different APIs from one grant. Audience-restricted tokens stop a token for one API being replayed to another (Chapter 12A).

**RAR** (RFC 9396) adds `authorization_details`, a JSON array of objects with a mandatory `type` and type-specific fields; common fields include `locations`, `actions`, `datatypes`, `identifier` and `privileges`. An Enterprise One payment request:

```json
[{
  "type": "payment_initiation",
  "actions": ["initiate"],
  "locations": ["https://api.enterprise-one.test/payments"],
  "instructedAmount": {"currency": "EUR", "amount": "120.00"},
  "creditorName": "Example Utilities Ltd",
  "creditorAccount": {"iban": "DE02100100100006820101"}
}]
```

*(illustrative values)*

The object travels in the authorization request (pushed with PAR, because it is large and must not be altered — Chapter 14), is shown to the user at consent, is returned in the token response, and appears in the access token or introspection response, where the resource server enforces it. The AS can refuse or narrow details, and the token response states what was granted. RAR combines with step-up (RFC 9470, Chapter 7) for the payment step-up flow AF-05: approval of a specific transaction at a specific assurance level.

### 15.4.4 Introspection, JWT introspection responses and revocation

**Introspection** (RFC 7662): an authenticated resource server POSTs `token` (and an optional `token_type_hint`) to the AS's introspection endpoint and receives `{"active": true, ...}` with `scope`, `client_id`, `sub`, `aud`, `iss`, `exp` and similar, or `{"active": false}` and nothing more. The endpoint must require authentication, otherwise it is a token-validity oracle. **JWT introspection responses** (RFC 9701) return the result as a signed JWT, so that the RS can prove later what the AS said, and the AS can also encrypt it for privacy (RFC 9701).

**Revocation** (RFC 7009): a client POSTs a refresh or access token to the revocation endpoint when it no longer needs it — at logout or uninstall. The AS responds 200 even for unknown tokens, so the endpoint reveals nothing. When a refresh token is revoked, an AS that supports access-token revocation SHOULD also invalidate all access tokens issued under the same grant; revoking an access token MAY revoke its refresh token (RFC 7009 §2.1).

The limit, shown in Lab 50: a revoked JWT access token still validates offline. Revocation takes effect at resource servers that introspect, or when the token expires, or when a revocation signal (Shared Signals and CAEP, Chapter 40A) reaches the RS. Figure 15.1 contrasts the paths.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client
    participant AS as Authorization server
    participant R1 as RS that introspects
    participant R2 as RS that validates JWT locally
    C->>AS: POST /revoke (refresh_token)
    AS->>AS: revoke grant and its tokens
    AS-->>C: 200 OK
    C->>R1: request with old access token
    R1->>AS: POST /introspect (token), authenticated
    AS-->>R1: active false
    R1-->>C: 401 invalid_token
    C->>R2: request with old access token
    R2->>R2: signature, aud, exp all valid
    R2-->>C: 200 OK until exp (minutes)
    Note over R2: CAEP session-revoked event (Ch 40A) or short lifetimes close this gap
```
<!-- html-figure: ch15-mmd-1 -->

*Figure 15.1 — Revocation reaches resource servers that introspect immediately; resource servers that validate JWTs locally accept the token until it expires or a revocation signal arrives.*

### 15.4.5 Client registration at scale

**Dynamic Client Registration** (RFC 7591, Proposed Standard) lets a client POST its metadata — `redirect_uris`, `grant_types`, `token_endpoint_auth_method`, `jwks_uri`, `client_name` — to a registration endpoint and receive a `client_id`; the registration may be open, require an initial access token, or require a **software statement** (a signed JWT from a trusted party vouching for the client's metadata). RFC 7592 (Experimental) adds management of registrations. Open registration means anyone can create clients, so consent screens and redirect URIs become the only defence; regulated ecosystems use software statements from a directory (Chapter 20).

**Client ID metadata documents** take another approach: the `client_id` is an HTTPS URL, and the AS fetches the client's metadata from it, so no registration step is needed and the client's domain vouches for its metadata. The Model Context Protocol prefers it to DCR for agents connecting to unknown servers (the draft itself is a working-group Internet-Draft). ▲ **Attack points:** server-side request forgery through the fetched URL, and look-alike domains on the consent screen.

### 15.4.6 Client assertions and attestation-based client authentication

The **assertion framework** (RFC 7521) defines how assertions serve both as client authentication (`client_assertion`) and as authorization grants (`grant_type` set to an assertion profile), with JWT (RFC 7523) and SAML (RFC 7522) profiles; RFC 10070 updated all three and PAR: client-authentication JWTs must carry the issuer identifier as their sole audience, while for assertion *grants* the client chooses an appropriate audience — the issuer identifier or the token endpoint URL (RFC 10070; Chapter 14). **Attestation-based client authentication** lets a client instance — a wallet or mobile app — prove it is a genuine, unmodified instance of a registered client by presenting an attestation signed by its backend together with a proof of possession of the instance key; it is a working-group Internet-Draft, revision -12 (October 2026), awaiting its shepherd write-up. It matters for wallets (Chapter 50) and wherever public clients need more than PKCE.

### 15.4.7 Protected resource metadata

**RFC 9728** lets a resource server publish metadata at `/.well-known/oauth-protected-resource`: its `resource` identifier, the `authorization_servers` it accepts, `scopes_supported`, `bearer_methods_supported` and `jwks_uri`. A 401 response can point clients to it with a `resource_metadata` parameter in `WWW-Authenticate`. A client that knows only an API's URL can thus discover where to obtain a token and request it with the right `resource` value — the discovery chain MCP clients use (AF-17). The client must check that the metadata's `resource` is identical to the resource identifier it used to build the metadata URL, and must not use the metadata otherwise (RFC 9728 §3.3); without that check an attacker's server can redirect token requests.

### 15.4.8 Cross-domain authorization and identity chaining

When a service in domain A must call an API in domain B, two authorization servers are involved and neither trusts the other's access tokens. The identity-chaining pattern — specified in *OAuth Identity and Authorization Chaining Across Domains* (draft-ietf-oauth-identity-chaining, an Internet-Draft in the RFC Editor queue as of November 2026 [I-D.oauth-identity-chaining]) — combines two standards:

1. The client presents its domain-A token to AS A in a **token exchange** with B's authorization server as the target and receives a short-lived **JWT authorization grant** whose audience is AS B.
2. The client presents that grant to AS B with the **JWT bearer grant** (RFC 7523). AS B validates the issuer against its trust configuration, checks that the grant is addressed to it (Lab 50 requires AS B's issuer as the sole audience), maps the foreign subject to a local one, applies its own policy and issues a domain-B access token.

AS B keeps control: it decides which foreign issuers it trusts, which subjects exist, and which scopes a foreign grant can ever yield. Figure 15.2 animates delegation within Enterprise One and chaining to a partner bank.

<!-- html-figure: ch15-exchange -->
<!-- static-only -->
*Figure 15.2 — Delegation by token exchange and cross-domain identity chaining. Interactive in the HTML edition.*

| Step | Delegation inside Enterprise One | Chaining to a partner domain |
|---|---|---|
| 1 | Agent holds the customer's token (aud = agent gateway) and its own SVID-based actor token | Agent holds the customer's token |
| 2 | Exchange at C-17: subject token + actor token, audience = payments API | Exchange at AS A: audience = AS B |
| 3 | C-17 checks policy, `may_act`, scope ceiling | AS A issues a JWT grant (aud = AS B, short-lived) |
| 4 | Token: sub = customer, act = agent, aud = payments API, RAR preserved | AS B validates issuer, sole audience, one-time use |
| 5 | Payments API authorizes on sub, act and RAR | AS B maps subject, caps scope, issues a domain-B token |
<!-- /static-only -->

### 15.4.9 GNAP as an alternative

The **Grant Negotiation and Authorization Protocol** (GNAP, RFC 9635, Proposed Standard, October 2024) redesigns delegation: every request is bound to a client key from the start, the client describes the access it wants in a structured request (similar to RAR), and interaction modes (redirect, user code, push) are negotiated rather than fixed by grant types. It removes many of OAuth's optional pitfalls by construction. Adoption in 2026 remains small compared with OAuth's ecosystem; Enterprise One tracks it but does not deploy it.

## 15.5 End-to-end flows

### 15.5.1 A customer-facing agent pays a bill

AF-16 at Enterprise One: a customer asks the banking assistant to pay a utility bill of 120 EUR.

1. The mobile app (Chapter 14 profile) pushes an authorization request with a `payment_initiation` RAR object to C-03; the customer approves the specific payment with a passkey at AAL2 (AF-05).
2. The token for the agent gateway carries `sub` = customer, `authorization_details` and `may_act` naming the assistant's workload identity.
3. The agent exchanges it at C-17 with its own actor token for a token whose audience is the payments API; `act` names the agent; the RAR object is carried unchanged.
4. The gateway (C-18) and the payments service check audience, sender-constraint, `act` against the agent registry, and that the payment matches the RAR object exactly.
5. Every log record holds customer, agent and authorization detail; the customer can see "paid by the assistant on your instruction".

These five steps are the token-service view of the agent scenario. Chapter 28 owns its complete walkthrough — flagship scenario FS-10, an AI agent acting for a user under delegated permissions — with the policy decision, the MCP gateway, revocation and the failure branches (Section 28.5).

### 15.5.2 Identity chaining to a partner bank: a complete walkthrough

Enterprise One's account-aggregation feature shows a customer the balance of her account at a partner bank, which runs its own authorization server and accounts API (Section 15.8.1, cross-domain; TB-7). Lab 50 implements the two authorization servers. Each step names the component that acts and what it checks.

1. **Local token.** The customer, signed in to the mobile app (Chapter 14, FS-04), opens *Linked accounts*. The aggregation service holds her Enterprise One access token, audience = the aggregation service, scope including `linked-accounts:read`.
2. **Chaining request (domain A).** The aggregation service, a registered client of the token exchange service C-17, sends a token exchange request (RFC 8693) with her token as `subject_token`, the partner bank's authorization server as the target, and the scope it needs.
3. **Domain A's checks.** C-17 verifies the subject token (its own issuer's signature, audience, expiry, not revoked), confirms that this client may chain to this partner (a per-partner trust record), and intersects the requested scope with the subject token's scope and the partner's allowed set. It issues a JWT authorization grant: `iss` = Enterprise One, `sub` = her Enterprise One identifier, `aud` = the partner AS's issuer and nothing else, the reduced scope, a lifetime of minutes and a unique `jti`.
4. **Grant presentation (domain B).** The aggregation service presents the grant to the partner AS with the JWT bearer grant (RFC 7523), authenticating as a client registered there, with `private_key_jwt` or mTLS (Chapter 14).
5. **Domain B's checks.** The partner AS looks up the grant's issuer in its trust configuration and verifies the signature with Enterprise One's published key; requires its own issuer as the *sole* audience (a profile choice Lab 50 implements; RFC 10070's sole-audience rule binds client-authentication assertions, Section 15.4.6); checks expiry; records the `jti` so the grant cannot be used twice; maps the foreign subject to its own customer through the mapping created when she linked the accounts; and intersects the scope with the ceiling it set for Enterprise One.
6. **Domain-B token and call.** The partner AS issues its own short-lived access token for its accounts API. The aggregation service calls that API; the partner's gateway and services authorize as they would for any of their clients — Enterprise One's policy ends at step 3.
7. **Records on both sides.** C-17 logs the chaining grant (subject, client, target, scope, `jti`); the partner logs the grant's redemption and the API call with the mapped subject. With the `jti` in both, a disputed access can be reconstructed across the two organisations; Enterprise One's records reach SIEM/ITDR C-29 through the logging pipeline C-38.

**Failure branch — a replayed or overreaching grant.** An attacker who has compromised a log collector at Enterprise One finds a chaining grant and presents it to the partner AS. If the grant is already redeemed, step 5 refuses it on `jti`; if it is fresh, the attacker still needs the aggregation service's client credentials at the partner, which the grant does not carry. A worse case is a compromise of domain A itself — C-17's signing key — which lets the attacker mint grants for any subject. Domain B's controls now matter: grants for subjects with no recorded mapping are refused ("no local account mapped for this foreign subject", in Lab 50), and the scope ceiling caps what any grant can yield. A partner that mapped subjects by email address instead of by a recorded link would have no such bound — the reason Section 15.7.3 makes the mapping agreement a precondition for chaining.

## 15.6 Failure modes

### 15.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Exchange policy sprawl | Each team adds targets for its service | Effective privilege grows silently | Policy as code with review; periodic reachability analysis |
| Token chains too deep | Each hop exchanges again | Latency, large nested `act` | Exchange at domain edges; transaction tokens inside (Chapter 30) |
| Introspection outage | AS overloaded by per-request calls | APIs fail closed or open | Short cache of results; JWT for low-risk APIs; capacity planning |
| RAR schema drift | Types change without versioning | Consent screens or RS checks break | Versioned `type` values; schema registry |
| DCR abuse | Open registration | Phishing clients with convincing names | Software statements; verified domains; consent warnings |
| Trust configuration drift in chaining | Partner rotates keys or changes issuer | Cross-domain calls fail | Metadata-driven trust (OpenID Federation, Chapter 20); monitoring |

*Table 15.3 — Operational failure modes — Advanced OAuth Capabilities.*

### 15.6.2 Common mistakes

- Forwarding user tokens between services instead of exchanging them.
- Impersonation where delegation was needed, losing the actor from audit trails.
- Exchange endpoints that do not check the subject token's audience.
- Using scopes for amounts and payees.
- Unauthenticated introspection endpoints.
- Believing revocation takes effect immediately at resource servers that validate JWTs locally.
- Accepting foreign JWT grants with array audiences or without replay protection.

## 15.7 Trade-offs

### 15.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Downstream calls | Forward · exchange · transaction tokens | Exchange at trust-boundary crossings; transaction tokens within a domain | AS load; added latency |
| Exchange semantics | Delegation · impersonation | Delegation whenever an agent or a different service acts | Larger tokens; RS must understand `act` |
| Token state | Local JWT · introspection · JWT introspection | Introspection for payments and admin APIs; JWT elsewhere with short lifetimes and CAEP | Introspection latency and AS dependency |
| Fine-grained consent | Scopes · RAR | RAR for transactions and data-sharing with specifics | Schema governance; UI work |
| Client onboarding | Manual · DCR with software statement · client ID metadata | Manual for partners; software statements in regulated ecosystems; metadata documents for open agent ecosystems | Trust in third-party metadata |
| Cross-domain | Federated users · identity chaining · shared AS | Chaining when both domains run their own AS | Trust configuration per partner |

*Table 15.4 — Design decisions — Advanced OAuth Capabilities.*

### 15.7.2 Comparison with alternatives

Proprietary OBO flows work within one vendor's ecosystem; RFC 8693 works across vendors and expresses actors. SAML assertions can serve as authorization grants (RFC 7522) where partners only have SAML. GNAP (Section 15.4.9) offers a cleaner model with little ecosystem. For service meshes, mTLS identities plus transaction tokens can replace per-hop OAuth exchanges (Part V).

### 15.7.3 When not to use it

The capabilities in this chapter solve real problems; each also has places where it is the wrong tool:

- **Token exchange on every internal hop.** Exchanging at each service-to-service call puts the authorization server in every request path and multiplies latency and failure points. Exchange where a trust boundary is crossed or an actor changes; inside one runtime trust domain, carry request context in a Transaction Token over mTLS between SPIFFE identities (Section 15.7.1; Chapter 30).
- **Impersonation where delegation is possible.** An impersonation token hides the actor from the resource server and the audit trail — the confused deputy in protocol form (Chapter 2). Enterprise One allows it only for listed internal platform services; agents always get delegation with `act` (Section 15.8.1).
- **RAR for coarse access.** `authorization_details` earns its schema governance and consent-screen work for transactions and specific data sharing; for "read my accounts", a scope is enough, and an unnecessary RAR type becomes one more contract to version.
- **Introspection for every API.** It gives immediate revocation at the price of a call (or a cache) per validation and a runtime dependency on the authorization server. Use it where revocation must be immediate — payments and administration at Enterprise One — and local JWT validation with short lifetimes and CAEP elsewhere. JWTs are not automatically better than opaque tokens, nor the reverse; Section 12A.7.3 makes the full argument.
- **Open dynamic client registration.** Anyone who can reach the registration endpoint becomes a client. Keep DCR for regulated ecosystems with signed software statements (Chapter 20), and register everything else as reviewed code.
- **Identity chaining without a subject-mapping agreement.** If domain B maps foreign subjects by email or by whatever the grant asserts, chaining becomes a way for domain A to assert any of B's users. Chain only with partners where subject mapping is pre-agreed per user (account linking) and scopes are capped by B (Section 15.5.2).
- **GNAP for new production systems.** Its design is cleaner, but the ecosystem — libraries, gateways, certified products — is small (Section 15.4.9). Adopt it where both ends are under your control and the benefit is specific.

## 15.8 Production reality

### 15.8.1 Architecture at Enterprise One

- **C-17 token exchange service (TB-3, TB-10).** The only place where tokens change audience. Policy per requesting client: allowed subject audiences, targets and scope ceilings; delegation mandatory for agents (AF-15, AF-16) with actor identities from SPIRE (C-22); impersonation allowed only for listed internal platform services.
- **RAR.** `payment_initiation` and `account_access` types, versioned, defined in a schema registry; payments services verify that each executed payment matches the token's RAR object.
- **Introspection.** Payments and administrative APIs introspect (with a five-second result cache, illustrative); other APIs validate JWTs locally and subscribe to CAEP revocation events (C-30, Chapter 40A).
- **Registration.** Partners and internal clients are registered as code; DCR is disabled except for the open-banking directory flow (Chapter 20); MCP servers exposed to external agents accept client ID metadata documents only from allowlisted domains (Chapter 52A).
- **Cross-domain.** Calls to two partner banks use identity chaining with per-partner trust records, subject mappings and scope ceilings (TB-7).

### 15.8.2 Operations and monitoring

Monitor exchanges per client, target and actor; refusals by reason (audience, policy, `may_act`, scope); depth of `act` chains; introspection latency, error rate and cache hit ratio; revocations per client; DCR registrations; and foreign grants accepted per partner. Alert when a client exchanges for a target it has never used before, or when an actor appears in tokens without a matching agent registration.

## 15.9 Security

| Category | Content |
|---|---|
| Assets | Exchange and introspection endpoints; delegation records; RAR consent; cross-domain trust configuration |
| Threat actors | Compromised services or agents; malicious registered clients; partner compromise; insiders editing policy |
| Entry points | Token exchange, introspection, revocation and registration endpoints; metadata URLs; foreign grants |
| Trust boundaries | TB-3 (identity plane to runtime), TB-7 (partners), TB-10 (agents) |
| Attack scenarios | Token laundering through exchange (Elevation of privilege); hidden actors via impersonation (Repudiation); RAR tampering (Tampering); introspection scanning (Information disclosure); SSRF via metadata fetch (Spoofing); cross-tenant actor token acceptance (Elevation of privilege) |
| Preventive controls | Subject-audience check, policy ceilings, delegation with `may_act`, PAR for RAR, authenticated introspection, sole-audience one-time foreign grants, metadata fetch allowlists |
| Detective controls | Exchange telemetry; new-target and new-actor alerts; RAR mismatch alerts at payment services (Chapter 53) |
| Recovery | Revoke grants; disable clients; withdraw partner trust; rotate keys (Chapter 56) |

*Table 15.5 — Security considerations — Advanced OAuth Capabilities.*

## 15.10 Practice

### 15.10.1 Practical implementation: Lab 50

Lab 50 (`labs/lab-50-token-exchange/`) runs two in-process authorization servers. Its 16 tests cover delegation with `act` and preserved RAR, impersonation without `act`, `may_act` enforcement, nested actor chains, scope widening and target policy refusals, laundering of a token addressed to someone else, expiry, introspection that requires authentication and reflects revocation while offline JWT validation does not, and cross-domain chaining: a grant accepted once by the partner AS, refusal of untrusted issuers, grants for another domain and unmapped subjects, and the partner's scope ceiling. Run `make test`.

### 15.10.2 Exercises

1. Extend Lab 50 so the payments API refuses a payment whose amount differs from the token's RAR object, and add a test.
2. Design the RAR `type` for "share 12 months of transactions from account X with provider Y" and the consent text derived from it.
3. Add a five-second introspection cache to Lab 50's resource side. What is the worst-case revocation delay, and is it acceptable for payments?
4. Write the protected resource metadata for Enterprise One's MCP gateway (C-34) and list the checks an MCP client must make on it.
5. Compare the audit record produced by delegation and by impersonation for the bill-payment flow of Section 15.5.1.

### 15.10.3 Investigation

Read Dirk-jan Mollema's write-up of CVE-2025-55241 ("One Token to rule them all", September 2025). Undocumented Entra ID actor tokens, used by Microsoft services for service-to-service impersonation, were accepted by the legacy Azure AD Graph API without validating the originating tenant, so a token from the researcher's tenant could impersonate any user, including Global Administrators, in other tenants; reads left no logs. Reported 14 July 2025, fixed globally on 17 July, CVE issued 4 September. Answer: which check of Listing 15.1 and Section 15.4.8 corresponds to the missing tenant validation; why impersonation without an `act` record made detection hard; and what an architect should demand of any internal service-to-service token format in Enterprise One.

### 15.10.4 Architecture challenge

Enterprise One will let corporate customers' own AI agents (running in the customers' environments) initiate payments through its APIs on behalf of the customers' employees, with per-payment approval above a threshold. Design the trust and delegation model: how the customer's agent and employee identities reach Enterprise One (chaining, federation or registration), how delegation is recorded, how RAR expresses limits, where step-up and approval happen (AF-05, with RAR), how Enterprise One revokes an agent's authority in seconds, and what appears in the audit trail.

### 15.10.5 Review questions

1. What distinguishes delegation from impersonation in RFC 8693, and why does it matter for audit?
2. Which three checks make a token-exchange endpoint safe?
3. Where does `authorization_details` appear in an authorization code flow with PAR?
4. Why must the introspection endpoint be authenticated, and what does it return for an inactive token?
5. Why does revoking a JWT access token not stop a resource server that validates it locally?
6. In identity chaining, which authorization server decides on access in domain B, and on what basis?

## Key takeaways

- Exchange, never forward: each hop gets a token minted for it, with narrowed authority.
- Record actors with delegation; reserve impersonation for a single trust boundary.
- Use RAR for transactions; scopes cannot carry amounts and payees.
- Introspection gives real-time state at the cost of a dependency; JWTs need short lifetimes and revocation signals.
- Cross-domain access is granted by the domain that owns the resource, from foreign assertions it trusts and caps.

## Further reading

- RFC 8693 §1–§4 — the delegation and impersonation semantics, `act` and `may_act`.
- RFC 9396 — Rich Authorization Requests, with worked payment and data-sharing examples.
- draft-ietf-oauth-identity-chaining — the cross-domain pattern of Section 15.4.8.
- Dirk-jan Mollema, "One Token to rule them all" (September 2025) — what happens when actor tokens are not bound to their tenant.

## Official references

- IETF, RFC 8693 *OAuth 2.0 Token Exchange* [RFC8693]; RFC 8707 *Resource Indicators for OAuth 2.0* [RFC8707]; RFC 9396 *OAuth 2.0 Rich Authorization Requests* [RFC9396].
- IETF, RFC 7662 *OAuth 2.0 Token Introspection* [RFC7662]; RFC 9701 *JWT Response for OAuth Token Introspection* [RFC9701]; RFC 7009 *OAuth 2.0 Token Revocation* [RFC7009].
- IETF, RFC 7591 *OAuth 2.0 Dynamic Client Registration Protocol* [RFC7591]; RFC 9728 *OAuth 2.0 Protected Resource Metadata* [RFC9728].
- IETF, RFC 7521 *Assertion Framework for OAuth 2.0* [RFC7521]; RFC 7523 [RFC7523]; RFC 10070 [RFC10070].
- IETF, draft-ietf-oauth-identity-chaining-17 (RFC Editor queue) [I-D.oauth-identity-chaining]; draft-ietf-oauth-attestation-based-client-auth-12 [I-D.oauth-attestation-client-auth]; draft-ietf-oauth-client-id-metadata-document [I-D.oauth-cimd] — work in progress.
- IETF, RFC 9635 *Grant Negotiation and Authorization Protocol (GNAP)* [RFC9635].
- Mollema, D., *One Token to rule them all — obtaining Global Admin in every Entra ID tenant via Actor tokens*, September 2025 [MOLLEMA-ACTOR-2025].
