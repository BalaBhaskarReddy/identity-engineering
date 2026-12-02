# Chapter 58 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE after the independent review below

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Spec topics: AWS 58.4.2; Azure 58.4.3; Google Cloud 58.4.4; multi-account 58.4.5; cloud federation 58.4.6; cloud IAM 58.4.1; workload identity and cross-cloud trust 58.4.7; cloud authorization 58.4.8; monitoring 58.4.9; CIEM 58.4.8. |
| 2 Technical accuracy | Pass (self) | C58-01…C58-06 ✔; Terraform arguments ◐ (provider majors). |
| 3 Standards | Pass | Vendor features labelled; no standards claims beyond owners. |
| 4 Diagrams | Pass | Figure 58.0 (ch58-where, CD-6 extended with OCLOUD); interactive 58.1 (ch58-crosscloud stepper). |
| 5 Implementation | Pass | Lab 42 Terraform part (listing 58.1 verbatim from cross_cloud.tf, inserted programmatically); illustrative, not production-ready. |
| 6 Security | Pass | Table 58.6 threat model. |
| 7 Operations | Pass | Table 58.4; 58.8 operations. |
| 8 Cross-references | Pass | Ch 4, 8, 13–17, 19, 25–27, 29–36, 41–46, 52A, 53–56, 58–60A. |
| 9 Editorial | Pass | Tables 58.1–58.6. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 58.1.2 local users → per-account federation → static keys, with limits. |
| Rule 1 — use / not | Table 58.5; 58.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 58.2.1 Figure 58.0 (CD-6) + paragraph: C-10, C-23, C-24, C-33, OCLOUD, C-09, C-01, C-13, C-11, C-38/C-29; TB-5; what crosses. |
| Rule 2 — E1 flow before isolation; neighbours say what crosses | 58.5.2 walkthrough across C-23, C-10, Google STS, Entra, C-13, C-09, C-11. |
| Rule 3 — canonical diagrams | CD-6 extended (OCLOUD) in canonical.py and recorded in ENTERPRISE_ONE §13 and the canonical appendix. |
| Rule 4 — complete walkthrough + failure branch | 58.5.2 ten steps; failure branches (no attribute condition; static key). |
| Rule 4 — flagship | Extends FS-06 (owner Ch 33) across clouds. |
| Rule 5 — When not to use it; conditional claims | 58.7.3. |
| Rule 5 — belief corrections | OAuth-not-universal-for-machines consistent (federation and signed requests preferred). |

**Open ◐ items:** C58-05 Terraform argument validation against google 8.x / azurerm 5.x.

**Self-review notes:** ADR-010 accepted.

## Independent review (2026-11-24)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 1; all findings dispositioned below. Pre-review copy: `archive/ch58-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run: all pass after the fixes below. Gate 11: Rule 1 (58.1 three identity systems; local cloud users, per-account federation and static workload keys as predecessors; Table 58.5; 58.7.3); Rule 2 (NN.2.1 Where this sits with Figure 58.0 built by `where()` on CD-6; neighbours named by C-/TB-/AF-/AZ- IDs, all verified against ENTERPRISE_ONE; AP-xx used only as principles; metadata matches the text); Rule 3 (only the canonical highlight depicts architecture; other figures are sequences, timelines or comparisons); Rule 4 (58.5.2 extends FS-06 across AWS, Google Cloud and Azure plus the privileged human path; failure branches (broad federation condition; static key)); Rule 5 (When not to use it, at least three cases with alternatives; claims conditional). Ten-part structure present (NN.1–NN.10, five mental models each ending in a rule). Illustrative values labelled; no realistic-looking credentials; code and Terraform/YAML labelled teaching or illustrative, not production-ready.

| # | Finding | Disposition |
|---|---|---|
| 1 | **Major** — C58-05: Listing 58.1 and Lab 42's `cross_cloud.tf` used `parent_id` and `resource_group_name` on `azurerm_federated_identity_credential`, but the lab pins azurerm ~> 5.0, whose resource requires `user_assigned_identity_id` (checked in the provider repository's docs at v4.40.0, v5.0.0 and v5.15.0). **Fixed** in the lab file and the listing (verbatim again). google v8.12.0 WIF pool/provider and aws v6.74.0 Pod Identity association arguments checked: correct. `terraform validate` still cannot run (releases.hashicorp.com blocked by egress policy; not worked around). Pre-change files archived as `lab42-cross_cloud.tf`, `lab42-versions.tf`. C58-05 ◐ → ✔ (documentation level). | fixed |
| 2 | Spot-checks ✔: AWS IAM outbound identity federation and STS GetWebIdentityToken (AWS docs, What's New 2025/11); Entra FIC limit 20 and `api://AzureADTokenExchange`; Google WIF with AWS; RCPs Nov 2024; Mandiant UNC5537 facts. | accepted with note |
| 3 | CD-6 OCLOUD node (canonical.py, ENTERPRISE_ONE §13, appendix) reviewed: correctly recorded. Rendering defect **fixed**: node widened so "Azure, Google Cloud" fits; edge label moved off the node. | fixed |

Checks after the fixes: `python3 publication/html/build.py` OK; runpage 0 errors on ch53–ch60a and canonical.html; balanced `<div>` on all 68 site pages; canonical.py and mmdfigs.py `--check` clean; tools/listing.py OK (Python listings); YAML/HCL listings 58.1, 59.1 and 59.2 diffed by hand against their lab files (verbatim); Mermaid check OK (Chapters 55, 59); headless-Chrome screenshots of ch54, ch55, ch58, ch60 and canonical.html (CD-6) inspected. Labs re-run: 35 (11), 43 (15), 44 (12), 45 (19), 41 (12), 42 (13, 1 skipped) — all pass; fixtures synthetic (3,332 records, all `_synthetic`); no private keys in the tree outside `.generated/`. Deferred to pending items: CROSS_REFERENCES §3 entries (book-wide Phase 6 item).
