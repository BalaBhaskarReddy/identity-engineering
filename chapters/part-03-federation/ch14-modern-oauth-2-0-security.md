---
chapter: "14"
title: "Modern OAuth 2.0 Security"
part: "III"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-21
depth: Focused
omitted_template_sections:
  - "Browser-based and native application patterns in depth (RFC 10017, RFC 8252): Chapter 46"
  - "FAPI 2.0 Security Profile as a whole: Chapter 20"
  - "Certificate issuance and mTLS infrastructure: Chapter 31"
  - "Private Key JWT operations at partner scale: Chapter 34 (Lab 18)"
enterprise_one_elements: [C-03, C-07, C-18, TB-1, TB-3, TB-7, AP-05, AF-04, AF-13, C-05, C-08, C-15, C-38, C-29, AZ-01, AZ-02]
labs: ["05", "18 (introduced)"]
code: [labs/lab-05-oauth-code-pkce/src/oauth_lab.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 14.2.1 Where this sits with Figure 14.0 (CD-3); new Section 14.5.3 flagship walkthrough FS-04 (a mobile app calls a backend API) with replayed-token and on-device-malware failure branches; Section 14.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch14-v0.1.1-rules/)"
---

# Chapter 14 — Modern OAuth 2.0 Security

## Chapter overview

RFC 6749 left most security decisions to implementers, and for a decade attackers found the gaps: intercepted codes, loose redirect URIs, tokens in URLs, mix-ups between authorization servers, leaked client secrets, and bearer tokens replayed from wherever they were stolen. The response was a set of specifications that each close one gap — PKCE, PAR, JAR, JARM, issuer identification, DPoP, mutual-TLS-bound tokens and asymmetric client authentication — gathered into the OAuth 2.0 Security Best Current Practice (RFC 9700) and the OAuth 2.1 draft.

This chapter explains each mechanism by the attack it stops, then assembles them into the profile Enterprise One deploys. Lab 05's hardening tests exercise PAR, issuer identification, DPoP and Private Key JWT.

## Learning objectives

After studying this chapter you will be able to:

1. Explain the attack each of PKCE, PAR, JAR, JARM, RFC 9207, DPoP and mTLS-bound tokens defends against.
2. Validate an authorization response completely: `state`, `iss`, and code redemption with PKCE.
3. Implement DPoP proof checks at the token endpoint and at a resource server, including `ath` and replay.
4. Choose between `private_key_jwt` and mutual TLS for client authentication, and apply RFC 10070's audience rule.
5. Summarise RFC 9700's requirements and the status of OAuth 2.1.
6. Assemble a deployment profile for public, confidential and partner clients.

## 14.1 Why

### 14.1.1 Historical background

OAuth 2.0's flexibility produced a decade of attacks. Malicious apps on mobile devices registered the same custom URL scheme as a legitimate app and received its codes, which led to PKCE (RFC 7636, 2015). Formal analysis by Fett, Küsters and Schmitz (2016) found the **mix-up attack**, in which a client talking to several authorization servers is tricked into sending a code from an honest AS to an attacker's AS [Fett2016OAuth]; its defence became Authorization Server Issuer Identification (RFC 9207, March 2022). Open-banking regulation demanded tamper-proof authorization requests and non-repudiable responses, producing JWT-Secured Authorization Requests (JAR, RFC 9101), JWT Secured Authorization Response Mode (JARM, OpenID Final, November 2022) and Pushed Authorization Requests (PAR, RFC 9126, September 2021). Token theft from logs, browsers and third parties drove sender-constraining: mutual-TLS certificate-bound tokens (RFC 8705, February 2020) and DPoP (RFC 9449, September 2023).

The IETF consolidated the lessons in the **OAuth 2.0 Security Best Current Practice** (RFC 9700, BCP 240, January 2025) and is consolidating the core framework in **OAuth 2.1**, an Internet-Draft whose revision -17 (31 October 2026) was still a working-group document. In November 2026, RFC 10070 updated JWT client authentication after audience ambiguities were shown to allow assertions to be reused against other servers (RFC 10070; the research history is summarised in its introduction).

An earlier approach, **Token Binding** (RFC 8471–8473, 2018), bound tokens to TLS connections through a browser-managed key. It required browser support that never became broad, and modern sender-constraining uses DPoP or mTLS instead.

### 14.1.2 Problems being solved

- Codes intercepted on the device or in transit can be redeemed by an attacker.
- Authorization request parameters in the browser can be read and modified.
- Authorization responses can be injected, swapped or sent to the wrong party.
- Shared client secrets leak and can be replayed.
- Bearer tokens work for whoever steals them.

## 14.2 Foundations

### 14.2.1 Where this sits

