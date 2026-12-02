# ADR-018: Privileged access model: JIT elevation, AAL3, break-glass

| Field | Value |
|---|---|
| Status | Accepted (Chapter 43, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 43 (Table 43.4; Sections 43.4.8, 43.7.3 and 43.8.1); applied in 8 (Section 8.8.1) and 60 (Section 60.4.10) |
| Enterprise One elements | C-01, C-09, C-10, C-13, C-26, C-29, TB-8, AF-07, AZ-08, AP-03, R-08 |

## Context

About 300 privileged administrators (E1-A6) control the directory, the IdPs, AWS, clusters, databases, PAM, IGA and KMS. Standing privilege turns every administrator compromise into a control-plane compromise (R-08). ENTERPRISE_ONE §5 sets AAL3 and hardware security keys for privileged roles.

## Decision

- **Zero standing privilege** for human control-plane administrators. Every human privileged role is held as an eligibility (Section 43.8.1).
- **Activation:**
  - AAL3 from privileged access workstations (PAWs), with FIPS-validated security keys (ADR-014).
  - Control-plane roles need approval. Operational roles are self-activated with an alert.
  - Maximum durations are 2–8 hours by role (illustrative).
- **Credentials:** injected where protocols allow, and ephemeral certificates (such as SSH certificates) where supported.
- **Cloud:**
  - Native just-in-time mechanisms, orchestrated and logged by C-13. AWS permission sets are assigned through groups that C-13 toggles (C-09).
  - Session durations are no longer than the activation maximum, and a deny-policy action allows early revocation.
  - AWS root users are sealed (break-glass only).
- **Sessions:** every control-plane and production-data session is recorded, to append-only storage and signed with a KMS key. Routine roles get command allow-lists, and full shells need dual approval (Table 43.4).
- **Break-glass accounts (Section 43.4.8):**
  - Two per control plane (IdP tenant and AWS organisation), independent of the systems they recover.
  - Hardware keys and credentials sealed in two safes held by different custodians.
  - Any sign-in raises a critical alert, and every use is reviewed within 24 hours.
  - Credentials are rotated and resealed after use.
- **Emergency activation** inside C-13, for when PAM works but no approver is reachable: a one-hour grant without approval, with a critical alert and a review within 24 hours.
- **Resilience:** C-13 runs in two Regions. Because PAM is itself tier 0, break-glass stays independent of it.

## Rationale

Just-in-time eligibility removes the standing target. AAL3 on PAWs removes phishable elevation. Native cloud mechanisms keep the tooling and audit of each cloud intact (Section 43.7.3).

## Alternatives rejected

- **Standing privilege.**
- **Showing passwords to administrators.**
- **A PAM proxy in front of cloud control planes:** it breaks tooling and duplicates native audit.
- **Approval for every on-call activation:** it trains people to use break-glass.
- **Single-holder break-glass custody.**

## Consequences

Control-plane work depends on approvers being available. Recording raises storage and privacy obligations. Break-glass access is tested quarterly (Sections 43.4.8, 43.8.1 and 60.4.10; Table 60.5).
