# ADR-010: Cloud identity across AWS accounts and other clouds

| Field | Value |
|---|---|
| Status | Accepted (Chapter 58, 2026-11-24; independent review passed 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 58 (with 33) |
| Enterprise One elements | C-01, C-09, C-10, C-23, C-24, C-33, TB-5, AF-07, AF-10, AF-11, AF-14, AZ-07 |

## Context

Enterprise One runs multiple AWS accounts under AWS Organizations and uses Azure and Google Cloud for specific workloads (analytics export, a SaaS integration).

## Decision

Humans reach every cloud through C-01: AWS through IAM Identity Center (C-09), Azure natively in the Entra tenant, Google Cloud through Workforce Identity Federation trusting C-01. Workloads never hold cloud keys: EKS Pod Identity (IRSA only where required), IAM Roles Anywhere on premises, CI OIDC federation with exact subject conditions, and for cross-cloud access Entra federated identity credentials and Google Workload Identity Federation trusting the workload's Kubernetes or AWS identity. Organisation guardrails: SCPs and RCPs in AWS; policy-based key-creation bans in Azure and Google Cloud. Privileged cloud roles only through C-13 (AF-07).

## Rationale

One human identity and one lifecycle (FS-01, FS-08) for every cloud; no static keys to leak (AP-04; Snowflake 2024 and CircleCI 2023 show what leaked static credentials cost).

## Consequences

Each cloud's federation conditions must be exact (Lab 42 RA-20…RA-23); a C-01 outage affects human access to all clouds, so break-glass accounts exist per cloud (Chapter 60).
