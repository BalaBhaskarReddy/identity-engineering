# Chapter 25 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 10 spec topics: models, languages, administration, evaluation, versioning, distribution, lifecycle, dynamic policies, conflicts, governance. |
| 2 Technical accuracy | Pass (self), ◐ | Cedar status and verification ✔ (C25-01); Cedar semantics ✔ by Lab 14 (C25-02); Power Apps facts ✔ (C25-04). ◐: XACML combining-algorithm list (C21-03), Cedar templates syntax, OPA decision-log revision field (C25-03). |
| 3 Security | Pass (self) | Threat-model Table 25.5; attack point on the PAP (25.4.3). |
| 4 Diagrams | Pass | Mermaid 25.1 (policy pipeline) parses; interactive 25.2 (combining approaches) with static table. |
| 5 Implementation | n/a | Exercises only; pipeline practised in Labs 11, 13, 14, 15. |
| 10 Independent review | **Not yet run** | — |

Probe points: Table in Figure 25.2 (XACML Indeterminate handling under each algorithm is simplified); the AAL3 threshold change narrative uses illustrative numbers (3,412 approvals).

## Independent review — disposition (v0.1.1, 2026-11-23)

Independent review: `ch25-independent-review.md` (APPROVE WITH MINOR REVISIONS; 2 Minor, 2 Nit). v0.1.0 and the pre-fix `ch25-combining.html` archived in `archive/ch25-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R25-01 | Fixed. Register C25-02 ✔. |
| R25-02 | Fixed in the static table and in `part4_figs.py`; `ch25-combining.html` regenerated. |
| R25-03, R25-04 | Fixed; register C25-03 ✔. |

Mermaid 1/1. No ◐ remains. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch25-v0.1.1-rules/`.

**Added or changed**

- Section 25.2.1 Where this sits: Figure 25.0, CD-5 highlight (`ch25-where`; C-14, C-15, C-11, C-16, SOR, C-38, C-29) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 25.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 25.5.3 (new): nine numbered steps of a policy change from change request to production (pull request in C-14, static checks and unit tests including missing attributes, decision diff against replayed logs, risk review, build and KMS signing in C-26, shadow, canary and rollout with signature verification and revision reporting, evidence chain); failure branch: a tampered bundle refused by signature verification (AT-13), as Lab 13 demonstrates with OPA. N.5 prose 217 → 719 words.
- Section 25.7.3 When not to use it: trivial local checks; business logic as policy; rapidly changing per-user grants; full shadow and canary for every change; unbounded risk-adaptive policy; unsigned bundles or mutable bundle servers.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-11, C-18, AZ-01).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 25.1.1 |
| Rule 1 — where to use / not use | 25.7.1 (Table 25.4); 25.7.3 |
| Rule 2 — N.2.1 Where this sits | 25.2.1, Figure 25.0 (CD-5) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 25.5.3 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 25.0 only; Figures 25.1–25.2 are a pipeline and a combining comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 25.5.3 (new) |
| Rule 4 — flagship scenario | None owned; supports FS-07 (Ch 27) |
| Rule 5 — When not to use it (≥3, with alternatives) | 25.7.3 |
| Rule 5 — conditions and costs; belief corrections | None owned |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Pipeline steps restate Sections 25.5.1 and 25.8.1 (opa check --strict, Cedar schema validation, decision diffs, KMS signing under dual control, shadow 24 h, canary 5%).
- Tampered-bundle behaviour restates Lab 13 as described in Chapter 26 Section 26.4.1 (digest mismatch refusal; foreign key fails verification).
- Identifiers: C-11, C-14, C-15, C-16, C-26, C-29, C-38, AZ-13.

**Status: COMPLETE (v0.2.0)**
