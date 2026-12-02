# Lab 05 — OAuth 2.0 authorization code with PKCE, and its hardening

**Chapters:** 13 (core) and 14 (hardening; also introduces Lab 18's Private Key JWT) · **Environment:** local (L) · **Status:** validated on 2026-11-21 — Python 3.13, PyJWT 2.15.0, cryptography 50.0.1, 27 tests pass (13 core, 14 hardening).

**Deviation from the lab plan (recorded):** the plan used Spring Authorization Server or Keycloak with a Java client and resource server. This version implements the authorization server, resource server and public client in-process in Python, without HTTP, so that every check is visible and testable; each method corresponds to an endpoint. JWT signing and verification use PyJWT on `cryptography`. Teaching code: no user authentication or consent UI, no persistence, no JAR/JARM, no mTLS, in-memory replay caches. Identifiers, URLs and the client secret are illustrative; keys are generated per run.

## 1. Objective

- **Core (Chapter 13).** Authorization code with PKCE S256 only; exact redirect URI matching (no redirect on mismatch); scope limited to registration; single-use, 60-second codes bound to client, redirect URI and challenge, with refresh-family revocation on code replay; client-side `state` check; refresh-token rotation with reuse detection and no scope widening; RFC 9068-style JWT access tokens with `aud` from the `resource` parameter; resource server checks of signature, issuer, audience, `typ`, expiry and scope; client credentials for confidential clients only; device authorization grant with `authorization_pending` and `slow_down`; RFC 8414 metadata.
- **Hardening (Chapter 14).** PAR (one-time `request_uri`, 60-second expiry, PAR required per client); RFC 9207 `iss` in every authorization response and client-side mix-up check; DPoP (proof `typ`, `alg`, public `jwk`, `htm`, `htu`, `iat` window, `jti` replay, `ath`, `cnf.jkt` binding, DPoP-bound refresh tokens for public clients); Private Key JWT client authentication per RFC 7523 as updated by RFC 10070 (issuer as sole `aud`; `typ: client-authentication+jwt` required by Enterprise One's profile — RFC 10070 makes typing a client SHOULD and does not recommend that general servers reject untyped assertions; `jti` replay, short lifetime).

## 2. Structure and commands

```text
lab-05-oauth-code-pkce/
├── Makefile
├── README.md
├── src/oauth_lab.py          AuthorizationServer, ResourceServer, ClientApp, Client, client_assertion
├── tests/test_core.py        13 tests (Chapter 13)
└── tests/test_hardening.py   14 tests (Chapter 14)
```

```sh
cd labs/lab-05-oauth-code-pkce
pip install PyJWT cryptography
make test     # Ran 27 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Unregistered or path-traversal redirect URI | Codes delivered to an attacker |
| `plain` PKCE, missing verifier | Intercepted codes redeemable |
| Code replay, refresh reuse | Stolen artifacts usable; theft undetected |
| `state`, `iss` mismatch | Login CSRF; mix-up attack |
| PAR required, `request_uri` reuse or expiry | Front-channel parameter tampering; request replay |
| DPoP proof checks, foreign key, replay | Stolen tokens usable by whoever holds them |
| Assertion audience, `typ`, replay, foreign key | Client impersonation; assertion reuse at other servers |
| Audience, scope, expiry at the RS | Tokens for other APIs or beyond their grant accepted |
