# Chapter 51 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 11 topics plus age assurance: minimisation and attribute disclosure 51.4.1; selective disclosure 51.4.2; ZKP and anonymous credentials 51.4.3; unlinkability and correlation 51.4.4; privacy-preserving authentication 51.4.5; PETs 51.4.6; GDPR 51.4.7; privacy vs fraud 51.4.8; age assurance 51.4.9. |
| 2 Technical accuracy | Pass (self) | C51-01 ✔/◐; C51-02 ✔; C51-03 ✔ secondary; C51-04 ✔. |
| 3 Standards | Pass | BBS cited as IRTF work in progress. |
| 4 Diagrams | Pass | Figure 51.0 (ch51-where, CD-3); interactive 51.1 (ch51-correlation cards). |
| 5 Implementation | Pass (exercises) | No new lab by plan; Lab 32 demonstrates selective disclosure and linkability. |
| 6 Security | Pass | Threat-model table present; STRIDE per scenario; detective and recovery link to Ch 53/56. |
| 7 Operations | Pass | Table 51.3. |
| 8 Cross-references | Pass | Ch 6, 8, 11, 12A, 13–16, 40A, 49, 50, 61. |
| 9 Editorial | Pass | Tables 51.1–51.5. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 | 51.1.1 (collect-everything registration, federation with global ids, stored proofing, telemetry → consent, pairwise sub, GDPR Art 25, cryptographic minimisation) |
| Rule 1 — use / not | Table 51.4; 51.7.3 |
| Rule 2 | 51.2.1, Figure 51.0 (CD-3): C-03, C-04, C-05, C-36, C-38, C-29, REC, RP, AF-04, AF-18, TB-2C |
| Rule 2 — E1 flow | 51.5.2 |
| Rule 3 | Figure 51.1 comparison |
| Rule 4 | 51.5.2 eight steps (pay-later at a partner merchant with pairwise sub and age predicate); failure branch over-asking merchant; attack branch colluding merchants |
| Rule 5 | 51.7.3 (five) |
| Belief corrections | None owned |

**◐ items and probe points for the independent reviewer**

- ◐ GDPR Art 4(5), 5(1)(c), 9(1) not re-fetched (C51-01).
- Probe: retention periods (30 days, 13 months, 90 days) are illustrative.

**Status at self-review: TECHNICAL REVIEW (v0.1.0)** — prose ≈3,600 words; N.5 ≈530 words.

## Independent review (2026-11-23)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch51-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run by the independent reviewer (single agent, did not draft the chapter): all pass after the fixes below. Gate 11: Rule 1 (NN.1 why/predecessors; NN.7 decision table and When not to use it), Rule 2 (NN.2.1 Where this sits, Figure 51.0 built with `where()`; neighbours named by ID; metadata matches), Rule 3 (only the canonical highlight is architecture; other figures are sequences/comparisons), Rule 4 (complete NN.5 walkthrough with failure/attack branch), Rule 5 (When not to use it with alternatives). Illustrative values labelled; no realistic secrets; attacks written defensively with lab-only demonstrations; code labelled as teaching code.

| # | Finding | Disposition |
|---|---|---|
| 1 | ◐ C51-01 — GDPR Art. 4(5), 5(1)(c) and 9(1) checked against the EUR-Lex text; 5(1)(c) now quoted. **Fixed** (◐ → ✔). | fixed |
| 2 | Minor — walkthrough step 7 said C-38 stores the pairwise identifier "only in the mapping table owned by C-03" (self-contradictory). **Fixed** (mapping only at C-03; C-38 receives keyed-hash pseudonyms). | fixed |
| 3 | Nit — `age_over_18` claim/scope now labelled Enterprise One-defined (no OIDC Core age claim). **Fixed**. | fixed |
| 4 | Probe — retention periods illustrative. **Accepted with note**. | accepted with note |
| 5 | No dedicated lab (Lab 32 exercises; Focused depth). **Accepted with note**. | accepted with note |

Checks after the fixes: build OK; runpage 0 errors; balanced `<div>` on all 59 pages; canonical.py and mmdfigs.py `--check` clean; listings verbatim; Mermaid check OK (Chapters 46, 50, 52A); headless-Chrome screenshots of ch45, ch50, ch52a and canonical.html inspected. Deferred to pending items: none for this chapter (CROSS_REFERENCES §3 entries remain with the book-wide Phase 6 item).
