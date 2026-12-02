# Chapter 57 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE after the independent review below

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Spec topics: platform architecture 57.4.1; IdP selection 57.4.3; authentication 57.4.4; federation and broker 57.4.5; authorization 57.4.6; directory 57.4.7; lifecycle 57.4.8; audit and compliance 57.4.9; integration patterns 57.4.10; reference ADRs 57.4.11. |
| 2 Technical accuracy | Pass (self) | Synthesis of verified chapter content; Entra backup authentication via C60-01; Midnight Blizzard facts as C53-02. |
| 3 Standards | Pass | Standards referenced by owner chapters; no new standards claims. |
| 4 Diagrams | Pass | Figure 57.0 (ch57-where, CD-8); interactive 57.1 (ch57-buildbuy cards), 57.2 (ch57-onboarding stepper). |
| 5 Implementation | Pass | No dedicated lab (exercises over Labs 05, 16, 21, 39, 44, 35, 46); no listings. |
| 6 Security | Pass | Table 57.9 platform threat model. |
| 7 Operations | Pass | Table 57.7 failure modes; 57.8 teams, objectives, roadmap. |
| 8 Cross-references | Pass | Ch 4, 8, 13–17, 19, 25–27, 29–36, 41–46, 52A, 53–56, 58–60A. |
| 9 Editorial | Pass | Tables 57.1–57.9. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 57.1.1–57.1.2 directory-as-platform → suites → identity as app feature, with limits. |
| Rule 1 — use / not | Table 57.8; 57.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 57.2.1 Figure 57.0 (CD-8) + paragraph naming every layer by C-xx with AF/AZ/LF and the artefacts that cross layer boundaries. |
| Rule 2 — E1 flow before isolation; neighbours say what crosses | 57.5.3 settlement API walkthrough across catalogue, C-22, C-23, C-07, C-06, C-17, C-14/15, C-18, C-21, C-34, C-11, C-38, C-29. |
| Rule 3 — canonical diagrams | CD-8 highlight; other figures are comparison and stepper. |
| Rule 4 — complete walkthrough + failure branch | 57.5.3 nine steps; failure branch (side road). |
| Rule 4 — flagship | Table 57.6 maps FS-01…FS-10 to layers (synthesis); links owners without repeating them. |
| Rule 5 — When not to use it; conditional claims | 57.7.3; conditional claims in 57.7.2. |
| Rule 5 — belief corrections | None assigned; consistent with ADR-004 and AP-02. |

**Open ◐ items:** None.

**Self-review notes:** Resolves ENTERPRISE_ONE §12 items (broker placement, IGA/PAM/SIEM sourcing); ADR-004 accepted.

## Independent review (2026-11-24)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch57-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run: all pass after the fixes below. Gate 11: Rule 1 (57.1 identity assembled per application; directory, suite and application-feature predecessors; Tables 57.3 and 57.8; 57.7.3); Rule 2 (NN.2.1 Where this sits with Figure 57.0 built by `where()` on CD-8; neighbours named by C-/TB-/AF-/AZ- IDs, all verified against ENTERPRISE_ONE; AP-xx used only as principles; metadata matches the text); Rule 3 (only the canonical highlight depicts architecture; other figures are sequences, timelines or comparisons); Rule 4 (57.5.3 settlement API from registration to first production decision across nine capabilities; side-road failure branch; Table 57.6 maps FS-01…FS-10); Rule 5 (When not to use it, at least three cases with alternatives; claims conditional). Ten-part structure present (NN.1–NN.10, five mental models each ending in a rule). Illustrative values labelled; no realistic-looking credentials; code and Terraform/YAML labelled teaching or illustrative, not production-ready.

| # | Finding | Disposition |
|---|---|---|
| 1 | No defects found in the text. ADR-004 checked against ENTERPRISE_ONE §12 and Chapter 17 (single workforce OP; broker for partners only); its status line updated. | accepted with note |
| 2 | Investigation 57.10.3 re-uses the verified Midnight Blizzard account (Chapter 53); no new incident claims. | accepted with note |

Checks after the fixes: `python3 publication/html/build.py` OK; runpage 0 errors on ch53–ch60a and canonical.html; balanced `<div>` on all 68 site pages; canonical.py and mmdfigs.py `--check` clean; tools/listing.py OK (Python listings); YAML/HCL listings 58.1, 59.1 and 59.2 diffed by hand against their lab files (verbatim); Mermaid check OK (Chapters 55, 59); headless-Chrome screenshots of ch54, ch55, ch58, ch60 and canonical.html (CD-6) inspected. Labs re-run: 35 (11), 43 (15), 44 (12), 45 (19), 41 (12), 42 (13, 1 skipped) — all pass; fixtures synthetic (3,332 records, all `_synthetic`); no private keys in the tree outside `.generated/`. Deferred to pending items: CROSS_REFERENCES §3 entries (book-wide Phase 6 item).
