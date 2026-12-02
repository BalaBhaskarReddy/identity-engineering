# Lab 26 — Identity-aware access proxy (C-19) with device certificates

**Chapter:** 39 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, real TLS 1.3 with client certificates (`ssl`), PyJWT 2.15 (EdDSA), cryptography 50; 10 tests pass.

**Deviation from the lab plan (recorded):** the plan named Envoy with an OIDC filter or oauth2-proxy (Lab 06's Keycloak behind it). Neither binary is obtainable here (GitHub release downloads are blocked), so the proxy is Python teaching code over real TLS 1.3 sockets: the browser redirect dance of OIDC is replaced by a bearer ID token presented by the test client, and the IdP is an Ed25519 key generated at test time. Certificates and keys are generated at test time into `.generated/` (removed afterwards); nothing secret is committed. Names, routes and inventory are illustrative.

## 1. Objective

- **Device identity at the transport:** the proxy requires a client certificate from the device CA (Chapter 31A); no certificate, or one from another CA, means no TLS session at all.
- **User identity at the application layer:** a signed ID token from the workforce IdP (issuer, audience, expiry, `auth_time` within eight hours).
- **Per-route policy, default deny:** group membership, device registered to the same user, device compliance where the route requires it.
- **Header hygiene:** every client-supplied `X-E1-*` header is stripped; the backend receives only the proxy's signed, 60-second assertion for its own audience.
- **Backends trust only the proxy:** direct requests and assertions for another application's audience are refused.
- **Decision log** with reason for every request.

## 2. Structure and commands

```text
lab-26-identity-aware-proxy/
├── Makefile
├── README.md
├── src/pki.py         test-time CAs and certificates (EC P-256, SKI/AKI for strict verification)
├── src/iap.py         Policy, IapHandler (TLS server, CERT_REQUIRED), BackendHandler, start_proxy, start_backend
└── tests/test_iap.py  10 tests
```

```sh
cd labs/lab-26-identity-aware-proxy
make test     # Ran 10 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| No device certificate; certificate from a rogue CA | Any laptop with a stolen password reaches internal applications |
| Non-compliant device blocked on the ops console but not on the wiki | Device posture is all-or-nothing, or ignored |
| Device registered to another user | A stolen device certificate is enough with anybody's token |
| Missing group, expired token, authentication older than eight hours | Coarse "authenticated = authorized"; sessions never re-authenticate |
| Unknown route | New applications are exposed by default |
| Spoofed `X-E1-User` and `X-E1-IAP-Assertion` stripped | Header injection impersonates any user (the classic proxy bypass) |
| Backend refuses direct and cross-audience requests | The proxy can be walked around on the internal network |

## 4. Limits

No OIDC redirect flow, cookies or session store (Lab 06 and Lab 09 cover those); posture is a static inventory (Lab 28 adds posture evaluation); one proxy instance; backends on loopback HTTP behind the proxy (production: mTLS or a private network plus the assertion check).
