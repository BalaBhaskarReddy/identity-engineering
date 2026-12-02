# Chapter 60 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE after the independent review below

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Spec topics 60.4.1–60.4.14: availability, HA, multi-Region, DR, backup and restore, key management, certificate lifecycle, signing-key rotation, token revocation, performance/scalability/capacity, migration strategies, legacy modernisation, vendor migration, testing (TOC [+]), operational maturity, cost. |
| 2 Technical accuracy | Pass (self) | C60-01…C60-03, C58-06 ✔. |
| 3 Standards | Pass | Vendor features labelled. |
| 4 Diagrams | Pass | Figure 60.0 (ch60-where, CD-8); interactive 60.1 (ch60-migration stepper), 60.2 (ch60-dr cards). |
| 5 Implementation | Pass | Lab 45 part two (8 tests; 19 total); Listing 60.1 verbatim. |
| 6 Security | Pass | Table 60.6 threat model. |
| 7 Operations | Pass | Tables 60.2, 60.4; 60.8 drills. |
| 8 Cross-references | Pass | Ch 4, 8, 13–17, 19, 25–27, 29–36, 41–46, 52A, 53–56, 58–60A. |
| 9 Editorial | Pass | Tables 60.1–60.6. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 60.1.2 on-prem clustered IdPs → SaaS as someone else's problem → big-bang migrations, with limits. |
| Rule 1 — use / not | Table 60.5; 60.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 60.2.1 Figure 60.0 (CD-8) + paragraph: C-03, C-04, C-01, C-06, C-07, C-26, C-25, C-28, C-27, C-02, C-18, C-09/C-10, C-13, C-38/C-29, LF-09, AF-06→AF-01; what crosses. |
| Rule 2 — E1 flow before isolation; neighbours say what crosses | 60.5.3 Halden migration across C-12, C-11, C-01, C-08, C-06, staged rollout. |
| Rule 3 — canonical diagrams | CD-8 highlight; others are stepper and comparison. |
| Rule 4 — complete walkthrough + failure branch | 60.5.3 ten steps; failure branches (gained access; Region loss during migration). |
| Rule 4 — flagship | Extends FS-01 and FS-08 (owner Ch 19) for a migrated population. |
| Rule 5 — When not to use it; conditional claims | 60.7.3. |
| Rule 5 — belief corrections | None assigned. |

**Open ◐ items:** None in chapter text.

**Self-review notes:** Sections 60.4.6 and 60.4.10 match Chapter 56's forward references. ADR-019 accepted.

## Independent review (2026-11-24)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch60-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run: all pass after the fixes below. Gate 11: Rule 1 (60.1 dependency of everything; clustered on-premises IdPs, SaaS as someone else's problem, big-bang migrations; Table 60.5; 60.7.3); Rule 2 (NN.2.1 Where this sits with Figure 60.0 built by `where()` on CD-8; neighbours named by C-/TB-/AF-/AZ- IDs, all verified against ENTERPRISE_ONE; AP-xx used only as principles; metadata matches the text); Rule 3 (only the canonical highlight depicts architecture; other figures are sequences, timelines or comparisons); Rule 4 (60.5.3 Halden from AD FS to C-01 in ten steps (extends FS-01, FS-08); failure branches (gained access; Region loss)); Rule 5 (When not to use it, at least three cases with alternatives; claims conditional). Ten-part structure present (NN.1–NN.10, five mental models each ending in a rule). Illustrative values labelled; no realistic-looking credentials; code and Terraform/YAML labelled teaching or illustrative, not production-ready.

| # | Finding | Disposition |
|---|---|---|
| 1 | Minor — the walkthrough used Entra staged rollout and a domain conversion without saying that Halden's domain must first be federated to Halden's AD FS in C-01's tenant (with password hash synchronisation), the precondition for both. **Fixed** (step 3). | fixed |
| 2 | Spot-checks ✔: Entra backup authentication system limits; Microsoft's Okta and AD FS migration guidance; Lab 45 part two (storm 222/s, failover tests). Halyard references consistent with Chapters 53–56 (date, names, HSM keys created in recovery). | accepted with note |
| 3 | ADR-019 re-read against 60.4.2 (Region-local keys; KMS multi-Region keys rejected): consistent; status line updated. | accepted with note |

Checks after the fixes: `python3 publication/html/build.py` OK; runpage 0 errors on ch53–ch60a and canonical.html; balanced `<div>` on all 68 site pages; canonical.py and mmdfigs.py `--check` clean; tools/listing.py OK (Python listings); YAML/HCL listings 58.1, 59.1 and 59.2 diffed by hand against their lab files (verbatim); Mermaid check OK (Chapters 55, 59); headless-Chrome screenshots of ch54, ch55, ch58, ch60 and canonical.html (CD-6) inspected. Labs re-run: 35 (11), 43 (15), 44 (12), 45 (19), 41 (12), 42 (13, 1 skipped) — all pass; fixtures synthetic (3,332 records, all `_synthetic`); no private keys in the tree outside `.generated/`. Deferred to pending items: CROSS_REFERENCES §3 entries (book-wide Phase 6 item).
