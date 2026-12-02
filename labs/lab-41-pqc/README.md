# Lab 41 — Post-quantum migration workbench: hybrid key agreement, an ML-DSA test PKI, ML-DSA JWS and a crypto inventory (Chapter 60A)

**Objective.** Work with the real post-quantum algorithms an identity platform will deploy: build the X25519MLKEM768 key shares and combined secret exactly as RFC 10024 lays them out; issue and validate a three-level ML-DSA X.509 chain (RFC 9881 identifiers) and compare its size with ECDSA; sign and verify ML-DSA JWS tokens (RFC 9964, AKP keys) with an algorithm allow-list; and turn a cryptographic inventory into migration waves.

**Prerequisites.** Python 3.11+, `cryptography==50.0.1` (bundles OpenSSL 4.0.2 with ML-KEM and ML-DSA), PyJWT. `make tools`. Chapters 4A, 31, 60A.

**Structure.**

| Path | Content |
|---|---|
| `src/pqc.py` | hybrid key shares and combiner; downgrade policy; ML-DSA PKI (`build_chain`, `verify_chain`, `chain_bytes`); RFC 9964 JWS (`akp_jwk`, `jws_sign`, `jws_verify`); inventory classification and waves |
| `data/inventory.json` | Illustrative Enterprise One cryptographic inventory (11 assets) |
| `tests/test_pqc.py` | 12 tests |

**Commands.** `make tools`, `make test`, `make pki` (writes the test chain's certificates — public material only — to `.generated/`), `make clean`.

**Expected output.** `Ran 12 tests … OK`. Measured on the authoring machine: ML-DSA chain (leaf + issuing CA, as sent in TLS) 11,890 bytes vs 962 bytes for ECDSA P-256; an ML-DSA-65 JWS access token ≈ 4.5 kB vs < 400 bytes for ES256.

**Security checks.** Client 1216 and server 1120 bytes, 64-byte secret, ML-KEM secret first (`test_x25519mlkem768_sizes_and_agreement`, `test_mlkem_secret_comes_first`); tampered ciphertext yields a different secret (`test_tampered_ciphertext_gives_different_secret`); hybrid-required policy fails closed on downgrade (`test_downgrade_fails_closed_under_hybrid_policy`); wrong anchor and substituted intermediate refused; JWS algorithm comes from the key and an allow-list, never from the header.

**Limits.** No TLS handshake: Python's `ssl` module in this environment links OpenSSL 3.0.13, which has no ML-KEM; the key-share layout and combiner are reproduced with the real primitives but outside a TLS stack. No composite (RFC 10073) certificates: the library does not build them. Keys live only in memory; `make pki` writes certificates, never private keys.

**Cleanup.** `make clean` (removes `.generated/`).

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "OpenSSL 3.5+, hybrid groups". Algorithms and certificates are real (pyca/cryptography with OpenSSL 4.0.2); the hybrid TLS handshake is replaced by a byte-exact key-share model. Closure: run `openssl s_client -groups X25519MLKEM768` against an OpenSSL 3.5+ or 4.x server when a system OpenSSL ≥ 3.5 is available.

## Change log

- **2026-11-24 — Real hybrid handshake (LV-09).** `make tls-hybrid` (OpenSSL 3.5.9 in `alpine:3.24`, author's machine): server restricted to X25519MLKEM768; hybrid client → `Negotiated TLS1.3 group: X25519MLKEM768`, TLSv1.3, TLS_AES_256_GCM_SHA384; x25519-only client → handshake-failure alert; client with OpenSSL's default groups → X25519MLKEM768. 3/3. The in-process byte-layout model in this lab is now matched by a real TLS stack. (WSL note: the container needed `DOCKER_RUN_ARGS='--dns 1.1.1.1'` to install the OpenSSL CLI.)
