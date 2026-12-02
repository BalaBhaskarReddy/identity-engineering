# Lab 06 — OpenID Connect relying party: ID tokens, JWKS caching, UserInfo, back-channel logout

**Chapter:** 16 · **Environment:** local (L) · **Status:** validated on 2026-11-21 — Python 3.13, PyJWT 2.15.0, cryptography 50.0.1, 16 tests pass.

**Deviation from the lab plan (recorded):** the plan built relying parties in Java and Go against Keycloak. This version runs a minimal OpenID Provider and a hardened RP in-process in Python so that each validation rule is visible and tested; the Java (Spring Security OAuth2 Client) and Go (coreos/go-oidc) variants are deferred. RS256 is used because every OP must support it. Teaching code: authorization and token endpoints collapsed into `OpenIDProvider.login`, no HTTP, no front-channel or session-management logout, in-memory stores. Identifiers and e-mail addresses are illustrative; keys are generated per run.

## 1. Objective

- **Discovery**: the RP refuses a discovery document whose `issuer` differs from the configured issuer.
- **ID token validation** (OpenID Connect Core §3.1.3.7 order): accepted `alg`, key from the cached JWKS by `kid`, signature, exact `iss`, `aud` contains the client, `azp` when there are several audiences, `exp` and `iat` with leeway, `nonce` equal to the request's, `max_age` via `auth_time`, required `acr`, `at_hash` binding the access token.
- **JWKS cache**: refresh on an unknown `kid` at most once per interval — rotation works, random `kid` floods do not cause fetch storms.
- **Accounts** keyed by (`iss`, `sub`), never by e-mail; UserInfo `sub` must equal the ID token's.
- **Back-channel logout** (OpenID Connect Back-Channel Logout 1.0): `typ: logout+jwt`, signature, `iss`, `aud`, the logout event in `events`, no `nonce`, `sid` or `sub`, fresh `iat`, `jti` replay; sessions ended by `sid`; ID tokens and logout tokens never accepted for each other.

## 2. Structure and commands

```text
lab-06-oidc-rp/
├── Makefile
├── README.md
├── src/oidc_lab.py       OpenIDProvider, JwksCache, RelyingParty
└── tests/test_oidc.py    16 tests
```

```sh
cd labs/lab-06-oidc-rp
pip install PyJWT cryptography
make test     # Ran 16 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Nonce missing or wrong | ID token injection and replay |
| Other issuer, other client, `azp` | Tokens minted for someone else accepted |
| Expired, future `iat`, `max_age`, `acr` | Stale or weak authentication accepted |
| `at_hash` | Access token substitution |
| Discovery issuer, JWKS flood | Metadata impersonation; denial of service on the OP |
| (`iss`, `sub`) account key, UserInfo `sub` | Account takeover through attacker-controlled e-mail claims (nOAuth) |
| Logout token rules, type confusion | Forged or replayed logouts; one JWT kind accepted as another |

## Change log
- **2026-11-24.** Regression test for a back-channel logout token without `exp` (REQUIRED by Back-Channel Logout 1.0, errata set 1) added to `test_logout_token_rules`; the test helper now omits any claim passed as `None`. Mutation-tested: removing the `exp` check makes the test fail. 16 tests.
