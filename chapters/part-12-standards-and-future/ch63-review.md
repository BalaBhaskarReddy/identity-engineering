# Chapter 63 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE v1.0.0 after the independent review of 2026-11-24 (below)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Spec topics: passwordless future and passkey adoption (63.4.1), continuous identity (63.4.7), decentralized identity (63.4.4), AI agent identity and autonomous authorization (63.4.5), privacy-preserving authentication (63.4.11), PQC and cryptographic agility (63.4.9), emerging trust models and future federation (63.4.10), identity infrastructure evolution (63.4.6, 63.4.8); plus recovery (63.4.2) and deepfake proofing (63.4.3). |
| 2 Technical accuracy | Pass (self) | Facts from catalogue ✔ rows and C63-01…03; every forecast labelled 'Forecast (author's opinion)'; adoption figures attributed to FIDO with their limits. |
| 3 Standards | Pass | Each topic separates Standardised / Drafted / Speculative with dated statuses. |
| 4 Diagrams | Pass | Figure 63.0 (ch63-where, CD-1); interactive 63.1 (ch63-horizon board), 63.2 (ch63-recovery stepper, two modes). |
| 5 Implementation | Pass (n/a) | Exercises over Labs 04, 32, 39, 40, 41. |
| 6 Security | Pass | Table 63.4 emerging threat model. |
| 7 Operations | Pass | 63.8 horizon review, capacity, telemetry; Table 63.2 failure modes. |
| 8 Cross-references | Pass | Ch 8–11, 15, 19, 22, 24–30, 32–33, 40, 40A, 43, 46, 49–53, 52A, 56, 59, 60A, 61, 62. |
| 9 Editorial | Pass | Tables 63.1–63.4. |
| 10 Independent review | Pass (2026-11-24, below) | Single agent that did not draft the chapter |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 63.1.1–63.1.2: hype-driven adoption and status-quo defence, with limits. |
| Rule 1 — use / not | Table 63.3 positions; 63.7.3 When not to use it (six cases). |
| Rule 2 — Where this sits | 63.2.1 Figure 63.0 (CD-1) + paragraph naming C-08, C-03, C-05, C-36 (CD-4), C-35, C-17, C-34, C-22, C-30, C-15, C-25, C-26 with AF/AZ/LF/TB and what crosses (audience-bound delegated tokens, SETs, AuthZEN decisions). |
| Rule 2 — E1 flow before isolation | 63.5.1 recovery walkthrough through C-03, C-05, proofing, C-36, C-38/C-29/C-30. |
| Rule 3 — canonical diagrams | CD-1 highlight; board and stepper only. |
| Rule 4 — complete walkthrough + failure branch | 63.5.1 eight steps (set in 2027, labelled illustrative); failure branch: detector misses; 63.5.2 draft adoption with incompatible-revision branch. |
| Rule 4 — flagship | None owned; FS-10 cited via Chapter 52A for ID-JAG. |
| Rule 5 — When not to use it; conditional claims | 63.7.3; 'what would change my mind' indicators per topic. |
| Rule 5 — belief corrections | Passkeys-not-magic (Ch 8) reinforced in 63.4.1–63.4.2; agent-not-a-service-account (Ch 52) reinforced in 63.3.4; RBAC-not-obsolete referenced in 63.4.8; decentralized-identity-does-not-eliminate-trust not contradicted. |

**Open ◐ items:** None in chapter text (forecasts are labelled opinion).

**Self-review notes:** Scattered Spider wording aligned with Chapter 1 (help-desk password and MFA resets). RISC event in 63.5.1 uses `recovery-activated` (listed in Chapter 40A).

Checks: `python3 publication/html/build.py` OK (70 chapters); `node /tmp/mmd/check.mjs` n/a (no Mermaid); `runpage.mjs` 0 errors on ch61–ch64 and index.html; balanced `<div>` on all site pages; `canonical.py --check` (70 variants) and `mmdfigs.py --check` (61 blocks) clean; `tools/listing.py` exit 0 (no listings); headless Chrome screenshots of the page and of each interactive figure inspected (explorer and recovery column subtitles shortened after inspection).

## Independent review (2026-11-24)

Reviewer: single agent that did not draft the chapter. Verdict: **APPROVE WITH MINOR REVISIONS** (Critical 0, Major 0, Minor 3, Nit 0); applied → **COMPLETE v1.0.0**. Pre-review copies: `archive/ch63-v0.1.0-prereview/` (chapter and `part12_figs.py`).

**Classification check (eleven topics, standardised / drafted / speculative):** every forecast is labelled *Forecast (author's opinion)* with a "What would change my mind" indicator (11 of 11). Statuses re-checked: WebAuthn L3, CTAP, CXF/CXP, SD-JWT VC, Token Status List, ID-JAG -06, Txn-Tokens -11, WIMSE -09, SSF/CAEP/RISC, IPSIE, AuthZEN, OAuth 2.1 -17, Identity Chaining (register §2.22). FinCEN FIN-2024-Alert004 (13 Nov 2024) and CISA AA23-320A help-desk resets (updated 29 Jul 2025) as C63-03 and C53-08 (primary).

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| IR63-01 | Minor | Privacy topic classified "Drafted: —" although BBS signatures are an IRTF CFRG draft (-12, Sep 2026; C51-02, cited in Chapter 51). | Fixed: Drafted paragraph in 63.4.11; Figure 63.1 entry and static row. |
| IR63-02 | Minor | Agents and Workloads rows placed MCP 2026-07-28, A2A 1.0 and Kubernetes pod certificates under "Standardised" without saying they are project releases or features, not standards. | Fixed: labelled in 63.4.5, 63.4.6, Figure 63.1 (column subtitle now "final standard, stable release or law in force") and the static table; FIDO recovery guidance labelled a white paper. |
| IR63-03 | Minor | Gate 9: CEN, ETSI, IESG, HAIP not expanded on first use. | Fixed; added to ACRONYMS.md. |

**Accepted with note:** the 2027 walkthrough (63.5.1) and the ID-JAG adoption steps after November 2026 (63.5.2) are marked illustrative; the RISC `recovery-activated` event for a refused recovery is consistent with Chapter 40A's event list (a recovery flow was activated). Halyard is not used in this chapter.

**Gate 11:** Rule 1 — 63.1, Table 63.3, 63.7.3 (six cases). Rule 2 — 63.2.1 Figure 63.0 (CD-1, `where("ch63-where")`); E1 flow 63.5.1. Rule 3 — CD-1 highlight; board and stepper only. Rule 4 — 63.5.1 eight steps with failure branch (detector misses); 63.5.2 with failure branch. Rule 5 — 63.7.3; forecasts never stated as fact. **All gates pass.**

Checks after the fixes: `python3 publication/html/build.py` OK (70 chapters); `node /tmp/mmd/check.mjs` OK on Chapters 61 and 62 (no Mermaid in 63, 64); `runpage.mjs` 0 errors on ch61–ch64, canonical.html and index.html; balanced `<div>` on all 72 site pages; `canonical.py --check` (70 variants) and `mmdfigs.py --check` (61 blocks) clean; `tools/listing.py` exit 0; standalone headless-Chrome renders of Figures 61.1, 61.2, 62.1, 63.1, 63.2, 64.1 and 64.2 inspected (complete at rest).
