# Chapter 6 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-13 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All TOC topics; passkeys and recovery delegated to Chapters 8 and 11. |
| 2 Technical accuracy | Pass (self), ◐ | OWASP Argon2id minimum checked against the cheat sheet (primary). scrypt, bcrypt and PBKDF2 minimums from secondary summaries of the same sheet; RFC 9106 parameter sets and the NIST password rules from earlier verified knowledge and Chapter 5's sources (register C5-01, C6-01). |
| 4 Diagrams | Pass | Mermaid Figure 6.1 parses. No interactive figure (Focused, to save effort). |
| 5 Implementation | Pass | Lab 02: 10 tests pass; listing verbatim. Deviation: Python only (Spring Security planned). |
| 6 Security | Pass | §6.8 with STRIDE. |
| 10 Independent review | **Not yet run** | Deferred to save usage. |

Probe points: PBKDF2/scrypt/bcrypt minimums against the current OWASP sheet; NIST wording on paste and password managers; whether Entra ID's banned-password list is correctly described.

## Independent review — disposition (v0.2.1, 2026-11-21)

Independent review: `ch06-independent-review.md` (APPROVE WITH MINOR REVISIONS; 3 Minor, 3 Nit). v0.2.0 archived in `archive/ch06-v0.2.0-prereview/`. Register C6-01 ◐ items all verified (✔).

| Finding | Disposition |
|---|---|
| R6-01 | Fixed. |
| R6-02 | Fixed (Chapter 31). |
| R6-03 | Fixed. |
| R6-04 | Fixed. |
| R6-05 | Not fixed — Phase 6 renumbering. |
| R6-06 | No change required. |

Lab 02: 10 tests pass; Listing 6.1 verbatim; Mermaid 1/1. **Status: COMPLETE** (v0.2.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.2.1, giving v0.3.0. Pre-retrofit copy: `archive/ch06-v0.2.1-rules/`.

**Added or changed**

- Section 6.2.1 Where this sits: Figure 6.0, CD-3 highlight (`ch06-where`; P-USER, AUTHN, CLIENT, C-01, C-03, C-04, C-08, REC) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 6.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 6.5.3 (new): nine numbered steps of a password-plus-TOTP sign-in at C-03 (normalisation, throttling before lookup, dummy-record handling, pepper HMAC with a key in C-26, Argon2id verification of a legacy PBKDF2 record, breach screening and rehash, TOTP via C-08, AAL2 assertion, telemetry to C-38/C-29) and a credential-stuffing failure branch. N.5 prose 241 → 794 words.
- Section 6.7.3 When not to use it: a password alone above AAL1; per-application password stores; email links for valuable accounts; passkeys as a complete answer (the mandatory 'passkeys are not magic' correction: recovery, synced-credential custody, device and ecosystem limits, session); a pepper without reliable key availability; Argon2id under FIPS mandates.
- Metadata: version 0.3.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-05, C-08, C-38, C-29, AF-04).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 6.1.1 (cleartext and encrypted storage, Morris–Thompson, composition and rotation rules), 6.1.2 |
| Rule 1 — where to use / not use | 6.7.1; 6.7.3 |
| Rule 2 — N.2.1 Where this sits | 6.2.1, Figure 6.0 (CD-3) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 6.5.3 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 6.0 only; Figure 6.1 is a decision flow |
| Rule 4 — complete numbered walkthrough + failure branch | 6.5.3 (new) |
| Rule 4 — flagship scenario | Applies FS-02 (Ch 8); the passkey alternative is referenced, not repeated |
| Rule 5 — When not to use it (≥3, with alternatives) | 6.7.3 |
| Rule 5 — conditions and costs; belief corrections | Passkeys are not magic — present (6.7.3, fourth item), consistent with Ch 8 |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Lab 02 figures (source throttled after 20 failures across 25 accounts; pepper as HMAC before hashing) match `labs/lab-02-password-auth/src/pwauth.py` and Section 6.4.4.
- Failure branch corrected during the check: Enterprise One accepts customer passwords only with an OTP (Section 6.8.1), so the earlier sentence about customers without a second factor was removed.
- k-anonymity screening by SHA-1 prefix and NFKC normalisation restate Sections 6.4.3 and 6.6.1. No new external facts.
- Identifiers: C-03, C-04, C-08, C-26, C-38, C-29, AF-04.

**Status: COMPLETE (v0.3.0)**
