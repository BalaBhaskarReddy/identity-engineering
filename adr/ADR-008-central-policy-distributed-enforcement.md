# ADR-008: Centralized vs distributed authorization; PDP deployment topology

| Field | Value |
|---|---|
| Status | Accepted (Chapter 27, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 27 (Sections 27.4.3, 27.4.7 and 27.8.1; Tables 27.2 and 27.4); placements from Chapter 26 (Table 26.2) |
| Enterprise One elements | C-14, C-15, C-16, C-18, C-19, C-21, C-29, C-38, AZ-01, AZ-02, AZ-06, AP-06, AP-07, AP-08 |

## Context

AP-06 sets the principle of central policy with distributed enforcement. This ADR records how Enterprise One applies it: where policy is authored, where it is evaluated, how enforcement points (PEPs) call decision points (PDPs), and what happens when no decision is available.

## Decision

- **Authoring is central.** The PAP (C-14) publishes signed bundles. Each PDP verifies bundle signatures against pinned keys, rejects older revisions (anti-rollback) and reports the revision it runs (Section 27.4.3).
- **Evaluation is distributed.** C-15 runs as replicas, either sidecars or node-local daemons, all with the same AuthZEN API. C-16 serves relationships as a policy information point (Section 27.8.1). The hottest paths embed the engine as a library with the same bundles (Section 27.7.3).
- **Enforcement is layered** (Figure 27.1). C-18 handles coarse admission (AZ-01), C-19 fronts workforce applications, the mesh C-21 decides workload to workload (AZ-06), and services make object-level decisions with the PDP (AZ-02).
- **Interface:** AuthZEN for PDP calls over the network, library calls for in-process engines (Table 27.4).
- **Fail modes:** the default is local fallback to the last good bundle, with a maximum bundle age of 24 hours. After that, payment and privileged routes fail closed. Writes and payments always fail closed, and customer views degrade to reads (Tables 27.2 and 27.4; AP-07).
- **Caching:** inputs are cached by default. Decisions are cached only for low-risk reads, with short lifetimes.
- **Evidence:** every PEP and PDP sends decision records to C-38 and on to C-29 (AP-08).

## Rationale

Each decision is made where the facts are (Section 27.7.2). The gateway has no knowledge of objects, which is the classic cause of BOLA. A central PDP fleet on every call would couple latency and availability to one service.

## Alternatives rejected

- **Authorization embedded in each service:** loses consistency and evidence.
- **Gateway-only authorization:** cannot make object-level decisions.
- **The mesh as the user-to-object PEP.**
- **A network PDP call on every high-volume read** (Section 27.7.3).

## Consequences

Bundle distribution and bundle age must be monitored. All layers must canonicalise paths and identifiers in the same way and propagate the same subject (Section 27.4.7). Each PIP grant widens the PDP's blast radius, so PDP service identities get read-only, field-limited access. Engine choice per decision class is ADR-009.
