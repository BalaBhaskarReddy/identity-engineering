# ADR-002: OpenID Connect as the default federation protocol; SAML 2.0 retained where OIDC is not supported

| Field | Value |
|---|---|
| Status | Accepted (Chapters 16 and 17) |
| Date | 2026-11-12 |
| Decided in | Chapters 16 and 17 |
| Enterprise One elements | C-01, C-03, C-06, AF-01, AF-02, AF-06 |

## Context

Enterprise One has 300 internal applications, many SaaS applications, and 500 partners. Some applications and many partner IdPs support only SAML 2.0; modern applications, mobile apps and APIs use OAuth 2.0 and OpenID Connect.

## Problem statement

Which federation protocol should new integrations use by default, and what is the policy for SAML?

## Requirements

1. R1 — Support browser, native mobile and API-centric applications.
2. R2 — Align with current security best practice (sender-constrained tokens, PAR, FAPI 2.0 for high-value APIs).
3. R3 — Interoperate with partner IdPs that support only SAML.
4. R4 — Minimize attack surface from complex parsing and signature handling.
5. R5 — Support logout and session-change propagation.

## Options considered

1. **OIDC default, SAML by exception** — new integrations use OIDC; SAML is permitted for applications or partners that cannot support OIDC, terminated at the broker where possible.
2. **SAML default** — continue the historical enterprise default.
3. **Protocol-neutral** — application teams choose.

## Decision

Option 1. OIDC (with OAuth 2.0 for API access) is the default for all new integrations. SAML 2.0 remains supported for existing applications and for partner IdPs; partner SAML is terminated at the federation broker, which issues OIDC to internal applications.

## Rationale

OIDC serves R1 natively (native apps and APIs), shares the OAuth security extension ecosystem (R2), and its JOSE-based assertions avoid XML Signature canonicalization and wrapping pitfalls (R4). Brokering preserves R3. Logout is imperfect in both protocols; OIDC back-channel logout and Shared Signals (CAEP) provide the better path for R5.

## Security implications

SAML integrations retain XML signature-wrapping and key-management risks; they require hardened libraries, strict schema validation and monitoring (Ch 12, 54). Brokering concentrates trust in the broker, which becomes a high-value target (TB-7) and must be protected accordingly.

## Operational implications

A migration backlog of SAML applications is maintained; the broker requires high availability and metadata lifecycle management.

## Cost implications

Migration effort for SAML-only internal applications; no licence change assumed.

## Alternatives rejected

Option 2 fails R1 for native and API clients and increases R4 exposure. Option 3 produces inconsistent security baselines and duplicated integration effort.

## Consequences

Follow-up decisions: ADR-011 (broker architecture), ADR-005 (token formats), ADR-021 (SPA sessions).

## References

SAML 2.0; OpenID Connect Core 1.0; RFC 9700; SP 800-63C-4 (see `STANDARDS_CATALOGUE.md`).
