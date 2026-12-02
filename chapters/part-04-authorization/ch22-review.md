# Chapter 22 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 10 spec topics: fundamentals, roles, permissions, users and groups, hierarchies, constraints, SoD, static and dynamic RBAC, enterprise RBAC, limitations. |
| 2 Technical accuracy | Pass (self), ◐ | INCITS 359-2012 (R2017) ✔ (C22-01); Société Générale facts ✔ (C22-02). ◐: standard's function names and the rule that deassignment removes roles from active sessions; general vs limited hierarchy definitions; Ferraiolo–Kuhn 1992 and RBAC96 dates; regulator's fine (not stated). |
| 3 Security | Pass (self) | Threat-model Table 22.4; attack point on hierarchy edits (22.4.2). |
| 4 Diagrams | Pass | Mermaid 22.1 (hierarchy with SSD/DSD) parses; interactive 22.2 (SoD controls) with static table. |
| 5 Implementation | Pass | Lab 10: 14 tests; Listing 22.1 verbatim (listing.py OK; second block checked as substring). Deviation: Python teaching engine instead of Spring Security + IdP groups. |
| 10 Independent review | **Not yet run** | — |

Probe points: INCITS 359 component list and DSD definition; claim that IdP group-claim overflow behaviour is vendor-specific; Lab 10 SSD re-check on hierarchy changes.

## Independent review — disposition (v0.1.1, 2026-11-23)

Independent review: `ch22-independent-review.md` (APPROVE WITH MINOR REVISIONS; 3 Minor, 3 Nit). v0.1.0 and the pre-fix Lab 10 source archived in `archive/ch22-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R22-01 | Fixed in text, review question, Lab 10 comment and README (standard leaves live sessions to the implementation; Lab 10 inactivates). Register C22-01 ✔. |
| R22-02 | Fixed: `add_inheritance` rolls back a refused edge; the SSD re-check test now asserts the hierarchy is unchanged (fails on the old code, passes now). |
| R22-03 – R22-06 | Fixed; register C22-02 ✔. |

Lab 10: 14 tests pass. Listing 22.1 verbatim (listing.py OK). Mermaid 1/1. No ◐ remains. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch22-v0.1.1-rules/`.

**Added or changed**

- Section 22.2.1 Where this sits: Figure 22.0, CD-2 highlight (`ch22-where`; LS-06, LS-12, LS-13, P-EMP, C-12, C-11, C-01, C-37, APPS, C-15) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 22.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 22.5.1 (rewritten): seven numbered steps from hire to approval to move (IGA business role with SSD check, governed groups in C-01, group identifiers in tokens mapped through a governed map, DSD activation in the console, object-level SoD and AAL at C-15, removal on move with reconciliation, review and records) and a hierarchy-edit failure branch (inherited approver rights for auditors, refused by Lab 10's SSD re-check). N.5 prose 188 → 533 words.
- Section 22.7.3 When not to use it: the mandatory correction 'RBAC is not obsolete', then where roles run out: ownership and sharing, many-valued scope, context, transaction-level SoD, dynamic membership for privileged roles, deep hierarchies.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-37, C-38, C-29, C-30).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 22.1.1 |
| Rule 1 — where to use / not use | 22.7.1 (Table 22.3); 22.7.3 |
| Rule 2 — N.2.1 Where this sits | 22.2.1, Figure 22.0 (CD-2) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 22.5.1 (rewritten) |
| Rule 3 — canonical diagrams only for architecture | Figure 22.0 only; Figures 22.1–22.2 are a model diagram and a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 22.5.1 (rewritten) |
| Rule 4 — flagship scenario | Applies FS-01/FS-08 (Ch 19) for assignment and removal |
| Rule 5 — When not to use it (≥3, with alternatives) | 22.7.3 |
| Rule 5 — conditions and costs; belief corrections | RBAC is not obsolete — owner; present in 22.7.3 |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Lab 10 behaviour checked in `labs/lab-10-rbac/src/rbac_lab.py`: add_inheritance re-checks SSD for existing users and removes a refused edge; roles_from_groups maps governed identifiers only (Section 22.4.4).
- Business role, DSD for the small team and C-15 object-level SoD restate the previous 22.5.1 and Section 22.8.1.
- Identifiers: C-01, C-11, C-12, C-13, C-15, C-19, C-29, C-38, AZ-04, AZ-13, LF-01, LF-02.

**Status: COMPLETE (v0.2.0)**
