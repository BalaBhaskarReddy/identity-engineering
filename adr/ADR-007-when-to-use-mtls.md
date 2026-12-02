# ADR-007: When Enterprise One uses mTLS (and when it does not)

| Field | Value |
|---|---|
| Status | Accepted (Chapter 31, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 31 (Table 31.5; Sections 31.7.3 and 31.8.1); applied in 34 (Section 34.8.1) and 36 (Section 36.8.1) |
| Enterprise One elements | C-18, C-21, C-22, C-24, C-25, C-26, C-28, TB-3, TB-4, TB-7, AF-11, AF-12, AF-13 |

## Context

Mutual TLS authenticates both peers with certificates. It is often mistaken for authorization. Chapter 31's correction is that a successful handshake proves only that the peer holds a key certified by a trusted CA: it says nothing about what the peer may do. Enterprise One runs a private PKI (C-25) with an offline root in the on-premises HSM pair (C-26).

## Decision

Enterprise One uses mTLS in these places:

- **East-west service calls (AF-12):** terminated at the mesh (C-21) with X.509-SVIDs from SPIRE (C-22, ADR-003), STRICT mesh-wide (Table 31.5; Section 36.8.1).
- **Partner systems (AF-13, TB-7):** terminated at the gateway C-18 (Table 31.5). Partner certificates come from each partner's own issuing CA and sit in a partner trust store that is separate from the internal one. Tokens are bound to the certificate (ADR-006).
- **Devices:** TPM-backed certificates from a device issuing CA that issues for client authentication only (Section 31.8.1).
- **On-premises workloads calling AWS (AF-11):** IAM Roles Anywhere with its own trust anchor (C-24).

Enterprise One does not use mTLS in these cases (Section 31.7.3):

- **As authorization.** The decision is made on the certificate's SAN or SPIFFE ID by explicit policy in the mesh, the service or the PDP.
- **For people in browsers.** People use passkeys (ADR-014).
- **With public Web PKI roots** for internal client authentication.
- **Where a platform token suffices,** such as workload federation into a cloud provider (Chapter 33).

Certificate parameters (Table 31.5): a two-tier hierarchy. Leaf lifetimes are hours for SVIDs, 30 days for services and one year for TPM-backed devices with CRLs. Keys are ECDSA P-256 today.

## Rationale

Short-lived certificates remove most of the dependence on revocation. Every hop that terminates TLS loses the peer's identity, so termination happens at the mesh for east-west traffic and at the gateway for partners.

## Alternatives rejected

- **Pre-shared keys or bearer tokens between services:** they do not scale to thousands of peers and do not prove possession across a handshake (Section 31.7.2).
- **Raw public keys (RFC 7250):** used only between peers provisioned together; elsewhere they mean building a separate key distribution (Sections 31.7.2 and 31.7.3).

## Consequences

The gateway forwards the verified client identity over the mesh (Section 34.5.3). Certificate expiry (R-12) depends on automation: cert-manager (C-28), SPIRE and ACME. Internal mTLS adopts hybrid key agreement in ADR-020 wave 1.
