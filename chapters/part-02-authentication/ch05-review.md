# Chapter 5 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-13 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

## Self-review against quality gates

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All ten TOC topics covered; omitted template sections justified in the front matter. |
| 2 Technical accuracy | Pass (self), ◐ | AAL2 reauthentication limits checked against pages.nist.gov (SP 800-63B-4 AAL section). AAL1 and AAL3 limits, the "syncable authenticators SHALL NOT be used at AAL3" rule, the 15/8-character password minimums and the four recovery methods come from secondary summaries that quote the final text (register C5-01, ◐). Re-check against the primary text in the independent review. |
| 3 Standards | Pass | Table in §5.14 with statuses. |
| 4 Diagrams | Pass | One interactive figure generated with its static table from `publication/html/figures/src/ch05_data.py`; jsdom 0 errors. |
| 5 Implementation | N/A | No lab at Focused depth; exercises reuse Lab 01. |
| 6 Security | Pass | Table 5.2 with STRIDE categories. |
| 7–9 | Pass | Operations §5.9; cross-references to Chapters 2, 4, 6–11, 16, 31, 53, 55; terms consistent with GLOSSARY. |
| 10 Independent review | **Not yet run** | Deferred to save usage, per the author's instruction. |

## Points for the independent reviewer to probe

1. Every value in §5.6.2 against the SP 800-63B-4 primary text, including the AAL3 non-exportability wording.
2. Figure 5.1: whether a device-bound platform passkey can be stated to reach AAL3 without further conditions.
3. §5.6.3: whether push with number matching is correctly described as out-of-band and non-phishing-resistant.

## Independent review — disposition (v0.2.1, 2026-11-21)

Independent review: `ch05-independent-review.md` (APPROVE WITH MINOR REVISIONS; 2 Minor, 3 Nit). v0.2.0 archived in `archive/ch05-v0.2.0-prereview/`. The ◐ items in register C5-01 are all verified against the primary SP 800-63B-4 text (✔).

| Finding | Disposition |
|---|---|
| R5-01 | Fixed (5.6.1). |
| R5-02 | Fixed (Further reading added). |
| R5-03 | Not fixed — Phase 6 renumbering. |
| R5-04 | No change required. |
| R5-05 | Fixed; figure regenerated, unchanged. |

**Status: COMPLETE** (v0.2.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.2.1, giving v0.3.0. Pre-retrofit copy: `archive/ch05-v0.2.1-rules/`.

**Added or changed**

- Section 5.2.1 Where this sits: Figure 5.0, CD-3 highlight (`ch05-where`; P-USER, AUTHN, PLAT, CLIENT, C-01, C-03, C-04, C-08, C-05, SESS, REC, RP) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 5.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 5.5.2: expanded from a one-paragraph summary into eight numbered steps of a customer sign-in (PAR/PKCE request to C-03, uniform identification against C-04, C-05 scoring, passkey via C-08, verification, AAL2 with acr/amr, assertion and session, RFC 9470 step-up for a payee change) and a failure branch in which a password-plus-OTP fallback is relayed by an AiTM kit. N.5 prose 202 → 862 words.
- Section 5.7.3 When not to use it: high assurance on low-risk paths; applications authenticating users themselves; hard lockout; counting factors; human models for machines; knowledge questions.
- Metadata: version 0.3.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-04, C-05, AF-04, AF-05, TB-3).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 5.1.1 (passwords, OTP and smart cards, the Quest to Replace Passwords, FIDO), 5.1.2 |
| Rule 1 — where to use / not use | 5.7.1; 5.7.3 |
| Rule 2 — N.2.1 Where this sits | 5.2.1, Figure 5.0 (CD-3) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 5.5.2 |
| Rule 3 — canonical diagrams only for architecture | Figure 5.0 only; Figure 5.1 is a comparison table |
| Rule 4 — complete numbered walkthrough + failure branch | 5.5.2 |
| Rule 4 — flagship scenario | Applies FS-02 (Ch 8) — step 4 points to it rather than repeating the ceremony |
| Rule 5 — When not to use it (≥3, with alternatives) | 5.7.3 |
| Rule 5 — conditions and costs; belief corrections | Passkeys-not-magic (Ch 8) consistent: the branch shows the fallback, not the passkey, as the weak point |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Step-up values (AAL2, max_age 300 s for payments and payee changes) corrected during the check to match Section 7.8.1; an earlier draft said a passkey step-up was required, which E1 does not mandate for customers on the fallback.
- Failure-branch mitigations reworded to state that they depend on detection, not prevention, and to cite only controls the book already defines (C-05 scoring, payee notification, amr monitoring, passkey enrolment offered).
- KBA statement verified against SP 800-63B-4 §3.1.1.2 (RESEARCH_REGISTER RR-01). PAR/PKCE, acr/amr, RFC 9470 and synced-passkey AAL2 restate facts verified for Chapters 7, 8, 14 and 16.
- Identifiers checked: C-03, C-04, C-05, C-08, AF-04, AF-05, TB-2C, TB-3.

**Status: COMPLETE (v0.3.0)**
