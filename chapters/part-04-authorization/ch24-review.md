# Chapter 24 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 9 spec topics: ReBAC, graphs, object relationships, hierarchy, graph evaluation, Zanzibar architecture, tuples, consistency models, scaling. |
| 2 Technical accuracy | Pass (self), ◐ | Zanzibar abstract figures ✔ (C24-02); OpenFGA CNCF incubating, consistency modes, SpiceDB modes ✔ (C24-03); CVE-2024-31452 ✔ (C24-04); OpenFGA model semantics ✔ by running `fga model test` 0.9.0. ◐: Zanzibar internals and terminology (rewrite names, Leopard, Spanner, API list, §2.2), OpenFGA origin and storage back ends, Fong 2011. |
| 3 Security | Pass (self) | Threat-model Table 24.4; attack points in 24.4.2 and Figure 24.2. |
| 4 Diagrams | Pass | Mermaid 24.1 (graph) parses; interactive 24.2 (check traversal, two modes) with static table. |
| 5 Implementation | Pass | Lab 12: OpenFGA model tests 6/6 (15 checks, ListObjects 2, ListUsers 1) in the real engine; 5 Python tests incl. regression guard and teaching model of consistency tokens. Listing 24.1 verbatim. Deviation: CLI-embedded engine instead of a server. |
| 10 Independent review | **Not yet run** | — |

Probe points: CEL condition syntax and timestamp/duration parameter types; ListUsers returning usersets' members; README claim about `openfga run` memory datastore and `fga store import`.

## Independent review — disposition (v0.1.1, 2026-11-23)

Independent review: `ch24-independent-review.md` (APPROVE WITH MINOR REVISIONS; 2 Minor, 2 Nit). v0.1.0 archived in `archive/ch24-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R24-01, R24-02 | Fixed. Register C24-03 ✔ (origin corrected). |
| R24-03, R24-04 | Fixed; register C24-01, C24-02 ✔. |

Lab 12: `fga model test` 6/6 (15 checks, ListObjects 2, ListUsers 1); 5 Python tests pass. Listing 24.1 verbatim. Mermaid 1/1. No ◐ remains. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch24-v0.1.1-rules/`.

**Added or changed**

- Section 24.2.1 Where this sits: Figure 24.0, CD-5 highlight (`ch24-where`; C-16, C-15, SVC, C-03, P-CALLER, C-18, C-38) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 24.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 24.5.2 (rewritten): eight numbered steps of share, check and revoke (AZ-03): app request through C-18, can_share derived from owner written by the accounts service, consent record and conditional delegate tuple, the adviser's check by traversal with current_time, attribute rules at C-15, revocation, a post-revocation check with OpenFGA HIGHER_CONSISTENCY, records and the ListUsers review page; failure branch: the new-enemy problem under MINIMIZE_LATENCY. N.5 prose 130 → 627 words.
- Section 24.7.3 When not to use it: job-function access; context-dependent rules; small local hierarchies; a relationship store as a second source of truth; latency-critical paths without a consistency design; ad hoc tuples outside the model repository.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-18, C-38, C-29).
- **Correction of pre-existing text:** v0.1.1 Section 24.5.2 said that the sharing service stored a consistency token returned by C-16 (OpenFGA) with each revocation. OpenFGA does not return consistency tokens (it offers MINIMIZE_LATENCY and HIGHER_CONSISTENCY; tokens are under consideration); verified on openfga.dev and recorded as RESEARCH_REGISTER RR-03. The walkthrough now uses HIGHER_CONSISTENCY on shared-account paths and describes tokens as the Zanzibar/SpiceDB mechanism that Lab 12's teaching model tests.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 24.1.1 (ACLs, groups, Zanzibar) |
| Rule 1 — where to use / not use | 24.7.1 (Table 24.3); 24.7.3 |
| Rule 2 — N.2.1 Where this sits | 24.2.1, Figure 24.0 (CD-5) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 24.5.2 (rewritten) |
| Rule 3 — canonical diagrams only for architecture | Figure 24.0 only; Figures 24.1–24.2 are a graph and a stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 24.5.2 (rewritten) |
| Rule 4 — flagship scenario | None owned; FS-07 (Ch 27) referenced |
| Rule 5 — When not to use it (≥3, with alternatives) | 24.7.3 |
| Rule 5 — conditions and costs; belief corrections | RBAC-not-obsolete (Ch 22) consistent with the first item |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- The traversal in step 4 restates Figure 24.2 and Lab 12's model (delegate with not_expired condition, blocked exclusion).
- OpenFGA consistency options verified against openfga.dev (RR-03); Section 24.4.6 already stated them correctly, and the walkthrough, Where-this-sits paragraph and When-not-to-use text now agree with it.
- Identifiers: C-03, C-15, C-16, C-18, C-38, AZ-01, AZ-02, AZ-03, AZ-10.

**Status: COMPLETE (v0.2.0; the factual correction above is verified against the primary documentation)**
