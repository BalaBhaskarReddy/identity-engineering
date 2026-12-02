# Chapter 62 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE v1.0.0 after the independent review of 2026-11-24 (below)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Spec topics: identity architecture maturity (62.4.6, 62.4.9), governance models (62.4.1), ownership (62.4.2), control frameworks and risk management (62.4.3), access governance (cross-ref Ch 42), NHI governance (62.4.2 ownership rules, Table 62.3), KPIs (62.4.7), audit readiness (62.4.8), architecture review (62.4.4), enterprise maturity assessment (62.4.9). |
| 2 Technical accuracy | Pass (self) | CISA ZTMM v2.0 and CSF 2.0 Tiers presented as published (C62-01, C61-05); the maturity model labelled as the book's own; ADR counts from the index (C62-02); KPI values labelled illustrative except decision debt. |
| 3 Standards | Pass | CISA ZTMM v2.0 (Apr 2023), CSF 2.0 (26 Feb 2024), OWASP NHI Top 10 (2025). |
| 4 Diagrams | Pass | Figure 62.0 (ch62-where, CD-8); interactive 62.1 (ch62-radar, own generator); Mermaid 62.2 ARB decision tree (ch62-mmd-1). |
| 5 Implementation | Pass (n/a) | Exercises on the book's own records. |
| 6 Security | Pass | Table 62.8 governance threat model. |
| 7 Operations | Pass | 62.8 cadence, tooling, people; Table 62.6 failure modes. |
| 8 Cross-references | Pass | Ch 11, 19, 22, 25–27, 29, 36, 37, 40, 41–43, 45, 52, 52A, 53, 55, 57, 60, 61, 64. |
| 9 Editorial | Pass | Tables 62.1–62.8; acronyms ARB, KPI, KRI, RACI. |
| 10 Independent review | Pass (2026-11-24, below) | Single agent that did not draft the chapter |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 62.1.1–62.1.2: identity as project, compliance-driven governance, maturity models as targets — limits stated. |
| Rule 1 — use / not | Table 62.7; 62.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 62.2.1 Figure 62.0 (CD-8) + paragraph: ownership (C-12, C-11, LF-06, LF-10, C-22, C-35), decisions (C-14→C-15, C-01, C-03, C-06, C-07, C-13/TB-8, C-34/TB-10), measurement (C-38, C-29, C-30), custody C-26. |
| Rule 2 — E1 flow before isolation | 62.5.1 partner-agent write-access request through ARB, C-07, C-18, C-15, C-11, C-38/C-29. |
| Rule 3 — canonical diagrams | CD-8 highlight; radar (comparison) and decision tree only. |
| Rule 4 — complete walkthrough + failure branch | 62.5.1 nine steps; failure branch: decision made in a chat thread (scope added to C-07). |
| Rule 4 — flagship | None owned; consistent with 57.5.3 settlement API policy. |
| Rule 5 — When not to use it; conditional claims | 62.7.3; ZTMM not presented as a private-sector target; level 4 not a universal goal. |
| Rule 5 — belief corrections | None assigned; RBAC-not-obsolete (Ch 22) not contradicted. |

**Open ◐ items:** C62-01 pillar name 'Networks' (CISA text not fetched directly; Microsoft rendering used for functions).

**Self-review notes:** Self-assessment consistent with Table 60.3 (operations level 3, C-03 level 4) and with open items recorded elsewhere (Halden migration, ADR-012 unwritten, Kerberos-only apps). KPI 'phishing-resistant workforce sign-ins' set to 95% (illustrative) to match Halden's 400 users.

Checks: `python3 publication/html/build.py` OK (70 chapters); `node /tmp/mmd/check.mjs` OK (1 block); `runpage.mjs` 0 errors on ch61–ch64 and index.html; balanced `<div>` on all site pages; `canonical.py --check` (70 variants) and `mmdfigs.py --check` (61 blocks) clean; `tools/listing.py` exit 0 (no listings); headless Chrome screenshots of the page and of each interactive figure inspected (explorer and recovery column subtitles shortened after inspection).

## Independent review (2026-11-24)

Reviewer: single agent that did not draft the chapter. Verdict: **APPROVE WITH MINOR REVISIONS** (Critical 0, Major 0, Minor 1, Nit 0); applied → **COMPLETE v1.0.0**. Pre-review copy: `archive/ch62-v0.1.0-prereview/`.

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| IR62-01 | Minor | Gate 9: CISO, CIO, MSA, MTTD/MTTR and PIV not expanded on first use. | Fixed; added to ACRONYMS.md. |

**Verified:** ADR register (22 ADRs: 5 Accepted — 003, 004, 010, 019, 020; 2 Proposed — 001, 002; 15 Planned; 0 Superseded) matches `adr/` and ARCHITECTURE_DECISIONS.md §2 (RV12-11). ADR status vocabulary matches §1. CSF 2.0 functions and Tiers (C61-05). CISA ZTMM v2.0 stages and Identity functions as C62-01. Storm-0558 CSRB findings as RV10-10 (secondary). Every C-/AF-/AZ-/LF-/TB-/R-/AP- identifier exists in ENTERPRISE_ONE.md; AT-14 exists in canonical.py CD-9; R-13 is in §11 with its §13 log line and the pre-change copy archived. Values in Tables 62.5 and Figure 62.1 are marked illustrative (decision debt counted). Self-assessment consistent with Table 60.3.

**◐ items:** C62-01 resolved — "Networks" per security.cms.gov and Microsoft; CISA's press release writes "Network" (RV12-04).

**Gate 11:** Rule 1 — 62.1, Table 62.7, 62.7.3 (five cases). Rule 2 — 62.2.1 Figure 62.0 (CD-8, `where("ch62-where")`) with paragraph; E1 flow 62.5.1. Rule 3 — CD-8 highlight; radar (comparison) and decision tree only. Rule 4 — 62.5.1 nine steps, failure branch (decision in a chat thread). Rule 5 — 62.7.3; ZTMM not a private-sector target. **All gates pass.**

Checks after the fixes: `python3 publication/html/build.py` OK (70 chapters); `node /tmp/mmd/check.mjs` OK on Chapters 61 and 62 (no Mermaid in 63, 64); `runpage.mjs` 0 errors on ch61–ch64, canonical.html and index.html; balanced `<div>` on all 72 site pages; `canonical.py --check` (70 variants) and `mmdfigs.py --check` (61 blocks) clean; `tools/listing.py` exit 0; standalone headless-Chrome renders of Figures 61.1, 61.2, 62.1, 63.1, 63.2, 64.1 and 64.2 inspected (complete at rest).
