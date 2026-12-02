# Chapter 27 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 10 spec topics: PEP, PDP, PAP, PIP, policy retrieval, context enrichment, decision caching, fail-open vs fail-closed, distributed enforcement, observability. |
| 2 Technical accuracy | Pass (self), ◐ | AuthZEN endpoints, fields, batch semantics, errors, X-Request-ID ✔ (C21-01, C27-02); Istio CVE-2021-39156 ✔ (C27-03). ◐: PEP/PDP history and SP 800-207 component naming (C27-01). |
| 3 Security | Pass (self) | Threat-model Table 27.5; attack points in 27.4.2, 27.4.6 and Figure 27.2. |
| 4 Diagrams | Pass | Mermaid 27.1 (layered enforcement) parses; interactive 27.2 (PEP–PDP stepper, two modes) with static table. |
| 5 Implementation | Pass | Lab 15: 14 tests (AuthZEN-shaped service with Cedar primary and OPA shadow using a freshly signed Lab 13 bundle; PEP fail modes and cache). Listing 27.1 verbatim (listing.py OK). Deviation: Python teaching service, loopback HTTP, illustrative PEP credentials; not conformance-tested. |
| 10 Independent review | **Not yet run** | — |

Probe points: Lab 15's short-circuit behaviour follows the specification's examples (non-normative on omission); the illustrative HTTP example's response `context` content is implementation-defined.

## Independent review — disposition (v0.1.1, 2026-11-23)

Independent review: `ch27-independent-review.md` (APPROVE WITH MINOR REVISIONS; 1 Minor, 3 Nit). v0.1.0 and the pre-fix Lab 15 PEP archived in `archive/ch27-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R27-01 | Fixed: `_post` rejects non-object bodies (falls to the fail mode); new test `test_non_object_or_non_boolean_responses_never_permit` (errors on the old code, passes now); text and README updated (15 tests). |
| R27-02 – R27-04 | Fixed; register C27-01 ✔; RFC 2753 added to Official references. |

Lab 15: 15 tests pass. Listing 27.1 verbatim (listing.py OK). Mermaid 1/1. No ◐ remains. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch27-v0.1.1-rules/`.

**Added or changed**

- Section 27.2.1 Where this sits: Figure 27.0, CD-5 highlight (`ch27-where`; all sixteen CD-5 components except C-17 and C-11 (C-03, P-CALLER, C-18, C-19, C-21, SVC, C-34, C-14, C-15, C-16, C-05, SOR, C-38, C-29)) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 27.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 27.5.3 (new, flagship FS-07): ten numbered steps of a customer transfer: DPoP-bound token from C-03, AZ-01 at C-18, PEP route mapping and fail-mode manifest, AuthZEN request with X-Request-ID and PEP credential, PDP authentication and shape validation, enrichment from systems of record and C-16 with caller properties ignored, Cedar primary evaluation from a signed bundle, OPA shadow, decision record, response checks and enforcement; failure branches: PDP unreachable (fail-closed transfer, declared fail-open reads) and a non-decision response (non-object body or foreign request ID treated as no decision). N.5 prose 108 → 846 words.
- Section 27.7.3 When not to use it: network PDP calls on the hottest paths; decision caching for writes; fail-open as a default; PDP pulling every attribute; AuthZEN over the network for in-process engines; the mesh as user-to-object PEP; permanent full-volume shadow.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-03, C-05, C-11, C-34, AZ-09).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 27.1.1 |
| Rule 1 — where to use / not use | 27.7.1 (Table 27.4); 27.7.3 |
| Rule 2 — N.2.1 Where this sits | 27.2.1, Figure 27.0 (CD-5) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 27.5.3 (new, flagship FS-07) |
| Rule 3 — canonical diagrams only for architecture | Figure 27.0 only; Figures 27.1–27.2 are a sequence and a stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 27.5.3 (new, flagship FS-07) |
| Rule 4 — flagship scenario | Owner of FS-07 — complete walkthrough in 27.5.3; Ch 26 and 45 extend |
| Rule 5 — When not to use it (≥3, with alternatives) | 27.7.3 |
| Rule 5 — conditions and costs; belief corrections | None owned; RBAC/ABAC corrections not contradicted |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Steps 4–10 checked against `labs/lab-15-authzen-pdp/src/pdp_service.py` (PEP bearer authentication, validate, enrich ignoring caller properties and filtering context per action, Cedar primary with errors denying, OPA shadow, decision log) and `src/pep.py` (X-Request-ID echo check, non-object refusal, per-action fail-open, cache only when configured).
- Fail-mode manifest, read-only decision caches, 24-hour maximum bundle age restate Section 27.8.1.
- Identifiers: C-03, C-05, C-11, C-14, C-15, C-16, C-18, C-19, C-21, C-29, C-34, C-38, AZ-01, AZ-02, AZ-06, AZ-09, AZ-13.

**Status: COMPLETE (v0.2.0)**
