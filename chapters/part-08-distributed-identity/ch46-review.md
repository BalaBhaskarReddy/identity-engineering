# Chapter 46 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 13 topics plus app attestation, RFC 10017, RFC 8252: web 46.4.2; SPA 46.4.3; native 46.4.5; desktop 46.4.6; BFF 46.4.4; public/confidential Table 46.2; storage 46.4.7; browser session security (Ch 10 + 46.4.4); mobile security 46.4.8; deep linking 46.4.9; redirect URIs 46.4.5/46.4.9; mobile app authentication 46.5.4; logout 46.4.10. |
| 2 Technical accuracy | Pass (self) | RFC 10017 ✔ C10-01; RFC 8252 ✔ C46-01; App Attest ✔ C46-02; Play Integrity ✔ C46-03; Expo ✔ C46-04; App Links ✔ / Universal Links ◐ C46-05. |
| 3 Standards | Pass | RFC 8252 catalogue row updated. |
| 4 Diagrams | Pass | Figure 46.0 (ch46-where, CD-3); Mermaid Figure 46.1 (BFF sequence, ch46-mmd-1, check.mjs OK); interactive 46.2 (ch46-clients cards). mmdfigs --check up to date (55 blocks). |
| 5 Implementation | Pass | Lab 48: 13 tests pass, reusing Labs 05 and 09 by import. Listing 46.1 verbatim. Deliberately vulnerable redirect proxy bannered. Deviation recorded (Python BFF instead of Spring). |
| 6 Security | Pass | Threat-model table present; STRIDE per scenario; detective and recovery link to Ch 53/56. |
| 7 Operations | Pass | Table 46.4; logout failure branch. |
| 8 Cross-references | Pass | Ch 8, 9, 10, 13, 14, 16, 40A, 45. |
| 9 Editorial | Pass | Tables 46.1–46.6 in order. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 | 46.1.1 (server-rendered → implicit → code+PKCE in SPA → BFF; WebView → RFC 8252 → keystores/attestation) |
| Rule 1 — use / not | Table 46.5; 46.7.3 |
| Rule 2 | 46.2.1, Figure 46.0 (CD-3): C-03, C-05, C-08, C-18, C-30, TB-1, TB-3, AF-04, AF-05, AZ-01 |
| Rule 2 — E1 flow | 46.5.3 |
| Rule 3 | Figure 46.1 sequence; 46.2 comparison |
| Rule 4 | 46.5.3 ten steps (BFF web banking); attack branch compromised third-party script (client hijacking); failure branch end-session outage; 46.5.4 extends FS-04 (owner Ch 14) |
| Rule 5 | 46.7.3 (six) |
| Belief corrections | None owned; consistent with Ch 14 (DPoP not an XSS defence) and Ch 8 |

**◐ items and probe points for the independent reviewer**

- ◐ C46-05: Apple apple-app-site-association/Associated Domains named from prior knowledge.
- Probe: 'RFC 9700 says the implicit grant should not be used' — RFC 9700 §2.1.2 wording (SHOULD NOT).
- Probe: refresh-token idle limit 30 days is illustrative.

**Status at self-review: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,700 words; N.5 ≈900 words.

## Independent review (2026-11-23)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch46-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run by the independent reviewer (single agent, did not draft the chapter): all pass after the fixes below. Gate 11: Rule 1 (NN.1 why/predecessors; NN.7 decision table and When not to use it), Rule 2 (NN.2.1 Where this sits, Figure 46.0 built with `where()`; neighbours named by ID; metadata matches), Rule 3 (only the canonical highlight is architecture; other figures are sequences/comparisons), Rule 4 (complete NN.5 walkthrough with failure/attack branch extending FS-04 in 46.5.4), Rule 5 (When not to use it with alternatives). Illustrative values labelled; no realistic secrets; attacks written defensively with lab-only demonstrations; code labelled as teaching code.

| # | Finding | Disposition |
|---|---|---|
| 1 | ◐ C46-05 Apple AASA path — verified on developer.apple.com: `https://<domain>/.well-known/apple-app-site-association`, https with a valid certificate, no redirects, `applinks:` entitlement entries, Apple CDN fetch since iOS 14/macOS 11. **Fixed** (◐ → ✔); failure-mode row now covers stale CDN copies. | fixed |
| 2 | Minor — Expo investigation said the hotfix shipped "on the day of disclosure (18 February 2023)" while public disclosure was 24 May 2023. **Fixed** (hotfix after Salt Labs' private report; deprecation not dated). | fixed |
| 3 | Probe — RFC 9700 §2.1.2 implicit-grant wording verified (SHOULD NOT, with the injection/leakage exception). **Fixed** (precise wording). | fixed |
| 4 | Probe — 30-day refresh idle limit illustrative. **Accepted with note**. | accepted with note |

Checks after the fixes: build OK; runpage 0 errors; balanced `<div>` on all 59 pages; canonical.py and mmdfigs.py `--check` clean; listings verbatim; Mermaid check OK (Chapters 46, 50, 52A); headless-Chrome screenshots of ch45, ch50, ch52a and canonical.html inspected. Deferred to pending items: none for this chapter (CROSS_REFERENCES §3 entries remain with the book-wide Phase 6 item).
