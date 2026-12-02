# Chapter 40 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All eleven topics: CAE (40.4.1), contextual identity (40.4.2), risk-based access (40.4.3), device posture (40.4.4), location and behaviour (40.4.5), session re-evaluation (40.4.6), dynamic authorization (40.4.7), identity risk signals (40.4.8, Table 40.2), continuous trust assessment (40.4.9), policy enforcement, revocation and reauthentication (40.4.10, Table 40.3). |
| 2 Technical accuracy | Pass (self) | CAEP 1.0 events and claims ✔ C40-01; Microsoft CAE ✔ C40-02 (critical events, 28 h, 15 min, IP enforcement, strict location preview, 1 h non-CAE default); RFC 9470 ✔ C7-01; RISC ✔ C40A-05; Okta 2023 ✔ C40-03. |
| 3 Standards | Pass | CAEP/RISC OpenID Final 29 Aug 2025; RFC 9470 PS Sep 2023. |
| 4 Diagrams | Pass | Figure 40.0 (ch40-where, CD-7); Figure 40.1 Mermaid sequence converted (ch40-mmd-1, step-through); interactive Figure 40.2 (ch40-reevaluation stepper, two modes) with static table. Canonical `--check` 44 variants valid; mmdfigs `--check` up to date (51 blocks); Mermaid parses (check.mjs); runpage errors 0; balanced `<div>` on all pages; headless-Chrome screenshot of Chapter 37 (Figures 37.0 and 37.1) inspected. |
| 5 Implementation | Pass | Lab 28: 8 Rego + 8 Python tests; drafting finding: an unknown tier made the whole decision undefined (fixed; PEP treats undefined as deny). Lab 29: 8 tests. Listing 40.1 (Rego) verified verbatim by script; Listing 40.2 verbatim (listing.py OK). |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 40.1.1 (time → risk at sign-in → change-driven re-evaluation) |
| Rule 1 — where to use / not use | Table 40.5; 40.7.3 |
| Rule 2 — N.2.1 Where this sits | 40.2.1, Figure 40.0 (CD-7); names C-31, C-05, C-29, C-01, C-03, C-15, C-19, C-18, C-30, AZ-12, FS-09, FS-08 |
| Rule 2 — shown in an Enterprise One flow | 40.5.3 (AF-01, AZ-12) |
| Rule 3 — canonical diagrams only for architecture | Figure 40.0; Figure 40.1 is a sequence; Figure 40.2 a stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 40.5.3: eight steps (session-established, replay blocked by device certificate, session-presented from SaaS, risk-level-change, IdP revocation, receivers, recovery, records); failure branch: receiver that does not listen; false positive at medium risk |
| Rule 5 — When not to use it | 40.7.3 (six) |
| Rule 5 — belief corrections | None owned; consistent with FS-08/FS-09 objectives (one minute at receivers) |

**◐ items and probe points for the independent reviewer**

- Probe: lifetimes in 40.8.1 (10-minute workforce access tokens) are illustrative — check consistency with Chapters 10 and 13.
- Probe: 40.5.3 treats the SaaS tenant as a CAEP transmitter of session-presented — vendor-dependent, stated as Enterprise One's assumption.

**Status: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,650 words; N.5 ≈690 words.

## Independent review — disposition (v0.1.1, 2026-11-23)

Review: `ch40-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 2, Nit 1). Pre-review copy: `archive/ch40-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R40-01 | Fixed: §40.5.3 step 2 — C-19 never sees the cookie. |
| R40-02 | Fixed: strict location enforcement marked public preview. |
| R40-03 | Fixed: Figure 40.1 label "via hub C-30"; re-rendered. |

Labs 28 (8 Rego + 8) and 29 (8) pass, no code change. Mermaid parses. Gate 11 passes. No ◐ remains. **Status: COMPLETE (v0.1.1).**
