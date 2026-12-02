# Lab 09 — Sessions after login: BFF, rotation, device binding and revocation

**Chapter:** 10 · **Environment:** local (L) · **Status:** validated on 2026-11-13 — Python 3.13, `cryptography` 50, 14 tests pass.

**Deviation from the lab plan (recorded):** the plan used a Spring Boot BFF in front of Keycloak with a browser. This version models the BFF's session logic in Python with an explicit clock, so each rule is testable without a browser or IdP. Teaching code: no persistence, no verification of logout-token or SET signatures (Chapter 12A), no concurrency control. Host names are illustrative; all secrets are generated per run.

## 1. Objective

- Keep OAuth tokens on the server (RFC 10017 BFF pattern); give the browser only a `__Host-` cookie with `Secure`, `HttpOnly`, `Path=/` and `SameSite=Lax`.
- New random session id at every login (fixation), stored by hash; idle and absolute limits per AAL.
- Refuse cross-origin state-changing requests by checking `Origin`.
- Rotate refresh tokens and revoke the whole family when an old one is replayed (RFC 9700).
- Bind the session to a device key (simplified Device Bound Session Credentials): short-lived cookies, renewed only with a signature from the device key.
- Revoke sessions through OIDC Back-Channel Logout (by `sid` or `sub`) and a CAEP `session-revoked` event.

## 2. Structure and commands

```text
lab-09-sessions-bff/
├── Makefile
├── README.md
├── src/bff.py           session_cookie, AuthorizationServer (rotation), BFF
└── tests/test_bff.py    14 tests
```

```sh
cd labs/lab-09-sessions-bff
make test     # Ran 14 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Cookie has `__Host-`, Secure, HttpOnly, SameSite, no Domain | Cookie readable by scripts, sent over HTTP, or overwritable from a subdomain |
| Tokens absent from the cookie; ids stored by hash | XSS or a database read yields usable tokens or session ids |
| New id at login | Session fixation |
| Idle, absolute and AAL3 limits | Abandoned or stolen sessions live for ever |
| Cross-origin POST refused | CSRF |
| Replayed refresh token revokes the family | A stolen refresh token keeps working beside the real one |
| Bound cookie expires; attacker key cannot renew it | Stolen cookies replayable from another machine |
| Back-channel and CAEP revocation | Sign-out or compromise at the IdP leaves RP sessions alive |

## 4. Limits

DBSC is reduced to its core idea; the real protocol uses `Secure-Session-Registration` headers, registration and refresh endpoints and a JWT proof (Chapter 10, Section 10.4.5). Malware running on the device while it is in use can still use the session; binding stops replay elsewhere.
