# ADR-012: Service mesh data plane: sidecar vs ambient

| Field | Value |
|---|---|
| Status | Accepted (Chapter 36, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 36 (Table 36.3; Sections 36.7.3 and 36.8.1) |
| Enterprise One elements | C-15, C-20, C-21, C-22, TB-4, AF-12, AZ-06, AP-07 |

## Context

The mesh C-21 is Istio on every production cluster. In sidecar mode, an Envoy proxy in each pod enforces both layer-4 and layer-7 policy. In ambient mode, a per-node ztunnel carries mTLS and layer-4 authorization, and optional waypoint proxies per namespace or service enforce layer-7 policy. ENTERPRISE_ONE §12 left the choice of data plane open.

## Decision

The data plane depends on the policy each namespace needs (Table 36.3):

- **Ambient** for the channels and analytics namespaces, and in general for new namespaces whose policy is mostly layer 4.
- **Sidecar** for payments, and wherever per-pod layer-7 policy and mature tooling matter.

Table 36.3 dates the split to 2027.

Both modes share the rest of the design (Section 36.8.1):

- STRICT mTLS mesh-wide, with `allow-nothing` in every namespace.
- ALLOW policies generated from the service catalogue.
- Identities from SPIRE via SDS in trust domain `prod.enterprise-one.example` (ADR-003).
- CUSTOM `ext_authz` to the PDP C-15 for the few policies that need business context, failing closed for payments.

## Rationale

Ambient mode saves a proxy per pod where layer-4 identity rules are enough. Where most services need method, path or claim rules, every service needs a waypoint. The saving then shrinks, and the design gains a failure mode: layer-7 rules silently go unenforced on a service without a waypoint (Section 36.7.3). Payments need layer-7 rules throughout, so they keep sidecars.

## Alternatives rejected

- **Sidecars everywhere:** pays the per-pod resource cost even where layer-4 policy is enough.
- **Ambient everywhere:** payments would need a waypoint for every service.

## Consequences

The mesh runs both modes. CI flags layer-7 rules on ambient services that have no waypoint (Table 36.2), and admission policy requires either sidecar injection or ambient enrolment. Ambient components are tracked closely for advisories: ISTIO-SECURITY-2026-009 fixed ambient-mode bypasses in Istio 1.30.8 and 1.31.4 (Section 36.10.3). Object-level authorization stays in the services under either mode (ADR-008).
