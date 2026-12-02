# ADR-001: Keycloak as the reference identity provider for laboratories and the CIAM reference implementation

| Field | Value |
|---|---|
| Status | Accepted (Chapters 4 and 57) |
| Date | 2026-11-12 |
| Decided in | Chapter 4 (labs), confirmed in Chapter 57 (platform) |
| Enterprise One elements | C-03, C-06, C-07, C-17 |

## Context

The book needs one identity provider that readers can run locally in containers, that implements the protocols taught (OIDC, OAuth 2.0 extensions, SAML 2.0, WebAuthn, identity brokering, token exchange), and whose configuration can be shown in full. Enterprise One additionally needs a CIAM platform for two million customers and a broker for 500 partners.

## Problem statement

Which identity provider is used (a) in laboratories and (b) as the reference implementation of the customer identity plane and partner broker?

## Requirements

1. R1 — Runs locally in containers without licences or cloud accounts.
2. R2 — Implements OIDC, OAuth 2.0 with PKCE, PAR and DPoP, SAML 2.0, WebAuthn/passkeys, identity brokering and token exchange.
3. R3 — Configuration is inspectable and reproducible as code (exportable realm configuration, operator or Terraform provider).
4. R4 — Actively maintained with a published security-fix process.
5. R5 — Does not become a product endorsement; protocol behaviour must be portable to other IdPs.
6. R6 — Suitable to illustrate production concerns (clustering, database, high availability, upgrades).

## Options considered

| Option | R1 | R2 | R3 | R4 | R5 | R6 |
|---|---|---|---|---|---|---|
| A — Keycloak (open source, CNCF incubating) | Yes | Yes (some features versioned or preview — verify per lab) | Yes (realm export, operator, Terraform provider) | Yes (frequent releases; only latest minor supported) | Neutral if protocol-first teaching | Yes |
| B — Commercial cloud IdP (workforce or CIAM SaaS) | No (account required) | Varies | Partial | Yes | Risk of vendor-specific teaching | Operated by vendor |
| C — Spring Authorization Server | Yes | Partial (authorization server only; no SAML IdP, no brokering UI) | Yes (code) | Yes | Yes | Library, not a product |
| D — Several IdPs in different chapters | Partial | Yes | Varies | Varies | Yes | Fragmented labs |

## Decision

Use **Keycloak** as the reference IdP for laboratories and for the CIAM and broker reference implementation (option A). Use **Microsoft Entra ID** as the Enterprise One workforce IdP in architecture narrative and in cloud labs where an Entra tenant is optional. Use **Spring Authorization Server** where a chapter needs to show authorization-server internals in code (Chapters 13–15).

## Rationale

Keycloak alone satisfies R1–R4 and R6. R5 is met by the editorial rule that every lab teaches protocol messages first and Keycloak configuration second, and every lab chapter includes a note on how the same behaviour is configured in other IdPs.

## Security implications

Keycloak releases security fixes frequently and supports only the latest minor version; labs pin a version and the reference implementation must include an upgrade process. Some capabilities used by the book (for example OID4VCI) are marked experimental in Keycloak and must be labelled as such.

## Operational implications

The reference implementation must cover clustering, database backing, cache configuration, upgrade cadence and zero-downtime patching (Ch 60).

## Cost implications

No licence cost for labs; production cost is engineering and operations effort rather than licences.

## Alternatives rejected

Option B fails R1 and risks vendor-specific teaching. Option C does not cover SAML, brokering or WebAuthn administration. Option D fragments the lab environment.

## Consequences

Positive: one reproducible lab IdP across Parts II–IX. Negative: readers on other IdPs must translate configuration; mitigated by protocol-first presentation. Follow-up: ADR-004 (separate identity planes) and ADR-019 (CIAM multi-region topology).

## References

`STANDARDS_CATALOGUE.md` §2.1–2.3; `labs/LAB_STRATEGY.md` §2.
