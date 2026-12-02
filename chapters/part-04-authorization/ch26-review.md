# Chapter 26 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 10 spec topics: OPA, Rego, Cedar, XACML, Zanzibar-style engines, centralized engines, embedded authorization, decision services, performance and caching, distributed evaluation. |
| 2 Technical accuracy | Pass (self), ◐ | OPA 1.x behaviour, signed bundles, v0 rejection, negation pitfall ✔ by running OPA v1.22.4 (C23-04, C26-01); Cedar semantics, validation and skip-on-error ✔ by cedarpy (C25-02); latency measured (C26-04, illustrative); CVE-2024-8260 ✔ (C26-05). ◐: OPA status/discovery/partial-evaluation details, XACML profiles (C26-02), Topaz (C26-03), Cutler et al. venue, OPA CNCF graduation year (not stated). |
| 3 Security | Pass (self) | Threat-model Table 26.5; attack points in 26.4.1 and 26.4.3. |
| 4 Diagrams | Pass | Interactive 26.1 (engine families) with static table. One figure only (Focused). |
| 5 Implementation | Pass | Lab 13 (OPA: 12 Rego tests, 100% coverage; 9 Python tests incl. signed-bundle tamper refusal) and Lab 14 (Cedar: 9 tests incl. shared decision table). Listing 26.1 verbatim. Deviations: no Regal; cedarpy instead of the Cedar CLI. |
| 10 Independent review | **Not yet run** | — |

Probe points: the claim that OPA 1.0's server binds to localhost by default; "Rust implementation differentially tested against the Lean specification" wording; the Lab 13 observation about `not is_boolean(undefined)` (engine-version-specific — re-test on upgrade).

## Independent review — disposition (v0.1.1, 2026-11-23)

Independent review: `ch26-independent-review.md` (APPROVE; 0 Minor, 3 Nit). v0.1.0 archived in `archive/ch26-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R26-01, R26-02 | Fixed; register C26-01, C26-02, C26-03 ✔. |
| R26-03 | Fixed in Chapter 23 §23.3.3 (see its disposition). |

Lab 13: 12/12 Rego (100% coverage), 9 Python tests; Lab 14: 9 tests — all pass. Listing 26.1 verbatim. No Mermaid in this chapter. No ◐ remains. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch26-v0.1.1-rules/`.

**Added or changed**

- Section 26.2.1 Where this sits: Figure 26.0, CD-5 highlight (`ch26-where`; C-15, C-16, C-14, C-18, C-21, SVC, C-38) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 26.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 26.5.3 (new): seven numbered steps of one AZ-02 transfer inside Cedar and OPA (request document from token and system of record, verified bundle revision, Cedar entities and validation, Cedar evaluation with determining policy, OPA evaluation with default deny and object.get forbid, the shared 14-case decision table, return and record), extending FS-07 at engine level; failure branch: Cedar skip-on-error on an unvalidated forbid (Lab 14's high-risk-no-transfer) and the Rego equivalent. N.5 prose 119 → 707 words.
- Section 26.7.3 When not to use it: Cedar for non-authorization policy; Rego where analysability is required; rule engines for large graphs; relationship engines for attribute rules; a new engine for one simple service; two engines without a shared table; unvalidated Cedar or unmonitored errors.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-38, C-29, AZ-10).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 26.1.1 |
| Rule 1 — where to use / not use | 26.7.1 (Table 26.4); 26.7.3 |
| Rule 2 — N.2.1 Where this sits | 26.2.1, Figure 26.0 (CD-5) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 26.5.3 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 26.0 only; Figure 26.1 is a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 26.5.3 (new) |
| Rule 4 — flagship scenario | Extends FS-07 (owner Ch 27) inside the engines |
| Rule 5 — When not to use it (≥3, with alternatives) | 26.7.3 |
| Rule 5 — conditions and costs; belief corrections | ABAC-not-always-simpler (Ch 23) consistent |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Policy rules quoted from `labs/lab-14-cedar/policy/customer_api.cedar` and `labs/lab-13-opa-rego/policy/customer_api.rego`; account a-100 (owner c-1, limit 5,000, not frozen) and the decision-table cases from `labs/lab-13-opa-rego/tests/decision_table.json`.
- Skip-on-error case matches Lab 14's test (`high-risk-no-transfer` allowed without validation, refused when guarded); Lab 15's decision service denies on any evaluation error (`pdp_service.py`).
- Identifiers: C-14, C-15, C-16, C-18, C-21, C-26, C-29, C-38, AZ-02, AZ-03, AZ-07, AZ-10.

**Status: COMPLETE (v0.2.0)**
