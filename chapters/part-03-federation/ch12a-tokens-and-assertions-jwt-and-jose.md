---
chapter: "12A"
title: "Tokens and Assertions: JWT and the JOSE Family"
part: "III"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-21
depth: Focused
omitted_template_sections:
  - "JWS JSON serialization with multiple signatures, unencoded payloads (RFC 7797): summarised only"
  - "SD-JWT and verifiable credentials: Chapter 50"
  - "Post-quantum JOSE algorithms (ML-DSA, RFC 9964): Chapter 60A"
  - "Production deployment and scalability of token validation at the gateway: Chapter 45"
enterprise_one_elements: [C-01, C-03, C-07, C-18, C-26, TB-3, TB-9, C-15, C-21, C-30, C-38, AF-04, AZ-02, AZ-06]
labs: ["38"]
code: [labs/lab-38-jwt-jose/src/jose_lab.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 12A.2.1 Where this sits with Figure 12A.0 (CD-3); new Section 12A.5.3 walkthrough of one access token from issuance through use to the revocation gap, with a decode-without-verify failure branch; Section 12A.7.3 When not to use it with the JWT-versus-opaque correction; Foundations subsections renumbered; 0.1.1 archived in archive/ch12a-v0.1.1-rules/)"
---

# Chapter 12A — Tokens and Assertions: JWT and the JOSE Family

## Chapter overview

Almost every modern identity protocol moves trust as a token: an OAuth access token presented to an API, an OpenID Connect ID token presented to a relying party, a DPoP proof, a client assertion, a logout token, a security event. Most of these are **JSON Web Tokens (JWTs)** protected by the **JSON Object Signing and Encryption (JOSE)** family of specifications. SAML (Chapter 12) did the same with XML and paid for XML's complexity in a long line of signature bugs; JOSE is simpler, but it has its own recurring failure: letting the token decide how it should be verified.

This chapter explains JWS, JWE, JWK and JWA, the registered JWT claims, explicit typing, proof-of-possession key confirmation and the compact binary cousins (CBOR, COSE, CWT). Its centre is a validation algorithm that every chapter after it relies on. Lab 38 builds a hardened validator and breaks a deliberately vulnerable one with the classic attacks.

## Learning objectives

After studying this chapter you will be able to:

1. Decode a JWS and a JWE compact serialization and name every part.
2. Explain what `alg`, `kid`, `typ`, `crit`, `jku`, `jwk` and `x5c` mean and which of them a verifier may act on.
3. Apply the JWT validation algorithm of Section 12A.4.6 in order, and say what each step defends against.
4. Distinguish ID tokens, access tokens and other JWTs by explicit typing, and explain cross-JWT confusion.
5. Choose between JWT and opaque tokens, signed and encrypted tokens, and between algorithms, for a given deployment.
6. Recognise the JWT attack catalogue — `none`, algorithm confusion, key injection, `kid` injection, zero signatures — and the design rule that defeats each.

## 12A.1 Why

### 12A.1.1 Historical background

Before JOSE, web protocols signed messages ad hoc: OAuth 1.0 (RFC 5849) signed HTTP requests with a bespoke base string, and SAML used XML Signature. The IETF JOSE working group produced five specifications published together in May 2015 — JSON Web Signature (JWS, RFC 7515), JSON Web Encryption (JWE, RFC 7516), JSON Web Key (JWK, RFC 7517), JSON Web Algorithms (JWA, RFC 7518) and JSON Web Token (JWT, RFC 7519), all Proposed Standards. OpenID Connect, finalised in 2014, had already adopted the drafts for its ID token.

The first serious attack wave came almost at once. In 2015 several JWT libraries were shown to accept `"alg": "none"` tokens and to verify RS256 tokens with HMAC when an attacker changed the header to HS256, using the public key as the HMAC secret (Auth0 security advisory, March 2015; Section 12A.9.1). The lesson was codified in JSON Web Token Best Current Practices (RFC 8725, BCP 225, February 2020). In 2022 Java's ECDSA implementation (Java 15 to 18) was found to accept a signature whose two values were both zero, letting anyone forge ES256 JWTs (CVE-2022-21449). An update to the BCP, draft-ietf-oauth-rfc8725bis, which will obsolete RFC 8725, was in the RFC Editor queue on 21 November 2026 with no RFC number yet. It adds guidance on encryption–signature confusion, JWE decompression and PBES2 iteration limits, stricter explicit typing and server-side request forgery through header URLs.

### 12A.1.2 Problems being solved

- **Portable, verifiable claims**: a resource server can verify who issued a token and what it says without calling the issuer.
- **Compactness in URLs and headers**: base64url text that survives query strings, form posts and `Authorization` headers.
- **Algorithm and key agility**: keys published as JWK Sets with identifiers, algorithms named per message, so keys rotate and algorithms migrate without protocol changes.
- **Confidentiality where needed**: JWE encrypts claims to a recipient, including inside a signed token.
- **Proof of possession**: the `cnf` claim binds a token to a key, so that a stolen token alone is not enough (Chapter 14).

## 12A.2 Foundations

### 12A.2.1 Where this sits

