# ADR-013: Secrets management: AWS Secrets Manager, Vault/OpenBao, External Secrets Operator

| Field | Value |
|---|---|
| Status | Accepted (Chapter 35, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 35 (Table 35.4; Sections 35.7.3 and 35.8.1); project decision D5 (`PROGRESS.md` §3) |
| Enterprise One elements | C-23, C-26, C-27, C-28, C-33, TB-9, AP-04, AP-09, R-06 |

## Context

AP-04 removes long-lived workload credentials wherever a platform-attested alternative exists (ADR-003, ADR-010). What remains still needs a store: database credentials, partner keys and legacy secrets. Project decision D5 (2026-11-12) made AWS Secrets Manager primary in AWS, with Vault in labs and a note on OpenBao compatibility.

## Decision

- **Eliminate first.** A store is for what cannot be federated (Section 35.7.3).
- **AWS workloads:** AWS Secrets Manager (C-27), with rotation functions for RDS and partner keys.
- **On premises and in labs:** OpenBao, for dynamic credentials.
- **Kubernetes distribution:** high-value credentials, such as payment and signing credentials, are read directly or through a CSI driver using workload identity. The External Secrets Operator (ESO) is used only for low-risk convenience secrets. Access is by workload identity only.
- **Static or dynamic:** dynamic credentials wherever the target supports user creation. Otherwise, rotated static credentials, with alternating users or dual secrets for anything whose consumers cache it.
- **Rotation:** on a schedule, and also on owner change, leak or incident.
- **CI/CD (C-33):** OIDC federation, environment-scoped secrets, pinned actions, and no secrets for pull requests from forks.
- **Inventory:** every secret has an entry in the NHI inventory with owner, consumers, rotation method and last rotation.

Key custody (KMS by default, HSM for offline roots and regulatory needs; Table 35.4) is recorded in ADR-022.

## Rationale

ESO copies secrets into Kubernetes Secrets, which widens exposure to etcd, to every principal that can `get` or `list` Secrets in the namespace, and to the node. Encrypted files in Git turn rotation into a commit and a redeploy. Rotating on a schedule before consumers can survive it causes outages, and outages end rotation programmes (Section 35.7.3).

## Alternatives rejected

- **SOPS or sealed secrets for credentials.**
- **ESO for high-value secrets.**
- **Single-user rotation for credentials whose consumers cache them.**
- **A dedicated HSM for every key.**

## Consequences

Two stores must be operated and audited. Consumers must re-read a secret when authentication fails. This ADR records Chapter 35's text, which differs from D5 in one respect: D5 named Vault for labs, while Chapter 35 names OpenBao for on-premises use and labs. Lab 25 implements the rotation logic in Python, because the authoring environment has no cluster (`labs/LAB_STRATEGY.md`).
