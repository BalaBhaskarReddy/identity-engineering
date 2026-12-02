# Lab 17 — Client credentials OAuth for machine-to-machine access

**Chapter:** 34 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, PyJWT 2.15.0, cryptography 50.0.1, Python `ssl` (OpenSSL 3.0.13); builds on Labs 05, 18 and 20; 11 tests pass.

**Deviation from the lab plan (recorded):** the plan used a Keycloak realm as the M2M authorization server (C-07). Keycloak cannot run in the authoring environment (no container runtime), so the AS is Lab 05's teaching AS extended through Lab 18 — over real HTTPS (TLS 1.3, optional client certificates) on loopback, with certificates from Lab 20's CA.

## 1. Objective

- `POST /token` with `grant_type=client_credentials`, `scope` and `resource` (RFC 8707), returning a JWT access token (`typ` `at+jwt`) and **no refresh token** (RFC 6749 §4.4.3).
- Three client authentication methods on one endpoint: `client_secret_basic` with **overlapping secret versions** (each with a `not_after`), `private_key_jwt` (Lab 18 / Lab 05), and `tls_client_auth` by registered SAN URI (RFC 8705 §2.1).
- **Certificate-bound tokens** (`cnf.x5t#S256`, RFC 8705 §3) whenever the client connected with a certificate; a resource server that checks the binding, and one that requires it.
- Per-client resource allowlists (`invalid_target`) and scopes (`invalid_scope`); public clients refused (`unauthorized_client`).

## 2. Structure and commands

```text
lab-17-client-credentials/
├── Makefile
├── README.md
├── src/m2m_as.py      M2MAuthorizationServer (extends Lab 18 → Lab 05), token_endpoint, resource_endpoint, https_server
└── tests/test_m2m.py  11 tests over real HTTPS
```

```sh
cd labs/lab-17-client-credentials
make test       # Ran 11 tests ... OK
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Secret basic works; no refresh token issued | Long-lived refresh credentials for machines that can re-authenticate |
| Old secret valid during overlap, refused after `not_after`; new secret valid | Rotation either breaks consumers or never ends |
| Wrong secret → 401 `invalid_client` | Error semantics leak or misclassify authentication failures |
| Private Key JWT accepted | — (baseline from Labs 05/18) |
| mTLS client gets a bound token; stolen token refused with another certificate or none | Bearer replay of M2M tokens (R-03) |
| Certificate not matching the registered SAN URI, or none → 401 | Any certificate from the CA authenticates as any client |
| Strict API refuses unbound tokens | High-value APIs accept bearer tokens (AP-05) |
| Resource outside the allowlist → `invalid_target`; scope outside → `invalid_scope` | Clients obtain tokens for any API or scope |
| RS rejects a token for another audience | Tokens replayable across APIs |
| Public client refused | Unauthenticated clients mint M2M tokens |
| Token without the required scope → 403 | Scope not enforced at the RS |

## 4. Limits

In-memory registry; no token introspection or revocation endpoint (Chapter 13); no DPoP for M2M (Chapter 14 covers DPoP); `tls_client_auth` matches SAN URI only (RFC 8705 also defines subject DN, DNS, IP and e-mail options).