<!-- html-figure: ch12a-where -->
<!-- static-only -->
![Figure 12A.0 — Where JWTs and the JOSE family sit in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Browser or app; Workforce IdP (C-01); Customer IdP (C-03); Relying parties; APIs; Session service.
<!-- /static-only -->

*Figure 12A.0 — Where JWTs and the JOSE family sit in the authentication architecture (CD-3).*

Figure 12A.0 highlights where tokens are made and where they are read. JWTs are minted by the issuers — the customer IdP and authorization server C-03, the M2M authorization server C-07 and the workforce IdP C-01 — as ID tokens for relying parties (Chapter 16), access tokens for APIs (Chapters 13, 14) and client assertions for authenticating clients (Chapter 14). They cross TB-3 inside the client's requests and are validated by the API gateway C-18, by services behind it (which re-check audience) and by relying parties. Their signing keys live with the issuers (vendor-held for C-01; Keycloak's key provider for C-03 and C-07, the recorded custody exception) and their public halves are published as JWKS documents (Chapter 4A). Neighbouring formats meet JOSE at precise points: SAML assertions (Chapter 12) are the XML predecessor; SD-JWT verifiable credentials (Chapter 50) extend JWS with selective disclosure; COSE and CWT carry the same ideas in CBOR for WebAuthn attestation and mdoc (Section 12A.4.7); Transaction Tokens and JWT-SVIDs (Chapters 30, 32) reuse the format inside TB-4. Opaque tokens and introspection (Chapter 15) are the alternative this chapter weighs JWTs against.

### 12A.2.2 Before you read

- **Chapter 4A** — hashes, MACs, signatures, AEAD and key agreement; this chapter applies them.
- **Chapter 10** — bearer versus bound state; a JWT is usually a bearer artifact.
- **Chapter 12** — the SAML assertion, the XML predecessor of the ID token, and the "signed is not read" lesson.

### 12A.2.3 Key terms

| Term | Meaning |
|---|---|
| JOSE | The family: JWS, JWE, JWK, JWA (and JWT, which uses them) |
| JWS / JWE | A signed (or MACed) object / an encrypted object |
| Compact serialization | `header.payload.signature` (JWS, three parts) or five dot-separated parts (JWE) |
| Protected header | JSON header covered by the signature or authenticated by the encryption |
| JWK / JWK Set | A key as JSON / a JSON object `{"keys": [...]}` published at a `jwks_uri` |
| Claim | A name–value pair in a JWT payload; registered claims are `iss`, `sub`, `aud`, `exp`, `nbf`, `iat`, `jti` |
| Explicit typing | Declaring the kind of JWT in the `typ` header, for example `at+jwt` |
| Bearer token | Usable by whoever holds it; contrast with a sender-constrained token |
| Opaque token | A reference with no meaning to the client or resource server; resolved by introspection |
| COSE / CWT | CBOR Object Signing and Encryption / CBOR Web Token, the binary counterparts |

*Table 12A.1 — Key terms — Tokens and Assertions: JWT and the JOSE Family.*

## 12A.3 Mental models

### 12A.3.1 A JWT is a letter with a seal, not a sealed envelope

A signed JWT is readable by anyone who holds it: base64url is an encoding, not encryption. The signature proves who wrote it and that it was not changed.

**Rule:** never put in a signed JWT anything the holder, the browser or the logs must not read; encrypt it or leave it out.

### 12A.3.2 The header is the attacker's input

The header travels with the token and is chosen by whoever produced the token — including an attacker. It may *suggest* which key to use; it must never *decide* the algorithm, supply the key, or point to where keys are fetched.

**Rule:** the verifier binds each trusted key to one algorithm in configuration; the header's `alg` must match that binding, and keys never come from the token.

### 12A.3.3 Every JWT kind needs its own lock

ID tokens, access tokens, logout tokens, DPoP proofs and client assertions are all JWTs, often signed by the same issuer with the same key. Without explicit types and distinct validation rules, one kind is accepted as another.

**Rule:** each consumer accepts exactly one `typ`, one issuer, one audience and the claim set of that kind.

### 12A.3.4 Self-contained means hard to take back

A signed JWT is valid until it expires, wherever it is presented; nothing in the token can be revoked.

**Rule:** keep JWT lifetimes short, bind high-value tokens to keys, and use introspection or revocation signals where immediate withdrawal matters.

## 12A.4 Mechanics

### 12A.4.1 JSON Web Signature

A JWS in compact serialization has three base64url-encoded parts separated by dots: the protected header, the payload and the signature. The **JWS Signing Input** is `BASE64URL(header) || "." || BASE64URL(payload)` as ASCII bytes; the signature or MAC is computed over that input, so the header is protected as well as the payload. A JSON serialization also exists, allowing several signatures over one payload; identity protocols almost always use the compact form.

The header parameters a verifier meets are:

| Parameter | Meaning | Verifier's attitude |
|---|---|---|
| `alg` | Signature or MAC algorithm | Must equal the algorithm bound to the selected key |
| `kid` | Key identifier | Hint to select a key from the verifier's own key set |
| `typ` | Media type of the whole object (`at+jwt`, `JWT`) | Must equal the type this consumer expects |
| `cty` | Content type of the payload (`JWT` for nested tokens) | Used when decrypting nested tokens |
| `crit` | Extensions that must be understood | Reject if any listed extension is not supported |
| `jku`, `x5u` | URL of a JWK Set or certificate chain | Do not fetch; keys come from configuration or metadata |
| `jwk`, `x5c` | A key or certificate chain inside the header | Do not trust as a verification key (except where a protocol, such as DPoP, defines it as the key being proven) |
| `x5t#S256` | Certificate thumbprint | Hint only |

*Table 12A.2 — JSON Web Signature.*

▲ **Attack point.** Every row with "do not" exists because a library once did. The token's author controls the header.

### 12A.4.2 JSON Web Algorithms

