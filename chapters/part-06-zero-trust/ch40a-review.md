# Chapter 40A — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Catalogue row for 40A: SSF, CAEP, RISC, RFC 8417, 8935, 8936, 9493 — all covered (40A.4.1–40A.4.9); stream setup and event delivery shown (Figures 40A.1, 40A.2). |
| 2 Technical accuracy | Pass (self), ◐ | SSF ✔ C40A-01 (three targeted reads incl. statuses, subjects, stream-updated, security considerations); RFC 8935 ✔ C40A-02; RFC 8936 ✔ C40A-03; RFC 9493 ✔ C40A-04; RISC ✔ C40A-05; CircleCI ✔ C40A-06; RFC 8417 ✔ C40A-07. ◐ RISC acronym expansion inconsistent between BIBLIOGRAPHY and ACRONYMS (not expanded in the chapter). |
| 3 Standards | Pass | RFC 8417/8935/8936/9493 catalogue rows moved ◐ → ✔. |
| 4 Diagrams | Pass | Figure 40A.0 (ch40a-where, CD-2 — chosen because CD-7 does not show C-30); Figure 40A.1 Mermaid sequence converted (ch40a-mmd-1); interactive Figure 40A.2 (ch40a-ssf-delivery stepper, three modes) with static table. Canonical `--check` 44 variants valid; mmdfigs `--check` up to date (51 blocks); Mermaid parses (check.mjs); runpage errors 0; balanced `<div>` on all pages; headless-Chrome screenshot of Chapter 37 (Figures 37.0 and 37.1) inspected. |
| 5 Implementation | Pass | Lab 39: 13 tests over real TLS 1.3 with ES256 SETs. Drafting finding: the poll endpoint first looked up the stream from the request body (which RFC 8936 does not carry) — fixed to use the path. Listing 40A.1 verbatim (listing.py OK). Deviation recorded. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 40A.1.1 (lifetimes, logout protocols, proprietary webhooks → SET layers → SSF) |
| Rule 1 — where to use / not use | Table 40A.4; 40A.7.3 |
| Rule 2 — N.2.1 Where this sits | 40A.2.1, Figure 40A.0 (CD-2); names C-30, C-01, C-03, C-11, C-12, C-31, C-05, C-29, C-19, C-18, C-37, C-38, TB-7, AZ-12, AP-08 |
| Rule 2 — shown in an Enterprise One flow | 40A.5.3 (FS-08 extension, LF-03, AZ-12) |
| Rule 3 — canonical diagrams only for architecture | Figure 40A.0; Figures 40A.1–40A.2 are sequences |
| Rule 4 — complete numbered walkthrough + failure branch | 40A.5.3: nine steps across C-12, C-11, C-01, C-30 (receiver and transmitter), C-19, C-18, SaaS (push), partner (poll), C-38/C-29; failure branch: receiver rejecting with invalid_audience for three weeks; paused stream |
| Rule 4 — flagship scenario | Extends FS-08 (owner Ch 19) as §3A.4 requires |
| Rule 5 — When not to use it | 40A.7.3 (six) |
| Rule 5 — belief corrections | None owned |

**◐ items and probe points for the independent reviewer**

- ◐ RISC expansion (records only).
- Probe: 40A.4.4 states SSF's PUT replace returns 200 — from the SSF read (C40A-01); Lab 39 does not implement PUT (recorded).
- Probe: hub re-signing SETs (40A.5.3 step 4) is Enterprise One's design; SSF does not define hubs.

**Status: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,500 words; N.5 ≈700 words.

## Independent review — disposition (v0.1.1, 2026-11-23)

Review: `ch40a-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 3, Nit 1). Pre-review copy: `archive/ch40a-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R40A-01 | Fixed: BIBLIOGRAPHY [OIDF-RISC] title and expansion per the specification; ACRONYMS already correct; register C40A-05 ◐ → ✔. |
| R40A-02 | Fixed: §40A.4.10 back-channel logout is optional. |
| R40A-03 | Fixed: §40A.5.3 step 4 states the hub is Enterprise One's design and its trust consequence. |
| R40A-04 | Fixed: §40A.1.1 publication vs approval-announcement dates. |

Lab 39: 13/13 pass, no code change. Mermaid parses. Gate 11 passes. No ◐ remains. **Status: COMPLETE (v0.1.1).**
