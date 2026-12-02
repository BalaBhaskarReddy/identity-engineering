# Chapter 43 — Independent technical review

**Chapter reviewed:** `ch43-privileged-access-management.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 43.0 (`ch43-where`, CD-8), interactive Figure 43.2 (`ch43-jit`) and static table; Listings 43.1 and 43.2; Lab 47 (9 tests, real PTY); register C42-03, C43-01…C43-04, C44-01; consistency with Chapter 38's C-19 SSH gateway and ENTERPRISE_ONE AF-07/AZ-08; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** PAM's functions, eligible-versus-active assignments and PIM's scope (Entra roles, Azure resource roles, PIM for Groups), JEA (cmdlet/function/command limits, virtual accounts or gMSAs, transcripts), PCI DSS 8.2.2 and 8.4.1, SP 800-53 AC-6(5)/(9), the enterprise access model and the LastPass 2022 investigation match their sources. The walkthrough is complete and the threat model consolidated. Two substantive gaps: an AWS revocation subtlety that made "the grant expires" overstate what happens, and a terminology clash between break-glass accounts and PAM's no-approval emergency path that made the walkthrough contradict the chapter's own "When not to use it". Counts: **Critical 0 · Major 0 · Minor 2 · Nit 0**.

## 2. Findings

| ID | Sev. | Location | Finding | Fix |
|---|---|---|---|---|
| R43-01 | Minor | §43.4.8, §43.5.3 failure branch (a), Figure 43.2 | Break-glass accounts (sealed, split custody, for when C-01 or C-13 fail) were conflated with a one-hour no-approval grant inside C-13 used when an approver is unreachable; the walkthrough had "the security on-call engineer, a break-glass custodian" use it alone, contradicting split custody and §43.7.3 ("rather than training people to use break-glass"). | §43.4.8 now distinguishes break-glass accounts from **emergency activation** inside C-13 (Lab 47's `break_glass`); the failure branch uses emergency activation of her own eligible role, leaves the sealed accounts untouched and records the self-activation design finding. Figure 43.2 column and data renamed; `part7_figs.py ch43` regenerated. |
| R43-02 | Minor | §43.4.5, §43.8.1 | AWS elevation "through groups that C-13 toggles … at expiry it removes it" implies revocation at expiry. Removing the IAM Identity Center assignment stops new role sessions only; IAM role sessions already issued remain valid until their session duration ends, and AWS documents a deny policy naming the user as the way to cut them short. | Added with source: permission-set session duration no longer than the activation maximum; deny-policy action for early revocation. |

Probe points: Table 43.2 and the break-glass design are Enterprise One's (not vendor guidance) and read as such; AWS elevation via groups is labelled a design choice; Table 43.4's "ephemeral certificates (SSH, Chapter 38)" is consistent with the C-19 boundary recorded in ENTERPRISE_ONE §13 (unprivileged via C-19, privileged via C-13); Listings 43.1 and 43.2 verbatim (listing.py OK); Tables 43.1–43.5 in reading order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| PIM: JIT, approval, MFA, justification, eligible vs active, PIM for Groups | ✔ (C43-01) | learn.microsoft.com pim-configure |
| JEA | ✔ (C43-04) | learn.microsoft.com JEA overview |
| PCI DSS 8.2.2, 8.4.1 | ✔ (C43-03) | as C41-02 |
| SP 800-53 AC-6(5), AC-6(9) | ✔ (C42-03) | csf.tools |
| LastPass incident 2 (DevOps engineer, media software RCE, keylogger after MFA, until 26 Oct 2022) | ✔ (C43-02) | blog.lastpass.com, 1 Mar 2023 |
| Active IAM role sessions persist after assignment removal; deny policy ≥12 h | ✔ verified 2026-11-23 (RV7-02) | docs.aws.amazon.com singlesignon revoke-user-permissions |

## 4. Claims not verifiable

None outstanding.
