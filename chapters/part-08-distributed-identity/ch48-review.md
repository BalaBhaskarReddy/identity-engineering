# Chapter 48 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 12 topics: architecture 48.4.1; isolation 48.4.2; tenant IdPs 48.4.3; tenant authorization 48.4.4; B2B federation and cross-org trust 48.4.5; delegated admin 48.4.6; onboarding 48.4.7; lifecycle 48.4.8; data isolation 48.4.9; multi-tenant authorization 48.4.4; partner access 48.4.10. |
| 2 Technical accuracy | Pass (self) | BingBang ✔ C48-01; Keycloak Organizations ✔ C48-02; Entra claims validation ✔ C48-03. |
| 3 Standards | Pass | — |
| 4 Diagrams | Pass | Figure 48.0 (ch48-where, CD-4); interactive 48.1 (ch48-tenant stepper, 3 modes). |
| 5 Implementation | Pass | Lab 51: 5 OpenFGA model tests (18 checks, real fga 0.9.0) + 12 Python tests. Listing 48.1 verbatim; .fga excerpt with one comment line omitted (stated). Deviation recorded (no Keycloak). |
| 6 Security | Pass | Threat-model table present; STRIDE per scenario; detective and recovery link to Ch 53/56. |
| 7 Operations | Pass | Table 48.4; lifecycle enforcement points. |
| 8 Cross-references | Pass | Ch 11, 12, 16, 17, 19, 20, 22, 24, 28, 34, 35, 41, 42. |
| 9 Editorial | Pass | Tables 48.1–48.6 in order. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 | 48.1.1 (outsider accounts → bilateral federation → multi-tenant SaaS and multi-tenant app registrations → native organisation features) |
| Rule 1 — use / not | Table 48.5; 48.7.3 |
| Rule 2 | 48.2.1, Figure 48.0 (CD-4): C-06, C-01, C-03, C-07, C-11, C-15, C-16, C-18, C-30, C-38, C-29, TB-7, TB-2W/2C, AF-06, AF-13, AZ-10, AP-02 |
| Rule 2 — E1 flow | 48.5.2 |
| Rule 3 | 48.1 sequence stepper |
| Rule 4 | 48.5.2 ten steps (partner onboarding to termination); attack branch any-tenant token; failure branch same e-mail two IdPs; 48.5.3 extends FS-03 (owner Ch 17) |
| Rule 5 | 48.7.3 (five) |
| Belief corrections | None owned |

**◐ items and probe points for the independent reviewer**

- Probe: 'tenant restrictions on managed devices' stated generically (no product feature claimed).
- Probe: DNS TXT verification token format is Enterprise One's.

**Status at self-review: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,500 words; N.5 ≈850 words.

## Independent review (2026-11-23)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch48-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run by the independent reviewer (single agent, did not draft the chapter): all pass after the fixes below. Gate 11: Rule 1 (NN.1 why/predecessors; NN.7 decision table and When not to use it), Rule 2 (NN.2.1 Where this sits, Figure 48.0 built with `where()`; neighbours named by ID; metadata matches), Rule 3 (only the canonical highlight is architecture; other figures are sequences/comparisons), Rule 4 (complete NN.5 walkthrough with failure/attack branch extending FS-03), Rule 5 (When not to use it with alternatives). Illustrative values labelled; no realistic secrets; attacks written defensively with lab-only demonstrations; code labelled as teaching code.

| # | Finding | Disposition |
|---|---|---|
| 1 | Minor — text said reports grant `can_view` only via `can_use_portal`; the model also grants it via a tenant-granted `support` window (and `can_download` has no support path). **Fixed**. | fixed |
| 2 | Minor — suspension step did not say how already-issued API tokens stop; Table 48.3 says the gateway refuses them. **Fixed** (C-18 refuses by tenant state). | fixed |
| 3 | Minor — Figure 48.0 highlights C-03 but the paragraph did not explain it. **Fixed** (broker edges to C-01/C-03 are the only controlled paths; partner identities never enter those planes; Chapter 17). | fixed |
| 4 | Probes — tenant restrictions stated generically; DNS TXT token format is Enterprise One's. **Accepted with note**. | accepted with note |

Checks after the fixes: build OK; runpage 0 errors; balanced `<div>` on all 59 pages; canonical.py and mmdfigs.py `--check` clean; listings verbatim; Mermaid check OK (Chapters 46, 50, 52A); headless-Chrome screenshots of ch45, ch50, ch52a and canonical.html inspected. Deferred to pending items: none for this chapter (CROSS_REFERENCES §3 entries remain with the book-wide Phase 6 item).