JWA (RFC 7518) registers algorithm names. For signatures: `HS256` (HMAC with SHA-256, a shared secret), `RS256` (RSASSA-PKCS1-v1_5 with SHA-256), `PS256` (RSASSA-PSS), `ES256` (ECDSA on P-256 with SHA-256) and `none` (an unsecured JWS, which verifiers of security tokens refuse). EdDSA was added for JOSE by RFC 8037 (January 2017); Fully-Specified Algorithms for JOSE and COSE (RFC 9864, October 2025) deprecates the polymorphic `EdDSA` name in favour of `Ed25519` and `Ed448`. ML-DSA for JOSE and COSE (RFC 9964, May 2026) adds post-quantum signatures, covered in Chapter 60A.

Two details matter in practice. An ES256 signature is the raw concatenation of the two 32-byte values r and s, not the DER encoding that most crypto APIs produce, so libraries convert between them — and a verifier must check that both values are in range (CVE-2022-21449). And an HMAC algorithm verifies with the same secret that signs, so any party able to verify an HS256 token can also mint one: HMAC suits a single party issuing tokens to itself, not an issuer with many relying parties.

### 12A.4.3 JSON Web Encryption

A JWE compact serialization has five parts: protected header, encrypted key, initialization vector, ciphertext and authentication tag. The header names two algorithms. `alg` is the **key management** algorithm that delivers the content-encryption key (CEK) to the recipient: key transport (`RSA-OAEP-256`), key agreement (`ECDH-ES`, directly or with key wrapping as `ECDH-ES+A256KW`), key wrapping with a shared key (`A256KW`), direct use of a shared key (`dir`), or password-based (`PBES2-*`). `enc` is the **content encryption** algorithm, always authenticated: `A256GCM` or the CBC-plus-HMAC composites such as `A128CBC-HS256`. The protected header is the additional authenticated data, so changing it breaks decryption.

A **nested JWT** is signed and then encrypted: the JWE plaintext is a JWS, and the JWE header carries `"cty": "JWT"`. Sign-then-encrypt lets the recipient prove to others who issued the claims; encryption alone proves nothing about the sender unless the key management mode authenticates it. RSA1_5 key transport is discouraged by RFC 8725 §3.2 ("Avoid all RSA-PKCS1 v1.5 encryption algorithms", preferring RSAES-OAEP) because of padding-oracle attacks. The bis draft adds limits on PBES2 iteration counts and on decompressed size for `"zip": "DEF"`.

### 12A.4.4 JSON Web Keys, key sets and thumbprints

A JWK represents a key as JSON. Every key has `kty` (`EC`, `RSA`, `OKP`, `oct`) and type-specific members: `crv`, `x`, `y` for elliptic curves; `n`, `e` for RSA. Optional members include `kid`, `use` (`sig` or `enc`), `key_ops`, `alg` and `x5c`. Issuers publish public keys as a **JWK Set** at a URL announced in their metadata (`jwks_uri`, Chapters 13 and 16). A verifier caches the set, selects by `kid`, and refreshes on an unknown `kid` — with a rate limit, so that tokens with random `kid` values cannot make it fetch the set on every request.

A **JWK thumbprint** (RFC 7638) is a hash of a key's required members only, serialized as JSON with members in lexicographic order and no whitespace, then base64url-encoded SHA-256. It gives a stable identifier for a key regardless of optional members; DPoP uses it as `jkt` (Chapter 14). Lab 38 cross-checks its own thumbprint code against an independent library.

### 12A.4.5 JWT claims and explicit typing

RFC 7519 registers seven claims: `iss` (issuer), `sub` (subject, unique within the issuer), `aud` (audience: a string or an array), `exp` (expiration), `nbf` (not before), `iat` (issued at) and `jti` (a unique identifier). Times are NumericDate: seconds since the Unix epoch. A subject is only unique within its issuer: identity is the pair (`iss`, `sub`) — a rule Chapter 16 returns to.

**Explicit typing** (RFC 8725 §3.11) puts the kind of JWT in the `typ` header, using a media type with the `application/` prefix omitted. Registered types include `at+jwt` for JWT access tokens (RFC 9068), `secevent+jwt` for security event tokens (RFC 8417), `logout+jwt` for OpenID Connect back-channel logout tokens, `dpop+jwt` for DPoP proofs (RFC 9449) and `client-authentication+jwt` for client assertions, recommended by RFC 10070. ID tokens predate the practice and usually carry `typ: JWT` or none; their consumers must instead rely on distinct claims and audiences.

The **JWT Profile for OAuth 2.0 Access Tokens** (RFC 9068, October 2021) standardises access-token claims: `iss`, `exp`, `aud`, `sub`, `client_id`, `iat` and `jti` are required, with optional `scope`, `auth_time`, `acr`, `amr` and authorization attributes such as `groups` and `roles` (RFC 9068 §2.2). Resource servers must check that `typ` is `at+jwt` or `application/at+jwt` (§4).

**Proof-of-possession key semantics** (RFC 7800) define the `cnf` (confirmation) claim, which names the key the presenter must prove it holds: `jwk` (the key itself), `kid`, or a thumbprint — `jkt` (RFC 9449, DPoP) or `x5t#S256` (RFC 8705, a certificate thumbprint for mutual TLS). A token with `cnf` is useless to a thief without the private key.

### 12A.4.6 The validation algorithm

Figure 12A.1 shows the order in which a resource server validates a JWS-protected JWT. The order matters: nothing from the payload is trusted before the signature verifies, and the header is used only to select among keys the verifier already trusts.

