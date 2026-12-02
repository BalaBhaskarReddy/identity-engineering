# Chapter 21 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 11 spec topics: architecture, subjects, objects, resources, actions, permissions, policies, context, decision and enforcement, lifecycle, centralized and distributed. |
| 2 Technical accuracy | Pass (self), ◐ | AuthZEN 1.0 Final and request shape ✔ (C21-01); OWASP API 2023 entries ✔ (C21-02); First American facts ✔ (C21-04). XACML obligation/advice wording and the PEP/PDP/PIP/PAP attribution ◐ (C21-03); Lampson/Anderson/Saltzer dates from Chapter 2. |
| 3 Security | Pass (self) | Threat-model Table 21.6; attack points in 21.4.1, 21.4.3, 21.5.2. |
| 4 Diagrams | Pass | Mermaid 21.1 (lifecycle) parses; interactive 21.2 (models × questions) generated from part4_figs.py with static table. |
| 5 Implementation | n/a | Exercises only (LAB_STRATEGY); Labs 10–15 in Chapters 22–27. |
| 10 Independent review | **Not yet run** | — |

Probe points: AuthZEN request/response field names (§21.4.1); claim that SP 800-207 splits the PDP into policy engine and policy administrator; Table 21.2 attribute sources; First American summary (885 million documents, NYDFS USD 1 million, Nov 2023).

## Independent review — disposition (v0.1.1, 2026-11-23)

Independent review: `ch21-independent-review.md` (APPROVE WITH MINOR REVISIONS; 2 Minor, 2 Nit). v0.1.0 archived in `archive/ch21-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R21-01 | Fixed: obligations exist since XACML 2.0; 3.0 added advice and obligation expressions. Register C21-03 ✔ (corrected). |
| R21-02 | Fixed: PEP/PDP attributed to RFC 2753 (January 2000); RFC 2753 added to Official references; bibliography chapter list updated. |
| R21-03 | Fixed (static table aligned with the figure; figure unchanged). |
| R21-04 | No action. |

Mermaid 1/1. No ◐ remains in the chapter. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch21-v0.1.1-rules/`.

**Added or changed**

- Section 21.2.1 Where this sits: Figure 21.0, CD-5 highlight (`ch21-where`; P-CALLER, C-19, C-18, C-21, SVC, C-34, C-14, C-15, C-11, C-16, C-05, SOR, C-38) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 21.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 21.5.2 (rewritten): six numbered steps of AZ-13's four enforcement layers (proxy admission with device compliance, coarse console permission from AZ-04, object-level request built from the system of record, C-15 evaluation with deny and step_up:aal3 obligation, step-up and permit, records) and a broken-object-level-authorization failure branch (decision input built from the request body). N.5 prose 216 → 585 words.
- Section 21.7.3 When not to use it: a central PDP for one simple service; every model at once; gateway-only authorization; scopes as object permissions; fail-open for writes; network controls as authorization.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-01, C-05, C-11, C-34, C-38, C-29, AZ-06, AZ-09).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 21.1.1 |
| Rule 1 — where to use / not use | 21.7.1 (Table 21.5); 21.7.3 |
| Rule 2 — N.2.1 Where this sits | 21.2.1, Figure 21.0 (CD-5) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 21.5.2 (rewritten) |
| Rule 3 — canonical diagrams only for architecture | Figure 21.0 only; Figures 21.1–21.2 are a model comparison and a question matrix |
| Rule 4 — complete numbered walkthrough + failure branch | 21.5.2 (rewritten) |
| Rule 4 — flagship scenario | None owned; FS-07 (Ch 27) referenced from the Where-this-sits paragraph |
| Rule 5 — When not to use it (≥3, with alternatives) | 21.7.3 |
| Rule 5 — conditions and costs; belief corrections | RBAC-not-obsolete (Ch 22) and ABAC-not-always-simpler (Ch 23) consistent with the 'every model at once' item |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- AZ-13 policy (approver role, not initiator, AAL3 at or above 25,000 EUR, step_up:aal3 obligation) restates the previous 21.5.2 text, Chapter 23 Figure 23.2 and Lab 11's policy.
- The 2,000,000-versus-20 EUR attack restates the previous attack point; the rule 'resource attributes from the system of record' restates Table 21.2.
- Identifiers: C-01, C-11, C-14, C-15, C-19, C-29, C-31, C-38, AZ-04, AZ-13.

**Status: COMPLETE (v0.2.0)**
