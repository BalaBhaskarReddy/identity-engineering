# Chapter 49 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All ten topics plus DID 1.1 and Controlled Identifiers: centralized vs decentralized 49.4.1; DIDs/DID Core 49.4.2; methods 49.4.4; documents 49.4.3; resolution 49.4.5; key management 49.4.6; trust models 49.4.7; security and privacy 49.4.8; use cases 49.4.9. |
| 2 Technical accuracy | Pass (self) | DID 1.1 ✔ C49-01; CID ✔ C49-02; did:web ✔ C49-03; Ronin ✔ C49-04; did:key ◐ C49-05. |
| 3 Standards | Pass | DID 1.0 Rec, DID 1.1 CR Snapshot, CCG specs labelled as such. |
| 4 Diagrams | Pass | Figure 49.0 (ch49-where, CD-4 with the new wallet branch — canonical.py extended, ENTERPRISE_ONE §13 row); interactive 49.1 (ch49-trust stepper, 3 modes). |
| 5 Implementation | Pass | Lab 32 part A: 4 of 13 tests. Listing 49.1 verbatim. |
| 6 Security | Pass | Threat-model table present; STRIDE per scenario; detective and recovery link to Ch 53/56. |
| 7 Operations | Pass | Table 49.3. |
| 8 Cross-references | Pass | Ch 4A, 9, 11, 16, 20, 28, 31, 32, 35, 50, 51. |
| 9 Editorial | Pass | Tables 49.1–49.5. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 | 49.1.1 (issued identifiers → PGP web of trust → user-centric → ledgers → W3C DID) |
| Rule 1 — use / not | Table 49.4; 49.7.3 |
| Rule 2 | 49.2.1, Figure 49.0 (CD-4): C-36, C-03, C-26, EXTISS, WALLET, TLIST, AF-18, TB-2C |
| Rule 2 — E1 flow | 49.5.2 |
| Rule 3 | CD-4 extended in canonical.py (not a local copy); Figure 49.1 is a sequence stepper |
| Rule 4 | 49.5.2 nine steps (accountant credential for a business loan); attack branch domain hijack; failure branch lost did:key |
| Rule 5 | 49.7.3 (six) |
| Belief corrections | **Owner: decentralized identity does not eliminate trust** — 49.3.2, 49.7.2, Figure 49.1, investigation |

**◐ items and probe points for the independent reviewer**

- ◐ C49-05 did:key spec version.
- ◐ DID Resolution v0.3 maturity.
- Probe: 'EUDI issuers trusted through trusted lists and certificates rather than DID methods' rests on C50-08 (secondary).

**Status at self-review: TECHNICAL REVIEW (v0.1.0)** — prose ≈3,800 words; N.5 ≈490 words.

## Independent review (2026-11-23)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch49-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run by the independent reviewer (single agent, did not draft the chapter): all pass after the fixes below. Gate 11: Rule 1 (NN.1 why/predecessors; NN.7 decision table and When not to use it), Rule 2 (NN.2.1 Where this sits, Figure 49.0 built with `where()`; neighbours named by ID; metadata matches), Rule 3 (only the canonical highlight is architecture; other figures are sequences/comparisons), Rule 4 (complete NN.5 walkthrough with failure/attack branch), Rule 5 (When not to use it with alternatives ; owns 'decentralized identity does not eliminate trust' (49.7.2)). Illustrative values labelled; no realistic secrets; attacks written defensively with lab-only demonstrations; code labelled as teaching code.

| # | Finding | Disposition |
|---|---|---|
| 1 | ◐ C49-05 did:key — verified: *The did:key Method v0.9* (CCG draft), no update/deactivate. **Fixed** (◐ → ✔). | fixed |
| 2 | Minor — multicodec prefixes mixed a varint byte sequence (`0xed01`) with a code value (`0x1200`). **Fixed** (codes 0xed/0x1200, bytes 0xed 0x01 / 0x80 0x24; Lab 32 was already correct). | fixed |
| 3 | ◐ DID Resolution maturity — w3.org/TR shows *DID Resolution v1.0*, W3C Candidate Recommendation Draft 20 November 2026 (DID 1.1 exit criteria still cite "v0.3"); error names in the draft are INVALID_DID/NOT_FOUND types. **Fixed** (C49-06 ✔; catalogue row ⚠ → ✔; bibliography W3C-DID-RESOLUTION added). | fixed |
| 4 | Nit — DID 1.1 status re-checked (still CR Snapshot 5 Mar 2026). No change. | verified, no change |

Checks after the fixes: build OK; runpage 0 errors; balanced `<div>` on all 59 pages; canonical.py and mmdfigs.py `--check` clean; listings verbatim; Mermaid check OK (Chapters 46, 50, 52A); headless-Chrome screenshots of ch45, ch50, ch52a and canonical.html inspected. Deferred to pending items: none for this chapter (CROSS_REFERENCES §3 entries remain with the book-wide Phase 6 item).
