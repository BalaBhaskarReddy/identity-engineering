# Chapter 29 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 12 spec topics: NHI lifecycle, application identities, service accounts, machine identities, API clients, automation identities, CI/CD identities, workload identities, ownership, inventory, governance, risks. |
| 2 Technical accuracy | Pass (self), ◐ | OWASP NHI Top 10 2025 entries ✔ (C29-01); WIMSE statuses ✔ (C29-02); NIST IR 8587 ✔ (C29-03); SPIFFE graduation ✔ (C29-04); GitHub OIDC claims and `id-token: write` ✔ (C29-05); tj-actions CVE-2025-30066 ✔ (C29-06). ◐: none stated as fact beyond the register; quarterly review cadence and the 90-day unused threshold are Enterprise One policy choices, labelled as such. |
| 3 Security | Pass (self) | Threat-model Table 29.8; attack points in 29.5.2 (wildcard `sub`) and Figure 29.2. |
| 4 Diagrams | Pass | Mermaid 29.1 (lifecycle) parses; interactive 29.2 (credential designs × incidents, cards) with static table. |
| 5 Implementation | n/a | Exercises only (per LAB_STRATEGY); mechanisms in Labs 17–25. |
| 10 Independent review | **Not yet run** | — |

Probe points: Table 29.2's "typical credential today" column is Enterprise One's baseline, not an industry statistic; the credential ladder (Table 29.3) is this book's model; pinning actions to a commit SHA is flagged as common practice not stated by CISA.

## Independent review — disposition (v0.2.0, 2026-11-23)

Review: `ch29-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 2, Nit 2). Pre-review copy: `archive/ch29-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R29-01 | Fixed: §29.5.2 separates the organisation-level and repository-level wildcards and explains the environment-form `sub`. |
| R29-02 | Fixed: `enterprise_one_elements` extended. |
| R29-03 | Fixed: Lab 36 added to §29.10.1. |
| R29-04 | No change needed. |

No ◐ in text; register C29-01…C29-06 ✔ (C29-03 re-checked 2026-11-23). Mermaid 1/1 (unchanged). No lab.

## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied together with the review fixes, giving v0.2.0.

**Added or changed**

- Section 29.2.1 Where this sits: Figure 29.0, CD-6 highlight (`ch29-where`; P-DEV, C-31, WLA, WLB, C-22, C-23, C-27, C-10, C-24, C-33, ONPREM, PART, C-07) and a paragraph naming every credential issuer by Enterprise One identifier and chapter, plus the off-diagram NHI records in C-11 and the lifecycle flows LF-06/07/08/10. Former 29.2.1–29.2.2 renumbered to 29.2.2–29.2.3 (no references elsewhere).
- Section 29.5.3 (new): eight numbered steps of a pipeline NHI from catalogue request to retirement (C-11, C-33, C-10, AZ-07, C-38, C-29, LF-03), with a failure branch for a wildcard trust policy (prevention, detection and recovery including revocation of active sessions). N.5 prose 280 → 1,033 words.
- Section 29.7.3 When not to use it: certification campaigns for attested identities; a service account for an agent acting for people (correction, owner Ch 52); OAuth client credentials as the universal machine credential (correction, owner Ch 34); per-replica identities; a separate NHI inventory; pretending every vendor can be federated; disabling unowned NHIs on sight.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 29.1.1 (directory service accounts, API keys, client secrets, instance roles, federation) and 29.1.2 |
| Rule 1 — where to use / not use | 29.7.1 (Table 29.7); 29.7.3 |
| Rule 2 — N.2.1 Where this sits | 29.2.1, Figure 29.0 (CD-6) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 29.5.3 (CI OIDC token → STS → role session → CloudTrail) |
| Rule 3 — canonical diagrams only for architecture | Figure 29.0 only; Figures 29.1–29.2 are a lifecycle and a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 29.5.3 |
| Rule 4 — flagship scenario | None owned (AF-14 walked here; FS-05/FS-06 in Ch 30/33) |
| Rule 5 — When not to use it (≥3, with alternatives) | 29.7.3 (seven) |
| Rule 5 — belief corrections | OAuth-not-universal (also Ch 29) and agent-not-a-service-account (also Ch 29) placed in 29.7.3; owners' wording not contradicted |

**Independent-style check of the new text only**

- Trust-policy conditions and `id-token: write` restate C29-05; STS validation and IAM evaluation restate Chapter 33 (C33-02); revocation of active sessions is IAM's documented "revoke active sessions" behaviour (a deny policy on sessions issued before the revocation time).
- Identifiers: C-07, C-10, C-11, C-22, C-23, C-24, C-27, C-29, C-31, C-33, C-35, C-38, AF-08–AF-15, AZ-07, LF-03, LF-06–LF-08, LF-10, TB-5, TB-6, TB-7.

**Status: COMPLETE (v0.2.0)**
