# ADR-019: CIAM multi-region topology

| Field | Value |
|---|---|
| Status | Accepted (Chapter 60, 2026-11-24; independent review passed 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 60 |
| Enterprise One elements | C-03, C-04, C-26, E1-A2, LF-09 |

## Context

C-03 serves 2,000,000 customers in two AWS Regions (E1-A2); ENTERPRISE_ONE §12 left active-active vs active-passive open. Peak ~60 authentications/s sustained, ~250/s burst (§1.3, illustrative).

## Options considered

1. Active-passive, signing keys only in Region A. 2. Active-passive, a published signing key per Region, asynchronous session replication. 3. Active-active with replicated sessions and capacity for a re-authentication storm.

## Decision

Option 3 for the token and session tier, with a published, Region-local signing key per Region (both in the JWKS), asynchronous replication of the credential store with conflict rules, and capacity sized for a 30-minute re-authentication of daily active users (Lab 45 capacity test).

## Rationale

Option 1 cannot issue tokens after failover (Lab 45). Option 2 loses in-flight sessions and depends on a correct failover decision under pressure. Payments availability obligations (E1-A1) justify the cost of option 3.

## Consequences

Two keys trusted by every relying party; key compromise in one Region requires removing only that key; data residency of the credential store must allow replication; cost roughly doubles the C-03 tier.
