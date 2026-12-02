# Lab 50 — Token exchange and cross-domain identity chaining

**Chapter:** 15 · **Environment:** local (L) · **Status:** validated on 2026-11-21 — Python 3.13, PyJWT 2.15.0, cryptography 50.0.1, 16 tests pass.

**Deviation from the lab plan (recorded):** the plan used two authorization servers built on Lab 05's Java stack. This version runs two in-process Python authorization servers so that each exchange and chaining rule is visible and tested; it does not reuse Lab 05's code because the two labs exercise different endpoints. The cross-domain flow follows the pattern of draft-ietf-oauth-identity-chaining (in the RFC Editor queue on 21 November 2026; no RFC number yet). Teaching code: no HTTP, no client authentication at the exchange endpoint beyond the `client_id` argument, in-memory revocation and replay lists. Identifiers, the IBAN and the introspection secret are illustrative; keys are generated per run.

## 1. Objective

- **Token exchange (RFC 8693)** at AS A: only subject tokens issued *to* the exchanging service are accepted; per-client policy of target audiences and maximum scopes; down-scoping by default, refusal of widening; delegation with `act` when an actor token is supplied, enforcement of `may_act`, nested `act` for multi-hop chains; impersonation (no `act`) when it is not; `authorization_details` (RFC 9396) carried unchanged.
- **Introspection (RFC 7662)** requires an authenticated resource server and returns only `{"active": false}` for inactive tokens; **revocation (RFC 7009)** is reflected by introspection but, by design, not by offline JWT validation.
- **Cross-domain chaining**: AS A issues a JWT authorization grant with AS B's issuer as its audience; AS B accepts it with the RFC 7523 JWT bearer grant only from trusted issuers, only once, only with its own issuer as sole audience (RFC 10070), maps the foreign subject to a local account and applies its own scope ceiling.

## 2. Structure and commands

```text
lab-50-token-exchange/
├── Makefile
├── README.md
├── src/exchange_lab.py      AS (token_exchange, introspect, revoke, chaining_grant, jwt_bearer)
└── tests/test_exchange.py   16 tests
```

```sh
cd labs/lab-50-token-exchange
pip install PyJWT cryptography
make test     # Ran 16 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Delegation, `may_act`, nested `act` | Actors invisible, or any service can act for any user |
| Scope widening, target policy, unauthorized client | Exchange becomes privilege escalation |
| Subject token addressed to another audience, expired | Any captured token can be laundered through the exchange |
| Introspection authentication, revocation | Token scanning by anyone; revoked tokens accepted where introspection is used |
| Chaining: replay, untrusted issuer, wrong audience, unmapped subject, scope ceiling | Foreign domains mint access in this domain |
