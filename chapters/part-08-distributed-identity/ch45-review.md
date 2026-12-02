# Chapter 45 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 14 topics plus RFC 9728 and OWASP mapping: architecture 45.4.1; gateway identity 45.4.2; OAuth-protected APIs 45.4.2; JWT validation 45.4.3; introspection 45.4.4; scopes and audience 45.4.5; mTLS 45.4.2/Table 45.4; token exchange 45.4.8; API authorization 45.4.7; policies and rate limiting 45.4.9; API keys 45.3.4; monitoring 45.4.10. |
| 2 Technical accuracy | Pass (self) | OWASP 2023 ✔ C45-01; RFC 9728 ✔ C45-02; Optus ✔ C45-03 (allegations stated as such); RFC 9068 typ ✔ C12A-02; RFC 9470 ✔ (Ch 7). |
| 3 Standards | Pass | Statuses as catalogue; RFC 9728 and OWASP rows updated to ✔. |
| 4 Diagrams | Pass | Figure 45.0 (ch45-where, CD-5); interactive 45.1 (ch45-request stepper, 3 modes) and 45.2 (ch45-owasp cards) with static tables. No Mermaid. canonical --check valid; runpage 0 errors. |
| 5 Implementation | Pass | Lab 16: 9 Rego tests (real OPA 1.22.4) + 16 Python tests pass. Listing 45.1 verbatim (listing.py OK); Listing 45.2 (Rego) checked verbatim by script. Deviation recorded (Python gateway instead of Envoy). |
| 6 Security | Pass | Threat-model table present; STRIDE per scenario; detective and recovery link to Ch 53/56. |
| 7 Operations | Pass | Table 45.3; fail modes stated (gateway closed; service closed for writes; PDP outage 503). |
| 8 Cross-references | Pass | Owners cited: 12A, 13–15, 21, 24, 26–27, 30, 34, 52A. |
| 9 Editorial | Pass | Tables 45.1–45.6 captioned in order; glossary/acronyms added. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 45.1.1 (cookies/none → API keys → Basic → OAuth bearer → RFC 8707/9068/9449/9728) |
| Rule 1 — where to use / not | Tables 45.4, 45.5; 45.7.3 |
| Rule 2 — Where this sits | 45.2.1, Figure 45.0 (CD-5): C-03, C-07, C-18, C-21, C-17, C-15, C-16, C-38, C-29, TB-0, TB-3, TB-4, AF-04, AF-13, AZ-01..03, AZ-11 |
| Rule 2 — in an E1 flow | 45.5.3 |
| Rule 3 | Figure 45.0 only architecture view; 45.1 sequence stepper; 45.2 comparison |
| Rule 4 — walkthrough + failure | 45.5.3 nine steps extending FS-04 (owner Ch 14) and FS-07 (owner Ch 27); attack branch BOLA scraping; failure branch PDP down |
| Rule 5 — When not to use it | 45.7.3 (six) |
| Rule 5 — belief corrections | JWT-vs-opaque decision per API class (Table 45.5) consistent with Ch 12A; closes ENTERPRISE_ONE §12 open item |

**◐ items and probe points for the independent reviewer**

- Probe: Table 45.5 is Enterprise One's decision; illustrative volumes from ENTERPRISE_ONE §1.3.
- Probe: 404-for-BOLA is a design choice, not a standard requirement.
- Probe: RFC 6750 §5.3 wording ('should not be passed in page URLs') from prior knowledge of the RFC text.

**Status at self-review: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,700 words; N.5 ≈660 words.

## Independent review (2026-11-23)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch45-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run by the independent reviewer (single agent, did not draft the chapter): all pass after the fixes below. Gate 11: Rule 1 (NN.1 why/predecessors; NN.7 decision table and When not to use it), Rule 2 (NN.2.1 Where this sits, Figure 45.0 built with `where()`; neighbours named by ID; metadata matches), Rule 3 (only the canonical highlight is architecture; other figures are sequences/comparisons), Rule 4 (complete NN.5 walkthrough with failure/attack branch extending FS-04 and FS-07), Rule 5 (When not to use it with alternatives ; JWT-vs-opaque decision consistent with Ch 12A). Illustrative values labelled; no realistic secrets; attacks written defensively with lab-only demonstrations; code labelled as teaching code.

| # | Finding | Disposition |
|---|---|---|
| 1 | Minor — Labs 16 and 40 accepted only `typ` `at+jwt`; RFC 9068 §4 requires RSs to accept `at+jwt` or `application/at+jwt` (verified). **Fixed** in both labs, Listing 45.1 and 45.4.3 text; Lab 16 regression test added (17 Python tests). Pre-change sources archived in archive/ch45-v0.1.0-prereview/ and archive/ch52a-v0.1.0-prereview/. | fixed |
| 2 | Minor — walkthrough step 8 omitted the introspection-on-execute that Table 45.5 prescribes for payments. **Fixed**. | fixed |
| 3 | Minor — attack branch implied a JWT access token cannot be stopped after family revocation, inconsistent with Ch 40/47 (gateway is a CAEP receiver). **Fixed** (revocation ends the attack; the deny path protected other customers). | fixed |
| 4 | Nit — 404-for-BOLA now stated as an Enterprise One design choice that HTTP permits, not a standard requirement. **Fixed**. | fixed |
| 5 | Nit — RFC 6750 §5.3 wording re-checked and quoted precisely (✔). **Fixed**. | fixed |
| 6 | Nit — `enterprise_one_elements` lacked C-19, TB-4, AF-05 used in the text. **Fixed**. | fixed |
| 7 | Probe — Table 45.5 volumes illustrative (ENTERPRISE_ONE §1.3). **Accepted with note**. | accepted with note |

Checks after the fixes: build OK; runpage 0 errors; balanced `<div>` on all 59 pages; canonical.py and mmdfigs.py `--check` clean; listings verbatim; Mermaid check OK (Chapters 46, 50, 52A); headless-Chrome screenshots of ch45, ch50, ch52a and canonical.html inspected. Deferred to pending items: none for this chapter (CROSS_REFERENCES §3 entries remain with the book-wide Phase 6 item).
