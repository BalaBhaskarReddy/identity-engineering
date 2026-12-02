# ADR-017: Continuous access evaluation via SSF/CAEP across IdPs and SaaS

| Field | Value |
|---|---|
| Status | Accepted (Chapter 40A, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 40A (Table 40A.4; Sections 40A.7.3 and 40A.8.1); applied in 28 (Section 28.8.1) and 56 (Section 56.4.3) |
| Enterprise One elements | C-01, C-03, C-05, C-11, C-18, C-19, C-26, C-29, C-30, C-31, AZ-12, LF-03, AP-08 |

## Context

Sessions and tokens outlive the conditions under which they were issued. Examples are a leaver, a non-compliant device, a raised risk level or a revoked share. AZ-12 requires sessions to be re-evaluated continuously. AP-08 requires relevant identity events to be shared through the Shared Signals Framework (SSF).

## Decision

- **Topology:** the hub C-30 runs inside the enterprise, highly available in two Regions. It fans events out and translates subjects. Point-to-point streams are used only where a single vendor is involved.
- **Transmitters into the hub:** C-01, C-03, C-11, C-31, C-05 and C-29.
- **Receivers:** C-19, C-18, the customer BFFs, eight SaaS tenants and two partner applications (counts illustrative; Section 40A.8.1).
- **Streams:** one per receiver. External receivers use `default_subjects: NONE`. C-11 adds a subject when it provisions the identity to the receiver and removes it at deprovisioning.
- **Delivery and subjects:** push where the receiver can expose an endpoint, poll behind strict firewalls. Subjects are `iss_sub` internally, the vendor's account key externally, and complex subjects for device and session events (Table 40A.4).
- **Management API:** OAuth with asymmetric client authentication.
- **Events:**
  - CAEP `session-revoked`, `credential-change`, `device-compliance-change`, `risk-level-change` and `assurance-level-change`.
  - RISC `account-disabled`, `account-enabled`, `account-purged`, and `credential-compromise` for customers.
  - Leavers get both CAEP and RISC events.
  - The stream also carries an Enterprise One-defined key-revoked event, which is not a CAEP event type (Section 56.4.3; ENTERPRISE_ONE §13).
- **Keys:** the hub signs with keys in KMS (C-26), rotated with overlap, and publishes its JWKS.

## Rationale

SSF is the cross-vendor transport for security events. Proprietary webhooks need different formats and security for each vendor, and vendor continuous access evaluation works only inside one ecosystem (Section 40A.7.2).

## Alternatives rejected

- **Proprietary webhooks or a single vendor's continuous access evaluation.**
- **SSF for provisioning:** SCIM covers it (Chapter 19).
- **SSF for high-volume telemetry:** that belongs in C-38 and C-29.

## Consequences

SSF is not guaranteed delivery, so bounded session and token lifetimes remain the backstop (Section 40A.7.3). A receiver that cannot act on an event gets shorter lifetimes or a PEP in front of it. The hub is a critical component and a key holder. Events about people are personal data, so a subject is added only where there is a basis for sharing it. Each stream is verified every 15 minutes.
