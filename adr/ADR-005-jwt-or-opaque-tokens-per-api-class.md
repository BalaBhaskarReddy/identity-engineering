# ADR-005: JWT or opaque access tokens per API class

| Field | Value |
|---|---|
| Status | Accepted (Chapter 45, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 45 (Table 45.5; Section 45.4.4); correction from Chapter 12A (Section 12A.7.3) |
| Enterprise One elements | C-03, C-07, C-17, C-18, AF-04, AF-13, AZ-01, AZ-02, AZ-11, AP-05 |

## Context

Enterprise One exposes about 100 external APIs (ENTERPRISE_ONE §5) to its mobile app, web banking, partners and agents. ENTERPRISE_ONE §12 left "JWT versus opaque access tokens per API class" open. Chapter 12A's correction applies: JWTs are not automatically better than opaque tokens; the right format depends on volume, revocation needs and who can read the claims.

## Decision

Table 45.5, per API class:

- **Customer reads via the app:** JWT, DPoP-bound, five-minute lifetime, validated locally.
- **Customer payments:** JWT with RAR, DPoP-bound, introspected at C-03 on execute.
- **Partner APIs (AF-13):** opaque, mTLS-bound, introspected.
- **Internal service-to-service:** transaction tokens from C-17 (Chapter 30), not user access tokens.
- **Agent tool calls:** exchanged, audience-bound JWTs carrying the delegation chain in `act` (ADR-015).

Introspection results are cached for at most 30 seconds and never beyond `exp` (Section 45.4.4).

## Rationale

Customer reads reach about 8,000 requests per second at peak (illustrative), so local validation is what scales. Payments add an online revocation check where it matters, at the moment of execution. Partners must not see claims, and a terminated contract must end access in seconds, not at `exp` (Section 45.7.3).

## Alternatives rejected

- **JWT everywhere:** partner revocation waits for `exp`, and claims leak to partners.
- **Opaque everywhere:** the authorization server is on the path of every customer read.
- **OAuth access tokens for every internal hop:** adds an AS dependency without adding information; SVIDs and transaction tokens are used instead (Section 45.7.3).

## Consequences

C-03 and C-07 run introspection endpoints sized for payment executions and partner traffic. For customer reads, revocation lag is bounded by the five-minute lifetime. C-18 keeps one validation configuration per issuer and API class (Section 45.8.1). Chapter 34's partner walkthrough (Section 34.5.3) follows this decision: opaque, mTLS-bound tokens introspected at the gateway. This ADR records Table 45.5, which closes the §12 item.
