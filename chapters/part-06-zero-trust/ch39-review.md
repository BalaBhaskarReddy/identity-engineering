# Chapter 39 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All eleven topics: segmentation (39.4.1), microsegmentation (39.4.2), SDP (39.4.3), IAP (39.4.4), SASE (39.4.6), ZTNA (39.4.5), east-west / north-south (39.4.7, Table 39.2), cloud network identity and workload isolation (39.4.8), network policy enforcement (39.4.9). |
| 2 Technical accuracy | Pass (self), ◐ | SDP v2 date ✔ C39-01; SASE 2019 ✔ (secondary); Ivanti/ED 24-01 ✔ C39-02 (the chaining sentence is stated as an inference from the two verified descriptions); Kubernetes NetworkPolicy semantics (unselected pods accept all; additive) — standard Kubernetes behaviour, consistent with Lab 30's model. ◐: SDP single packet authorization (C39-01). |
| 3 Standards | Pass | CSA SDP v2.0 row added to the catalogue. |
| 4 Diagrams | Pass | Figure 39.0 (ch39-where, CD-7); Figure 39.1 Mermaid flowchart converted (ch39-mmd-1); interactive Figure 39.2 (ch39-access-models cards) with static table. Canonical `--check` 44 variants valid; mmdfigs `--check` up to date (51 blocks); Mermaid parses (check.mjs); runpage errors 0; balanced `<div>` on all pages; headless-Chrome screenshot of Chapter 37 (Figures 37.0 and 37.1) inspected. |
| 5 Implementation | Pass | Lab 26: 10 tests (real TLS 1.3, client certificates); drafting finding: Python 3.13's strict X.509 verification required AKI/SKI extensions in test certificates. Lab 30: 7 tests reusing Lab 24's checker and model. Listings 39.1 and 39.2 verbatim (listing.py OK). Deviations recorded. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 39.1.1 (segments as small perimeters; address-based rules; VPN), 39.1.2 |
| Rule 1 — where to use / not use | Table 39.4; 39.7.3 |
| Rule 2 — N.2.1 Where this sits | 39.2.1, Figure 39.0 (CD-7); names C-19, C-31, C-01, C-15, C-18, C-20, C-21, C-22, C-32, C-10, TB-0, TB-5, AF-01, AF-03, AF-08, AF-12, AZ-06 |
| Rule 2 — shown in an Enterprise One flow | 39.5.3 (AF-01 via federation, AF-12, AZ-06) |
| Rule 3 — canonical diagrams only for architecture | Figure 39.0; Figure 39.1 is a layered request path (sequence-like view), Figure 39.2 a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 39.5.3: nine steps (edge, device, user, decision, assertion, east-west mTLS, NetworkPolicy, mesh decision, records, expiry); failure branch: direct path with spoofed header; label impostor pod — each stopped by the other layer (both tested in Labs 26 and 30) |
| Rule 5 — When not to use it | 39.7.3 (seven) |
| Rule 5 — belief corrections | Carries 'Zero Trust does not eliminate perimeter controls' (also Ch 39 per §3A.5): 39.3.4, 39.5.2 last row, 39.7.3 first bullet, takeaways |

**◐ items and probe points for the independent reviewer**

- ◐ C39-01: single packet authorization in CSA SDP v2.0.
- Probe: '14 legacy applications' on the VPN (39.8.1) is illustrative.
- Probe: contractor guest account federated through C-01 (39.5.3) — consistent with Chapter 17's B2B pattern?

**Status: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,400 words; N.5 ≈680 words.

## Independent review — disposition (v0.1.1, 2026-11-23)

Review: `ch39-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 3). Pre-review copy: `archive/ch39-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R39-01 | Fixed: §39.5.3 — sponsored contractor identity (C-11, end date; Chapter 41), workforce not AF-06, passkey; steps 2, 3, 4, 9 reworded; metadata adds C-06, C-11, AF-06. |
| R39-02 | Fixed: §39.4.3 SPA statement verified and rewritten; register C39-01 ◐ → ✔. |
| R39-03 | Fixed: Figure 39.1 laptop label; Mermaid re-extracted and re-rendered. |

Labs 26 (10) and 30 (7) pass, no code change. Mermaid parses; `mmdfigs.py --check` up to date. Gate 11 passes. No ◐ remains. **Status: COMPLETE (v0.1.1).**
