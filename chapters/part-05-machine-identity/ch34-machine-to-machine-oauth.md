---
chapter: "34"
title: "Machine-to-Machine OAuth"
part: "V"
status: COMPLETE
version: 0.2.3
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Client authentication and sender-constraining mechanics first presented: Chapter 14"
  - "Token exchange and delegation: Chapter 15"
  - "API gateway enforcement for partner traffic: Chapter 45"
enterprise_one_elements: [C-07, C-11, C-15, C-17, C-18, C-22, C-25, C-26, C-29, C-38, AP-02, AP-04, AP-05, TB-3, TB-7, TB-9, AF-10, AF-12, AF-13, AF-14, AZ-01, AZ-02, LF-07, LF-08, R-03]
labs: ["17", "18"]
code: [labs/lab-17-client-credentials/src/m2m_as.py, labs/lab-18-private-key-jwt/src/pkjwt.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 applies the independent review of 2026-11-23 (ch34-independent-review.md: partner-CA and authorization-flow identifiers made consistent with Enterprise One and Chapter 31; previously unverified RFC details confirmed) and retrofits the editorial rules of 2026-11-23: Section 34.2.1 Where this sits with Figure 34.0 (CD-6); Section 34.5.3, a complete partner walkthrough from onboarding to offboarding with stolen-token and compromised-host failure branches; Section 34.7.3 When not to use it, the owned OAuth-is-not-universal-for-machines correction; Foundations subsections renumbered; 0.1.0 archived in archive/ch34-v0.1.0-prereview/"
---

# Chapter 34 — Machine-to-Machine OAuth

## Chapter overview

When no user is involved — a partner's settlement system calling Enterprise One's accounts API, a nightly batch job, an internal service calling an API in another trust domain — OAuth's client credentials grant lets a confidential client obtain an access token in its own name. The grant is simple; the engineering is in what surrounds it: how the client authenticates (a shared secret, a signed JWT, a TLS certificate, or a federated workload token), how its keys and secrets are registered and rotated, which resources and scopes it may obtain tokens for, whether those tokens are bearer or sender-constrained, and how the authorization server, gateway and APIs enforce all of it.

Lab 17 runs a client credentials authorization server over real HTTPS with three authentication methods, secret rotation with overlap, resource indicators and certificate-bound tokens; Lab 18 extends Lab 05's Private Key JWT with JWKS rotation and bounded refresh.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the client credentials grant and its limits (no user, no refresh token).
2. Compare client authentication methods — `client_secret_basic`, `private_key_jwt`, `tls_client_auth`, `self_signed_tls_client_auth`, and federated workload assertions.
3. Register M2M clients with keys, allowed resources and scopes; rotate secrets and keys without outages.
4. Issue and enforce sender-constrained (certificate-bound) access tokens.
5. Decide when token exchange is required instead of client credentials.
6. Apply M2M security patterns from FAPI 2.0 and the OWASP NHI Top 10.

## 34.1 Why

### 34.1.1 Historical background

Before OAuth, APIs authenticated machines with API keys or HTTP Basic credentials sent on every request. OAuth 2.0 (RFC 6749, 2012) added the client credentials grant (§4.4): the client authenticates to the authorization server and receives a short-lived access token, so the long-term credential is shown only to the AS. Client authentication started with shared secrets (`client_secret_basic`, `client_secret_post`). RFC 7523 (2015) defined JWT client assertions (Private Key JWT), updated in 2026 by RFC 10070, which makes the AS's issuer identifier the assertion's sole audience after research showed audience ambiguity attacks. RFC 8705 (2020) defined mutual-TLS client authentication and certificate-bound access tokens; RFC 8707 (2020) defined resource indicators; RFC 9068 (2021) a JWT profile for access tokens; RFC 9449 (2023) DPoP. FAPI 2.0 (OpenID Final, 2025) requires confidential clients to authenticate with `private_key_jwt` or mTLS and requires sender-constrained tokens (Chapter 20). Meanwhile, the most damaging M2M incidents involved OAuth tokens held by integrations: in August 2025, tokens of the Salesloft Drift integration were stolen and used to export data from many Salesforce instances (Section 34.10.3).

### 34.1.2 Problems being solved

- **Authenticate machines** without sending long-term secrets to every API.
- **Least privilege** per client: which APIs (resources) and which operations (scopes).
- **Credential strength:** move from shared secrets to keys that never leave the client.
- **Replay resistance:** tokens that are useless if stolen.
- **Rotation** of secrets and keys without coordinated downtime.
- **Governance** of hundreds of partner and internal clients (TB-7, LF-07, LF-08).

## 34.2 Foundations

### 34.2.1 Where this sits

<!-- html-figure: ch34-where -->
<!-- static-only -->
![Figure 34.0 — Where machine-to-machine OAuth sits in the machine identity architecture (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: Partner system; M2M auth server (C-07); HSM / KMS (C-26); Private PKI (C-25); SPIRE server (C-22); payments-api.
<!-- /static-only -->

*Figure 34.0 — Where machine-to-machine OAuth sits in the machine identity architecture (CD-6).*


Figure 34.0 highlights the M2M authorization server C-07 and the machines that use it. Partner systems across the partner boundary TB-7 authenticate to C-07 with a certificate (`tls_client_auth`) or a signed JWT (`private_key_jwt`) and receive short-lived, audience-restricted, sender-constrained access tokens (AF-13; partner onboarding LF-08 and client registration LF-07); internal workloads that must call an API in another administrative domain authenticate with the SVIDs that SPIRE C-22 issues, so that no client secret is registered (Chapter 32). C-07's signing keys stay in its Keycloak key provider, the recorded exception to signing in custody, with compensating controls (Table 4A.6); the certificates it accepts chain to registered partner CAs or to the private PKI C-25 (Chapter 31). The token then crosses to the authorization diagram CD-5: the API gateway C-18 validates signature, issuer, audience, scope and the certificate binding (AZ-01; Chapter 45), and the service asks the policy decision service C-15 whether this client may touch this object (AZ-02; Chapter 27). Each registration is a non-human identity in the inventory of the IGA platform C-11 with an owner and an expiry (Chapter 29), and issuance and gateway decisions go to C-38 and C-29. Two neighbours are deliberately *not* OAuth: service-to-service calls inside the trust domain use SVID mTLS and transaction tokens (AF-12; Chapter 30), and workloads reach AWS through cloud federation (AF-10, AF-14; Chapter 33). When a machine acts for a person, the token comes from token exchange at C-17 rather than from client credentials (Chapter 15).

### 34.2.2 Before you read

- **Chapter 13** — OAuth roles, grants, tokens, scopes.
- **Chapter 14** — client authentication methods and sender-constrained tokens (DPoP, mTLS); Lab 05.
- **Chapter 15** — token exchange, actors, audience restriction.
- **Chapter 31** — X.509 and mutual TLS; Labs 19 and 20.

### 34.2.3 Key terms

| Term | Meaning |
|---|---|
| Client credentials grant | `grant_type=client_credentials`: a confidential client obtains a token for itself (RFC 6749 §4.4). |
| Confidential client | A client able to hold credentials securely (servers, workloads), as opposed to a public client. |
| Client authentication method | How the client proves its identity to the token endpoint (`token_endpoint_auth_method`). |
| Private Key JWT | `private_key_jwt`: the client signs a JWT assertion with its private key; the AS verifies with the registered key (RFC 7523, RFC 10070). |
| `tls_client_auth` / `self_signed_tls_client_auth` | mTLS client authentication with a CA-issued certificate matched by subject or SAN, or with a registered self-signed certificate (RFC 8705 §2). |
| Certificate-bound access token | Token carrying `cnf.x5t#S256` of the client certificate; usable only over mTLS with that certificate (RFC 8705 §3). |
| Resource indicator | `resource` parameter naming the target API; the AS sets the token audience (RFC 8707). |
| Workload OAuth | A workload authenticating to the AS with a platform-issued token (JWT-SVID, Kubernetes token) as its client assertion. |

*Table 34.1 — Machine-to-machine OAuth terms.*

## 34.3 Mental models

### 34.3.1 The client is the principal

In the client credentials grant, the access token's subject is the client itself. Every authorization decision is about the client's identity, and every audit record names the client — not a user it may serve. When a machine acts *for* a user or another principal, client credentials is the wrong grant; token exchange (Chapter 15) carries the subject and names the client as actor.

**Rule:** use client credentials only when the client acts on its own authority; when it acts for someone else, exchange a token that names that someone.

### 34.3.2 Keys over secrets, bound tokens over bearer tokens

A client secret is a password: the AS must store a verifier for it, the client must store it, and anyone who copies it is the client. A private key (Private Key JWT, mTLS) stays with the client; the AS stores only the public key. Binding the issued token to the same key (`cnf`) means a stolen token is useless elsewhere.

**Rule:** for partner and high-value clients, authenticate with keys and issue sender-constrained tokens (AP-05).

### 34.3.3 Rotation is a two-credential state

Every credential rotation passes through a period where the old and the new are both valid: publish the new key alongside the old, switch the client, retire the old. Systems that allow only one active credential force outages, and outages end rotation programmes.

**Rule:** support at least two active credentials per client, each with an explicit expiry, and automate the overlap.

### 34.3.4 Tokens are for one audience

An M2M client may call several APIs; a token valid for all of them can be replayed from any one of them to the others. Resource indicators let the AS issue one token per API, with that API as audience.

**Rule:** require `resource` (or an equivalent audience parameter) in M2M token requests, allowlist resources per client, and make every API check `aud`.

## 34.4 Mechanics

### 34.4.1 The client credentials grant

```http
POST /token HTTP/1.1
Host: m2m.enterprise-one.test
Content-Type: application/x-www-form-urlencoded
Authorization: Basic YmF0Y2gtcmVwb3J0czppbGx1c3RyYXRpdmUtc2VjcmV0LXYy

grant_type=client_credentials&scope=accounts%3Aread&resource=https%3A%2F%2Fapi.enterprise-one.test%2Faccounts
```

*Illustrative values — not a real credential (the Basic header encodes an illustrative client ID and secret).*

| Parameter | Meaning |
|---|---|
| `grant_type` | `client_credentials` |
| `scope` | Requested scopes, at most those registered for the client |
| `resource` | Target API (RFC 8707); becomes the token's `aud` |
| `Authorization: Basic` | `client_secret_basic` client authentication; alternatives below |

*Table 34.2 — The client credentials grant.*

The response carries `access_token`, `token_type`, `expires_in` and `scope`; RFC 6749 §4.4.3 says "A refresh token SHOULD NOT be included" — the client can simply authenticate again. Errors follow RFC 6749 §5.2 (`invalid_client` with HTTP 401 when authentication fails, `invalid_scope`, `unauthorized_client`, `unsupported_grant_type`) and RFC 8707 (`invalid_target`: "The requested resource is invalid, missing, unknown, or malformed"). Listing 34.1 is Lab 17's grant handler.

*Listing 34.1 — Client credentials with resource allowlist, scopes and certificate binding (excerpt of `labs/lab-17-client-credentials/src/m2m_as.py`; Python 3.13; teaching code)*

```python
def client_credentials(self, form: dict, auth: dict) -> dict:
    now = self.clock()
    client = self.authenticate_client(auth, now)
    if form.get("grant_type") != "client_credentials":
        raise OAuthError("unsupported_grant_type", form.get("grant_type", ""), redirect=False)
    if client.public:                                  # no credential, no client credentials grant
        raise OAuthError("unauthorized_client", "public clients cannot use client_credentials", redirect=False)
    if "client_credentials" not in client.grant_types:
        raise OAuthError("unauthorized_client", "client_credentials not allowed for this client", redirect=False)
    resource = form.get("resource")
    if resource not in self.resources.get(client.client_id, set()):
        raise OAuthError("invalid_target", f"resource {resource} not allowed for this client", redirect=False)
    scope = set(form.get("scope", "").split()) or client.scopes
    if not scope <= client.scopes:
        raise OAuthError("invalid_scope", "scope not allowed", redirect=False)
    claims = {"iss": self.issuer, "sub": client.client_id, "client_id": client.client_id, "aud": resource,
              "scope": " ".join(sorted(scope)), "iat": int(now), "exp": int(now) + self.AT_TTL, "jti": secrets.token_hex(8)}
    if auth.get("client_cert"):                       # certificate-bound whenever the client used mTLS
        claims["cnf"] = {"x5t#S256": x5t_s256(x509.load_der_x509_certificate(auth["client_cert"]))}
    token = jwt.encode(claims, self.key, algorithm="ES256", headers={"kid": self.kid, "typ": "at+jwt"})
    return {"access_token": token, "token_type": "Bearer", "expires_in": self.AT_TTL, "scope": claims["scope"]}
```

Lab 17 issues JWT access tokens (RFC 9068), the form most client credentials deployments use. Enterprise One's partner APIs use opaque tokens instead (Table 45.5), so the walkthrough in Section 34.5.3 shows introspection at the gateway; the grant checks above are the same for both formats.

### 34.4.2 Client authentication methods

| Method | Client holds | AS stores | Replay of the credential | Notes |
|---|---|---|---|---|
| `client_secret_basic` / `_post` | Shared secret | Secret verifier (hash) | Unlimited until rotated | Still the most common; acceptable only for low-risk internal clients |
| `client_secret_jwt` | Shared secret (HMAC key) | The secret itself | Per assertion (jti) | AS must hold the secret in recoverable form; avoid |
| `private_key_jwt` | Private key | Public key or `jwks_uri` | Per assertion; short lifetime; jti | RFC 7523 + RFC 10070: `iss` = `sub` = client ID, `aud` = issuer identifier only; Enterprise One requires `typ` `client-authentication+jwt` |
| `tls_client_auth` | Private key + CA-issued certificate | Expected subject DN or SAN (`tls_client_auth_subject_dn`, `_san_dns`, `_san_uri`, `_san_ip`, `_san_email`) | None (TLS handshake) | Also enables certificate-bound tokens |
| `self_signed_tls_client_auth` | Private key + self-signed certificate | The certificate (in JWKS `x5c`) | None | No CA needed; key rotation by JWKS |
| Workload assertion | Platform-issued token (JWT-SVID, Kubernetes token) | Trust in the platform issuer | Per token lifetime | No stored secret (Chapter 33's federation pattern) |

*Table 34.3 — Client authentication methods for M2M OAuth.*

Lab 05 (Chapter 14) implements Private Key JWT verification; Lab 18 adds what production needs: keys fetched from the client's `jwks_uri` and cached, refresh on an unknown `kid` at most once per minute (so that forged `kid` values cannot make the AS hammer a partner's endpoint), rollover with overlap, a lifetime limit of 300 seconds computed from `iat`, and a replay cache whose entries expire. Lab 17 serves `tls_client_auth` over a real TLS 1.3 connection: the TLS layer validates the certificate chain against Enterprise One's issuing CA; the AS then checks that the certificate's SAN URI equals the one registered for the client — at Enterprise One, the client's SPIFFE ID, so that internal workloads authenticate with their SVIDs.

### 34.4.3 Workload OAuth

For internal workloads, Enterprise One's preferred method avoids registered secrets and keys entirely: the workload authenticates to the M2M AS with a JWT-SVID whose audience is the AS's issuer identifier, as a client assertion, or with mTLS using its X.509-SVID. The AS trusts the SPIFFE trust domain's bundle and maps SPIFFE IDs to client registrations. This is the same model as cloud workload federation (Chapter 33) and Microsoft Entra's federated credentials, applied to the enterprise's own AS.

### 34.4.4 Certificate-bound tokens

When the client authenticated with mTLS, the AS includes `cnf` with `x5t#S256` — the base64url SHA-256 thumbprint of the client's DER certificate — and the resource server compares it with the certificate presented on its own mTLS connection (RFC 8705 §3). Lab 17's API rejects a stolen bound token presented with another valid certificate or with none, and a "strict" API rejects unbound tokens entirely. DPoP (RFC 9449, Chapter 14) gives the same property without TLS client certificates and is preferable where mTLS terminates before the API.

### 34.4.5 Client registration and lifecycle

Each M2M client at Enterprise One is registered (LF-07, LF-08) with: client ID; owning team and, for partners, contract reference; `token_endpoint_auth_method`; keys (`jwks_uri` or `jwks`) or the expected certificate SAN; allowed `resource` values; allowed scopes; token lifetime; whether tokens must be bound; and an expiry date for the registration itself. Dynamic Client Registration (RFC 7591) and its management protocol (RFC 7592) can automate this for partners with signed software statements; Enterprise One uses it only through the partner onboarding portal, never open registration. Registrations feed the NHI inventory (Chapter 29).

### 34.4.6 Credential rotation

| Credential | Rotation mechanism | Overlap |
|---|---|---|
| Client secret | AS supports two secret versions with `not_after`; client switches; old expires | Lab 17: old version valid until its `not_after` |
| Private Key JWT key | Client publishes new key in `jwks_uri`, starts signing with it, removes old key | Lab 18: refresh on unknown `kid`; old key valid until cache TTL after removal |
| mTLS certificate | Renew before expiry from the CA (Chapter 31); `tls_client_auth` matches names, so no re-registration | Old and new certificates both valid until the old expires |
| AS signing key | Publish new key in AS JWKS before use; RSs refresh | RSs must cache JWKS no longer than the overlap |

*Table 34.4 — Rotation of M2M credentials.*

### 34.4.7 Token exchange and service authorization

If a partner system needs to act for one of its users at Enterprise One, client credentials loses the user; the right pattern is token exchange (RFC 8693) or a user-delegated grant (Chapter 15, Chapter 48). Internal services calling across trust domains on their own authority use client credentials with workload authentication; inside a trust domain they use mTLS identities and transaction tokens (Chapter 30). APIs authorize M2M tokens on `client_id` and scope at the gateway (AZ-01, C-18) and on the client's relationship to the resource in the service (for example, a partner may read only the accounts covered by its contract — AZ-02, decided by C-15).

## 34.5 End-to-end flows

### 34.5.1 A partner settlement system calling the accounts API (AF-13)

Figure 34.1 shows the flow with `tls_client_auth` and a bound token.

```mermaid
sequenceDiagram
    autonumber
    participant P as Partner client
    participant AS as M2M AS C-07
    participant GW as API gateway C-18
    participant API as Accounts API
    P->>AS: TLS 1.3 handshake with partner certificate (CA trusted for TB-7)
    P->>AS: POST /token grant_type=client_credentials, scope accounts:read, resource accounts API
    Note over AS: Certificate SAN equals registered tls_client_auth_san_uri - resource and scope allowlisted
    AS-->>P: opaque access_token (grant stored with aud accounts API, cnf x5t#35;S256), expires_in 300, no refresh token
    P->>GW: GET /accounts over mTLS with the same certificate, Authorization Bearer token
    GW->>AS: Introspect token (RFC 7662)
    AS-->>GW: active, aud, exp, scope, cnf x5t#35;S256
    Note over GW: Active, aud, exp, scope - thumbprint of presented certificate equals cnf
    GW->>API: Forward with verified client_id (mesh mTLS inside)
    Note over API: Object-level check - partner may read only its customers' accounts
    API-->>P: 200 accounts
    Note over P,GW: Error path - stolen token without the certificate gives 401 invalid_token
```
<!-- html-figure: ch34-mmd-1 -->

*Figure 34.1 — Partner M2M access (AF-13, TB-7): mTLS client authentication at the AS, an opaque certificate-bound token, and introspection with binding enforcement at the gateway.*

### 34.5.2 Comparing authentication methods

Figure 34.2 is interactive in the HTML edition: choose a client authentication method and see how it fares against six M2M threats.

<!-- html-figure: ch34-client-auth -->
<!-- static-only -->
*Figure 34.2 — Client authentication methods against six machine-to-machine threats. Interactive in the HTML edition.*

| Threat | Client secret | Private Key JWT, bearer token | mTLS with bound token | Workload assertion + bound token |
|---|---|---|---|---|
| Credential committed to a repository | Usable until rotated | Key file usable if committed | Key file usable if committed | No stored credential |
| Access token stolen from logs | Replayable for its lifetime | Replayable for its lifetime | Useless without the key | Useless without the key |
| AS credential store breached | Verifiers exposed (offline guessing of weak secrets) | Only public keys | Only names or certificates | Only issuer trust |
| Rotation | Coordinated change | Publish and switch keys | Renew certificate | Automatic |
| Assertion or credential replay | Secret replayable | Single-use assertions, 5 min | TLS handshake | Short-lived platform token |
| Third-party integration breached | Every token it can mint | Every token it can mint | Every token it can mint, only from its hosts | Every token for its workloads |
<!-- /static-only -->

### 34.5.3 A partner's settlement system from onboarding to offboarding: a complete walkthrough

The walkthrough follows AF-13 for partner `northwind-pay`, whose settlement system reads the balances of the Enterprise One accounts it settles for. It crosses the onboarding portal, the M2M authorization server C-07, the API gateway C-18, the accounts service with the PDP C-15, the IGA inventory C-11 and the logging pipeline C-38.

1. **Onboarding (LF-08 → C-07, C-11).** The partner contract is signed; the onboarding portal registers client `northwind-settlement` with: owner (Enterprise One's partner-integration team and the partner's named contact), contract reference, `token_endpoint_auth_method` `tls_client_auth` with `tls_client_auth_san_uri` set to the URI the partner's certificate will carry, the single allowed resource `https://api.enterprise-one.example/accounts`, scope `accounts:read`, a 5-minute token lifetime, binding required, allowed source networks and an expiry date for the registration. The partner's issuing CA is added to the partner trust store (TB-7) — never to the internal services trust store. The registration becomes an NHI record in C-11 (Chapter 29).
2. **Token request (partner → C-07).** The settlement system opens TLS 1.3 to the token endpoint and presents its certificate; it posts `grant_type=client_credentials`, `scope=accounts:read`, `resource=https://api.enterprise-one.example/accounts`.
3. **Client authentication and policy (C-07).** The TLS layer validates the chain against the partner trust store; the AS finds the client whose registered SAN URI equals the certificate's, checks that the grant is allowed for the client, that the resource is on its allowlist (`invalid_target` otherwise; RFC 8707) and that the scope is within its registration, and that the request comes from a registered network.
4. **Issuance (C-07).** Partner APIs use opaque tokens (Table 45.5, ADR-005): the AS issues a random reference and stores its grant — `sub` and `client_id` `northwind-settlement`, the accounts API as audience, `scope` `accounts:read`, a 5-minute expiry and `cnf.x5t#S256`, the thumbprint of the certificate just presented (RFC 8705). The partner learns nothing from the token, and C-07 can revoke it at once when the contract changes. No refresh token is issued (RFC 6749 §4.4.3: "A refresh token SHOULD NOT be included"). The issuance record names client, resource, scope and certificate thumbprint.
5. **API call and admission (partner → C-18, AZ-01).** The settlement system calls `GET /accounts/a-200/balance` over mTLS *with the same certificate* and the token as `Authorization: Bearer`. The gateway introspects the token at C-07 (RFC 7662; the result cached for at most 30 seconds, Table 47.3), checks `active`, audience, expiry and scope, and compares the thumbprint of the certificate on this connection with the `cnf` member of the introspection response (RFC 8705 §3.2) — then rate-limits per `client_id` and forwards the verified client identity over the mesh.
6. **Object-level authorization (accounts service, C-15, AZ-02).** The service asks the PDP whether client `northwind-settlement` may read account `a-200`; the PDP checks the relationship recorded for the contract — the partner settles for this account's merchant — and permits. A request for an account outside the contract is denied here even though the token is valid.
7. **Records (C-38 → C-29, C-11).** The AS issuance log, the gateway decision and the PDP decision share the token's reference identifier and the client ID. C-11 records last use and scopes exercised; C-29 alerts on use from unregistered networks, on bound-token failures and on volumes far above the partner's baseline.
8. **Rotation.** Before the certificate expires, the partner renews it from its CA with the same SAN URI; `tls_client_auth` matches names, so no re-registration is needed and old and new certificates work side by side until the old expires (Table 34.4).
9. **Offboarding (LF-08).** When the contract ends, the portal disables the registration, removes the partner CA from the trust store if no other client uses it, and marks the NHI record retired; C-07 revokes the client's active tokens, so they fail at the next introspection rather than living out their five minutes.

**Failure branch — stolen token, then a compromised partner host.** (a) A token is copied from a partner log file and replayed from elsewhere: the gateway rejects it with `invalid_token` because the presenting connection has no certificate, or a different one, whose thumbprint does not match `cnf`. A bearer token would have been usable for its lifetime. (b) The attacker instead compromises the settlement host itself and with it the private key: now every token the client can mint is available to the attacker — exactly the Salesloft Drift lesson (Section 34.10.3). What limits the damage is what the registration allows: one resource, one read scope, five-minute tokens, object-level checks for the partner's own accounts only, registered networks. Detection is behavioural — bulk reads, new networks, odd hours. Recovery: disable the client at C-07 (new tokens stop at once), let outstanding tokens expire within minutes or block the client ID at the gateway immediately, ask the partner to revoke the certificate and re-enrol, and use the shared `jti`s to scope what was read (Chapter 56).

## 34.6 Failure modes

### 34.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| JWKS endpoint unavailable | Partner outage | New assertions with unknown `kid` fail | Cache with TTL; partners rotate with overlap |
| Secret rotation outage | One active secret only | Partner integration down | Two versions with `not_after` (Lab 17) |
| Certificate expiry | Partner forgot to renew | `invalid_client` | Expiry monitoring; ACME/EST automation; notifications 30 days ahead |
| Token cache stampede | All clients refresh at once | AS overload | Jittered refresh; tokens cached until ~80% of lifetime |
| Clock skew | Client clock wrong | Assertions "not yet valid" or expired | Small leeway; NTP requirement in partner onboarding |
| mTLS terminated at a load balancer | Infrastructure change | Bound tokens fail at RS | End-to-end mTLS to the gateway, or DPoP |

*Table 34.5 — Operational failure modes of M2M OAuth.*

### 34.6.2 Common mistakes

- Using client credentials for a service acting on a user's behalf (the user disappears from the audit trail).
- Issuing refresh tokens to M2M clients.
- Tokens without audience restriction, accepted by every API.
- Accepting the token endpoint URL as Private Key JWT audience (RFC 10070 requires the issuer identifier).
- Refetching the JWKS on every unknown `kid`.
- Long-lived tokens "to reduce AS load".
- Granting third-party integrations broad scopes because the vendor's documentation asks for them.

## 34.7 Trade-offs

### 34.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Client authentication | Secret · Private Key JWT · mTLS · workload assertion | Workload assertion or mTLS (SVID) internally; Private Key JWT or mTLS for partners; secrets only for legacy low-risk clients with expiry | Partner capability; PKI |
| Sender constraint | Bearer · mTLS-bound · DPoP | mTLS-bound where mTLS reaches the gateway; DPoP otherwise; bearer only for internal low-risk | Client support |
| Token lifetime | 5 · 15 · 60 minutes | 5 minutes for partners and payment APIs | AS load |
| Token format | JWT (RFC 9068) · opaque + introspection | Opaque for partner APIs (Table 45.5: no claims leak, immediate revocation per contract); JWT for internal high-volume reads validated at the gateway | Introspection load vs revocation latency |
| Registration | Manual · portal with RFC 7591 · open DCR | Portal with software statements | Portal build |
| Third-party scopes | Vendor-requested · least privilege negotiated | Least privilege with documented exceptions | Integration effort |

*Table 34.6 — M2M OAuth decisions.*

### 34.7.2 Comparison with alternatives

API keys are simpler than OAuth for both sides and offer no separation between the long-term credential and the request credential. Mutual TLS alone, without OAuth, authenticates clients but provides no scopes, audiences or central policy. SPIFFE identities with mesh authorization (Chapters 32, 36) replace OAuth for east-west calls inside a trust domain; OAuth remains the interoperable choice across organisations and wherever an AS-issued, scoped token is needed. GNAP (RFC 9635) offers key-bound access natively but has little deployment.

### 34.7.3 When not to use it

OAuth is not universal for machines. Client credentials is the right tool when a machine crosses into another administrative domain, or when an API needs centrally issued scopes and audiences; in several common situations it is the wrong one.

- **East-west calls inside one trust domain.** Every service already holds an X.509-SVID; adding a client registration and an authorization-server round trip per call adds a credential, a dependency and latency without adding identity. Use SVID mTLS with peer authorization, and transaction tokens for user context (Chapters 30 and 32).
- **Workloads calling their cloud provider.** AWS, Azure and Google Cloud evaluate their own role sessions; an OAuth token from your AS means nothing to S3. Use the provider's workload federation (Chapter 33).
- **Messages that pass through intermediaries or queues.** An access token authorizes a connection to an API, not a message that is stored and processed later by someone else. Sign the message (HTTP message signatures, RFC 9421, or a signed payload) and authorize the consumer with its own identity.
- **Machines acting for a person.** Client credentials erases the person from the token and the audit trail. Use token exchange naming the subject and the actor, or a user-delegated grant (Chapters 15 and 28).
- **Devices joining a network.** Network admission needs EAP-TLS with a device certificate (Chapter 31A); there is no authorization server in that path.
- **Client secrets for anything new.** `client_secret_basic` survives for legacy, low-risk clients with an expiry date; new partners use `private_key_jwt` or mTLS, and new internal clients use workload identity. `client_secret_jwt` should not be used at all: the AS must keep the secret in recoverable form.
- **Bearer tokens for partners and payment APIs.** Where a token crosses an organisation boundary, a stolen bearer token is a usable credential; require sender-constrained tokens (mTLS-bound or DPoP; AP-05).

## 34.8 Production reality

### 34.8.1 Architecture at Enterprise One

- **AS:** a dedicated M2M realm (C-07), separate from the customer and workforce IdPs (AP-02); its signing keys stay in the Keycloak key provider under the compensating controls of Table 4A.6.
- **Partners (TB-7):** `tls_client_auth` with certificates from the partner's own issuing CA, registered in a partner trust store that is separate from the internal services trust store (Chapter 31) and matched by the registered SAN, or `private_key_jwt` with `jwks_uri`; tokens bound (mTLS or DPoP); 5-minute lifetimes; resources allowlisted per contract.
- **Internal:** workloads authenticate with SVIDs (mTLS) or JWT-SVID assertions; no client secrets for new internal clients.
- **Gateway (C-18):** validates signature, issuer, audience, scope and binding; rate limits per `client_id`; object-level checks in services.
- **Governance:** registrations in the NHI inventory with owner and expiry; quarterly scope reviews for partners.

### 34.8.2 Operations, monitoring and performance

Clients cache tokens until shortly before expiry, so AS load is roughly one token request per client per audience per lifetime. Monitor issuance by client and resource, `invalid_client` spikes (credential stuffing or broken rotation), assertions with unknown `kid`, bound-token failures at gateways (stolen tokens or proxy changes), and scope usage versus grants (unused scopes are candidates for removal). Alert on tokens used from networks outside a partner's registered ranges.

## 34.9 Security

| Category | Content |
|---|---|
| Assets | Client secrets and keys; AS signing keys; registrations (scopes, resources); issued tokens |
| Threat actors | Attackers with stolen client credentials; compromised partner or SaaS integrations; insiders with AS admin rights |
| Entry points | Token endpoint; JWKS endpoints; registration portal; partner networks; logs containing tokens |
| Trust boundaries | TB-7 (partners), TB-3 (identity to runtime), TB-9 (AS keys) |
| Attack scenarios | Leaked secret mints tokens (Spoofing); token replay from logs (Spoofing); audience-confused assertion (Spoofing); unknown-kid amplification (Denial of service); over-scoped third-party integration exfiltrates data (Information disclosure); rogue registration (Elevation) |
| Preventive controls | Keys over secrets; bound tokens; resource indicators and `aud` checks; RFC 10070 audience rules; bounded JWKS refresh; least-privilege scopes |
| Detective controls | Anomalous client usage; failed binding checks; unknown kid rates; scope drift (Chapter 53) |
| Recovery | Revoke client registration and tokens; rotate keys; contact partner; review data accessed (Chapter 56) |

*Table 34.7 — M2M OAuth threat model.*

## 34.10 Practice

### 34.10.1 Practical implementation: Labs 17 and 18

Lab 18 (`labs/lab-18-private-key-jwt/`) extends Lab 05's Private Key JWT with `jwks_uri` caching, bounded refresh, rollover, lifetime limits and an expiring replay cache (7 tests). Lab 17 (`labs/lab-17-client-credentials/`) builds the M2M AS on Lab 18 and serves it over real HTTPS with optional client certificates: secret basic with two versions, Private Key JWT, `tls_client_auth`, resource allowlists, scopes, certificate-bound tokens, and two resource servers (binding checked; binding required) — 11 tests. The authorization server is a Python teaching implementation rather than a Keycloak realm. Run `make test` in each.

### 34.10.2 Exercises

1. Add `self_signed_tls_client_auth` to Lab 17: register a client's self-signed certificate in its JWKS `x5c` and accept only that certificate.
2. Accept a JWT-SVID from Lab 21 as a client assertion for internal workloads, with the AS issuer as audience.
3. Add DPoP binding to Lab 17 for clients whose mTLS terminates before the API, reusing Lab 05's DPoP code.
4. Implement RFC 7662 introspection for Lab 17's tokens and measure the latency cost against local JWT validation.
5. Write the partner onboarding checklist: certificate or JWKS, resources, scopes, lifetimes, contacts, expiry, monitoring.

### 34.10.3 Investigation

Google Threat Intelligence Group reported that from as early as 8 August 2025 through at least 18 August 2025 the actor UNC6395 used compromised OAuth access and refresh tokens of the Salesloft Drift third-party application to access customer Salesforce instances and systematically export large volumes of data (accounts, opportunities, users, cases); the actor then searched the data for further credentials such as AWS access keys, passwords and Snowflake-related tokens, and deleted query jobs to reduce evidence. Salesloft and Salesforce revoked all active Drift access and refresh tokens on 20 August 2025; GTIG later reported that Drift Email integration tokens were also compromised and advised treating all Drift-connected tokens as compromised, revoking and rotating credentials, reviewing logs and restricting connected-app scopes and IP ranges. Analyse: which NHI on Enterprise One's side (Chapter 29) a SaaS integration's OAuth grant represents; why refresh tokens held by a third party extended the exposure; which controls in this chapter — narrow scopes, audience restriction, sender-constrained tokens, IP restrictions, short lifetimes, an inventory of third-party grants — would have limited the export; why attackers mine exfiltrated data for more NHI secrets; and what Enterprise One's detection rules for its own SaaS tenants should look for (unusual user agents, bulk queries, access from Tor exit nodes).

### 34.10.4 Architecture challenge

Enterprise One will offer an open-banking-style API to 300 fintech partners, each with its own security maturity. Design the M2M layer: onboarding with software statements, client authentication options and their minimum requirements, sender-constraining, token lifetimes and audiences, per-partner rate limits and anomaly detection, how a partner's customer consent (Chapter 28) combines with the partner's M2M identity, and the incident playbook when one partner's credentials are stolen.

### 34.10.5 Review questions

1. Why should a client credentials response not include a refresh token?
2. Compare `client_secret_basic`, `private_key_jwt` and `tls_client_auth` in what the AS stores and what a thief gains.
3. What does RFC 10070 change about Private Key JWT audiences?
4. How does a resource server verify a certificate-bound access token?
5. Why must a JWKS cache bound its refreshes on unknown `kid`?
6. When must an M2M client use token exchange instead of client credentials?

## Key takeaways

- Client credentials is for machines acting on their own authority; token exchange when they act for others.
- Prefer keys (Private Key JWT, mTLS, workload assertions) to secrets, and bind tokens to keys.
- Restrict every token to one resource and the minimum scopes; enforce `aud` everywhere.
- Rotation needs overlapping credentials and automation.
- Third-party integrations' OAuth grants are NHIs: inventory them, scope them, and be ready to revoke them.

## Further reading

- RFC 8705 — mutual-TLS client authentication methods and certificate-bound tokens.
- RFC 10070 — the audience requirements for JWT client authentication and the attacks behind them.
- OpenID FAPI 2.0 Security Profile — client authentication and sender-constraining requirements.
- Google Threat Intelligence Group, *Widespread Data Theft Targets Salesforce Instances via Salesloft Drift* (August 2025).

## Official references

- IETF RFC 6749, *The OAuth 2.0 Authorization Framework*, §4.4 and §5.2, Proposed Standard, October 2012 [RFC6749].
- IETF RFC 7523, *JWT Profile for OAuth 2.0 Client Authentication and Authorization Grants*, Proposed Standard, May 2015 [RFC7523].
- IETF RFC 10070, *Updates to OAuth 2.0 JWT Client Authentication and Assertion-Based Authorization Grants*, Proposed Standard, November 2026 [RFC10070].
- IETF RFC 8705, *OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens*, Proposed Standard, February 2020 [RFC8705].
- IETF RFC 8707, *Resource Indicators for OAuth 2.0*, Proposed Standard, February 2020 [RFC8707].
- IETF RFC 9068, *JSON Web Token (JWT) Profile for OAuth 2.0 Access Tokens*, Proposed Standard, October 2021 [RFC9068].
- IETF RFC 9449, *OAuth 2.0 Demonstrating Proof of Possession (DPoP)*, Proposed Standard, September 2023 [RFC9449].
- IETF RFC 7591, *OAuth 2.0 Dynamic Client Registration Protocol*, Proposed Standard, July 2015 [RFC7591].
- IETF RFC 8693, *OAuth 2.0 Token Exchange*, Proposed Standard, January 2020 [RFC8693].
- Google Threat Intelligence Group, *Widespread Data Theft Targets Salesforce Instances via Salesloft Drift*, August 2025 [INC-2025-SALESLOFT-DRIFT].
