# Chapter 23 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 10 spec topics: architecture, subject/resource/action/environment attributes, policy evaluation, context-aware authorization, attribute authorities, attribute quality, implementation. |
| 2 Technical accuracy | Pass (self), ◐ | SP 800-162/205 dates ✔ (C23-01); Capital One facts ✔ (C23-03); OPA 1.x behaviour ✔ by running OPA v1.22.4 (C23-04). ◐: SP 800-178 date and the 800-162 functional-flow wording; XACML combining algorithms and NotApplicable/Indeterminate; AWS condition-key names (C23-02). |
| 3 Security | Pass (self) | Threat-model Table 23.5; attack points in 23.4.3 and 23.4.7 (fail-open negation found and fixed while writing the lab). |
| 4 Diagrams | Pass | Mermaid 23.1 parses; interactive 23.2 (ABAC stepper, two modes) with static table. |
| 5 Implementation | Pass | Lab 11 with the real OPA engine: 13 Rego tests (95% coverage), `opa check --strict`, `opa fmt`; 9 Python tests. Listing 23.1 (Rego) checked verbatim by substring. |
| 10 Independent review | **Not yet run** | — |

Probe points: Rego v1 semantics of `not` over undefined; obligations as a non-standard OPA output shape; freshness limits presented as illustrative.

## Independent review — disposition (v0.1.1, 2026-11-23)

Independent review: `ch23-independent-review.md` (APPROVE WITH MINOR REVISIONS; 1 Minor, 2 Nit). v0.1.0 and the pre-fix Lab 11 PEP archived in `archive/ch23-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R23-01 | Fixed (Rego undefined, Cedar error and skip, XACML empty bag / Indeterminate). |
| R23-02 | Fixed (docstring; behaviour unchanged). |
| R23-03 | Fixed; register C23-01, C23-02 ✔; C21-03 extended with the combining-algorithm list. |

Lab 11: 13/13 Rego (95.1% coverage), 9 Python tests pass. Listing 23.1 verbatim. Mermaid 1/1. No ◐ remains. **Status: COMPLETE** (v0.1.1).

Addendum (2026-11-23, from Chapter 26 review R26-03): §23.3.3 now notes the observed exception that a `not` over a function call with an undefined argument is itself undefined (Lab 13). No change to Lab 11.


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch23-v0.1.1-rules/`.

**Added or changed**

- Section 23.2.1 Where this sits: Figure 23.0, CD-5 highlight (`ch23-where`; SVC, C-19, C-15, C-14, C-11, C-05, SOR, C-38) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 23.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 23.5.2 (rewritten): eight numbered steps of AZ-05 (request through C-19, subject attributes from C-12 via C-11 and the token, resource attributes from the data catalogue, device posture from C-31, freshness limits, Lab 11 policy evaluation at C-15 with default deny and reasons, enforcement with explanation, records with attribute ages) and a fail-open-negation failure branch (the `not high_value` rule found while writing Lab 11). N.5 prose 111 → 643 words.
- Section 23.7.3 When not to use it: the mandatory correction 'ABAC is not always simpler' (attribute quality, explainability and review, testing), then: stable job-function access; attributes without authorities; ownership and sharing; small low-risk applications; self-asserted attributes.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-11, C-14, C-19, C-38, C-29).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 23.1.1 |
| Rule 1 — where to use / not use | 23.7.1 (Table 23.4); 23.7.3 |
| Rule 2 — N.2.1 Where this sits | 23.2.1, Figure 23.0 (CD-5) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 23.5.2 (rewritten) |
| Rule 3 — canonical diagrams only for architecture | Figure 23.0 only; Figures 23.1–23.2: Figure 23.1 (pre-rules attribute-flow view) is now captioned against Figure 23.0, and Figure 23.2 is a stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 23.5.2 (rewritten) |
| Rule 4 — flagship scenario | None owned; FS-07 (Ch 27) referenced |
| Rule 5 — When not to use it (≥3, with alternatives) | 23.7.3 |
| Rule 5 — conditions and costs; belief corrections | ABAC is not always simpler — owner; present in 23.7.3; RBAC-not-obsolete (Ch 22) not contradicted |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Policy semantics checked against `labs/lab-11-abac-opa/policy/abac.rego` (default deny; device_ok for confidential and restricted; purpose_ok; strong_enough written positively with the fail-open comment). The failure branch describes the negation found while Lab 11 was written (PROGRESS changelog) and is framed as such.
- Freshness limits (HR 24 h, device 1 h) restate Table 23.2; stale attributes deny without calling the PDP, as in Figure 23.2.
- Identifiers: C-01, C-05, C-11, C-12, C-14, C-15, C-19, C-29, C-31, C-38, AZ-05, AZ-07, AZ-13.

**Status: COMPLETE (v0.2.0)**
