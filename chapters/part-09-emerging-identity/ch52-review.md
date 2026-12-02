# Chapter 52 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 17 topics plus prompt injection as authorization: identity 52.4.1; registration 52.4.2; authentication 52.4.3; authorization and delegated authority 52.4.4; agent-to-agent 52.4.5; machine and short-lived credentials 52.4.6; tool authorization and capabilities 52.4.7; privilege boundaries 52.4.8; human approval 52.4.9; lifecycle 52.4.10; auditing 52.4.11; MCP overview (52.2.1, 52A); autonomous workload identity and confused deputy 52.4.12, Table 52.2. |
| 2 Technical accuracy | Pass (self) | C52-01, C52-02, C52-04 ✔; NCCoE ✔ (catalogue); FS-10 consistent with Ch 28 (C-34/C-15/C-17 roles, AZ-09, AZ-13 non-delegable). |
| 3 Standards | Pass | Guidance documents labelled as such (no standards claimed). |
| 4 Diagrams | Pass | Figure 52.0 (ch52-where, CD-1); interactive 52.1 (ch52-delegation stepper, 3 modes) and 52.2 (ch52-models cards). |
| 5 Implementation | Pass | Lab 33 (8 tests) and Lab 34 (10 tests), reusing Labs 21 and 50. Listing 52.1 verbatim. |
| 6 Security | Pass | Threat-model table present; STRIDE per scenario; detective and recovery link to Ch 53/56. OWASP ASI identifiers used. |
| 7 Operations | Pass | Table 52.3; fail closed on exchange outage. |
| 8 Cross-references | Pass | Ch 1, 7, 8, 15, 28, 29, 32, 34, 40A, 41, 42, 47, 52A. |
| 9 Editorial | Pass | Tables 52.1–52.5. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 | 52.1.1 (service accounts → RPA impersonation → OAuth clients → LLM agents and indirect prompt injection) |
| Rule 1 — use / not | Table 52.4; 52.7.3 |
| Rule 2 | 52.2.1, Figure 52.0 (CD-1): C-35, C-22, C-11, C-01, C-03, C-17, C-34, C-15, C-38, C-29, C-30, TB-10, AF-15, AF-16, AZ-09, AZ-13, AP-11 |
| Rule 2 — E1 flow | 52.5.3 |
| Rule 3 | Figures 52.1 stepper, 52.2 comparison |
| Rule 4 | 52.5.3 twelve steps — **extends FS-10** (owner Ch 28) with registration, SVIDs, sub-agent, non-delegable AZ-13, owner leaving; failure branch injected exfiltration |
| Rule 5 | 52.7.3 (five) |
| Belief corrections | **Owner: agent identity is not solved by a service account** — 52.7.2, Table 52.2, Figure 52.2, Lab 34 test_agent_own_token_is_not_authority |

**◐ items and probe points for the independent reviewer**

- Probe: AZ-13 threshold 25,000 EUR illustrative (ENTERPRISE_ONE AZ-13).
- Probe: Greshake et al. 2023 cited from prior knowledge (register baseline row 52).

**Status at self-review: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,650 words; N.5 ≈650 words.

## Independent review (2026-11-23)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch52-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run by the independent reviewer (single agent, did not draft the chapter): all pass after the fixes below. Gate 11: Rule 1 (NN.1 why/predecessors; NN.7 decision table and When not to use it), Rule 2 (NN.2.1 Where this sits, Figure 52.0 built with `where()`; neighbours named by ID; metadata matches), Rule 3 (only the canonical highlight is architecture; other figures are sequences/comparisons), Rule 4 (complete NN.5 walkthrough with failure/attack branch extending FS-10), Rule 5 (When not to use it with alternatives ; owns 'agent identity is not solved by a service account' (52.7.2)). Illustrative values labelled; no realistic secrets; attacks written defensively with lab-only demonstrations; code labelled as teaching code.

| # | Finding | Disposition |
|---|---|---|
| 1 | Minor — tool-decision step 4 said "the first agent's capability ceiling"; Lab 34 checks the outermost `act` (RFC 8693's current actor). **Fixed** (text states which actor, and how the orchestrator's ceiling bounds a sub-agent via exchange narrowing). | fixed |
| 2 | Nit — metadata lacked C-19, AF-01, AZ-08 used in the walkthrough. **Fixed**. | fixed |
| 3 | Probes — AZ-13 25,000 EUR threshold consistent with ENTERPRISE_ONE and Ch 1 (illustrative); Greshake et al. 2023 is the known arXiv paper. **Accepted with note**. | accepted with note |

Checks after the fixes: build OK; runpage 0 errors; balanced `<div>` on all 59 pages; canonical.py and mmdfigs.py `--check` clean; listings verbatim; Mermaid check OK (Chapters 46, 50, 52A); headless-Chrome screenshots of ch45, ch50, ch52a and canonical.html inspected. Deferred to pending items: none for this chapter (CROSS_REFERENCES §3 entries remain with the book-wide Phase 6 item).