<!-- html-figure: ch14-where -->
<!-- static-only -->
![Figure 14.0 — Where modern OAuth security sits in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Person; Device platform; Browser or app; Customer IdP (C-03); MFA, passkeys (C-08); Session service; APIs; Risk engine (C-05).
<!-- /static-only -->

*Figure 14.0 — Where modern OAuth security sits in the authentication architecture (CD-3).*

Figure 14.0 highlights the path a customer's mobile app takes from sign-in to an API call — the boundaries this chapter hardens. TB-1, between the app and the customer authorization server C-03, carries the authorization request (pushed with PAR), the code (bound by PKCE, attributed by `iss`) and the token request (signed with a DPoP proof); the app's DPoP key lives in the device platform's keystore (Chapter 9). TB-3, between the app and the APIs, carries the access token, bound to that key through `cnf.jkt`, which the API gateway C-18 checks before the payments service and the policy decision service C-15 make the business decision (Chapters 27, 45). Upstream of C-03 is the passkey sign-in (Chapter 8, FS-02) and the risk engine C-05; downstream, the refresh-token family whose compromise is FS-09 (Chapter 10). For partner systems the same ideas cross TB-7 through the M2M authorization server C-07: client credentials with `private_key_jwt` or mutual TLS, and certificate- or DPoP-bound tokens (AF-13, Chapter 34). FAPI 2.0 (Chapter 20) fixes a selection of this chapter's mechanisms into a conformance-tested profile.

### 14.2.2 Before you read

- **Chapter 12A** — JWS, JWK thumbprints, `cnf`, explicit typing.
- **Chapter 13** — roles, the authorization code flow, client types, refresh tokens.
- **Chapter 4A** — signatures and TLS; **Chapter 10** — why browsers are hostile territory for secrets.

### 14.2.3 Key terms

| Term | Meaning |
|---|---|
| PKCE | Code verifier and S256 challenge binding a code to the client instance (RFC 7636) |
| PAR | Pushed Authorization Request: request parameters sent on the back channel, referenced by `request_uri` (RFC 9126) |
| JAR / request object | Authorization request parameters in a signed (optionally encrypted) JWT (RFC 9101) |
| JARM | Authorization response returned as a signed JWT (`response_mode=jwt`) |
| Mix-up attack | Client confused about which AS produced a response |
| Sender-constrained token | A token usable only with proof of a key held by the legitimate client |
| DPoP proof | A per-request JWT signed by the client's key (`typ: dpop+jwt`, RFC 9449) |
| Certificate-bound token | Token whose `cnf.x5t#S256` names the client's TLS certificate (RFC 8705) |
| `private_key_jwt` | Client authentication by a JWT signed with the client's private key (RFC 7523, RFC 10070) |

*Table 14.1 — Key terms — Modern OAuth 2.0 Security.*

## 14.3 Mental models

### 14.3.1 Every artifact must be bound to its rightful holder

A code is bound to the client instance by PKCE, an authorization response to its issuer by `iss`, a request to its sender by PAR or JAR, a token to its client by `cnf`. An unbound artifact belongs to whoever holds it.

**Rule:** for every value an attacker could steal, name the binding that makes it useless when stolen.

### 14.3.2 Move parameters out of the front channel

What travels through the browser can be read, altered and replayed; what travels on an authenticated back channel cannot.

**Rule:** push requests (PAR), keep responses minimal and single-use, and exchange everything valuable directly.

### 14.3.3 Prove possession, do not present secrets

A shared secret is presented and can be replayed; a private key signs a fresh challenge and never leaves the client.

**Rule:** prefer asymmetric client authentication and sender-constrained tokens wherever the client can hold a key.

### 14.3.4 Validate the response, not just the token

Many attacks succeed before any token exists: the client accepts a response it did not ask for, from an AS it did not use.

**Rule:** check `state` and `iss` before redeeming any code, and redeem only with the PKCE verifier from the same transaction.

## 14.4 Mechanics

### 14.4.1 PKCE

The client generates a high-entropy **code verifier**, sends `code_challenge = BASE64URL(SHA-256(verifier))` with `code_challenge_method=S256` in the authorization request, and sends the verifier in the token request (Chapter 13). An attacker who intercepts the code lacks the verifier; an attacker who sees the authorization request sees only the hash. The `plain` method offers no protection when the request is observed and is refused by Enterprise One's AS. RFC 9700 requires PKCE for public clients and recommends it for confidential clients, where it also defends against authorization code injection (RFC 9700 §2.1.1). The AS MUST enforce it: it must refuse a token request with a verifier when no challenge was sent, otherwise an attacker can strip the challenge from a request (a PKCE downgrade, which RFC 9700 requires authorization servers to mitigate).

### 14.4.2 Redirect URI security and authorization response validation

The AS compares the `redirect_uri` with registered values by **exact string match** (RFC 9700); the only common exception is a variable port for loopback redirects of native apps (RFC 8252). On a mismatch it shows an error and does **not** redirect. Pattern matching, prefix matching and open redirectors on the client's domain have all been used to steal codes and tokens.

The client validates every authorization response before using it:

1. `state` equals the value stored for this browser session (login CSRF).
2. `iss` equals the issuer of the AS this request was sent to (mix-up, RFC 9207). An AS that supports it advertises `authorization_response_iss_parameter_supported` in its metadata.
3. Error responses are handled without retrying blindly with another AS.
4. The code is redeemed once, with the verifier from the same transaction, at the token endpoint of the same AS.

Responses arrive in the query string by default. `response_mode=form_post` returns them in an auto-submitted POST body, keeping them out of URLs and `Referer` headers. **JARM** returns the response as a signed JWT (`response_mode=jwt` or `query.jwt`, `form_post.jwt`, `fragment.jwt`) containing `iss`, `aud`, `exp` and the response parameters, which gives integrity and issuer authentication to the response itself (OpenID Final, November 2022).

### 14.4.3 PAR and JAR

With **PAR** (RFC 9126), the client POSTs the authorization request parameters to the AS's `pushed_authorization_request_endpoint`, authenticating as it would at the token endpoint (public clients send only `client_id`). The AS validates them immediately and returns a `request_uri` (a `urn:ietf:params:oauth:request_uri:` value) and a short `expires_in`. The browser is then sent to the authorization endpoint with only `client_id` and `request_uri`. Effects: parameters cannot be tampered with or read in the browser; requests are authenticated before the user sees anything; and the URL stays short, which matters for RAR (Chapter 15). An AS can require PAR for all clients (metadata `require_pushed_authorization_requests`, RFC 9126 §5) or per client (the client metadata of the same name). Lab 05 makes `request_uri` single-use with a 60-second lifetime (illustrative).

**JAR** (RFC 9101) puts the request parameters in a signed **request object** — a JWT passed by value (`request`) or by reference (`request_uri`) — so the AS can verify the client's signature and, if encrypted, keep parameters confidential. PAR alone provides integrity through client authentication on the back channel; JAR adds non-repudiation of the request, which some regulated profiles require (FAPI 2.0 Message Signing, Chapter 20). Both together are allowed: a signed request object pushed via PAR.

### 14.4.4 DPoP

**Demonstrating Proof of Possession** (DPoP, RFC 9449) binds tokens to a key pair the client generates and keeps, without requiring client certificates. On every request to the token endpoint and to resource servers, the client sends a `DPoP` header containing a fresh JWT:

| Part | Content |
|---|---|
| Header | `typ: dpop+jwt`, an asymmetric `alg`, and `jwk` — the client's **public** key |
| `jti` | Unique identifier; the server rejects replays within its window |
| `htm`, `htu` | HTTP method and target URI of this request (without query and fragment) |
| `iat` | Creation time; accepted only within a short window |
| `ath` | At resource servers: base64url SHA-256 of the access token being presented |
| `nonce` | When the server has supplied one via the `DPoP-Nonce` header, to limit pre-generated proofs |

*Table 14.2 — DPoP.*

At the token endpoint the AS verifies the proof and issues an access token whose `cnf.jkt` is the JWK thumbprint (RFC 7638) of the proof key, with `token_type: DPoP`. Refresh tokens issued to public clients are bound to the same key. At the resource server the client sends `Authorization: DPoP <token>` plus a new proof; the RS verifies the proof, checks `ath` against the token and compares the proof key's thumbprint with `cnf.jkt`. The authorization code itself can be bound by sending `dpop_jkt` — the thumbprint of the DPoP key — in the authorization request (RFC 9449 §10).

▲ **Attack point.** DPoP stops replay of a stolen token from another machine. It does not stop malware that runs inside the client and can ask the client's key to sign proofs; a non-exportable key in a secure enclave limits that to the device (Chapter 9). Listing 14.1 shows Lab 05's proof checks.

*Listing 14.1 — DPoP proof validation (excerpt of `labs/lab-05-oauth-code-pkce/src/oauth_lab.py`; Python 3.13; teaching code)*

```python
def _check_dpop(self, proof: str, htm: str, htu: str, now: float, access_token: str | None = None) -> str:
    try:
        header = jwt.get_unverified_header(proof)
        if header.get("typ") != "dpop+jwt" or header.get("alg") != "ES256" or "jwk" not in header:
            raise OAuthError("invalid_dpop_proof", "typ, alg or jwk wrong", redirect=False)
        if "d" in header["jwk"]:
            raise OAuthError("invalid_dpop_proof", "private key in proof", redirect=False)
        claims = jwt.decode(proof, jwt.PyJWK(header["jwk"]).key, algorithms=["ES256"],
                            options={"require": ["jti", "htm", "htu", "iat"], "verify_aud": False})
    except jwt.PyJWTError as exc:
        raise OAuthError("invalid_dpop_proof", f"proof invalid: {exc}", redirect=False) from exc
    if claims["htm"] != htm or claims["htu"] != htu:
        raise OAuthError("invalid_dpop_proof", "htm or htu does not match this request", redirect=False)
    if abs(now - claims["iat"]) > self.PROOF_WINDOW:
        raise OAuthError("invalid_dpop_proof", "iat outside acceptance window", redirect=False)
    if claims["jti"] in self.seen_jti:
        raise OAuthError("invalid_dpop_proof", "proof replayed", redirect=False)
    self.seen_jti.add(claims["jti"])
    if access_token is not None and claims.get("ath") != b64u(hashlib.sha256(access_token.encode()).digest()):
        raise OAuthError("invalid_dpop_proof", "ath does not match the access token", redirect=False)
    return jwk_thumbprint(header["jwk"])
```

### 14.4.5 Mutual TLS: client authentication and certificate-bound tokens

**RFC 8705** uses the TLS layer. For client authentication, the client presents a certificate during the TLS handshake with the token endpoint: either issued by a CA the AS trusts, with the subject registered for the client (`tls_client_auth`), or a self-signed certificate whose key is registered in the client's JWKS (`self_signed_tls_client_auth`). For **certificate-bound access tokens**, the AS puts the SHA-256 thumbprint of the client certificate in `cnf.x5t#S256`, and the resource server requires the same certificate on the TLS connection over which the token arrives. mTLS suits server-to-server partners with managed PKI (Chapter 31); it is awkward for browsers and mobile apps, and TLS termination at proxies must forward the verified certificate safely to the resource server.

### 14.4.6 Client authentication with Private Key JWT

With `private_key_jwt` the client authenticates by sending `client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer` and a `client_assertion` JWT signed with its private key, whose public key the AS holds from registration or the client's JWKS URL. RFC 10070 (November 2026) updated the rules of RFC 7523: the `aud` claim must be the AS's **issuer identifier as its sole value** — not the token endpoint URL, and not an array — and the assertion SHOULD carry `typ: client-authentication+jwt` (RFC 10070). The AS MUST reject an assertion without its issuer identifier as the sole audience; RFC 10070 does *not* recommend that servers reject untyped assertions, so a profile that does — Enterprise One requires typing of its own registered clients, and Lab 05 tests it — is making a deliberate, closed-ecosystem choice. The other claims are `iss` and `sub` equal to the `client_id`, a short `exp` and a unique `jti` that the AS remembers until expiry.

The advantage over a client secret is structural: the AS stores only a public key; nothing in its database or logs lets an attacker impersonate the client; and rotation is a JWKS update. Lab 18 (Chapter 34) operates it at partner scale; Lab 05 introduces it.

### 14.4.7 The Security BCP and OAuth 2.1

RFC 9700's main requirements, which Enterprise One treats as its baseline:

| Area | Requirement (RFC 9700, paraphrased) |
|---|---|
| Redirect URIs | Exact string matching; no open redirectors |
| Code flow | PKCE for public clients and recommended for all; AS must enforce it once used |
| Implicit grant | Should not be used |
| Password grant | Must not be used |
| Mix-up | Clients using more than one AS must defend (RFC 9207 `iss` or distinct redirect URIs) |
| Tokens | Should be sender-constrained; audience-restricted; never in URLs |
| Refresh tokens (public clients) | Sender-constrained or rotated with reuse detection |
| Client authentication | Asymmetric methods recommended over shared secrets |
| CSRF and clickjacking | `state` or PKCE-based protection; framing protections on authorization pages |

*Table 14.3 — The Security BCP and OAuth 2.1.*

(Paraphrased from RFC 9700 §2, with access tokens in URLs from §4.3.2 and clickjacking from §4.16; consult the RFC for the normative text.)

**OAuth 2.1** consolidates RFC 6749, RFC 6750 and these practices into one framework: PKCE required for the authorization code grant, exact redirect URI matching, implicit and password grants removed, bearer tokens never in query strings, and refresh tokens for public clients sender-constrained or single-use. As of 21 November 2026 it remains an Internet-Draft; deployments cite RFC 9700 for normative force and treat OAuth 2.1 as the direction of travel. The Model Context Protocol, for example, builds its authorization on the OAuth 2.1 draft (Chapter 52A).

## 14.5 End-to-end flows

### 14.5.1 The hardened mobile flow

Figure 14.1 shows Enterprise One's customer mobile app (AF-04): a public client using PAR, PKCE, RFC 9207 and DPoP.

```mermaid
sequenceDiagram
    autonumber
    participant App as Mobile app (public client)
    participant B as System browser
    participant AS as C-03 authorization server
    participant RS as C-18 gateway + payments API
    App->>App: generate DPoP key (non-exportable), PKCE verifier, state
    App->>AS: POST /par (client_id, redirect_uri, scope, resource, code_challenge, state, dpop_jkt)
    AS-->>App: request_uri (one-time, 60 s), expires_in
    App->>B: open /authorize?client_id and request_uri only
    B->>AS: GET /authorize
    AS->>AS: authenticate (passkey), consent
    AS-->>B: 302 claimed https redirect with code, state, iss
    B->>App: app link callback
    App->>App: check state, check iss equals C-03 issuer
    App->>AS: POST /token (code, code_verifier) + DPoP proof (htm POST, htu /token)
    AS->>AS: PKCE, proof signature, jti, iat, jkt equals dpop_jkt
    AS-->>App: access_token (cnf.jkt), token_type DPoP, refresh_token bound to key
    App->>RS: POST /payments with Authorization DPoP and proof (ath)
    RS->>RS: validate token (12A), proof, ath, thumbprint equals cnf.jkt
    RS-->>App: 201 Created
    Note over RS: replayed proof or token without key gives 401
```
<!-- html-figure: ch14-mmd-1 -->

*Figure 14.1 — The hardened authorization code flow for Enterprise One's mobile app (AF-04, C-03 → C-18 across TB-1 and TB-3). Each artifact is bound: request to client (PAR), code to verifier (PKCE) and key (`dpop_jkt`), response to issuer (`iss`), tokens to key (`cnf.jkt`).*

### 14.5.2 Attacks against three profiles

Figure 14.2 runs the classic OAuth attacks against the 2012 baseline, a baseline with PKCE, exact redirects and `state`, and the modern profile of this chapter.

<!-- html-figure: ch14-profiles -->
<!-- static-only -->
*Figure 14.2 — OAuth attacks against three deployment profiles. Interactive in the HTML edition.*

| Attack | RFC 6749 baseline | + PKCE, exact redirect, `state` | Modern profile |
|---|---|---|---|
| Code interception on the device | Attacker wins | Blocked (PKCE) | Blocked |
| Redirect URI manipulation | Attacker wins | Blocked (exact match) | Blocked |
| Login CSRF | Attacker wins | Blocked (`state`) | Blocked |
| Mix-up between authorization servers | Attacker wins | Attacker wins | Blocked (`iss`) |
| Front-channel parameter tampering | Attacker wins | Limited | Blocked (PAR) |
| Stolen access token replayed | Attacker wins | Attacker wins | Blocked (DPoP/mTLS) |
| Stolen refresh token | Attacker wins | Limited (rotation) | Blocked (bound) |
| Leaked client secret | Attacker wins | Attacker wins | Blocked (`private_key_jwt`) |
<!-- /static-only -->

### 14.5.3 Flagship scenario FS-04 — a mobile app calls a backend API: a complete walkthrough

This is the book's reference walkthrough of a mobile app calling a backend API (flagship scenario FS-04); Chapters 45 and 46 extend it with API gateway and mobile-platform detail. It follows Figure 14.1 across every Enterprise One component, from the app's first launch to an audited payment (flows AF-04, AZ-01, AZ-02).

1. **Client keys and secrets.** On first launch the app — a public client with no client secret — asks the platform keystore (Secure Enclave or StrongBox, Chapter 9) for a non-exportable P-256 key for DPoP. For this sign-in it generates a PKCE verifier and a `state`.
2. **Pushed authorization request.** The app POSTs its authorization parameters directly to C-03's PAR endpoint over TLS: `client_id`, the claimed HTTPS `redirect_uri`, `scope`, `resource` (the payments API), `code_challenge` (S256), `state` and `dpop_jkt`, the thumbprint of its DPoP key. C-03 validates them against the client's registration — exact redirect URI, allowed scopes — and returns a one-time `request_uri` valid for 60 seconds (Section 14.4.3, Figure 14.1).
3. **Authorization.** The app opens the system browser at C-03's authorization endpoint with only `client_id` and `request_uri`, so nothing in the front channel can be tampered with. C-03 authenticates the customer with her passkey (Chapter 8, FS-02), the risk engine C-05 scores the context, and C-03 records the authentication.
4. **Code to the right app.** C-03 redirects to the claimed HTTPS link with `code`, `state` and `iss`. The operating system delivers the link only to the app that proved ownership of the domain, not to any app that registered a custom scheme. The app checks `state` and that `iss` equals C-03's issuer (RFC 9207), refusing a response from any other authorization server.
5. **Token request with proof of possession.** The app POSTs the code and PKCE verifier to C-03's token endpoint with a DPoP proof: a JWT signed by its key, with header `typ: dpop+jwt` and the public key, and claims `htm` (POST), `htu` (the token endpoint), `iat` and a unique `jti`.
6. **Token issuance.** C-03 marks the code used, checks the PKCE verifier against the stored challenge, verifies the proof's signature, its `htm`/`htu`, freshness and that `jti` is unseen, and that the proof key's thumbprint equals the `dpop_jkt` from step 2. It issues an access token with `cnf.jkt`, `token_type: DPoP`, a five-minute lifetime and the payments API as audience, plus a rotated, DPoP-bound refresh token (Section 14.8.1).
7. **The API call.** To pay a bill, the app sends `POST /payments` with `Authorization: DPoP <token>` and a new proof whose claims also include `ath`, the hash of the access token.
8. **Gateway enforcement (AZ-01).** The API gateway C-18 validates the access token (Chapter 12A, Figure 12A.1), then the proof: signature with the key in its header, `htm` and `htu` equal to this request, fresh `iat`, `jti` not in its replay cache, `ath` matching the token, and the key's thumbprint equal to `cnf.jkt`. Scope and audience are checked for the route. The payments API refuses any token without `cnf` (Section 14.8.1).
9. **Business decision (AZ-02).** The payments service checks that the token is still active by introspection at C-03, with a five-second result cache, as Enterprise One requires for payments APIs (RFC 7662; Section 15.8.1), and asks the policy decision service C-15 whether this subject may pay from this account to this payee; payment-specific step-up, if the amount requires it, follows RFC 9470 (Chapter 7). C-15 permits; the payment executes.
10. **Records.** C-03 logs the PAR, authentication, code redemption and issuance; C-18 logs token and proof validation with `jti` and thumbprint; the service and C-15 log the decision with policy version — all joined at SIEM/ITDR C-29 through the logging pipeline C-38 by correlation identifier.

**Failure branch 1 — a stolen access token.** A logging library in a third-party SDK inside the app writes request headers to a crash-report service; an attacker with access to those reports replays the token against `POST /payments` from his own machine. At step 8 he has the token but not the key: he cannot produce a proof whose key matches `cnf.jkt`, and an old proof copied from the logs fails the `jti` replay cache, the `iat` freshness check and the `htu`/`ath` match. C-18 returns 401 and logs the failure; a burst of such failures for one subject is a C-29 signal that tokens are leaking, and the leak, not the replay, becomes the incident.

**Failure branch 2 — malware on the device.** A banking trojan running on the customer's unlocked phone does not need to steal the key: it asks the keystore to sign proofs, and every check in steps 5–8 passes, because the requests genuinely come from the bound key. Sender-constraining has confined the attacker to the device; it has not stopped him. What remains is outside OAuth: step-up with a passkey gesture for payments (Chapter 7), payee and amount risk scoring by C-05 and the payments service, notifications, and transaction approval on a second device for high values (Chapters 9, 20).

## 14.6 Failure modes

### 14.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| DPoP proof rejected for `htu` | Proxy rewrites host, scheme or path | All requests through that path fail | Compare against the externally visible URI; normalise per RFC 9449 |
| Clock skew on devices | Phone clocks wrong | Proofs outside `iat` window | Server nonces (`DPoP-Nonce`) instead of tight `iat` windows |
| Replay cache loss | Cache not shared across nodes | Replays accepted, or false rejections | Shared cache keyed by `jti` and `htu`, TTL = window |
| PAR `request_uri` expired | User slow at the authorization endpoint | Error page | Expiry long enough for a redirect (tens of seconds), restart cleanly |
| mTLS behind TLS terminators | Client certificate not forwarded or forwarded unsafely | Binding fails or can be forged by header | Terminate at the RS or use an authenticated forwarding mechanism |
| Client key rotation | Partner rotates without publishing new key first | `invalid_client` | JWKS URL with overlap; alert on unknown `kid` |
| Lost device key | App reinstalled, key gone | Refresh tokens unusable; user signs in again | Expected behaviour; keep sign-in fast with passkeys |

*Table 14.4 — Operational failure modes — Modern OAuth 2.0 Security.*

### 14.6.2 Common mistakes

- Accepting `plain` PKCE, or not enforcing PKCE when the request had a challenge.
- Validating redirect URIs with `startsWith` or regular expressions.
- Ignoring `iss` because "we only use one AS" — until a second one appears.
- Accepting DPoP proofs without `jti` replay checks or `ath` at the RS.
- Treating DPoP as client authentication: a public client's DPoP key proves continuity, not identity.
- Sending client assertions with the token endpoint as `aud` (refused after RFC 10070).
- Long-lived client secrets for partners, shared by e-mail.

## 14.7 Trade-offs

### 14.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Sender-constraining | DPoP · mTLS · none | DPoP for mobile and browser-adjacent clients; mTLS for partners with PKI; none only for low-value, short-lived tokens | DPoP: per-request signing and replay cache; mTLS: PKI, proxy handling |
| Confidential client authentication | `client_secret_basic` · `private_key_jwt` · mTLS | `private_key_jwt` by default; mTLS where already bound by mTLS | Key management at the client |
| Request integrity | Plain front channel · PAR · PAR + JAR | PAR for all Enterprise One clients; add JAR where non-repudiation is required | JAR: client signing keys |
| Response protection | Query · `form_post` · JARM | `form_post` for web; JARM where regulation needs signed responses | JARM: client must verify JWTs |
| Mix-up defence | `iss` (RFC 9207) · per-AS redirect URIs | `iss` everywhere | Client code change |

*Table 14.5 — Design decisions — Modern OAuth 2.0 Security.*

### 14.7.2 Comparison with alternatives

GNAP (RFC 9635) builds key-bound requests into the protocol from the start rather than as extensions (Chapter 15). FAPI 2.0's Security Profile (OpenID Final, February 2025) is not an alternative but a fixed selection of this chapter's mechanisms — PAR, PKCE, sender-constrained tokens, asymmetric client authentication, `iss` — with an attacker model and conformance tests (Chapter 20). Enterprise One's profile is deliberately close to it.

### 14.7.3 When not to use it

The modern profile of this chapter is the right default for Enterprise One's customer and partner clients. Some of its mechanisms are wrong, or do less than expected, elsewhere:

- **DPoP in a browser-only client as the defence against XSS.** A non-extractable WebCrypto key cannot be copied, but script injected into the page can *use* it to sign proofs while the page is open, exactly as Chapter 10 describes for sessions. For applications that matter, keep tokens out of the browser with a BFF (Chapter 10); DPoP in the browser is a mitigation for token *exfiltration*, not for script injection.
- **Mutual TLS sender-constraining through TLS-terminating intermediaries.** If CDNs, load balancers or API management terminate TLS before the resource server, the client certificate must be forwarded and trusted out of band, which reintroduces the trust problem mTLS was meant to remove. Use DPoP where the TLS path is not end to end; use mTLS where it is and partners already run PKI (Section 14.7.1).
- **JAR and JARM everywhere.** Signed requests and responses add client keys, verification code and debugging cost; they buy non-repudiation and protection where the front channel is untrusted. Use them where a regulator or a partner contract requires signed messages; PAR already removes most front-channel tampering for Enterprise One's clients.
- **A full FAPI 2.0 conformance programme for low-risk internal applications.** The profile's value is a certified, attacker-modelled selection for high-value APIs (Chapter 20). For an internal tool with short-lived tokens, PKCE, exact redirects and `iss` give most of the benefit at a fraction of the cost.
- **Sender-constraining as the answer to malware on the client device.** A bound token is useless *off* the device; malware on the device uses the key in place (Section 14.5.3, failure branch 2; Chapter 9). Combine binding with step-up for sensitive actions and with detection.
- **Static client secrets for anything new.** A shared secret leaks from configuration, logs and repositories and authenticates whoever holds it; `private_key_jwt` or mTLS costs little more (Figure 14.2, last row).

## 14.8 Production reality

### 14.8.1 Architecture at Enterprise One

- **Customer mobile app (AF-04, C-03).** Public client: PAR, PKCE S256, claimed HTTPS redirect, `iss` check, DPoP with a non-exportable key; access tokens five minutes; refresh tokens DPoP-bound and rotated.
- **Web banking (C-03).** Backend-for-frontend as a confidential client with `private_key_jwt`, PAR, `form_post`; tokens never reach the browser (RFC 10017, Chapter 46).
- **Partners (AF-13, C-07, TB-7).** Client credentials with mTLS (`tls_client_auth`) or `private_key_jwt`, certificate- or DPoP-bound tokens per AP-05.
- **Gateway (C-18, TB-3).** Enforces sender-constraining for every token with `cnf`; payments APIs refuse unbound tokens altogether.
- **Authorization server policy.** Exact redirect URIs, PKCE enforced, implicit and password grants disabled, `iss` in responses, PAR required for all customer clients.

### 14.8.2 Operations and monitoring

Track PKCE failures, redirect URI mismatches (often probing), `iss` check failures reported by clients, DPoP failures by reason (`htu`, `iat`, replay, key mismatch), refresh reuse events, client-assertion failures and unknown `kid` values, and the share of tokens that are sender-constrained per API. Replay caches and nonce services are production dependencies with their own capacity planning.

## 14.9 Security

| Category | Content |
|---|---|
| Assets | Codes, tokens, client keys and secrets, authorization request integrity |
| Threat actors | Malicious apps on the device; web attackers; network attackers; honest-but-compromised AS in multi-AS clients; insiders with log access; partner compromise |
| Entry points | Authorization, PAR and token endpoints; redirect handlers; resource servers; client storage |
| Trust boundaries | TB-1, TB-3, TB-7 |
| Attack scenarios | Code interception and injection (Spoofing); redirect manipulation (Spoofing); mix-up (Spoofing); parameter tampering (Tampering); token replay (Spoofing); client impersonation (Spoofing); PKCE downgrade (Tampering) |
| Preventive controls | PKCE S256, exact redirects, `state`, `iss`, PAR/JAR, JARM or `form_post`, DPoP/mTLS, `private_key_jwt` with RFC 10070 audience, short lifetimes |
| Detective controls | Failure telemetry by mechanism; refresh reuse; anomalous client behaviour (Chapter 53) |
| Recovery | Revoke tokens and refresh families; rotate client keys; disable clients (Chapter 56) |

*Table 14.6 — Security considerations — Modern OAuth 2.0 Security.*

## 14.10 Practice

### 14.10.1 Practical implementation: Lab 05 (hardening)

`labs/lab-05-oauth-code-pkce/tests/test_hardening.py` adds 14 tests to Lab 05: PAR required per client, one-time and expiring `request_uri`; a response from another AS rejected by the client's `iss` check; DPoP-bound tokens that work with a fresh proof and fail without it, with another key, with the wrong method, URI, time or `ath`, or with a replayed proof; DPoP-bound refresh tokens; and Private Key JWT with a valid assertion, refusal of the token endpoint or an array as `aud`, refusal of untyped assertions (Enterprise One's profile, stricter than RFC 10070 requires), replay and foreign keys. With the 13 core tests, the lab runs 27 tests. Run `make test`.

