# ADR-006: Sender-constraining mechanism: DPoP for public clients, mTLS-bound tokens for partner M2M

| Field | Value |
|---|---|
| Status | Accepted (Chapters 14 and 34, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 14 (Table 14.5; Section 14.8.1) and Chapter 34 (Table 34.6; Section 34.8.1); applied in 20 (Table 20.4), 45 (Table 45.5) and 46 (Section 46.8.1) |
| Enterprise One elements | C-03, C-07, C-18, TB-3, TB-7, AF-04, AF-13, AP-05 |

## Context

AP-05 requires sender-constrained tokens for high-value APIs and for all partner M2M access. Whoever holds a bearer token can use it until it expires. Two binding mechanisms are available: DPoP (RFC 9449), where the client signs a proof per request, and certificate-bound tokens over mutual TLS (RFC 8705).

## Decision

- **Public clients:** the customer mobile app (AF-04) uses DPoP with a non-exportable key, in the Secure Enclave or StrongBox where available. Access tokens last five minutes, and refresh tokens are DPoP-bound and rotated (Sections 14.8.1 and 46.8.1).
- **Partner M2M (AF-13, C-07, TB-7):** tokens are mTLS-bound (`cnf` `x5t#S256`) where mTLS reaches the gateway, and DPoP-bound otherwise (Table 34.6). Clients authenticate with `tls_client_auth` or `private_key_jwt`. Tokens last five minutes.
- **Enforcement:** C-18 checks the binding of every token that carries `cnf`, and payments APIs refuse unbound tokens altogether (Section 14.8.1).
- **Bearer tokens** are used only for low-value, short-lived or internal low-risk tokens (Tables 14.5 and 34.6).

## Rationale

DPoP needs no PKI, so it suits public clients that cannot hold certificates. mTLS reuses partners' PKI and binds at the transport layer, which suits server-to-server partners and FAPI 2.0 (Table 20.4). In both walkthroughs (Sections 14.5.3 and 34.5.3), a copied token replayed from elsewhere fails the binding check.

## Alternatives rejected

- **mTLS for the mobile app:** puts client certificates on customer devices.
- **DPoP for all partners:** discards their existing PKI and adds per-request signing.
- **Bearer tokens for partners:** contradicts AP-05.

## Consequences

C-18 keeps a DPoP `jti` replay cache and checks `htu` and `ath`. mTLS must reach the gateway end to end, because a load balancer that terminates it breaks bound tokens (Table 34.5). The partner CA trust store stays separate from the internal one (Section 34.8.1). Sender-constraining confines on-device malware to the device but does not stop it, so step-up and risk scoring remain (Section 14.5.3, failure branch 2). Web banking keeps tokens out of the browser altogether (ADR-021).
