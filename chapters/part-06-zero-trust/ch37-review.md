# Chapter 37 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All nine spec topics: perimeter security (37.1.1), evolution (37.1.2), never trust always verify (37.4.1), identity-centric (37.4.2), explicit trust (37.4.3), least privilege (37.4.4), continuous verification (37.4.5), components (37.4.6, Table 37.2), maturity (37.4.7, Figure 37.2). Folded sections recorded in front matter. |
| 2 Technical accuracy | Pass (self) | SP 800-207 tenets/components ✔ C37-01; CISA ZTMM 2.0 ✔ C37-02 (secondary: Microsoft Learn; CISA PDF not fetchable); DoD strategy ✔ C37-03 (secondary); M-22-09 ✔ C37-04; Kindervag ✔ C37-05; Uber ✔ C37-06 (Uber's own statement; press claims about hard-coded PAM credentials deliberately not used); SP 1800-35 ✔ C38-02. Figure 37.2 stage descriptions labelled as the book's illustration, not CISA text. |
| 3 Standards | Pass | Statuses: SP 800-207 Final Aug 2020; ZTMM v2.0 Apr 2023; M-22-09 memo; DoD strategy Nov 2022. |
| 4 Diagrams | Pass | Figure 37.0 (ch37-where, CD-7 all nodes); Figure 37.1 Mermaid flowchart converted (ch37-mmd-1); interactive Figure 37.2 (ch37-ztmm cards) with static table. Canonical `--check` 44 variants valid; mmdfigs `--check` up to date (51 blocks); Mermaid parses (check.mjs); runpage errors 0; balanced `<div>` on all pages; headless-Chrome screenshot of Chapter 37 (Figures 37.0 and 37.1) inspected. |
| 5 Implementation | Pass (exercises) | No lab of its own by plan; mechanisms in Labs 26–30, 39 (all passing). |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 37.1.1 (three changes that broke the perimeter), 37.1.2 (each stage answers the limit of the last), 37.1.3 |
| Rule 1 — where to use / not use | 37.7.1 Table 37.4; 37.7.3 |
| Rule 2 — N.2.1 Where this sits | 37.2.1, Figure 37.0 (CD-7), paragraph names C-19, C-18, C-21, C-15, C-14, C-01, C-31, C-25, C-38, C-29, C-30, TB-0, AZ-12, AF-01, AZ-13 and owning chapters |
| Rule 2 — shown in an Enterprise One flow | 37.5.3 (AF-01, AZ-13, AZ-12) |
| Rule 3 — canonical diagrams only for architecture | Figure 37.0; Figure 37.1 is a comparison (allowed); Figure 37.2 a maturity grid |
| Rule 4 — complete numbered walkthrough + failure branch | 37.5.3: nine steps (C-31/C-25, TB-0, C-19, C-01/C-08, C-15, PA, AZ-13 step-up, AZ-12 via C-30, C-38/C-29); failure branch: stolen password + MFA fatigue, managed-laptop variant |
| Rule 5 — When not to use it | 37.7.3 (six situations, with alternatives); explicit statement that the principle itself has no wrong situation |
| Rule 5 — belief corrections | **Owner** of 'Zero Trust does not eliminate perimeter controls': 37.3.5, 37.7.3, 37.8.1 (retained controls), takeaways |

**◐ items and probe points for the independent reviewer**

- CISA ZTMM function names per pillar were not used (only pillars/stages), so no ◐ there.
- Enterprise One baseline stage per pillar (37.4.7) is the book's assertion for the case study, not a fact to verify.
- Probe: 37.4.6 Table 37.2 restates tenets in short form — compare wording with SP 800-207 §2.1.
- Probe: 37.5.3 step 7 threshold (25,000 EUR, AAL3) must match AZ-13 in ENTERPRISE_ONE and Chapter 22.

**Status: TECHNICAL REVIEW (v0.1.0)** — prose ≈5,200 words incl. front and back matter; N.5 ≈920 words.

## Independent review — disposition (v0.1.1, 2026-11-23)

Review: `ch37-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 2, Nit 2). Pre-review copy: `archive/ch37-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R37-01 | Fixed: §37.4.7 states the DoD totals and the 91-vs-92 target-level discrepancy between DoD officials and Microsoft's guidance; register C37-03 updated. |
| R37-02 | Fixed: Table 37.2 tenet 2 — TLS to every application regardless of network, mesh mTLS; 802.1X noted as authenticating devices only. |
| R37-03 | Fixed: AF-03 removed from metadata. |
| R37-04 | Fixed: "(PAM, C-13)" in §37.4.2. |

No lab; Labs 26–30 and 39 pass. Mermaid 1/1 parses; `mmdfigs.py --check` up to date. Gate 11 passes (self-check above confirmed by the reviewer). No ◐ remains. **Status: COMPLETE (v0.1.1).**
