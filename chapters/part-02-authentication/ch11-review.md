# Chapter 11 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-14 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Proofing model, evidence, biometrics and documents, injection/deepfakes, digital evidence, regulation (EU, India, US), enrollment, recovery, help desk. Wallet protocols → Ch 49–50. No lab, per plan. |
| 2 Technical accuracy | Pass (self), ◐ | Facts from extended research report wf-da54c58a with primary sources for SP 800-63A-4, CEN/TS 18099, ETSI TS 119 461, AMLR, EBA, RBI, CIP, FinCEN, CISA, Entra. Research corrected two premises: Rev 4 code validity (not "7 days") and ISO/IEC TS 18013-7 is a TS. ◐: recovery-strength gap interpretation, ISO/IEC 25456, ETSI lab-test deadline, AMLA RTS dates, FIDO IDV thresholds, NIST section numbers (C11-02/03/04/12). |
| 3 Security | Pass (self) | Threat model covers synthetic identity, deepfake injection, data washing, help desk, SIM swap, recovery weakening passkeys, insiders. |
| 4 Diagrams | Pass | Interactive 11.1 and 11.3 run without script errors, with static tables; Mermaid 11.2 parses. Figures renumbered into reading order. Hand-written figures: keep static tables in step. |
| 5 Implementation | N/A | No lab. |
| 6 Illustrative values | Pass | Cooling-off periods and E1 policies marked illustrative. |
| 10 Independent review | **Not yet run** | Deferred to save usage. |

Probe points: AAL2 recovery combinations wording in SP 800-63B-4; the IAL3 kiosk-with-remote-agent rule; AMLR Art. 22(6)(b) quotation; RBI V-CIP paragraph numbering.

## Independent review — disposition (v0.2.1, 2026-11-21)

Independent review: `ch11-independent-review.md` (APPROVE WITH MINOR REVISIONS; 5 Minor, 2 Nit). v0.2.0 archived in `archive/ch11-v0.2.0-prereview/`.

| Finding | Disposition |
|---|---|
| R11-01 – R11-05 | Fixed. |
| R11-06 | Kept ◐ (peripheral). |
| R11-07 | Not fixed — Phase 6. |

Register C11-02 ✔; C11-12 ✔ status / ◐ wording. Mermaid 1/1. **Status: COMPLETE** (v0.2.1). Remaining ◐ are peripheral standards-pipeline and regulatory-wording details, not security requirements.


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.2.1, giving v0.3.0. Pre-retrofit copy: `archive/ch11-v0.2.1-rules/`.

**Added or changed**

- Section 11.2.1 Where this sits: Figure 11.0, CD-3 highlight (`ch11-where`; P-USER, AUTHN, CLIENT, REC, C-01, C-03, C-04, C-08, C-05, C-29) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 11.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 11.5.4 (new): eight numbered steps of a high-value customer recovery after losing every authenticator: C-03 recovery flow and C-05 scoring, routing to repeated proofing, wallet-first then document-and-selfie with PAD, injection detection and portrait match compared with the IAL2 record in C-04, revocation of old authenticators and new passkey binding through C-08 with fresh recovery codes, refresh-family revocation and CAEP events through C-30, notifications with post and a 72-hour payment block with call-back, records to C-29; failure branch: help-desk social engineering (Scattered Spider pattern) against the workforce. N.5 prose 510 → 1177 words.
- Section 11.7.2 When not to use it: document-and-selfie when a wallet credential is available; proofing for low-risk products; repeated proofing for every lost phone; email/SMS-only recovery for passkey accounts (passkeys-are-not-magic correction); knowledge-based verification; face matching without PAD and injection detection; help-desk resets on knowledge.
- Metadata: version 0.3.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-04, C-30, C-38, AZ-12, AF-04).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 11.1.1 (branch KYC, CIP rule, remote onboarding) |
| Rule 1 — where to use / not use | 11.7.1; 11.7.2 |
| Rule 2 — N.2.1 Where this sits | 11.2.1, Figure 11.0 (CD-3) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 11.5.4 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 11.0 only; Figures 11.1–11.3 are a mapping, an attack walk-through and a recovery table |
| Rule 4 — complete numbered walkthrough + failure branch | 11.5.4 (new) |
| Rule 4 — flagship scenario | Applies FS-02 (Ch 8) for the new passkey binding; FS-01 (Ch 19) for workforce proofing at hire |
| Rule 5 — When not to use it (≥3, with alternatives) | 11.7.2 |
| Rule 5 — conditions and costs; belief corrections | Passkeys are not magic — present for recovery (11.7.2), consistent with Ch 8 |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Route and controls (repeated proofing for high-value accounts, notification by post, 72-hour payment block, call-back) are the illustrative policy of Figure 11.3; nothing new was added to it.
- Proofing checks restate Sections 11.4.2–11.4.3 (SP 800-63A-4 values, register C11-01). An NFC chip-reading detail in the first draft was removed during the check because the chapter does not establish it.
- Help-desk controls and Entra ID Verified ID recovery restate Section 11.5.3 (register C11-10). KBV statement consistent with Section 11.4.1 (C11-01).
- Identifiers: C-03, C-04, C-05, C-08, C-29, C-30, C-38, AF-04, AZ-12.

**Status: COMPLETE (v0.3.0)**