### 14.10.2 Exercises

1. Add `DPoP-Nonce` support to Lab 05: the RS returns a nonce in a `401 use_dpop_nonce` response and requires it in the next proof.
2. Implement the PKCE downgrade check: refuse a token request carrying a `code_verifier` for a code issued without a challenge.
3. Add `form_post` response mode to the AS and explain which leaks it prevents compared with the query string.
4. Write the client registration for a partner using `tls_client_auth`: which certificate fields identify the client, and what happens at certificate renewal?
5. A colleague argues that DPoP is unnecessary because access tokens last only five minutes. Write the counter-argument with an attack timeline.

### 14.10.3 Investigation

In July 2022 Frans Rosén (Detectify) published "Account hijacking using 'dirty dancing' in sign-in OAuth-flows". Read the write-up and explain: how changing `response_type` or `response_mode` pushed the flow onto a "non-happy path" where the code or token stayed in the URL; how third-party scripts, `postMessage` listeners or `Referer` leaks then exfiltrated it; which controls from this chapter (exact redirects, PKCE, `form_post`, `iss`, sender-constraining) would have made the leaked value worthless; and why the AS refusing unexpected response types is part of the defence.

### 14.10.4 Architecture challenge

Enterprise One acquires a fintech whose 2018-era OAuth deployment uses the implicit grant for its single-page app, client secrets in its mobile app, wildcard redirect URIs and 24-hour bearer tokens, with two million active users. Design the migration to Enterprise One's profile without a forced logout of all users: the order of changes, what can be enforced server-side immediately, what needs app releases, how to measure adoption, and when to switch off the legacy paths.

