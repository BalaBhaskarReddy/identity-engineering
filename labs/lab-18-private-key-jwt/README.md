# Lab 18 — Private Key JWT client authentication with key rotation

**Chapter:** 34 (introduced in Chapter 14's Lab 05) · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, PyJWT 2.15.0; extends Lab 05; 7 tests pass.

**Relationship to Lab 05 (recorded):** Lab 05 already implements Private Key JWT verification (RFC 7523 as updated by RFC 10070). Rather than duplicate it, Lab 18 subclasses Lab 05's authorization server and adds the production concerns: `jwks_uri` registration with a cache, bounded refresh on unknown `kid`, key rollover with overlap, an explicit 300-second lifetime limit computed from `iat`, and a replay cache whose entries expire.

## 1. Objective

- Verify Lab 05's `client_assertion()` through a client's `jwks_uri`.
- Roll keys: publish new key → use it → retire old key → old-key assertions fail after the cache TTL.
- Refresh on unknown `kid` at most once per 60 seconds, so forged `kid` values cannot drive fetches.
- Reject `alg: none` and HMAC key-confusion (HS256 with the public key as secret), over-long and expired assertions, replays, and the token endpoint as audience.

## 2. Structure and commands

```text
lab-18-private-key-jwt/
├── Makefile
├── README.md
├── src/pkjwt.py          JtiCache, JwksCache, JwksUriAuthorizationServer (extends Lab 05)
└── tests/test_pkjwt.py   7 tests
```

```sh
cd labs/lab-18-private-key-jwt
make test       # Ran 7 tests ... OK
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Lab 05 assertion verifies via jwks_uri (one fetch) | Integration with registered keys broken |
| Rollover with overlap; retired key refused after TTL | Rotation causes outages, or retired keys stay valid |
| ≤ 2 fetches for 20 unknown-kid assertions | The AS can be used to amplify requests to client JWKS endpoints |
| `none` and HS256 key confusion refused | Algorithm confusion forges client authentication |
| Lifetime > 300 s and expired assertions refused | Long-lived assertions become reusable bearer credentials |
| Replay refused; cache entries expire | Replay, or unbounded memory growth |
| Token endpoint as `aud` refused (RFC 10070) | Audience ambiguity attacks |

## 4. Limits

JWKS fetch is injected (no HTTPS client); no `x5c`-based keys; ES256 only (as Lab 05).
