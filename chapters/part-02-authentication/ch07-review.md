# Chapter 7 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-13 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All TOC topics; device posture sources delegated to Chapters 31A and 40. |
| 2 Technical accuracy | Pass (self), ◐ | HOTP/TOTP behaviour proven by the RFC test vectors in Lab 03. RFC 9470 parameters from the RFC (known text; not re-fetched). Microsoft number-matching enforcement "in 2023" from prior knowledge (◐). |
| 4 Diagrams | Pass | Mermaid Figure 7.1 parses. |
| 5 Implementation | Pass | Lab 03: 8 tests; listing verbatim. Deviation: Python instead of Keycloak flows. |
| 10 Independent review | **Not yet run** | Deferred to save usage. |

Probe points: RFC 9470 header syntax and whether `acr_values`/`max_age` are the exact parameter names; the 2023 number-matching date.

## Independent review — disposition (v0.2.1, 2026-11-21)

Independent review: `ch07-independent-review.md` (APPROVE WITH MINOR REVISIONS; 3 Minor, 2 Nit). v0.2.0 archived in `archive/ch07-v0.2.0-prereview/`. ◐ items verified and recorded as register C7-01 and C7-02.

| Finding | Disposition |
|---|---|
| R7-01 | Fixed (C-18). |
| R7-02 | Fixed. |
| R7-03 | Fixed (8 May 2023). |
| R7-04 | Fixed. |
| R7-05 | Not fixed — Phase 6 renumbering. |

Lab 03: 8 tests pass; Listing 7.1 verbatim; Mermaid 1/1. **Status: COMPLETE** (v0.2.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.2.1, giving v0.3.0. Pre-retrofit copy: `archive/ch07-v0.2.1-rules/`.

**Added or changed**

- Section 7.2.1 Where this sits: Figure 7.0, CD-3 highlight (`ch07-where`; P-USER, AUTHN, PLAT, CLIENT, C-01, C-03, C-08, C-05, SESS, API) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 7.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 7.5.2 (new): nine numbered steps: risk-scored sign-in from a new phone (C-05 raises the floor), TOTP via C-08, tokens with acr/amr/auth_time, passkey registration, payee change, RFC 9470 challenge, passkey step-up, AZ-11 decision and notification, records to C-38/C-29; MFA-fatigue failure branch on workforce push (number matching, prompt caps, reject alert) including the real-time relay limit. N.5 prose 140 → 767 words.
- Section 7.7.2 When not to use it: OTP/push against phishing; SMS for anything that matters; a risk engine that lowers the bar; prompting on every request; UI-only step-up; MFA as a substitute for session protection.
- Metadata: version 0.3.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-38, C-29, AF-01, AF-04, AF-05, TB-3).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 7.1.1 (hardware OTP, HOTP/TOTP, SMS, SIM swap, AiTM, fatigue, number matching) |
| Rule 1 — where to use / not use | 7.7.1; 7.7.2 |
| Rule 2 — N.2.1 Where this sits | 7.2.1, Figure 7.0 (CD-3) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 7.5.2 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 7.0 only; Figure 7.1 is a sequence |
| Rule 4 — complete numbered walkthrough + failure branch | 7.5.2 (new) |
| Rule 4 — flagship scenario | Applies FS-02 (Ch 8) and FS-09-adjacent session concerns (Ch 10) by reference |
| Rule 5 — When not to use it (≥3, with alternatives) | 7.7.2 |
| Rule 5 — conditions and costs; belief corrections | None owned; passkeys-not-magic not contradicted |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Step-up parameters (AAL2, max_age 300) and the challenge format match Listing 7.1 and Section 7.8.1; workforce push is described as a temporary method, as in 7.8.1.
- The new-phone scenario was reworded during the check so that the synced passkey's absence is explained (different vendor ecosystem) rather than implied.
- Number matching and fatigue limits restate Section 7.4.3; no new external facts.
- Identifiers: C-01, C-03, C-04, C-05, C-08, C-38, C-29, AF-04, AF-05, AZ-11.

**Status: COMPLETE (v0.3.0)**
