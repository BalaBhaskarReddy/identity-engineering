# Lab 31 — OpenID Federation: trust anchor, intermediate, leaves, trust marks

**Chapter:** 20 · **Environment:** local (L) · **Status:** validated on 2026-11-21 — Python 3.13, PyJWT 2.15.0, cryptography 50.0.1, 11 tests pass.

**Deviation from the lab plan (recorded):** the plan built on Lab 06's Java OIDC stack with HTTP federation endpoints. This version implements the protocol-independent core of OpenID Federation 1.1 (OpenID Final) in Python, in-process: entities are looked up in a dictionary standing in for `/.well-known/openid-federation` and the `federation_fetch_endpoint`. Teaching code: metadata policy covers merge and application of `value`, `add`, `default`, `one_of`, `subset_of` and `essential` only (no `superset_of`, no `metadata_policy_crit`); constraints cover `max_path_length` only; no resolve, list, trust-mark status or historical-keys endpoints; trust-mark issuer keys are taken from the directory rather than from the issuer's own resolved chain. Entity identifiers are illustrative; keys are generated per run.

## 1. Objective

- **Entity Configurations**: self-signed `entity-statement+jwt` with `jwks`, `metadata`, `authority_hints`, `trust_marks`; the trust anchor's configuration lists `trust_mark_issuers`.
- **Subordinate Statements** from the superior's fetch endpoint carry the subordinate's keys, `metadata_policy` and `constraints`.
- **Trust chain resolution** walks `authority_hints` to a configured trust anchor (loop and depth limits) and **validates** top-down: the anchor's configuration with out-of-band keys, each subordinate statement with its superior's vouched-for keys, the leaf's configuration with the key its superior vouched for; `typ`, `kid`, signature, `sub`, `iss`, `iat`/`exp`; `max_path_length`.
- **Metadata policy** merged from the anchor down (conflicts invalidate the chain) and applied to the leaf's metadata.
- **Trust marks** accepted only from issuers the trust anchor authorises for that type, for this subject, unexpired.

## 2. Structure and commands

```text
lab-31-openid-federation/
├── Makefile
├── README.md
├── src/federation_lab.py      Entity, Resolver, verify_statement, merge_policies, apply_policy
└── tests/test_federation.py   11 tests
```

```sh
cd labs/lab-31-openid-federation
pip install PyJWT cryptography
make test     # Ran 11 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Untrusted anchor | Any self-declared federation accepted |
| Leaf key not vouched for by its superior | A hijacked host publishes its own keys and is trusted |
| Subordinate removed, statement expired | Revoked or stale members still trusted |
| `max_path_length` | Unbounded delegation through extra intermediates |
| Policy `subset_of`, `one_of`, conflicts, `essential` | Members advertise capabilities the federation forbids (for example implicit grant or shared secrets) |
| Trust marks: issuer authorisation, subject, expiry | Self-awarded or transferred certification marks |
