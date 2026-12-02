# ADR-003: Workload identity foundation — SPIFFE/SPIRE for service identity, cloud-native federation for AWS access

| Field | Value |
|---|---|
| Status | Accepted (Chapter 32, 2026-11-23) |
| Date | 2026-11-12 |
| Decided in | Chapters 32 and 33; applied in Chapter 59 |
| Enterprise One elements | C-21, C-22, C-23, C-24, TB-4, TB-5, AF-09–AF-12 |

## Context

Enterprise One runs 200 microservices on several EKS clusters plus on-premises workloads. Services authenticate to each other, to AWS APIs, to on-premises systems and to partners. The architecture principle AP-04 forbids long-lived workload credentials where an attested short-lived alternative exists.

## Problem statement

What is the source of workload identity for service-to-service authentication, and how do workloads obtain AWS credentials?

## Requirements

1. R1 — Short-lived, automatically rotated credentials with no secrets in images or manifests.
2. R2 — Identity established by attestation of the runtime environment.
3. R3 — A single identity namespace across EKS clusters and on-premises workloads.
4. R4 — Interoperability: X.509 for mTLS and JWT for application-layer use.
5. R5 — Native, supported path to AWS APIs.
6. R6 — Ability to federate with partner trust domains in future.

## Options considered

1. **SPIFFE/SPIRE for service identity + EKS Pod Identity (IRSA where required) and IAM Roles Anywhere for AWS access.**
2. **Cloud-native only:** Kubernetes service account tokens and EKS Pod Identity everywhere; mesh-issued certificates (Istio CA) for mTLS.
3. **Mesh-only identity:** Istio CA identities for all service-to-service traffic; no separate identity system.

## Decision

Option 1, with one production trust domain (`prod.enterprise-one.example`) spanning production clusters and a separate non-production trust domain. Istio is configured to consume SPIRE-issued identities rather than its built-in CA. AWS access uses EKS Pod Identity on EKS and IAM Roles Anywhere for on-premises workloads, both anchored to the same organizational PKI where applicable.

## Rationale

SPIRE meets R1–R4 and R6 across heterogeneous platforms (EKS and on-premises), which option 2 does not (R3). Option 3 ties identity to the mesh and leaves non-mesh workloads without identity. AWS-native mechanisms satisfy R5 better than generic federation and avoid managing an OIDC trust per workload.

## Security implications

SPIRE server and its upstream CA become critical trust anchors (TB-9); compromise allows workload impersonation across the trust domain. Mitigations: HA SPIRE with an HSM/KMS-backed upstream authority, restricted registration API, audit of registration entries, short SVID TTLs. A single trust domain across production clusters widens blast radius relative to per-cluster domains; this trade-off is re-evaluated in Chapter 32.

## Operational implications

SPIRE requires HA deployment, datastore operations, registration-entry automation from deployment pipelines, and monitoring of SVID issuance and rotation failures. Two identity systems (SPIFFE IDs and AWS IAM roles) must be mapped consistently.

## Cost implications

Operational effort for SPIRE; no licence cost. AWS Private CA cost if used as upstream authority.

## Alternatives rejected

Option 2: cannot give on-premises workloads the same identity namespace; ties identity to Kubernetes. Option 3: identity limited to meshed workloads; mesh CA not designed as an enterprise identity authority.

## Consequences

Follow-up: ADR-012 (mesh data plane), ADR-010 (cross-account identity), ADR-007 (mTLS policy). Chapter 32 decides single vs per-cluster trust domains with nested SPIRE servers.

## References

SPIFFE standards; SPIRE documentation; IETF WIMSE architecture draft (work in progress); AWS EKS Pod Identity and IAM Roles Anywhere documentation.

## Decision record (Chapter 32, 2026-11-23)

One production trust domain (`prod.enterprise-one.example`) with a root SPIRE server pair in the platform cluster, chained to the services issuing CA (key in KMS/HSM), and nested SPIRE servers in `prod-a` and `prod-b`; `k8s_psat` node attestation on EKS and `tpm_devid` on-premises; `nonprod.enterprise-one.example` separate and never federated into production; partner trust domains federated one-way with `https_spiffe` and explicit authorization of foreign SPIFFE IDs. AWS access: EKS Pod Identity by default, IRSA where required, IAM Roles Anywhere on-premises (Chapter 33).
