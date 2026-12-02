# Lab 04 — WebAuthn relying party and software authenticator

**Chapter:** 8 · **Environment:** local (L) · **Status:** validated on 2026-11-13 — Python 3.13, `cryptography` 50.0.1, 14 tests pass.

**Deviation from the lab plan (recorded):** the plan used a Java relying-party library (java-webauthn-server or webauthn4j) with a browser. This version implements the relying-party checks directly in Python against a software authenticator, so each check in the WebAuthn Level 3 verification procedure is visible and testable without a browser or hardware. It supports ES256 credentials and `none` attestation only. It is **teaching code**: production relying parties use a maintained library (Chapter 8, Section 8.10.2). Host names are illustrative; all keys are generated per run.

## 1. Objective

- Run the registration ceremony (`webauthn.create`) and the authentication ceremony (`webauthn.get`) end to end.
- Verify, in the relying party: ceremony type, single-use challenge, allowed origin, RP ID hash, user-present and user-verified flags, backup flags, the ES256 signature over `authenticatorData ‖ SHA-256(clientDataJSON)`, and the signature counter.
- Show the difference between a **device-bound** credential (BE=0, BS=0, counter increases) and a **synced passkey** (BE=1, BS=1, counter commonly 0).

## 2. Structure and commands

```text
lab-04-webauthn-rp/
├── Makefile
├── README.md
├── src/webauthn_rp.py          minimal CBOR/COSE, SoftAuthenticator, RelyingParty
└── tests/test_webauthn_rp.py   14 tests
```

```sh
cd labs/lab-04-webauthn-rp
pip install cryptography   # if not already present
make test                  # Ran 14 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Response from a look-alike origin refused | Phishing-resistance lost: the RP trusts an origin it never served |
| Authenticator offers no credential for another RP ID | Credentials usable across sites |
| RP ID hash mismatch refused | Assertions for one RP accepted by another |
| Reused challenge refused | Replay of a captured assertion |
| `webauthn.get` data in a registration refused | Ceremony confusion |
| UV flag cleared → refused when UV is required | A "something you have" check accepted where two factors were required |
| Flag changed after signing → signature invalid | Authenticator data not covered by the signature |
| Counter not increasing → warning | A cloned device-bound authenticator goes unnoticed |
| Synced passkey with zero counters → no warning | False clone alarms for synced passkeys |
| Assertion for another user's challenge refused | Credential-to-account binding missing |

## 4. Limits

No attestation verification beyond `none`, no FIDO Metadata Service lookup, no extensions, no RS256/EdDSA, no related-origin requests. A real browser also refuses an RP ID that is not a registrable suffix of the page's origin; the software authenticator models only the credential scoping.
