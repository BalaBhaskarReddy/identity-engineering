# Chapter 41 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All ten topics: JML (41.4.1, 41.5), provisioning (41.4.4), HR-driven identity (41.4.2), attribute synchronisation (41.4.3), account creation (41.4.4), suspension (41.4.6), deprovisioning (41.4.7), access reviews and entitlement management (41.4.8), automation (41.4.9). |
| 2 Technical accuracy | Pass (self) | PCI DSS text ✔ C41-02 (via Microsoft's requirement mapping pages, which quote the standard; PCI SSC library needs sign-in); SP 800-53 AC-2 enhancements ✔ C41-03; Midnight Blizzard ✔ C41-01; SCIM RFC dates from the catalogue. |
| 3 Standards | Pass | — |
| 4 Diagrams | Pass | Figure 41.0 (ch41-where, CD-2); Figure 41.1 Mermaid flowchart (states) converted; interactive Figure 41.2 (ch41-jml stepper, three modes) with static table. Canonical `--check` 48 variants valid; mmdfigs `--check` up to date (54 blocks; Figures 41.1, 42.1, 44.1 laid out top-to-bottom via mmd_layout.json, as were 37.1 and 39.1); Mermaid parses; runpage errors 0; balanced `<div>` on all pages; headless-Chrome screenshot of Chapter 44 (Figures 44.0, 44.1, 44.2) inspected. |
| 5 Implementation | Pass | Lab 46 extended: `src/lifecycle.py`, 9 new tests, 25 total pass. Listing 41.1 verbatim (listing.py OK). Deviation recorded (in-process). |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 41.1.1 (tickets → central directory → provisioning → HR-driven + governance) |
| Rule 1 — where to use / not use | Table 41.3; 41.7.3 |
| Rule 2 — N.2.1 Where this sits | 41.2.1, Figure 41.0 (CD-2); names C-12, C-11, C-01, C-02, C-37, C-09, C-08, C-30, C-13, C-38, C-29, LF-01/02/03, AZ-04, AZ-12, AP-02, TB-2W |
| Rule 2 — shown in an Enterprise One flow | 41.5.3 (LF-02, AF-01, AZ-04) |
| Rule 3 — canonical diagrams only for architecture | Figure 41.0; Figure 41.1 is a state diagram (drawn as a flowchart); Figure 41.2 a stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 41.5.3: ten steps for the mover (C-12, C-11 pending change, delta, SoD, C-01/C-02, SCIM/C-09, C-30 token-claims-change, re-justification, reconciliation, final state); failure branch: locally granted role invisible to the delta, caught by reconciliation and review |
| Rule 4 — flagship scenario | Extends FS-01 and FS-08 (owner Ch 19) in 41.5.1 without repeating them; adds the mover |
| Rule 5 — When not to use it | 41.7.3 (five) |
| Rule 5 — belief corrections | None owned |

**◐ items and probe points for the independent reviewer**

- Probe: 14-day grace, 90-day purge, six-month contractor maximum are illustrative (stated).
- Probe: CAEP token-claims-change use in 41.5.3 step 7 — consistent with Chapter 40's Table 40.2.

**Status: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,400 words; N.5 ≈810 words.

## Independent review — disposition (v0.1.1, 2026-11-23)

Review: `ch41-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 2, Nit 2). Pre-review copy: `archive/ch41-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R41-01 | Fixed: `dept-treasury-ops` / `dept-payments-ops` in §41.5.3 and Figure 41.2 data (regenerated). |
| R41-02 | Fixed: §41.4.9 partner users through C-06 (AF-06), not workforce guest accounts. |
| R41-03 | Fixed: metadata (C-17 removed; C-06, C-19, AF-06 added); C-31 named in §41.3.2. |
| R41-04 | Fixed: wording in §41.7.3. |

Lab 46: 25/25 pass, no code change. Mermaid parses; `mmdfigs.py --check` up to date. Gate 11 passes. No ◐ remains. **Status: COMPLETE (v0.1.1).**
