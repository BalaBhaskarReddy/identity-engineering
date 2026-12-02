# Chapter 52A — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All TOC topics: MCP architecture 52A.4.1; versioning 52A.4.2; authorization profile 52A.4.3; registration 52A.4.4; audience binding and passthrough 52A.4.5; enterprise-managed authorization 52A.4.6; A2A trust 52A.4.7; supply chain 52A.4.8; threat model Table 52A.4; gateway pattern 52A.8.1. |
| 2 Technical accuracy | Pass (self) | MCP normative text quoted from the 2026-07-28 spec (C52A-01, -02, -03 ✔); ID-JAG -06 ✔; CIMD -03 ✔; A2A ✔; incidents ✔. Resolves STANDARDS_CATALOGUE §2 item 5 (DCR 'deprecated' in normative text). |
| 3 Standards | Pass | Drafts with revision and status; catalogue rows added (MCP EMA, ID-JAG) and A2A updated. |
| 4 Diagrams | Pass | Figure 52A.0 (ch52a-where, CD-5); Mermaid 52A.1 (MCP authorization sequence, ch52a-mmd-1); interactive 52A.2 (ch52a-mcp stepper with four modes). |
| 5 Implementation | Pass | Lab 40: 14 tests; real MCP Python SDK 2.3.0 server. Listing 52A.1 verbatim. |
| 6 Security | Pass | Threat-model table present; STRIDE per scenario; detective and recovery link to Ch 53/56. |
| 7 Operations | Pass | Table 52A.2. |
| 8 Cross-references | Pass | Ch 13–15, 34, 45, 47, 48, 49, 52, 53, 56. |
| 9 Editorial | Pass | Tables 52A.1–52A.4. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 | 52A.1.1 (bespoke plug-ins with API keys → MCP 2024 → authorization revisions → CIMD, issuer validation, stateless core; A2A) |
| Rule 1 — use / not | Table 52A.3; 52A.7.3 |
| Rule 2 | 52A.2.1, Figure 52A.0 (CD-5): C-34, C-35, C-01, C-03, C-17, C-15, C-18, C-38, C-29, TB-10, TB-7, AF-15, AF-17, AZ-09 |
| Rule 2 — E1 flow | 52A.5.3 |
| Rule 3 | Figures 52A.1 sequence and 52A.2 stepper |
| Rule 4 | 52A.5.3 ten steps — extends FS-10 at protocol level (internal server via gateway with exchange; external via ID-JAG); attack branch rug pull; failure branch missing iss |
| Rule 5 | 52A.7.3 (five) |
| Belief corrections | Consistent with Ch 52 (agent not a service account) and Ch 45 |

**◐ items and probe points for the independent reviewer**

- ◐ Mcp-Name header requirement observed in SDK behaviour, not quoted from the spec.
- Probe: 'MCP introduced by Anthropic in November 2024' and 'first authorization design in 2025-03-26' from prior knowledge consistent with register Phase 1 #11.
- Probe: Lab 40 description review is a keyword heuristic (stated as such).

**Status at self-review: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,700 words; N.5 ≈750 words.

## Independent review (2026-11-23)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch52a-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run by the independent reviewer (single agent, did not draft the chapter): all pass after the fixes below. Gate 11: Rule 1 (NN.1 why/predecessors; NN.7 decision table and When not to use it), Rule 2 (NN.2.1 Where this sits, Figure 52A.0 built with `where()`; neighbours named by ID; metadata matches), Rule 3 (only the canonical highlight is architecture; other figures are sequences/comparisons), Rule 4 (complete NN.5 walkthrough with failure/attack branch extending FS-10 at protocol level), Rule 5 (When not to use it with alternatives). Illustrative values labelled; no realistic secrets; attacks written defensively with lab-only demonstrations; code labelled as teaching code.

| # | Finding | Disposition |
|---|---|---|
| 1 | ◐ `Mcp-Name` — verified in the 2026-07-28 Streamable HTTP binding: `Mcp-Method` required for all requests; `Mcp-Name` (params.name/params.uri) required for tools/call, resources/read, prompts/get; mismatch or absence → 400 + `-32020` HeaderMismatch; Origin MUST be validated. **Fixed** (◐ → ✔, C52A-11); Lab 40 gained a test proving the real SDK refuses a mismatched `Mcp-Name` (15 tests). | fixed |
| 2 | Minor — DCR deprecation was quoted inexactly; now the specification's exact warning text. **Fixed** (C52A-12). | fixed |
| 3 | Minor — Lab 40 accepted only `typ` `at+jwt` (RFC 9068 §4 allows `application/at+jwt`). **Fixed** (shared with Ch 45). | fixed |
| 4 | Nit — "every HTTP request carries Authorization" narrowed to requests to protected servers. **Fixed**. | fixed |
| 5 | Re-checked: ID-JAG still -06 (31 Oct 2026, WG document); CIMD -03 (2 Nov 2026). No change. | verified, no change |
| 6 | Probes — MCP Nov 2024 origin and 2025-03-26 first authorization design consistent with register Phase 1 #11; description review is a labelled heuristic. **Accepted with note**. | accepted with note |

Checks after the fixes: build OK; runpage 0 errors; balanced `<div>` on all 59 pages; canonical.py and mmdfigs.py `--check` clean; listings verbatim; Mermaid check OK (Chapters 46, 50, 52A); headless-Chrome screenshots of ch45, ch50, ch52a and canonical.html inspected. Deferred to pending items: none for this chapter (CROSS_REFERENCES §3 entries remain with the book-wide Phase 6 item).
