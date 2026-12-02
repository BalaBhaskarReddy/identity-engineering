# Chapter 64 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE v1.0.0 after the independent review of 2026-11-24 (below)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass | Spec list: all 20 areas in Tables 64.2–64.3; architecture (64.4.1), deployment model (64.4.3), technology decisions (64.4.4), security boundaries and trust relationships (64.4.5), data flows (64.4.6), threat model (64.4.8, Table 64.13), operational model (64.4.7), implementation roadmap (64.8); capstone project and final challenge (64.10). |
| 2 Technical accuracy | Pass (self) | Synthesis of verified chapter content; FS traces checked against owner walkthrough step lists (8.5.3, 10.5.3, 14.5.3, 17.5.3, 19.5.3–4, 27.5.3, 28.5.3, 30.5.3, 33.5.3) and 52.5.3/52A.5.3 for 64.5.2; ADR register from the index. |
| 3 Standards | Pass | Refers to Chapter 61 for statuses. |
| 4 Diagrams | Pass | Figure 64.0 (ch64-where, CD-8, all 40 nodes); CD-1…CD-9 placed in 64.4.1; interactive 64.1 (ch64-explorer stepper, ten modes), 64.2 (ch64-roadmap board). |
| 5 Implementation | Pass (n/a) | Capstone project over all labs. |
| 6 Security | Pass | Table 64.8 consolidated threat model (R-01…R-13 × CD-9) and Table 64.13 summary — fulfils ENTERPRISE_ONE §11's deferral. |
| 7 Operations | Pass | 64.4.7 operational model; Table 64.10 cross-cutting failure modes; roadmap with exit criteria. |
| 8 Cross-references | Pass | Every part of the book; owner sections per FS. |
| 9 Editorial | Pass | Tables 64.1–64.14. |
| 10 Independent review | Pass (2026-11-24, below) | Single agent that did not draft the chapter |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 64.1.1–64.1.2: vendor reference architectures, slideware, project designs — limits stated. |
| Rule 1 — use / not | Table 64.11; 64.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 64.2.1 Figure 64.0 (CD-8, every component) + paragraph naming every layer by C-xx and the artefacts that cross. |
| Rule 2 — E1 flow before isolation | 64.5.1 (ten traces) and 64.5.2. |
| Rule 3 — canonical diagrams | CD-8 highlight; the nine canonical figures placed unchanged; explorer and roadmap are stepper/board. |
| Rule 4 — complete walkthrough + failure branch | 64.5.2 ten steps (Jon leaves while ap-assistant works) across C-12, C-11, C-01, C-02, C-30, C-17, C-34, C-15, C-35, C-37, C-09, C-31, C-38/C-29; failure branch: vendor AS not an SSF receiver. |
| Rule 4 — flagship | FS-01…FS-10 linked to owners, traced not repeated (Table 64.9, Figure 64.1). |
| Rule 5 — When not to use it; conditional claims | 64.7.3; conditions in Table 64.11. |
| Rule 5 — belief corrections | Zero-Trust-does-not-eliminate-perimeter (TB-0 row); agent-not-a-service-account (64.5.2 step 7); none contradicted. |

**Open ◐ items:** None in chapter text.

**Self-review notes:** New risk R-13 (governance decay) added to ENTERPRISE_ONE §11 and logged in §13. No new ADR written; fifteen Planned ADRs listed as decision debt with their interim location.

Checks: `python3 publication/html/build.py` OK (70 chapters); `node /tmp/mmd/check.mjs` n/a (no Mermaid); `runpage.mjs` 0 errors on ch61–ch64 and index.html; balanced `<div>` on all site pages; `canonical.py --check` (70 variants) and `mmdfigs.py --check` (61 blocks) clean; `tools/listing.py` exit 0 (no listings); headless Chrome screenshots of the page and of each interactive figure inspected (explorer and recovery column subtitles shortened after inspection).

## Independent review (2026-11-24)

