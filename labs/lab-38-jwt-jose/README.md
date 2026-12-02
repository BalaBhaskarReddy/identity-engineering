# Lab 38 — JWT and JOSE: build, validate and break

**Chapter:** 12A · **Environment:** local (L) · **Status:** validated on 2026-11-21 — Python 3.13, PyJWT 2.15.0, cryptography 50.0.1, joserfc 1.8.0, 20 tests pass.

**Deviation from the lab plan (recorded):** the plan called for JOSE examples in three languages (Java, Go, Python). This version is Python only, so each validation step and each attack is visible in one file; Java (Nimbus JOSE+JWT) and Go variants are deferred. Signing, verification and encryption use maintained libraries (PyJWT on `cryptography`; joserfc for JWE). The only hand-written verifier, `VulnerableValidator`, is **deliberately vulnerable — laboratory use only**. Teaching code: no key rotation, no JWKS fetching, no clock source other than the `now` argument. Issuers, audiences and subjects are illustrative; keys are generated per run and are never real credentials.

## 1. Objective

- An issuer signs ES256 JWT access tokens (`typ: at+jwt`) and publishes a JWK Set.
- `JwtValidator` applies the validation order of Section 12A.4.6: compact JWS only; refuse `jku`, `x5u`, `jwk`, `x5c` and unknown `crit`; select the key by `kid` from local configuration; require the header `alg` to equal the algorithm bound to that key; check `typ`; verify the signature; check `iss`, `aud`, required claims, time window with leeway and maximum lifetime.
- Attacks, each shown to succeed against `VulnerableValidator` and to fail against `JwtValidator` for a stated reason: `alg: none`, HS256/ES256 algorithm confusion, `kid` path injection, embedded-`jwk` key injection, `jku` redirection, ECDSA r = s = 0 (the CVE-2022-21449 shape), tampered payload, ID token presented as an access token (cross-JWT confusion), wrong audience, foreign issuer with the same `kid`, expiry, future `iat`, excessive lifetime, missing `sub`.
- RFC 7638 JWK thumbprint, cross-checked against joserfc; nested sign-then-encrypt JWE (ECDH-ES+A256KW, A256GCM), tamper and wrong-key refusal.

## 2. Structure and commands

```text
lab-38-jwt-jose/
├── Makefile
├── README.md
├── src/jose_lab.py        Issuer, JwtValidator, VulnerableValidator, forge_* helpers, jwk_thumbprint, JWE helpers
└── tests/test_jose.py     20 tests
```

```sh
cd labs/lab-38-jwt-jose
pip install PyJWT cryptography joserfc
make test     # Ran 20 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| `alg: none`, HS256 with the public key | The token chooses its own verification algorithm |
| `kid` path, embedded `jwk`, `jku` | The token chooses its own verification key |
| r = s = 0, tampered payload | Signature verification is broken or skipped |
| ID token as access token | No explicit typing: one JWT kind accepted as another |
| Audience, issuer, `kid` collision | Tokens for another API or from another issuer accepted |
| Expiry, future `iat`, lifetime, missing `sub` | Time and claim policy not enforced |
| JWE tamper, wrong key, JWE to JWS validator | Encryption integrity or format handling broken |

## 4. Note

The r = s = 0 test passes because `cryptography` rejects the signature; the lab does not reproduce the Java bug, it shows the input shape that a correct verifier must refuse.
