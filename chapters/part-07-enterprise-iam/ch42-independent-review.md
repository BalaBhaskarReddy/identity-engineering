# Chapter 42 — Independent technical review

**Chapter reviewed:** `ch42-identity-governance-and-administration.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 42.0 (`ch42-where`, CD-2), Mermaid Figure 42.1, interactive Figure 42.2 (`ch42-certification`) and static table; no lab of its own (Labs 10 and 46 pass); register C41-02, C42-01…C42-04 (◐ C42-04); Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The IGA architecture, entitlement governance, request and approval rules (deny on timeout, no self-approval), the separation of governance from runtime authorization, SoD (preventive and detective, cross-application), certification types and fail-closed design, the warning on bottom-up role mining, the compliance mapping (PCI DSS 7.2.4, 7.2.5.1, 8.2.4; SP 800-53 AC-2, AC-5, AC-6(5)/(7)) and the Capital One investigation (OCC NR 2020-101; DOJ 29 July 2019) match their sources and stay within what the sources state. The ◐ on Sarbanes–Oxley is resolved. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 0**.

## 2. Findings

| ID | Sev. | Location | Finding | Fix |
|---|---|---|---|---|
| R42-01 | Minor | §42.1.1 (◐ C42-04) | "the Sarbanes–Oxley Act of 2002 made management responsible for internal controls over financial reporting" — unverified and imprecise. | Verified against GAO-25-107500: Section 404(a) requires management's annual assessment of the effectiveness of internal control over financial reporting; 404(b) the external auditor's attestation for larger companies. Reworded; ◐ → ✔. |
| R42-02 | Minor | §42.5.3 step 7 | "The mover delta keeps `payment-approver`" contradicts Chapter 41's rule (§41.4.5) that a mover's *requested* grants go on a 14-day grace expiry and must be re-justified. | Step 7 applies the grace expiry and treats the micro-certification as the re-justification; the grant restarts with a new 12-month expiry; step 9 counts from the latest approval. |
| R42-03 | Minor | §42.5.3 step 8 | Six-monthly review of `payment-approver` attributed to PCI DSS 7.2.4 "for cardholder-data access", although nothing establishes that workforce payment approval is in cardholder-data scope. | Stated as Enterprise One's rule for sensitive entitlements, with PCI DSS 7.2.4 applying where the access is in scope. |

Probe points: the SOC 2 row of Table 42.3 is deliberately unspecific (acceptable — no criteria numbers claimed); '23 applications without APIs' is illustrative; the walkthrough's AZ-13 threshold matches ENTERPRISE_ONE; Tables 42.1–42.6 in reading order; Figure 42.2's static table matches the cards.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| Sarbanes–Oxley Section 404(a)/(b) | ✔ verified 2026-11-23 | GAO-25-107500 (files.gao.gov) |
| PCI DSS 7.2.4, 7.2.5.1, 8.2.4 | ✔ (C41-02) | as Chapter 41 |
| SP 800-53 AC-5, AC-6(5), AC-6(7) | ✔ (C42-03) | csf.tools |
| Entra access reviews and access packages | ✔ (C42-02) | learn.microsoft.com |
| Capital One: OCC $80M, 6 Aug 2020; DOJ 29 Jul 2019 quote, 17 and 19 July dates | ✔ (C42-01) | occ.treas.gov; justice.gov |

## 4. Claims not verifiable

None outstanding.
