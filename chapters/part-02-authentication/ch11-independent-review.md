# Chapter 11 — Independent technical review

**Chapter reviewed:** `ch11-identity-proofing-enrollment-and-recovery.md` v0.2.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Interactive Figures 11.1 and 11.3 with static tables; Mermaid Figure 11.2; ◐ items in the text, `ch11-review.md` and register C11-02, -03, -04, -12.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The proofing model, evidence combinations, biometric and document thresholds, injection controls, enrollment and recovery rules match SP 800-63A-4/63B-4; the probe points check out against the primary text. The main defects are Enterprise One identifiers and one regulatory quotation that could not be traced to a primary source. Counts: **Critical 0 · Major 0 · Minor 5 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R11-01 | Minor | §11.8.2, front matter | Wrong component IDs: fraud programme "(C-08)" (MFA services; fraud/risk is C-05); help-desk events "to detection (C-08)" (detection is C-29); workforce "(C-01, C-05)" for HR-driven proofing (HR is C-12); customer "AZ-13 step-up" (AZ-13 is workforce payment approval; customer step-up is AF-05). | Correct the IDs and `enterprise_one_elements`. |
| R11-02 | Minor | §11.8.1 AMLR row, §11.7.1, §11.8.2, §11.10.2 | AMLA's draft RTS is quoted as expecting eID "wherever possible" (◐). The status is confirmed (final draft RTS finalised and submitted to the Commission on 1 October 2026, not adopted), but the quoted phrase could not be confirmed from a primary or reliable secondary source. | Remove the quotation; state what is confirmed; keep ◐ on the exact wording. |
| R11-03 | Minor | §11.5.2 | Notification "to all of the subscriber's addresses" overstates: SP 800-63B-4 excludes postal addresses unless no other address exists or for AAL3 recovery. The AAL3 rule (biometric comparison for IAL3-proofed accounts) is missing, although Enterprise One administrators recover at AAL3. | State both. |
| R11-04 | Minor | §11.5.2 gap paragraph | Marked ◐ as a secondary interpretation; verified from the primary text (no matching-strength rule; AAL2 permits one code plus a single-factor authenticator). | Mark ✔ and give the evidence. |
| R11-05 | Minor | Back matter | No *Further reading*. | Add. |
| R11-06 | Nit | §11.4.3 table | ISO/IEC 25456 (working draft) and ETSI lab-testing deadlines remain ◐ (secondary). Peripheral. | Keep marked. |
| R11-07 | Nit | Uncaptioned tables | — | Phase 6. |

## 3. Probe points and claims verified

| Claim | Outcome | Source |
|---|---|---|
| AAL2 recovery: two codes by different methods, or one code + bound single-factor authenticator, or repeated proofing; two recovery addresses; notification rules | ✔ | pages.nist.gov/800-63-4/sp800-63b/events |
| AAL3 recovery for IAL3-proofed accounts requires biometric comparison | ✔ (added) | same |
| IAL3 only on-site attended; agent co-located or attending via a CSP-controlled kiosk; biometric collected and retained | ✔ | pages.nist.gov/800-63-4/sp800-63a/ial/ |
| IAL2/IAL3 evidence: FAIR+STRONG, 2×STRONG or SUPERIOR | ✔ | same |
| AMLA final draft CDD RTS submitted 1 Oct 2026, not adopted | ✔ (secondary, law-firm analysis) | klgates.com, 14 Oct 2026 |
| AMLR Art. 22(6)(b), eIDAS 2.0 dates, RBI Directions, CIP, FinCEN alert, Scattered Spider update | ✔ (register C11-05..08, unchanged) | register |

## 4. Claims not verifiable

AMLA RTS exact wording on eID; ISO/IEC 25456 stage; ETSI TS 119 461 lab-testing deadline — all peripheral regulatory or standards-pipeline details, marked ◐.
