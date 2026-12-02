# ADR-020: Post-quantum migration sequencing

| Field | Value |
|---|---|
| Status | Accepted (Chapter 60A, 2026-11-24; independent review passed 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 60A |
| Enterprise One elements | C-18, C-21, C-25, C-26, C-01, C-03, C-07, C-22, AP-10 |

## Context

FIPS 203/204/205 are final (August 2024); hybrid ML-KEM key agreement for TLS 1.3 is RFC 10024 (August 2026); ML-DSA certificate identifiers RFC 9881, composite ML-DSA RFC 10073, ML-DSA for JOSE/COSE RFC 9964. FN-DSA (FIPS 206) had no public draft at research date. NIST IR 8547 deprecates quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035.

## Decision

Wave 1 (now): hybrid X25519MLKEM768 key agreement on TB-0 edge TLS and internal mTLS where libraries allow, hybrid-required on internal paths. Wave 2: long-lived trust anchors (offline root, code signing) move to ML-DSA or composite certificates once HSM firmware supports them. Wave 3: short-lived token and assertion signing (C-01, C-03, C-07, SAML) when relying-party libraries accept ML-DSA; until then classical with crypto-agile configuration. FN-DSA not used before FIPS 206 is final.

## Rationale

Harvest-now-decrypt-later threatens confidentiality of recorded traffic today; signatures are only at risk while the signed object is trusted, so short-lived tokens are last (Lab 41 classification).

## Consequences

Inventory maintained (AP-10); handshake and certificate sizes grow (Lab 41: ~11.9 kB chain); JWTs grow to ~4.5 kB with ML-DSA-65, which affects headers and cookies; HSM procurement gate.