### 14.10.5 Review questions

1. What does PKCE prove, and why must the AS enforce it once a challenge was sent?
2. How does the mix-up attack work, and how does `iss` stop it?
3. What does PAR protect that PKCE does not?
4. List the claims of a DPoP proof and what each binds.
5. Why did RFC 10070 require the issuer identifier as the sole audience of client assertions?
6. What is the status of OAuth 2.1, and what should a deployment cite instead today?

## Key takeaways

- Each modern mechanism binds one artifact: PKCE the code, `iss` the response, PAR the request, DPoP or mTLS the token, `private_key_jwt` the client.
- Validate responses before redeeming codes: `state`, `iss`, then PKCE.
- Prefer keys over secrets for client authentication and for token use.
- RFC 9700 is the normative baseline; OAuth 2.1 consolidates it but is still a draft.
- Profiles such as FAPI 2.0 are this chapter's mechanisms, fixed and tested together.

## Further reading

- RFC 9700 §2 and §4 — the attack catalogue with its countermeasures; §4.4 explains mix-up in full.
- RFC 9449 §4–§9 — DPoP proof syntax, checking and nonces, the source of Listing 14.1.
- Fett, Küsters and Schmitz, *A Comprehensive Formal Security Analysis of OAuth 2.0* (CCS 2016) — the analysis that found mix-up.

