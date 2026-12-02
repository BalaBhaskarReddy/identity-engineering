# Chapter 42 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All ten topics: IGA architecture (42.4.1), access certification (42.4.6), entitlement governance (42.4.2), role mining (42.4.7), access requests (42.4.3), approval workflows (42.4.4), SoD (42.4.5), policy compliance (42.4.8, Table 42.3), audit evidence (42.4.9), governance automation (42.4.10). |
| 2 Technical accuracy | Pass (self), ◐ | PCI DSS ✔ C41-02; SP 800-53 AC-5/AC-6 ✔ C42-03; Entra governance features ✔ C42-02; Capital One ✔ C42-01 (only what OCC and DOJ state; the case analysis asks questions rather than asserting role permissions). ◐ C42-04: Sarbanes–Oxley characterisation (prior knowledge). |
| 3 Standards | Pass | — |
| 4 Diagrams | Pass | Figure 42.0 (ch42-where, CD-2); Figure 42.1 Mermaid flowchart converted; interactive Figure 42.2 (ch42-certification cards) with static table. Canonical `--check` 48 variants valid; mmdfigs `--check` up to date (54 blocks; Figures 41.1, 42.1, 44.1 laid out top-to-bottom via mmd_layout.json, as were 37.1 and 39.1); Mermaid parses; runpage errors 0; balanced `<div>` on all pages; headless-Chrome screenshot of Chapter 44 (Figures 44.0, 44.1, 44.2) inspected. |
| 5 Implementation | Pass (exercises) | No lab by plan; mechanisms run in Labs 10 and 46 (both passing). |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 42.1.1 (spreadsheet campaigns → IGA suites → role explosion and fatigue → prevention, events, usage, CIEM) |
| Rule 1 — where to use / not use | Table 42.5; 42.7.3 |
| Rule 2 — N.2.1 Where this sits | 42.2.1, Figure 42.0 (CD-2); names C-11, C-12, C-01, C-37, C-15, C-10, C-09, C-13, C-38, C-29, AZ-04, AZ-07, AZ-08, AZ-13, TB-5 |
| Rule 2 — shown in an Enterprise One flow | 42.5.3 (AZ-13, AZ-04) |
| Rule 3 — canonical diagrams only for architecture | Figure 42.0; Figure 42.1 is a process flow; Figure 42.2 a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 42.5.3: nine steps (request, eligibility and SoD conflict, resolution, approval, provisioning, runtime decision at C-15, event micro-certification, periodic review, expiry and evidence); failure branch: rubber stamp + cross-application conflict |
| Rule 5 — When not to use it | 42.7.3 (six) |
| Rule 5 — belief corrections | Consistent with Ch 22 (RBAC is not obsolete): roles defined top-down with owners |

**◐ items and probe points for the independent reviewer**

- ◐ C42-04 (Sarbanes–Oxley wording).
- Probe: Table 42.3 SOC 2 row is deliberately unspecific (no criteria numbers verified).
- Probe: '23 applications without APIs' is illustrative.

**Status: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,200 words; N.5 ≈750 words.

## Independent review — disposition (v0.1.1, 2026-11-23)

Review: `ch42-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 3). Pre-review copy: `archive/ch42-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R42-01 | Fixed: §42.1.1 Section 404(a)/(b) wording; register C42-04 ◐ → ✔ (GAO-25-107500). |
| R42-02 | Fixed: §42.5.3 steps 7 and 9 follow Chapter 41's mover rule. |
| R42-03 | Fixed: §42.5.3 step 8 PCI scope stated conditionally. |

No lab; Labs 10 and 46 pass. Mermaid parses. Gate 11 passes. No ◐ remains. **Status: COMPLETE (v0.1.1).**
