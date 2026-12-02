# ADR-011: Federation broker architecture for 500 partners; evaluation of OpenID Federation

| Field | Value |
|---|---|
| Status | Accepted (Chapters 17 and 20, recorded 2026-11-24) for the broker architecture and membership of the national financial federation; OpenID Federation for the bilaterally onboarded partners Proposed — see Consequences |
| Date | 2026-11-24 |
| Decided in | Chapter 17 (Table 17.5; Sections 17.7.3 and 17.8.1) and Chapter 20 (Table 20.4; Sections 20.7.3 and 20.8.1); broker scope fixed by ADR-004 |
| Enterprise One elements | C-01, C-06, C-26, C-37, TB-7, AF-06, AZ-10, LF-08, AP-02, R-05 |

## Context

Users at 500 partner organisations sign in to Enterprise One's partner portals. Bilateral federation between every partner IdP and every application grows as n × m relationships. ADR-004 places the broker C-06 in front of partners only. ENTERPRISE_ONE §12 lists "OpenID Federation for partner trust at scale vs bilateral metadata" as open.

## Decision (accepted)

1. **Hub and spoke.** The Keycloak broker realm C-06 is the only entry point for partner identities. It translates every partner protocol to OIDC for internal applications. Each partner's configuration is kept as code: verified domains, metadata URL and signature checks, attribute release, role allowlist, `acr` cap, IdP-initiated policy and contacts. The target is FAL2 (Section 17.8.1).
2. **Accounts.** SCIM is used where deprovisioning must be immediate, and JIT provisioning only for low-risk portals. Accounts are linked by (issuer, subject), only by the user and with dual authentication. Sign-in is SP-initiated, with IdP-initiated sign-in per partner on request. Partner assurance is capped per partner, with local step-up for high-value actions (Table 17.5).
3. **Strategic SaaS** federates bilaterally with C-01 rather than through the broker (Section 17.7.3).
4. **Ecosystem membership.** Enterprise One joins a national financial federation as a leaf under its banking association's intermediate. C-06 resolves trust chains and caches them until they expire. New deployments use OpenID Federation 1.1. Trust marks are certification signals, not authorization. Federation entity keys are distinct from token-signing keys and are held in C-26 (Table 20.4; Section 20.8.1).

## Rationale

The broker keeps 500 external IdPs away from internal applications and gives Enterprise One a single cut point. Disabling a partner IdP at C-06 is the fastest containment lever (Chapter 56).

## Alternatives rejected

- **Guest accounts in the workforce directory:** puts partners in the workforce breach domain (AP-02).
- **Local accounts per partner user:** duplicates credentials.
- **A broker in front of a handful of strategic SaaS applications** (Section 17.7.3).
- **Multilateral federation without an operator Enterprise One trusts.**

## Consequences

The broker is tier 0, with hardened administration, its own key custody and change control (Section 17.3.3), and a broker outage takes down every federated application, so Table 17.4 makes an active-active broker the mitigation. **Open (Proposed):** Chapter 20 recommends OpenID Federation for dynamic, multi-party ecosystems with an operator, and bilateral metadata for a handful of partners (Section 20.7.3). Neither chapter decides which side of that line Enterprise One's 500 bilaterally onboarded partners fall on. ENTERPRISE_ONE §12 and Table 64.5 keep the question open. Until it is decided, those partners keep per-partner metadata at C-06.
