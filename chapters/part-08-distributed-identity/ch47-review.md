# Chapter 47 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 13 topics plus chaining/Txn-Tokens in practice: architecture 47.4.1; identity/token propagation 47.4.2; cross-service authz 47.4.3; multi-cloud 47.4.5; multi-region 47.4.6; cross-account 47.4.4; distributed policy 47.4.7; caching and revocation 47.4.8; resilience 47.4.9; consistency 47.4.10; tracing/audit 47.4.11; chaining 47.4.12. |
| 2 Technical accuracy | Pass (self) | AWS ✔ C47-02; GCP ✔ C47-03; Entra ✔ C47-04; chaining ✔ C47-05; Txn-Tokens ✔ C28-04; Salesloft ✔ C47-01 (secondary quoting GTIG). |
| 3 Standards | Pass | Drafts cited as work in progress with revision. |
| 4 Diagrams | Pass | Figure 47.0 (ch47-where, CD-1); interactive 47.1 (ch47-chain stepper, 3 modes) and 47.2 (ch47-propagation cards). |
| 5 Implementation | Pass (exercises) | No new lab by plan; exercises use Labs 15, 23, 39, 50. |
| 6 Security | Pass | Threat-model table present; STRIDE per scenario; detective and recovery link to Ch 53/56. |
| 7 Operations | Pass | Table 47.4; Table 47.3 staleness bounds; fail modes. |
| 8 Cross-references | Pass | Ch 15, 19, 24, 26–27, 30, 32, 33, 36, 40A, 53, 60. |
| 9 Editorial | Pass | Tables 47.1–47.6 in order. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 | 47.1.1 (monolith session → SOA headers → forwarded tokens → workload identity, exchange, Txn-Tokens, federation) |
| Rule 1 — use / not | Table 47.5; 47.7.3 |
| Rule 2 | 47.2.1, Figure 47.0 (CD-1): C-18, C-03, C-07, C-22, C-21, C-17, C-10, C-23, C-15, C-30, C-38, C-29, TB-4, TB-5, TB-7, AF-10, AF-12, AZ-06, AZ-07, AZ-12 |
| Rule 2 — E1 flow | 47.5.3 |
| Rule 3 | 47.1 sequence stepper; 47.2 comparison |
| Rule 4 | 47.5.3 eight steps (payment across Regions and a partner); failure branches mid-flight revocation and Region A loss |
| Rule 5 | 47.7.3 (five) |
| Belief corrections | Consistent with OAuth-not-universal (Ch 34): Txn-Tokens/SVIDs inside the trust domain |

**◐ items and probe points for the independent reviewer**

- Probe: SPIRE OIDC discovery for JWT-SVID federation into Entra is an Enterprise One design; Microsoft documents SPIFFE/SPIRE as a scenario (C47-04).
- Probe: cache bounds in Table 47.3 are illustrative.
- Probe: FraudScore is an illustrative partner.

**Status at self-review: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,400 words; N.5 ≈640 words.

## Independent review (2026-11-23)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch47-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run by the independent reviewer (single agent, did not draft the chapter): all pass after the fixes below. Gate 11: Rule 1 (NN.1 why/predecessors; NN.7 decision table and When not to use it), Rule 2 (NN.2.1 Where this sits, Figure 47.0 built with `where()`; neighbours named by ID; metadata matches), Rule 3 (only the canonical highlight is architecture; other figures are sequences/comparisons), Rule 4 (complete NN.5 walkthrough with failure/attack branch across Regions and a partner), Rule 5 (When not to use it with alternatives). Illustrative values labelled; no realistic secrets; attacks written defensively with lab-only demonstrations; code labelled as teaching code.

| # | Finding | Disposition |
|---|---|---|
| 1 | Minor — Salesloft Drift investigation relied on secondary sources; the GTIG advisory was fetched and the text now follows it (dates, objects queried, credentials searched, 20 Aug revocation by Salesloft with Salesforce, 28 Aug scope update). The >700 organisations figure is labelled secondary. **Fixed** (bibliography GTIG-SALESLOFT-2025 added). | fixed |
| 2 | Minor — "revocation … only after ten days" was arithmetically wrong (8 → 20 August). **Fixed** (twelve days). | fixed |
| 3 | Minor — failure branch: gateway refusing a JWT by session needs a session identifier in the token; now stated as Enterprise One's `sid` deployment choice, not an RFC 9068 requirement. **Fixed**. | fixed |
| 4 | Nit — metadata lacked C-05, C-14, C-16, AF-04, AZ-11. **Fixed**. | fixed |
| 5 | Probes — SPIRE OIDC discovery into Entra (Enterprise One design on a documented Microsoft scenario), Table 47.3 bounds and FraudScore illustrative. **Accepted with note**. | accepted with note |
| 6 | No dedicated lab (exercises over Labs 15, 23, 39, 50; Focused depth, recorded in metadata). **Accepted with note**. | accepted with note |

Checks after the fixes: build OK; runpage 0 errors; balanced `<div>` on all 59 pages; canonical.py and mmdfigs.py `--check` clean; listings verbatim; Mermaid check OK (Chapters 46, 50, 52A); headless-Chrome screenshots of ch45, ch50, ch52a and canonical.html inspected. Deferred to pending items: none for this chapter (CROSS_REFERENCES §3 entries remain with the book-wide Phase 6 item).