## Official references

- IETF, RFC 7636 *PKCE* [RFC7636]; RFC 9126 *Pushed Authorization Requests* [RFC9126]; RFC 9101 *JWT-Secured Authorization Request (JAR)* [RFC9101]; RFC 9207 *Authorization Server Issuer Identification* [RFC9207].
- OpenID Foundation, *JWT Secured Authorization Response Mode for OAuth 2.0 (JARM)*, OpenID Final [OIDF-JARM].
- IETF, RFC 9449 *DPoP* [RFC9449]; RFC 8705 *Mutual-TLS Client Authentication and Certificate-Bound Access Tokens* [RFC8705].
- IETF, RFC 7523 *JWT Profile for OAuth 2.0 Client Authentication and Authorization Grants* [RFC7523]; RFC 10070 *Updates to OAuth 2.0 JWT Client Authentication and Assertion-Based Authorization Grants* [RFC10070].
- IETF, RFC 9700 *Best Current Practice for OAuth 2.0 Security*, BCP 240 [RFC9700]; draft-ietf-oauth-v2-1-17 (work in progress) [I-D.oauth-v2-1].
- IETF, RFC 8471 *The Token Binding Protocol Version 1.0* (historical context) [RFC8471].
- Fett, D., Küsters, R., Schmitz, G., *A Comprehensive Formal Security Analysis of OAuth 2.0*, ACM CCS 2016 [Fett2016OAuth].
- Rosén, F., *Account hijacking using "dirty dancing" in sign-in OAuth-flows*, Detectify Labs, July 2022 [DETECTIFY-DIRTY-DANCING-2022].
