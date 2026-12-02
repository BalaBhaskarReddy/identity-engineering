# Chapter 9 — Independent technical review

**Chapter reviewed:** `ch09-biometrics-and-hardware-backed-authentication.md` v0.2.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Interactive Figures 9.1–9.3 (hand-written) and their static tables; Mermaid Figure 9.4; ◐ items in the text, `ch09-review.md` and register C9-01..06.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The architecture (local match, non-exportable keys, attestation, transaction binding) and the security advice are sound. The Figure 9.2 static values recompute exactly from the stated model (e.g. threshold 50: FMR 1 − Φ(2.5) ≈ 1 in 161, FNMR Φ(−3.125) ≈ 0.09%, spoofs Φ(0.8) ≈ 79%; threshold 70: 1 in 3.5 million, 26.6%, 12%), and the interactive figure's pass marks (FMR 1 in 10,000, IAPAR 0.07) agree with SP 800-63B-4. The ◐ verification found one factual error in the FIDO certification thresholds and one unsupported claim. Counts: **Critical 0 · Major 0 · Minor 4 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R9-01 | Minor | §9.4.5, FIDO row | **Factual error (◐ item C9-04).** "Level 1+ FAR 0.01%" is wrong. FIDO Biometrics Requirements v4.1 (final) define BioLevels 1, 1+, 2, 2+: FAR < 1:100 at 1 and 1+ and < 1:10,000 at 2 and 2+; FRR < 7% at 1 and 2 and < 5% at 1+ and 2+; IAPAR ≤ 15% at 1/1+ and ≤ 7% at 2/2+. The claim that a certified component is "required for FIDO authenticator certification at Level 3 and above" is not in the primary text (it states only that results feed authenticator certification). | Replace with the v4.1 values from the primary source; drop the unsupported rule. |
| R9-02 | Minor | §9.4.5, NIST row | The row deferred NIST's biometric requirements to "read the primary text"; they are security requirements the chapter relies on. Verified from §3.2.3: FMR 1:10,000 for all demographic groups (SHALL); PAD SHALL for face, SHOULD for fingerprint and iris; IAPAR < 0.07 (SHOULD); 5 consecutive failed attempts (10 with PAD), overall 50 (100). | State them. |
| R9-03 | Minor | §9.1.1 | "Android's biometric framework classifying implementations by strength from Android 9 onwards (◐)": the AOSP measure page supports that SAR measurement began with Android 9; the Class 1–3 names replaced Convenience/Weak/Strong later. | Reword precisely. |
| R9-04 | Minor | Back matter | No *Further reading*. | Add. |
| R9-05 | Nit | §9.10.1 iOS and Windows bullets | Platform API details remain prior knowledge. The Android Keystore methods are now verified; the iOS and Windows notes are implementation hints and say to check vendor documentation. Windows wording "require TPM attestation for the key trust" was imprecise. | Keep ◐ on iOS/Windows (peripheral); reword Windows. |
| R9-07 | Minor | §9.8.1 customer app (found during the Chapter 10 review) | "Values above the AZ-13 threshold" applied the workforce payment-approval flow (AZ-13) to customers. | Reference AF-05 and an illustrative customer threshold. |
| R9-06 | Nit | Tables in §9.2.2, §9.4.1, §9.4.5, §9.4.6, §9.6.1, §9.7.1, §9.9 | Uncaptioned. | Phase 6. |

Also checked: ISO/IEC 19795-1 metric definitions; APCER/BPCER/IAPAR; Android CDD class table (Class 3 SAR ≤ 7% Level A, FAR 1/50k, FRR 10%, Keystore, 72 h fallback; Class 2 no Keystore; Class 1 no app API); GDPR Art. 9 special category; dynamic linking under Delegated Regulation (EU) 2018/389; Enterprise One rows (AZ-13 threshold illustrative; Keycloak key-store exception as recorded in Chapter 4).

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| SP 800-63B-4 §3.2.3 biometric requirements | ✔ (now stated) | pages.nist.gov/800-63-4/sp800-63b/authenticators/ |
| FIDO biometric thresholds | **Corrected** | fidoalliance.org/specs/biometric/requirements/Biometrics-Requirements-v4.1-fd-20250106.html |
| Apple: < 1 in 50,000 (Touch ID), < 1 in 1 million (Face ID, Optic ID), five unsuccessful attempts | ✔ | support.apple.com/guide/security/sec9479035f1 |
| Android classes and SAR from Android 9 | ✔ | source.android.com/docs/security/features/biometric/measure |
| ISO/IEC 30107-3:2023, ISO/IEC 24745:2022 | ✔ | iso.org/standard/79520, iso.org/standard/75302 |
| Android Keystore methods (StrongBox, user authentication, attestation challenge, parameters) | ✔ | developer.android.com KeyGenParameterSpec.Builder |

## 4. Claims not verifiable

iOS Secure Enclave access-control and App Attest details, and Windows Hello for Business TPM policy (§9.10.1): left ◐ — implementation notes outside the chapter's normative content; the text directs readers to vendor documentation.
