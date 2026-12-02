# Lab 07 — SAML 2.0 Web Browser SSO: minimal IdP, hardened SP

**Chapter:** 12 · **Environment:** local (L) · **Status:** validated on 2026-11-21 — Python 3.13, lxml 6.1.3, signxml 5.3.0, cryptography 50, 15 tests pass.

**Deviation from the lab plan (recorded):** the plan used a Spring Security SAML2 SP with a Keycloak SAML IdP. This version runs both roles in Python so each SP check and each attack can be tested without servers. XML signature processing uses signxml (maintained library); the lab never implements signature code itself. Teaching code: no metadata exchange, no encrypted assertions, no Single Logout, no HTTP bindings beyond passing the base64 POST value. Entity IDs and URLs are illustrative; keys are generated per run.

## 1. Objective

- IdP issues a Response with a signed Assertion (RSA-SHA256, exclusive C14N), bearer subject confirmation, audience restriction and an AuthnStatement.
- SP consumes it at its ACS and checks: no DTDs, Destination, status, exactly one assertion, signature with the **pinned** IdP certificate, continues only with the signed element, Issuer, time window with skew, Audience, bearer Recipient and expiry, InResponseTo against pending requests (unsolicited responses refused unless enabled), replay cache.
- Attack tests: tampered attribute, attacker-signed assertion, unsigned assertion, signature wrapping (XSW), comment injection in NameID, XXE, wrong audience/destination, expiry, replay, unsolicited, mismatched InResponseTo, error status.

## 2. Structure and commands

```text
lab-07-saml-sso/
├── Makefile
├── README.md
├── src/saml_lab.py        IdentityProvider, ServiceProvider, make_key_and_cert
└── tests/test_saml.py     15 tests
```

```sh
cd labs/lab-07-saml-sso
pip install lxml signxml cryptography
make test     # Ran 15 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Tampered attribute, attacker key, unsigned | The SP trusts unsigned or self-signed claims |
| Signature wrapping | The SP verifies one element and reads another |
| Comment in NameID | The SP reads a truncated identity (the 2018 multi-library flaw) |
| DTD / external entity | XXE: file disclosure or SSRF from the ACS |
| Audience, Destination, Recipient | Assertions for another SP accepted |
| Time window, replay cache | Captured responses reusable |
| Unsolicited, InResponseTo | Login CSRF and injected IdP-initiated responses |

## 4. Note on the comment-injection test

signxml returns the signed element as canonicalised without comments, so the SP reads the full NameID (`alice@bank.example.evil.test`) rather than the truncated value. The SP's own comment check is defence in depth for libraries that return the original tree.
