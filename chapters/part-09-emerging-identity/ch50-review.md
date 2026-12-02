# Chapter 50 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 16 topics plus TSL/BSL, DCQL, mdoc, HAIP, DC API, wallet and key attestation, EUDI: VCDM 50.4.1; issuer/holder/verifier 50.4.2–50.4.4; issuance 50.4.5; presentation 50.4.6; verification and selective disclosure 50.4.7; wallets 50.4.3/50.4.8; revocation 50.4.9; lifecycle 50.4.10; privacy 50.4.11. |
| 2 Technical accuracy | Pass (self) | C50-01…C50-07, C50-09 ✔; C50-08 ◐ secondary; C11-05/C11-06 reused (consistent with Ch 11). |
| 3 Standards | Pass | Catalogue rows updated (SD-JWT VC, TSL, BSL, DC API, 18013-7, ARF). |
| 4 Diagrams | Pass | Figure 50.0 (ch50-where, CD-4); Mermaid 50.1 (issuance + presentation sequence, ch50-mmd-1, check.mjs OK after removing a semicolon); interactive 50.2 (ch50-lifecycle stepper). |
| 5 Implementation | Pass | Lab 32: 13 tests with the real sd-jwt 0.10.4 library. Listings 50.1, 50.2 verbatim. |
| 6 Security | Pass | Threat-model table present; STRIDE per scenario; detective and recovery link to Ch 53/56. |
| 7 Operations | Pass | Table 50.2; status-cache bound as policy. |
| 8 Cross-references | Pass | Ch 8, 9, 11, 12A, 13–16, 35, 49, 51. |
| 9 Editorial | Pass | Tables 50.1–50.4. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 | 50.1.1 (documents → verification APIs → federation → VCs; VC 1.0 fragmentation → VC 2.0, SD-JWT, OpenID4VC, HAIP; eIDAS 2.0) |
| Rule 1 — use / not | Table 50.3; 50.7.3 |
| Rule 2 | 50.2.1, Figure 50.0 (CD-4): C-36, C-03, C-04, C-05, C-26, EXTISS, WALLET, TLIST, CAPPS, AF-18, TB-2C |
| Rule 2 — E1 flow | 50.5.3 |
| Rule 3 | Figures 50.1 sequence and 50.2 stepper |
| Rule 4 | 50.5.3 ten steps (wallet onboarding AF-18 + Enterprise One issuance); attack branch copied credential; failure branch revoked PID and cache bound |
| Rule 5 | 50.7.3 (five) |
| Belief corrections | Decentralized identity does not eliminate trust — repeated for wallets in 50.7.2 (owner Ch 49) |

**◐ items and probe points for the independent reviewer**

- ◐ C50-08 ARF v3.0.0 and CIR 2025/848 (secondary).
- ◐ ISO/IEC 18013-5 second edition year (HAIP refers to it).
- Probe: format identifiers dc+sd-jwt and mso_mdoc confirmed via HAIP (C50-04), not OpenID4VCI Appendix A text.
- Probe: DCQL example claim path for age is illustrative.

**Status at self-review: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,700 words; N.5 ≈680 words.

## Independent review (2026-11-23)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch50-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run by the independent reviewer (single agent, did not draft the chapter): all pass after the fixes below. Gate 11: Rule 1 (NN.1 why/predecessors; NN.7 decision table and When not to use it), Rule 2 (NN.2.1 Where this sits, Figure 50.0 built with `where()`; neighbours named by ID; metadata matches), Rule 3 (only the canonical highlight is architecture; other figures are sequences/comparisons), Rule 4 (complete NN.5 walkthrough with failure/attack branch), Rule 5 (When not to use it with alternatives ; repeats the decentralized-trust correction (50.7.2)). Illustrative values labelled; no realistic secrets; attacks written defensively with lab-only demonstrations; code labelled as teaching code.

| # | Finding | Disposition |
|---|---|---|
| 1 | ◐ C50-08 — primary sources: ARF v3.0.0 release of 23 July 2026 (Functional Conformance Assessment Framework, trust anchors from TLs and LoTEs) and CIR (EU) 2025/848 of 6 May 2025 on registration of wallet-relying parties (EUR-Lex). **Fixed** (◐ → ✔; bibliography EUDI-ARF-3.0, EU-2025-848). | fixed |
| 2 | ◐ ISO/IEC 18013-5 second edition — ISO lists it as DIS (edition 2, enquiry phase, to replace :2021); no publication year exists. **Fixed** (C50-10 ✔; catalogue ◐ → ✔). | fixed |
| 3 | Minor — SD-JWT VC is now revision -27 (16 Nov 2026, IESG evaluation); claims re-checked against -27 and the non-disclosable list completed (`vct`, `aka_vcts`). **Fixed** (chapter, catalogue, bibliography). | fixed |
| 4 | Nit — Token Status List re-checked: -21, RFC Editor queue, no RFC number. No change. | verified, no change |
| 5 | Nit — acronyms LoTE and MSO added. **Fixed**. | fixed |
| 6 | Probes — format identifiers confirmed (typ `dc+sd-jwt` in -27; `mso_mdoc` via HAIP); DCQL age path illustrative. **Accepted with note**. | accepted with note |

Checks after the fixes: build OK; runpage 0 errors; balanced `<div>` on all 59 pages; canonical.py and mmdfigs.py `--check` clean; listings verbatim; Mermaid check OK (Chapters 46, 50, 52A); headless-Chrome screenshots of ch45, ch50, ch52a and canonical.html inspected. Deferred to pending items: none for this chapter (CROSS_REFERENCES §3 entries remain with the book-wide Phase 6 item).