```mermaid
flowchart TD
    A["Token received"] --> B{"Three parts?<br/>(JWS compact)"}
    B -- no --> X["Refuse"]
    B -- yes --> C{"Header has jku, x5u,<br/>jwk, x5c or unknown crit?"}
    C -- yes --> X
    C -- no --> D{"kid in local key set?<br/>(refresh JWKS once, rate-limited)"}
    D -- no --> X
    D -- yes --> E{"header alg equals<br/>the key's bound alg?"}
    E -- no --> X
    E -- yes --> F{"typ equals expected?<br/>(at+jwt)"}
    F -- no --> X
    F -- yes --> G{"Signature verifies?"}
    G -- no --> X
    G -- yes --> H{"iss, aud, required claims?"}
    H -- no --> X
    H -- yes --> I{"exp, nbf, iat within leeway?<br/>lifetime within policy?"}
    I -- no --> X
    I -- yes --> J{"cnf present?<br/>then proof of possession"}
    J -- fails --> X
    J -- ok --> K["Accept: pass claims to authorization"]
```
<!-- html-figure: ch12a-mmd-1 -->

*Figure 12A.1 — JWT validation order at a resource server (Lab 38's `JwtValidator`). Steps C–F use only the header and local configuration; no claim is read before step G.*

Listing 12A.1 is the hardened validator from Lab 38. PyJWT performs the signature, issuer and audience checks; the code around it enforces what libraries typically leave to the caller.

*Listing 12A.1 — Hardened JWT validation (excerpt of `labs/lab-38-jwt-jose/src/jose_lab.py`; Python 3.13; teaching code; cryptography delegated to PyJWT and `cryptography`)*

```python
def validate(self, token: str, now: float) -> dict:
    if token.count(".") != 2:
        raise TokenError("not a JWS compact serialization (JWE or malformed)")
    try:
        header = jwt.get_unverified_header(token)  # used ONLY to select a local key
    except jwt.PyJWTError as exc:
        raise TokenError(f"malformed header: {exc}") from exc
    for member in ("jku", "x5u", "jwk", "x5c"):
        if member in header:
            raise TokenError(f"header '{member}' refused: keys come from configuration, not from the token")
    if header.get("crit"):
        raise TokenError("unsupported critical header parameters")
    entry = self.keys.get(header.get("kid"))
    if entry is None:
        raise TokenError("unknown kid")
    alg, key = entry
    if header.get("alg") != alg:
        raise TokenError(f"alg {header.get('alg')!r} is not the algorithm bound to this key")
    if str(header.get("typ", "")).lower().removeprefix("application/") != self.typ:
        raise TokenError(f"typ {header.get('typ')!r} refused: expected {self.typ}")
    try:
        claims = jwt.decode(token, key, algorithms=[alg], audience=self.audience, issuer=self.issuer,
                            options={"require": ["iss", "aud", "exp", "iat", "sub"],
                                     "verify_exp": False, "verify_nbf": False, "verify_iat": False})
    except jwt.InvalidSignatureError as exc:
        raise TokenError("signature invalid") from exc
    except jwt.PyJWTError as exc:
        raise TokenError(f"claims invalid: {exc}") from exc
    # PyJWT's own time checks are off (the lab applies its own leeway and lifetime rule), so its numeric-type
    # checks are off too: a string or boolean exp/iat/nbf must be refused here, not raise TypeError below.
    for name in ("exp", "iat", "nbf"):
        v = claims.get(name, 0)
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TokenError(f"claims invalid: {name} is not a NumericDate")
    if now > claims["exp"] + self.leeway:
        raise TokenError("expired")
    if claims.get("nbf", 0) > now + self.leeway or claims["iat"] > now + self.leeway:
        raise TokenError("not yet valid")
    if claims["exp"] - claims["iat"] > self.MAX_LIFETIME:
        raise TokenError("lifetime exceeds policy")
    return claims
```

Three design choices in the listing carry most of the security. The key set maps `kid` to a pair (algorithm, key) at load time, so `alg` is compared rather than obeyed. `algorithms=[alg]` passes exactly one algorithm to the library. And the `require` option makes missing claims an error rather than a silent pass — a library that checks `exp` only when present accepts a token without one.

### 12A.4.7 CBOR, COSE and CWT

Where bytes are scarce — authenticators, mobile documents, constrained devices — the same ideas are encoded in CBOR (RFC 8949). CBOR Object Signing and Encryption (COSE, RFC 9052, Internet Standard) defines signed and encrypted structures and COSE keys; WebAuthn public keys are COSE keys (Chapter 8). The CBOR Web Token (CWT, RFC 8392) carries JWT-like claims with integer labels. Entity Attestation Tokens (RFC 9711) and ISO mobile driving licences build on COSE (Chapters 31A and 50). The validation lessons carry over unchanged: algorithms bound to keys, explicit types, audience and time checks.

## 12A.5 End-to-end flows

### 12A.5.1 An access token from issuance to use, with key rotation

Figure 12A.2 follows an access token from Enterprise One's customer authorization server (C-03) to the API gateway (C-18) and through a signing-key rotation. The gateway never calls the issuer per request; it calls the issuer's JWKS endpoint only when its cache is stale or a new `kid` appears.

```mermaid
sequenceDiagram
    autonumber
    participant Client as Mobile app
    participant AS as C-03 authorization server
    participant RS as C-18 API gateway
    AS->>AS: publish k1 in JWKS (active), k2 (next, not yet signing)
    Client->>AS: POST /token (code, PKCE verifier)
    AS-->>Client: access_token (JWS, typ at+jwt, kid k1, exp +5 min)
    Client->>RS: GET /accounts with Authorization header
    RS->>AS: GET /jwks (cache empty)
    AS-->>RS: keys k1, k2
    RS->>RS: validate in Figure 12A.1 order, cache JWKS
    RS-->>Client: 200 OK
    AS->>AS: rotation: k2 becomes active, k1 stays published
    Client->>RS: request with token signed by k2
    RS->>RS: k2 already cached, validate
    Note over RS: unknown kid would trigger one rate-limited JWKS refresh
    Client->>RS: forged token, kid random-123
    RS->>AS: GET /jwks (at most once per interval)
    RS-->>Client: 401 invalid_token (unknown kid)
```
<!-- html-figure: ch12a-mmd-2 -->

*Figure 12A.2 — Issuing, validating and rotating at Enterprise One (C-03 → C-18 across TB-3). Publishing the next key before using it lets caches pick it up without failures; old keys remain published until every token they signed has expired.*

### 12A.5.2 Attacks against a validator

Figure 12A.3 runs the attack catalogue of Section 12A.9.1 against three validators: one that trusts the header, one that only restricts algorithms, and the full algorithm of Section 12A.4.6. Each card says what the attacker achieves.

<!-- html-figure: ch12a-attacks -->
<!-- static-only -->
*Figure 12A.3 — The JWT attack catalogue against three validators. Interactive in the HTML edition.*

| Attack | Trusts the header | Algorithm allowlist only | Full validation (12A.4.6) |
|---|---|---|---|
| `alg: none` | Attacker wins | Blocked | Blocked |
| HS256 with the public key as secret | Attacker wins | Blocked if HMAC is not allowed | Blocked: alg bound to key |
| `kid` path or SQL injection | Attacker wins | Limited: depends on key lookup | Blocked: kid only selects from local set |
| Embedded `jwk` or `jku` key | Attacker wins | Attacker wins | Blocked: keys from configuration |
| ID token as access token | Attacker wins | Attacker wins | Blocked: `typ` and audience |
| Token for another API | Attacker wins | Attacker wins | Blocked: `aud` |
| Expired or long-lived token | Attacker wins | Attacker wins | Blocked: time and lifetime policy |
| r = s = 0 signature | Attacker wins on vulnerable Java | Depends on the crypto library | Blocked by patched library; regression test |
<!-- /static-only -->

### 12A.5.3 One access token from issuance to revocation: a complete walkthrough

Figure 12A.2 shows the messages; this walkthrough follows one customer access token through every component that touches it, and ends where JWTs are weakest — revocation (flows AF-04, AZ-02).

1. **Claims.** At 10:00:00 the customer authorization server C-03 issues an access token to the mobile app. Header: `typ: at+jwt`, `alg: ES256`, `kid: k1`. Payload: `iss` (C-03's issuer URL), `sub` (the customer's internal identifier, not her email), `aud` (the accounts API), `client_id`, `scope`, `iat`, `exp` five minutes later, `jti`, `acr` and `auth_time` from her sign-in, and `cnf.jkt` binding it to the app's DPoP key (RFC 9068; Chapter 14). No name, email or account balance: internal access tokens carry identifiers, not personal data (Section 12A.8.1).
2. **Signature.** C-03 signs the JWS signing input with private key `k1` from its key provider; the public key is already in its JWKS.
3. **Presentation.** The app sends the token in the `Authorization: DPoP` header with a fresh DPoP proof.
4. **Validation at the gateway.** The API gateway C-18 runs Figure 12A.1: three parts; no `jku`, `x5u`, `jwk`, `x5c` or unknown `crit` header; `kid` found in its cached JWKS for this issuer; `alg` equal to the algorithm bound to `k1`; `typ` equal to `at+jwt`; signature valid; `iss` and `aud` as configured for this route; `exp`, `nbf`, `iat` within leeway and the lifetime within policy; DPoP proof valid and its key's thumbprint equal to `cnf.jkt`. Only now does it read any claim for routing.
5. **Validation behind the gateway.** The accounts service re-validates the token's audience and signature with its own library configuration, and passes `sub`, `client_id`, `scope` and `acr` to the policy decision service C-15 as *inputs* to the AZ-02 decision — may she read this account? (Chapter 27). The claims say who is asking and how strongly she authenticated; they do not say what she may do.
6. **Revocation — the gap.** At 10:02 she reports her phone stolen. C-03 revokes her refresh-token family and ends its session at once (Chapter 10). The access token issued at 10:00 is unaffected: its signature, issuer, audience and expiry are still valid, and nothing in steps 4–5 consults C-03. Until 10:05 it is accepted wherever it is presented — unless the gateway has received the CAEP `session-revoked` event from the Shared Signals hub C-30 and rejects the subject's earlier tokens (Section 10.5.3), or the token is DPoP-bound and the thief lacks the key, as here. Had the token been checked by introspection, step 4 would have asked C-03 (RFC 7662, Chapter 15) and the revocation would have taken effect on the next request, at the price of a call per validation or a cache that reintroduces a smaller gap. Enterprise One makes exactly that choice for its payments and administrative APIs, which introspect with a five-second result cache, while APIs such as this one validate locally and rely on CAEP (Section 15.8.1).
7. **Records.** C-03 logs issuance with `jti` and `kid`; the gateway and the service log validation outcomes and decisions with the same `jti`, so that every use of one token can be listed after an incident (Chapter 55).

**Failure branch — decode without verify.** A team behind the gateway decides that re-validation is redundant: "the gateway already checked the token", so the accounts service only base64-decodes the payload to read `sub`. A routing change then exposes the service on a path that bypasses the gateway. An attacker sends a token with `alg: none` and `sub` set to another customer; the service reads the forged `sub` and acts on it. Two controls stop this in Enterprise One: services validate tokens themselves (step 5), and the service mesh admits calls to the accounts service only from the gateway's SPIFFE ID (AZ-06, Chapter 36), so the bypass path does not exist. The gateway's monitoring (Section 12A.8.2) treats any `alg: none` token reaching it as an attack signal.

## 12A.6 Failure modes

### 12A.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Rotation outage | New key used for signing before verifiers cached it | All new tokens rejected | Publish next key first; switch after the longest cache lifetime |
| Old key removed too early | Key deleted while tokens it signed are still valid | Valid sessions fail | Keep old public keys until max token lifetime has passed |
| JWKS refresh storm | Every unknown `kid` triggers a fetch | Issuer overloaded; denial of service | One refresh per interval; negative cache |
| JWKS endpoint down | Network or issuer outage | New verifiers cannot start; rotations stall | Serve last-known-good cache; alert; never fail open |
| Clock skew | Unsynchronised hosts | Fresh tokens rejected as not yet valid | NTP; small leeway (seconds to a minute) |
| Oversized tokens | Many groups or roles in claims | Header limits exceeded (often 8–16 KB) | Claims by reference; per-audience claim filtering |
| Library upgrade changes defaults | New version requires or drops options | Silent acceptance or sudden rejection | Pin versions; regression tests like Lab 38 |
| Emergency revocation | A signing key is compromised | Forged tokens valid until key removed everywhere | Remove key from JWKS, purge caches, short lifetimes |

*Table 12A.3 — Operational failure modes — Tokens and Assertions: JWT and the JOSE Family.*

### 12A.6.2 Common mistakes

- Decoding the payload (for routing or logging) and using it before verification.
- Passing the header's `alg` to the library, or allowing a list that mixes HMAC and public-key algorithms.
- Fetching keys from `jku` or trusting `jwk` and `x5c` in the header.
- Accepting ID tokens as API credentials (Chapter 16) or any JWT from the right issuer as an access token.
- Treating `aud` as optional, or accepting an array that merely *contains* a value without considering the other audiences.
- Using `sub` alone, without `iss`, as an account key.
- Putting personal data in signed but unencrypted tokens that end up in browser history and logs.
- Long-lived JWT access tokens with no way to revoke them.

## 12A.7 Trade-offs

### 12A.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Token format | JWT (self-contained) · opaque + introspection (RFC 7662) | JWT for high-volume APIs inside one trust domain; opaque for third-party clients, sensitive claims, immediate revocation | JWT: no revocation, claims visible; opaque: introspection latency and AS dependency |
| Signature algorithm | RS256 · PS256 · ES256 · Ed25519 | ES256 for new issuers; RS256 where interoperability requires it (OIDC default); Ed25519 where all parties support it | RSA: larger tokens and keys; Ed25519: uneven library support |
| MAC versus signature | HS256 · asymmetric | HS256 only when issuer and verifier are the same service | Shared secrets spread forgery power |
| Confidentiality | Signed only · nested sign-then-encrypt | Encrypt when claims are personal or pass through untrusted parties | Key distribution to recipients; debugging |
| Lifetime | Minutes · hours | Minutes for access tokens; refresh tokens for continuity | More token requests |
| Binding | Bearer · `cnf` (DPoP, mTLS) | Bind for high-value APIs and partners (AP-05) | Client key management (Chapter 14) |
| Encoding | JSON (JOSE) · CBOR (COSE) | COSE for constrained devices and credential formats that require it | Two toolchains |

*Table 12A.4 — Design decisions — Tokens and Assertions: JWT and the JOSE Family.*

### 12A.7.2 Comparison with alternatives

SAML assertions (Chapter 12) carry richer, schema-validated attributes but bring XML canonicalization and signature-wrapping risk. Opaque tokens move validation to the issuer: simpler clients, real-time revocation, no claim leakage, but a call per validation (mitigated by caching and JWT introspection responses, Chapter 15). Platform-specific formats such as macaroons and Biscuit tokens support offline attenuation; they are not IETF standards and are rare in identity protocols. PASETO avoids algorithm choice in the header altogether, which removes one attack class by construction but is not used by OAuth or OpenID Connect.

### 12A.7.3 When not to use it

**JWTs are not automatically better than opaque tokens.** This is the misconception the chapter most needs to correct, and it is a question of conditions, not taste. A self-contained JWT is better *when* the verifier is inside a trust domain that can tolerate minutes of staleness, needs to validate at high volume without calling the issuer, and receives only claims it is entitled to read. Each of those conditions fails somewhere:

- **Revocation.** A JWT stays valid until `exp`, whatever happens at the issuer (Section 12A.5.3, step 6). Where an action must stop *now* — a disabled account, a stolen device, a withdrawn consent — use opaque tokens with introspection (RFC 7662), or keep JWT lifetimes to minutes and deliver revocation events to the verifiers (CAEP, Chapter 40A). "Short-lived JWT" is a bound on exposure, not revocation.
- **Size.** Every claim, and an RSA or post-quantum signature, travels on every request and in every log line. Large JWTs exceed header limits in proxies and inflate cookies. Use opaque references, or keep JWTs to identifiers and let the resource server look up the rest.
- **Leakage of claims.** A JWS is signed, not encrypted: the client, the browser, every proxy and every log can read it. Tokens issued to third-party clients should not carry personal or internal data. Use opaque tokens for third parties, or nested JWE where the recipient set is small and known — and prefer not putting the data in the token at all.
- **Validation mistakes.** A JWT moves the security-critical code from one issuer to every verifier, and the attack catalogue of Figure 12A.3 shows how many ways that code fails. An opaque token is validated by the one component that issued it. If you cannot ensure that every verifier uses a maintained library configured per Figure 12A.1, introspection is the safer design.

**Other places a JWT is the wrong tool:**

- **As a browser session cookie for a sensitive application.** It cannot be ended server-side and its claims are readable; use a server-side session (Chapter 10, Section 10.7.2).
- **HS256 between different parties.** A shared HMAC key lets every verifier forge tokens for all the others. Use an asymmetric algorithm whenever the verifier is not the issuer (Section 12A.7.1).
- **Long-lived credentials.** Refresh tokens, API keys and long-term delegations should be opaque, server-side records that can be rotated and revoked (Chapter 13).
- **Rolling your own JWT library or parser.** Use a maintained JOSE library; hand-written parsing fails Enterprise One's code review (Section 12A.8.1).

## 12A.8 Production reality

### 12A.8.1 Architecture at Enterprise One

- **Issuers.** C-03 (customer authorization server) and C-07 (M2M authorization server) are Keycloak; they issue RFC 9068 access tokens with `typ: at+jwt`, five-minute lifetimes (illustrative) and ES256 signatures, with RS256 for relying parties that registered no algorithm, as recorded in Chapter 4A. Their keys live in Keycloak's key provider — the accepted exception to signing in custody (TB-9) recorded in Chapter 4A, with compensating controls. C-01 (Entra ID) holds its own keys; relying parties pin its issuer and refresh keys from its metadata.
- **Verifiers.** The API gateway C-18 (TB-3) validates every access token with the Figure 12A.1 algorithm, one configuration per issuer: issuer URL, JWKS URL, expected `typ`, audience per API, algorithm per key. Services behind the gateway re-validate the token — signature and audience — and use claims only for authorization input (Part IV; Section 12A.5.3).
- **Binding.** Partner and mobile tokens carry `cnf` (DPoP `jkt` or mTLS `x5t#S256`, AP-05, Chapter 14).
- **Encryption.** Tokens that leave Enterprise One carrying personal attributes are nested JWTs encrypted to the recipient's published encryption key; internal access tokens carry identifiers, not personal data.
- **Libraries.** Java services use a maintained JOSE library (for example Nimbus JOSE+JWT through Spring Security); hand-written JWT parsing fails code review.

### 12A.8.2 Operations and monitoring

Track validation failures per issuer and reason (signature, `kid`, `typ`, audience, expiry), JWKS fetch rate and errors, appearances of new `kid` values (a rotation or an attacker probing), the oldest `kid` still seen in traffic before removing a key, and token sizes. Alert on any token with `alg: none` or an HMAC algorithm reaching a public-key verifier: it is an attack or a misconfigured client. JOSE library versions belong in the vulnerability inventory.

## 12A.9 Security

| Category | Content |
|---|---|
| Assets | Signing keys; the integrity of claims; confidentiality of claims in transit and at rest in logs |
| Threat actors | External attackers forging or replaying tokens; malicious clients presenting one token kind as another; insiders with log access |
| Entry points | Every endpoint accepting a JWT; JWKS endpoints and caches; logs and browser storage holding tokens |
| Trust boundaries | TB-3 (identity plane to runtime), TB-9 (key custody), TB-7 for partner-issued assertions |
| Attack scenarios | Forgery by header manipulation (Spoofing); claim tampering (Tampering); token theft and replay (Spoofing); cross-JWT confusion (Elevation of privilege); claim leakage (Information disclosure); JWKS storms (Denial of service) |
| Preventive controls | Validation algorithm of 12A.4.6; algorithm bound to key; explicit typing; short lifetimes; sender-constraining; encryption of sensitive claims |
| Detective controls | Validation-failure telemetry by reason; new-`kid` alerts; issuance anomaly detection at the AS (Chapter 53) |
| Recovery | Remove compromised key from JWKS, purge verifier caches, revoke refresh tokens, rotate (Chapter 56) |

*Table 12A.5 — Security considerations — Tokens and Assertions: JWT and the JOSE Family.*

### 12A.9.1 JWT attack catalogue

| Attack | How it works | Defence |
|---|---|---|
| `alg: none` | Header set to `none`, signature empty; a naive library skips verification | Never accept `none` for security tokens; algorithm bound to key |
| Algorithm confusion | RS256/ES256 token re-signed as HS256 using the public key bytes as the HMAC secret | One algorithm per key; never mix HMAC and public-key algorithms for one issuer |
| Key injection | Token carries its own key in `jwk` or `x5c`, or points to one with `jku`/`x5u` | Keys only from configuration or verified metadata; refuse these headers |
| `kid` injection | `kid` used in a file path or database query: `../../dev/null` gives an empty HMAC key; SQL injection returns a chosen key | `kid` is a lookup key into an in-memory map, never an expression |
| Zero or malformed signatures | ECDSA r = s = 0 accepted (CVE-2022-21449) | Patched library; range checks; regression test |
| Cross-JWT confusion | An ID token, logout token or SET accepted as an access token, or vice versa | Explicit `typ`; distinct audiences; kind-specific claims |
| Audience confusion | Token for API A replayed to API B of the same issuer | `aud` check per API; resource indicators (Chapter 15) |
| Substitution across issuers | Multi-tenant verifier accepts a token from tenant A for tenant B | Check `iss` against the configured issuer for that key (Section 12A.10.3) |
| Encryption–signature confusion | A JWE accepted where a JWS is required, or an unauthenticated encryption mode treated as proof of origin | Require JWS format; sign then encrypt; bis-draft guidance |
| SSRF via header URLs | A verifier fetches `jku` or `x5u` from inside the network | Never fetch header URLs |
| Decompression and PBES2 bombs | Huge `p2c` iteration count or deflated payload | Limits on iterations and decompressed size (bis draft) |

*Table 12A.6 — JWT attack catalogue.*

## 12A.10 Practice

### 12A.10.1 Practical implementation: Lab 38

Lab 38 (`labs/lab-38-jwt-jose/`) contains an ES256 issuer with a JWK Set, the hardened `JwtValidator` of Listing 12A.1, a hand-written `VulnerableValidator` (deliberately vulnerable — laboratory use only), forging helpers for each attack, an RFC 7638 thumbprint function cross-checked against joserfc, and nested sign-then-encrypt JWE with ECDH-ES+A256KW and A256GCM. Its 20 tests show each attack succeeding against the vulnerable validator and refused, for a stated reason, by the hardened one. The recorded deviation: the plan called for Java, Go and Python examples; this version is Python only. Run `make test`.

### 12A.10.2 Exercises

1. Decode (without verifying) a token produced by Lab 38 and label every header parameter and claim. Which values could an attacker change without breaking the signature?
2. Add JWKS caching to `JwtValidator` with a refresh on unknown `kid`, at most once per minute, and write a test that 1,000 random `kid` values cause a single fetch.
3. Extend the validator to accept DPoP-bound tokens: when `cnf.jkt` is present, require a proof whose JWK thumbprint matches (Chapter 14 completes the proof checks).
4. Compare the sizes of the same claims signed with ES256, RS256 (2048-bit) and Ed25519, and as a nested JWE.
5. Write the validation configuration (issuer, JWKS URL, `typ`, audience, algorithms) for three different consumers of tokens from C-03: the API gateway, the back-channel logout endpoint, and a relying party validating ID tokens.

### 12A.10.3 Investigation

In April 2022 CVE-2022-21449 showed that Java 15 to 18 accepted ECDSA signatures with r = s = 0 for any message and key. Read the original disclosure and Oracle's advisory, then answer: which JWT algorithms were affected and which were not; why an attacker needed no key material at all; why the check the library skipped is a one-line range test; and which test in Lab 38 would have caught it in a CI pipeline. Finally, compare it with the 2023 Storm-0558 intrusion (Chapter 17), where a correctly verified signature from the wrong key was accepted: which step of Figure 12A.1 failed in each case?

### 12A.10.4 Architecture challenge

Enterprise One runs four token issuers (C-01, C-03, C-07 and the token exchange service C-17) and forty APIs behind C-18, some of which also receive tokens from two partner authorization servers. Design the token-validation configuration as code: one record per issuer and token kind, the algorithm-to-key bindings, the JWKS caching and refresh policy, the audience scheme for the forty APIs, the rule for when an API requires sender-constrained tokens, and the procedure for an emergency key withdrawal that reaches every verifier within five minutes. State what fails closed and what fails open, and why.

### 12A.10.5 Review questions

1. What exactly does a JWS signature cover, and why does that matter for the header?
2. Why must a verifier bind algorithms to keys rather than read `alg` from the header?
3. What is cross-JWT confusion, and how do `typ` and `aud` prevent it?
4. When is HS256 appropriate, and why is it dangerous for an issuer with many relying parties?
5. What does `cnf` add to an access token, and what must the resource server do when it is present?
6. Name two situations where an opaque token is the better choice than a JWT.

## Key takeaways

- A JWT is a readable, signed letter: verify before reading, encrypt what must not be read.
- The header is attacker input; keys and algorithms come from configuration, never from the token.
- Validate in a fixed order — format, header policy, key, algorithm, type, signature, issuer and audience, time, binding — and require the claims you rely on.
- Type every JWT and give every consumer exactly one kind to accept.
- Short lifetimes, sender-constraining and published-before-used key rotation keep self-contained tokens manageable.

## Further reading

- RFC 8725, *JSON Web Token Best Current Practices*, and draft-ietf-oauth-rfc8725bis — short, and the source of most of Section 12A.9.1.
- RFC 9068 — what a resource server must check in a JWT access token.
- Neil Madden's analysis of CVE-2022-21449 ("Psychic signatures", April 2022) — the disclosure used in Section 12A.10.3.

## Official references

- IETF, RFC 7515 *JSON Web Signature (JWS)*; RFC 7516 *JSON Web Encryption (JWE)*; RFC 7517 *JSON Web Key (JWK)*; RFC 7518 *JSON Web Algorithms (JWA)*; RFC 7519 *JSON Web Token (JWT)*, Proposed Standards, May 2015 [RFC7515] [RFC7516] [RFC7517] [RFC7518] [RFC7519].
- IETF, RFC 7638 *JSON Web Key (JWK) Thumbprint* [RFC7638]; RFC 7800 *Proof-of-Possession Key Semantics for JWTs* [RFC7800].
- IETF, RFC 8725 *JSON Web Token Best Current Practices*, BCP 225 [RFC8725]; draft-ietf-oauth-rfc8725bis-10, in RFC Editor queue (work in progress) [I-D.oauth-rfc8725bis].
- IETF, RFC 9068 *JWT Profile for OAuth 2.0 Access Tokens* [RFC9068]; RFC 9864 *Fully-Specified Algorithms for JOSE and COSE* [RFC9864].
- IETF, RFC 9052 *COSE: Structures and Process* [RFC9052]; RFC 8392 *CBOR Web Token (CWT)* [RFC8392].
- CVE-2022-21449, Java ECDSA signature verification [CVE-2022-21449].
