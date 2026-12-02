# Lab 20 — A certificate authority laboratory: root, issuing CA, CSR profiles, CRL and OCSP

**Chapter:** 31 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, cryptography 50.0.1, OpenSSL 3.0.13 CLI for cross-checks; 11 tests pass.

**Deviation from the lab plan (recorded):** the plan named step-ca or an OpenSSL CA. step-ca could not be downloaded in the authoring environment, so the CA is built with the maintained Python `cryptography` library (no hand-rolled cryptography), and every path-validation and OCSP result is cross-checked with the real `openssl verify` and `openssl ocsp` commands. Keys are generated at test time into a temporary directory; no private key is stored in the repository.

## 1. Objective

- Build an offline-style root (pathLen 1) and an issuing CA (pathLen 0, CRL and OCSP pointers); optionally a name-constrained CA.
- Issue from CSRs under **profiles** (`server` 90 days, `client` 30 days, `workload` 1 day): EKU and lifetime fixed by the profile, SANs checked against the registration's allowed suffix, requested extensions such as `cA` ignored.
- Validate chains with the RFC 5280 verifier in `cryptography`, then check revocation explicitly against CRLs.
- Publish CRLs and answer OCSP requests with nonces; reject stale, replayed or foreign responses.

## 2. Structure and commands

```text
lab-20-ca-pki/
├── Makefile
├── README.md
├── src/ca.py          make_root, make_intermediate, make_csr, sign_csr (profiles), revoke, issue_crl,
│                      ocsp_respond/ocsp_request/check_ocsp, validate_chain, x5t_s256, pki()
└── tests/test_ca.py   11 tests, cross-checked with openssl verify / openssl ocsp
```

```sh
cd labs/lab-20-ca-pki
make test       # Ran 11 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Valid chain accepted by both validators | The lab's validator disagrees with OpenSSL |
| Expired certificate rejected | Lifetimes are not enforced |
| Client certificate rejected as server (EKU) | Any certificate from the CA can impersonate a server |
| Host name mismatch rejected | Any valid certificate is accepted for any name |
| Missing intermediate / untrusted root rejected | Chains are accepted without a trust anchor |
| Sub-CA below pathLen 0 rejected | A compromised issuing CA can create more CAs |
| Name outside a constrained CA rejected | A CA operator's mistake becomes a trusted certificate |
| CSR outside allowed names, too long, or without SAN refused; requested `cA` ignored | The CSR, not the CA, decides what is issued |
| Revoked certificate rejected; CRL past nextUpdate treated as unknown | Revocation silently ignored |
| OCSP: good and revoked answers; nonce mismatch and stale response rejected; openssl verifies the response | Replayed or forged status accepted |

## 4. Limits

One process; keys unencrypted in a temporary directory (lab only; production keys live in an HSM or KMS, Chapter 35); the OCSP responder signs with the CA key (no delegated responder); no CRL partitioning, delta CRLs or Certificate Transparency.
