# Chapter 56 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE after the independent review below

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Spec topics: classification 56.4.1; credential compromise and ATO 56.4.2; signing-key 56.4.3; certificate 56.4.4; IdP compromise 56.4.5; emergency revocation, token invalidation, session termination 56.4.6; trust-relationship recovery 56.4.7; forensics 56.4.8; DR 56.4.9 (owner Ch 60); lessons learned 56.4.10. |
| 2 Technical accuracy | Pass (self) | C56-01…C56-03 ✔ (Microsoft AD FS emergency rotation; CISA CM0050; Lab 45 measurements). |
| 3 Standards | Pass | CAEP/RISC (OpenID Final); RFC 7009, 7517. |
| 4 Diagrams | Pass | Figure 56.0 (ch56-where, CD-9); interactive 56.1 (ch56-recovery stepper, 3 modes); 56.2 (ch56-exposure cards). |
| 5 Implementation | Pass | Lab 45 part one (11 tests); Listing 56.1 verbatim. |
| 6 Security | Pass | Table 56.6 threat model of the IR process. |
| 7 Operations | Pass | Table 56.4 failure modes; 56.8 playbooks, RP inventory, out-of-band. |
| 8 Cross-references | Pass | Ch 10, 11, 12A, 13, 16, 17, 31, 32, 35, 40A, 43, 44, 45, 46, 52, 52A, 53, 54, 55, 58, 60. |
| 9 Editorial | Pass | Tables 56.1–56.6. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 56.1.1; 56.1.2 host-centric IR → password reset → CRLs, with limits. |
| Rule 1 — use / not | Table 56.5; 56.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 56.2.1 Figure 56.0 (CD-9) + paragraph: C-06, C-01, C-03, C-30, C-26, C-02, C-34, C-13; AZ-12, AF-07, AZ-08; what crosses. |
| Rule 2 — E1 flow before isolation; neighbours say what crosses | 56.5.2 walkthrough across C-13, C-06, C-30, C-34, Halden AD/AD FS. |
| Rule 3 — canonical diagrams | CD-9 highlight; others are timeline and comparison. |
| Rule 4 — complete walkthrough + failure branch | 56.5.2 twelve steps; failure branches: trust restored early (Lab 45 check_plan rejects), rotated once. |
| Rule 4 — flagship | Extends FS-09 to population-scale invalidation (owner Ch 10). |
| Rule 5 — When not to use it; conditional claims | 56.7.3; claims conditional (rebuild vs clean). |
| Rule 5 — belief corrections | None assigned. |

**Open ◐ items:** None in chapter text. Forward references to Sections 60.4.6 and 60.4.10 must match Chapter 60.

**Self-review notes:** Halden HSM partition and timeline values are scenario assumptions, labelled synthetic.

## Independent review (2026-11-24)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch56-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run: all pass after the fixes below. Gate 11: Rule 1 (56.1 problem and predecessors; Table 56.5; 56.7.3); Rule 2 (NN.2.1 Where this sits with Figure 56.0 built by `where()` on CD-9; neighbours named by C-/TB-/AF-/AZ- IDs, all verified against ENTERPRISE_ONE; AP-xx used only as principles; metadata matches the text); Rule 3 (only the canonical highlight depicts architecture; other figures are sequences, timelines or comparisons); Rule 4 (56.5.2 twelve numbered steps (declare, cut edge, invalidate, contain, krbtgt twice, rotate twice, restore); failure branches (trust restored too early; rotated once); extends FS-09); Rule 5 (When not to use it, at least three cases with alternatives; claims conditional). Ten-part structure present (NN.1–NN.10, five mental models each ending in a rule). Illustrative values labelled; no realistic-looking credentials; code and Terraform/YAML labelled teaching or illustrative, not production-ready.

| # | Finding | Disposition |
|---|---|---|
| 1 | Minor — the "trust restored too early" branch placed the restore after step 6 but before step 4, which is impossible (step 4 precedes step 6), and quoted `check_plan()` messages for a different plan. **Fixed**: the branch now rotates before the service accounts are reset and quotes the messages `check_plan()` returns for both plans (verified by running Lab 45). | fixed |
| 2 | Nit — step 3 repeated the T-88412 delegation suspension already made at 04:14 (53.5.2 step 10). **Fixed** (the suspension stays in force). | fixed |
| 3 | Spot-checks ✔: AD FS emergency rotation guidance; CISA CM0050 (two resets, at least 10 h); CircleCI report; forward references 60.4.6 and 60.4.10 exist. | accepted with note |

Checks after the fixes: `python3 publication/html/build.py` OK; runpage 0 errors on ch53–ch60a and canonical.html; balanced `<div>` on all 68 site pages; canonical.py and mmdfigs.py `--check` clean; tools/listing.py OK (Python listings); YAML/HCL listings 58.1, 59.1 and 59.2 diffed by hand against their lab files (verbatim); Mermaid check OK (Chapters 55, 59); headless-Chrome screenshots of ch54, ch55, ch58, ch60 and canonical.html (CD-6) inspected. Labs re-run: 35 (11), 43 (15), 44 (12), 45 (19), 41 (12), 42 (13, 1 skipped) — all pass; fixtures synthetic (3,332 records, all `_synthetic`); no private keys in the tree outside `.generated/`. Deferred to pending items: CROSS_REFERENCES §3 entries (book-wide Phase 6 item).
