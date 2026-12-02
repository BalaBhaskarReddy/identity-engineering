# ADR-014: Passkey strategy: synced passkeys for customers, device-bound for workforce, attestation policy

| Field | Value |
|---|---|
| Status | Accepted (Chapter 8, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 8 (Table 8.5; Sections 8.4.5 and 8.8.1); ENTERPRISE_ONE §5 |
| Enterprise One elements | C-01, C-03, C-05, C-08, TB-2W, TB-2C, TB-8, AF-04, AF-05, AZ-13, AP-03 |

## Context

AP-03 makes phishing-resistant authentication the default for the workforce, mandatory for privileged access, and offered to customers. ENTERPRISE_ONE §5 sets the targets: device-bound passkeys for employees, hardware security keys and AAL3 for privileged roles, and synced passkeys preferred for 2,000,000 customers.

## Decision

Section 8.8.1:

- **Customers (C-03, TB-2C):**
  - Keycloak's WebAuthn Passwordless Authenticator, with RP ID `enterprise-one.example`, `attestation: none` and user verification required.
  - Synced passkeys are accepted at AAL2.
  - Country brand sites use related origin requests rather than separate RP IDs.
  - Password plus OTP remains as a fallback during migration, with conditional mediation offering passkeys first.
  - Payment step-up asks for a passkey assertion with user verification (AF-05).
- **Workforce (C-01, TB-2W):** device-bound passkeys in the platform authenticator of managed devices for all staff. They replace push approval as the default.
- **Privileged administration (TB-8) and payment approval at or above 25,000 EUR (AZ-13; illustrative threshold):** device-bound, FIPS-validated security keys. Their `enterprise` or `direct` attestation is checked against an allow-list of AAGUIDs. Every administrator holds two keys.
- **Attestation policy:** `none` for consumers. Attestation is requested only where policy depends on the authenticator model, that is, for managed keys (Table 8.5).
- **Monitoring (C-05, C-08):** registrations, deletions, changes to the backup flags (BE/BS) and counter warnings are logged, and a registration immediately after account recovery raises an alert.

## Rationale

Synced passkeys typically return no attestation. Requiring it for customers would exclude users without improving phishing resistance (Section 8.4.5). On the workforce side, device-bound keys keep the credential on devices Enterprise One manages. Privileged and high-value approvals need hardware whose model can be verified.

## Alternatives rejected

- **Attestation for every user.**
- **Removing customer passwords immediately:** passwords are kept until passkey coverage is high, and the fallback is protected by step-up.
- **Hand-written relying-party code:** a maintained library is always used in production (Table 8.5).

## Consequences

The customer fallback stays phishable, which is credential debt (Table 62.3). Synced passkeys inherit the security of the sync provider. Hardware keys need logistics, and the AAGUID allow-list needs upkeep. Table 8.5's general guidance lists synced passkeys for "general staff". Enterprise One's choice of device-bound passkeys for all staff comes from Section 8.8.1 and ENTERPRISE_ONE §5.
