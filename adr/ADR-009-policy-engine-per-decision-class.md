# ADR-009: Policy engine selection per decision class (OPA, Cedar, ReBAC store)

| Field | Value |
|---|---|
| Status | Accepted (Chapter 26, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 26 (Table 26.4; Sections 26.7.3 and 26.8.1); applied in 27 (Section 27.8.1) |
| Enterprise One elements | C-14, C-15, C-16, C-18, C-21, C-26, AZ-02, AZ-03, AZ-10, AP-06 |

## Context

Under ADR-008, decisions are evaluated by C-15 replicas and by C-16. No single engine is best for every decision class. Rule engines handle conditions and relationship engines handle graphs, and among rule engines, analysability and generality pull in different directions.

## Decision

- **Cedar** for application authorization that needs analysis, such as AZ-02 in new Java and Rust services. It runs as in-process libraries. Cedar is the primary engine (Section 27.8.1).
- **OPA/Rego** as sidecars for existing services and for gateway and mesh integration through `ext_authz` (C-18, C-21). OPA is also used where one engine serves admission control or infrastructure-as-code checks, or where policies need arbitrary JSON data.
- **OpenFGA (C-16)** for relationship decisions: AZ-03 sharing and AZ-10 partner delegated administration, queried as a policy information point or directly. Thresholds, AAL, risk and amounts stay in a rule engine.
- **One interface:** both rule engines sit behind the same AuthZEN-shaped API. Bundles are signed with a KMS-held key (C-26) and verified against pinned keys.
- **Operation:** Enterprise One runs the engines itself (Section 26.8.1). Versions are pinned and new releases evaluated monthly. Upgrades are staged through non-production against shared decision tables, and security releases are fast-tracked (Table 26.4).

## Rationale

Cedar's schema validation and analysis tools can answer "can this policy ever permit X?", which auditors of payment policy ask. Rego's general-purpose power makes that question hard to answer (Section 26.7.3). Shipping a household-and-adviser graph into every bundle does not scale and goes stale, so global graphs belong in a relationship store.

## Alternatives rejected

- **One rule engine for everything:** Cedar is outside its design for admission control, and Rego cannot answer the analysis question.
- **Hand-written authorization libraries:** every team re-implements combining, defaults and logging (Section 26.7.2).
- **A rule engine for large relationship graphs**, or a relationship engine for attribute rules.

## Consequences

Running two rule engines is safe only with a common decision table that both must pass. Cedar's skip-on-error behaviour can turn an erroring `forbid` into a silent permit. CI must therefore enforce schema validation, and diagnostics must alert on evaluation errors, before any `forbid` over optional attributes is deployed (Section 26.7.3; Lab 14). The platform security team tracks advisories for OPA, Cedar and OpenFGA.
