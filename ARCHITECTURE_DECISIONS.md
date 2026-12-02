# ARCHITECTURE DECISIONS — Template and index

**Status:** ACTIVE · **Version:** 0.3.0 · **Date:** 2026-12-02 (previous version archived in `archive/adr-pre-rulings-2026-12-02/`)

Architecture Decision Records (ADRs) document every major Enterprise One decision, implementing §14 of the authoring instruction. Each ADR lives in `adr/ADR-NNN-<slug>.md`. Numbers are never reused; superseded ADRs stay in place with their status updated.

---

## 1. ADR template

```markdown
# ADR-NNN: <Title>

| Field | Value |
|---|---|
| Status | Proposed · Accepted · Superseded by ADR-NNN · Deprecated |
| Date | YYYY-MM-DD |
| Decided in | Chapter NN |
| Enterprise One elements | C-xx, TB-x, AF-xx, AZ-xx |

## Context
## Problem statement
## Requirements
(Functional, security, operational, regulatory; numbered so options can be scored against them.)
## Options considered
(Each option: description, how it meets each requirement, risks.)
## Decision
## Rationale
## Security implications
## Operational implications
## Cost implications
## Alternatives rejected
(Why each was rejected.)
## Consequences
(Positive, negative, follow-up decisions required.)
## References
```

---

## 2. ADR index

ADR-001 and ADR-002 began as baseline assumptions of the reference architecture and were accepted on 2 December 2026, once the chapters listed had confirmed them. ADR-005 to 009, 011 to 018, 021 and 022 were backfilled in November 2026: each records a decision already made in the chapter or chapters shown. ADR-011 leaves one part open (OpenID Federation for bilaterally onboarded partners), and its Consequences name it.

| ADR | Title | Status | Decided in |
|---|---|---|---|
| ADR-001 | Keycloak as the reference identity provider for laboratories and the CIAM reference implementation | Accepted (Chapters 4 and 57, 2026-12-02) | 4, 57 |
| ADR-002 | OpenID Connect as the default federation protocol; SAML 2.0 retained for applications that cannot support OIDC | Accepted (Chapters 16 and 17, 2026-12-02) | 16, 17 |
| ADR-003 | Workload identity foundation: SPIFFE/SPIRE for service identity, cloud-native federation for AWS access | Accepted (Chapter 32, 2026-11-23) | 32, 33 |
| ADR-004 | Separate workforce and customer identity planes; one workforce OP, broker for partners only | Accepted (Chapter 57, 2026-11-24; independent review passed 2026-11-24) | 4, 57 |
| ADR-005 | JWT or opaque access tokens per API class | Accepted (Chapter 45, recorded 2026-11-24) | 12A, 45 |
| ADR-006 | Sender-constraining mechanism: DPoP for public clients, mTLS-bound tokens for partner M2M | Accepted (Chapters 14 and 34, recorded 2026-11-24) | 14, 34 |
| ADR-007 | When Enterprise One uses mTLS (and when it does not) | Accepted (Chapter 31, recorded 2026-11-24) | 31 |
| ADR-008 | Centralized vs distributed authorization; PDP deployment topology | Accepted (Chapter 27, recorded 2026-11-24) | 27 |
| ADR-009 | Policy engine selection per decision class (OPA, Cedar, ReBAC store) | Accepted (Chapter 26, recorded 2026-11-24) | 26 |
| ADR-010 | Cloud identity across AWS accounts and other clouds | Accepted (Chapter 58, 2026-11-24; independent review passed 2026-11-24) | 33, 58 |
| ADR-011 | Federation broker architecture for 500 partners; evaluation of OpenID Federation | Accepted (Chapters 17 and 20, recorded 2026-11-24) for the broker and national-federation membership; OpenID Federation for bilaterally onboarded partners Proposed | 17, 20 |
| ADR-012 | Service mesh data plane: sidecar vs ambient | Accepted (Chapter 36, recorded 2026-11-24) | 36 |
| ADR-013 | Secrets management: AWS Secrets Manager, Vault/OpenBao, External Secrets Operator | Accepted (Chapter 35, recorded 2026-11-24) | 35 |
| ADR-014 | Passkey strategy: synced passkeys for customers, device-bound for workforce, attestation policy | Accepted (Chapter 8, recorded 2026-11-24) | 8 |
| ADR-015 | How AI agents obtain delegated permissions | Accepted (Chapter 52, recorded 2026-11-24) | 28, 52 |
| ADR-016 | MCP gateway as the enforcement point for agent tool access | Accepted (Chapter 52A, recorded 2026-11-24) | 52A |
| ADR-017 | Continuous access evaluation via SSF/CAEP across IdPs and SaaS | Accepted (Chapter 40A, recorded 2026-11-24) | 40A |
| ADR-018 | Privileged access model: JIT elevation, AAL3, break-glass | Accepted (Chapter 43, recorded 2026-11-24) | 43 |
| ADR-019 | CIAM multi-region topology: active-active, per-Region signing keys | Accepted (Chapter 60, 2026-11-24; independent review passed 2026-11-24) | 60 |
| ADR-020 | Post-quantum migration sequencing: transport, then trust anchors, then token signing | Accepted (Chapter 60A, 2026-11-24; independent review passed 2026-11-24) | 60A |
| ADR-021 | Session architecture for SPAs: BFF as default | Accepted (Chapter 46, recorded 2026-11-24) | 46 |
| ADR-022 | Signing-key custody and rotation for IdPs | Accepted (Chapters 35, 56 and 60, recorded 2026-11-24; Keycloak issuers' keys decided 2026-12-02: key provider, recorded exception) | 4A, 35, 56, 60 |