Reviewer: single agent that did not draft the chapter. Verdict: **APPROVE WITH MINOR REVISIONS** (Critical 0, Major 0, Minor 3, Nit 1); applied → **COMPLETE v1.0.0**. Pre-review copy: `archive/ch64-v0.1.0-prereview/`.

**Flagship traces (Table 64.9 / Figure 64.1) against the owner walkthroughs:** FS-02 (8.5.3), FS-04 (14.5.3), FS-05 (30.5.3), FS-06 (33.5.3), FS-07 (27.5.3), FS-08 (19.5.4; RISC `account-disabled` from 40A.5.3), FS-09 (10.5.3), FS-10 (28.5.3) agree step by step, and every failure branch named in the table is the owner's. FS-01 and FS-03 corrected (IR64-01). All extension sections cited exist (41.5.1, 16.5.3, 48.5.3, 46.5.4, 58.5.2, 59.5.2, 26.5.3, 40A.5.3, 52.5.3, 52A.5.3).

**ADR register (Table 64.5):** 22 rows match `adr/` (7 files) and the ARCHITECTURE_DECISIONS.md index exactly — 5 Accepted, 2 Proposed, 15 Planned, 0 Superseded; caption correct. **CD-1…CD-9:** titles and contents in 64.4.1 match canonical.py (CD-9 has 14 entry points AT-01…AT-14). **Roadmap:** phases, risks and exit criteria consistent with Tables 62.4/62.5 targets and ADR-020's waves (see IR64-02). Illustrative values marked (roadmap dates, 64.5.2 times, KPI values). Halyard is labelled synthetic in 64.10.3; Scattered Spider facts as C53-08.

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| IR64-01 | Minor | FS-01 trace sent SaaS SCIM `POST /Users` from C-37; 19.5.3 step 4 has C-01 push to SaaS (C-37 serves internal applications) and creates C-02 too. FS-03 trace had C-11 provisioning via SCIM; in 17.5.3 C-11 grants and C-01's SCIM connector provisions. | Fixed in Table 64.9 and Figure 64.1 data. |
| IR64-02 | Minor | Roadmap: Phase 3 "internal mTLS hybrid-required" is part of ADR-020 wave 1, which Phase 2 already names; reads as a separate wave. | Fixed: "completing ADR-020 wave 1" (text and Figure 64.2). |
| IR64-03 | Minor | Gate 9: IAL2, FAL2, NAC, SCPs/RCPs, WAF, DDoS, JWKS, PQ not expanded on first use. | Fixed; missing entries added to ACRONYMS.md. |
| IR64-04 | Nit | 64.5.2 failure branch said Table 63.3 requires SSF receivers "for vendors that accept ID-JAGs"; the table says "require in contracts" generally. | Fixed: wording aligned. |

**Gate 11:** Rule 1 — 64.1, Table 64.11, 64.7.3 (five cases). Rule 2 — 64.2.1 Figure 64.0 (CD-8, `where("ch64-where")`) with paragraph. Rule 3 — all nine canonical diagrams reused (no new architecture picture); explorer and roadmap are sequence and board figures. Rule 4 — 64.5.1 traces all ten flagships (linking owners, not repeating them); 64.5.2 ten-step walkthrough with failure branch (vendor that does not hear). Rule 5 — 64.7.3; costs stated per decision. **All gates pass.**

Checks after the fixes: `python3 publication/html/build.py` OK (70 chapters); `node /tmp/mmd/check.mjs` OK on Chapters 61 and 62 (no Mermaid in 63, 64); `runpage.mjs` 0 errors on ch61–ch64, canonical.html and index.html; balanced `<div>` on all 72 site pages; `canonical.py --check` (70 variants) and `mmdfigs.py --check` (61 blocks) clean; `tools/listing.py` exit 0; standalone headless-Chrome renders of Figures 61.1, 61.2, 62.1, 63.1, 63.2, 64.1 and 64.2 inspected (complete at rest).
