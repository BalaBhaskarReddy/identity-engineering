# Chapter 9 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-13 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 11 TOC topics (fingerprint, face, iris, templates, liveness, FAR/FRR, TPM, Secure Enclave, HSM, security keys, TEE). Identity-proofing biometrics → Ch 11; HSM depth → Ch 4A/42. No lab, per plan; exercises only. |
| 2 Technical accuracy | Pass (self), ◐ | Android classes, Apple rates, FIDO requirement versions and TPM 2.0 Library version verified (C9-03..05). SP 800-63B-4 biometric FMR, attempt limits and PAD wording, FIDO level thresholds, 30107-3/24745 editions and platform API details are ◐ (C9-01, C9-02, C9-04, C9-06). |
| 3 Security | Pass (self) | Threat model distinguishes key copying from key misuse; app-level biometric bypass and fallback strength covered. |
| 4 Diagrams | Pass | Three hand-written interactive figures (9.1 stepper, 9.2 slider, 9.3 mode switch) run without script errors in jsdom and render in headless Chrome; each has a static print table. Figure 9.2 static values recomputed from the model in Python. Mermaid Figure 9.4 parses. Figures are hand-written, not generated from a single data source: the static tables must be kept in step manually (noted for the independent reviewer). |
| 5 Implementation | N/A | No lab or code. Platform API names in §9.8 marked ◐. |
| 6 Illustrative values | Pass | Figure 9.2 model, AZ-13 threshold marked illustrative. |
| 10 Independent review | **Not yet run** | Deferred to save usage. |

Probe points: SP 800-63B-4 §3.2.3 biometric requirements (FMR, PAD, consecutive-failure limits); FIDO Level 3+ biometric component rule; whether Apple's current Platform Security Guide repeats the 1:50,000 / 1:1,000,000 figures; Android API names.

## Independent review — disposition (v0.2.1, 2026-11-21)

Independent review: `ch09-independent-review.md` (APPROVE WITH MINOR REVISIONS; 4 Minor, 2 Nit). v0.2.0 and the three interactive figures archived in `archive/ch09-v0.2.0-prereview/` (figures unchanged).

| Finding | Disposition |
|---|---|
| R9-01 | Fixed: FIDO v4.1 BioLevel values from the primary text; unsupported L3+ rule removed. |
| R9-02 | Fixed: NIST §3.2.3 values stated. |
| R9-03 | Fixed. |
| R9-04 | Fixed. |
| R9-05 | Partly: Android verified; Windows reworded; iOS/Windows remain ◐ (peripheral implementation notes). |
| R9-06 | Not fixed — Phase 6. |

Register C9-01..05 ✔; C9-06 ✔ (Android) / ◐ (iOS, Windows). Mermaid 1/1. **Status: COMPLETE** (v0.2.1); remaining ◐ are non-load-bearing platform notes.

**Post-review correction (v0.2.2, 2026-11-21).** While reviewing Chapter 10 the reviewer found that §9.8.1 applied the AZ-13 threshold to the *customer* app; AZ-13 is the workforce payment-approval flow (ENTERPRISE_ONE §8). Recorded as R9-07 (Minor) and fixed: customer high-value payments now reference AF-05 with an illustrative threshold. v0.2.1 archived in `archive/ch09-v0.2.1-prefix/`. Status remains COMPLETE.


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.2.2, giving v0.3.0. Pre-retrofit copy: `archive/ch09-v0.2.2-rules/`.

**Added or changed**

- Section 9.2.1 Where this sits: Figure 9.0, CD-3 highlight (`ch09-where`; P-USER, AUTHN, PLAT, CLIENT, C-01, C-03, C-08, API) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 9.2.x subsections renumbered (+1); register and review references to SP 800-63B-4 §3.2.3 are external section numbers and were left unchanged.
- Section 9.5.2 (new): eight numbered steps of the customer app's transaction-signing key: enrolment nonce, StrongBox key with user-verification binding, Android key attestation, server checks and recorded security level, match-on-device unlock, signature over payee/amount/challenge (dynamic linking), API verification with AZ-11 and RFC 9470 passkey step-up above the illustrative threshold, records; failure branches for a banking trojan on an unlocked phone (misuse, not theft) and weak hardware. N.5 prose 180 → 861 words.
- Section 9.7.2 When not to use it: biometrics as secrets or server-side matching; a local 'biometric succeeded' boolean; hardware as the defence against malware on an unlocked device; attestation for consumer passkeys or as device health; a biometric gate where coercion is the threat; biometrics as the only path.
- Metadata: version 0.3.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-08, C-05, C-38, C-29, AF-05, AZ-11, TB-3).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 9.1.1 (identification vs verification, phone sensors, TPM and secure elements), 9.1.2 |
| Rule 1 — where to use / not use | 9.7.1; 9.7.2 |
| Rule 2 — N.2.1 Where this sits | 9.2.1, Figure 9.0 (CD-3) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 9.5.2 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 9.0 only; Figures 9.1–9.4 are pipelines, trade-off views, comparisons and a sequence |
| Rule 4 — complete numbered walkthrough + failure branch | 9.5.2 (new) |
| Rule 4 — flagship scenario | Applies FS-02 (Ch 8) for the sign-in that precedes enrolment |
| Rule 5 — When not to use it (≥3, with alternatives) | 9.7.2 |
| Rule 5 — conditions and costs; belief corrections | Passkeys-not-magic not contradicted; complements it (hardware does not stop misuse) |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Android key attestation details (attestation challenge, certificate chain to Google's root, status list, StrongBox/TEE security levels, Class 3 binding) are standard platform behaviour already summarised in Sections 9.4.6, 9.5.1 and register C9-03; no new version-specific claims.
- Dynamic linking and the high-value rule (app key plus fresh passkey above an illustrative threshold) restate Section 9.8.1 and Delegated Regulation (EU) 2018/389 as already cited.
- Branch 2 was reworded during the check: the earlier draft invented a PIN fallback for the payment key; the text now states only that the key is not created and that the exclusion is the recorded cost.
- Identifiers: C-03, C-05, C-38, C-29, AF-04, AF-05, AZ-11.

**Status: COMPLETE (v0.3.0)**
