# Chapter 29 — Independent technical review

**Chapter reviewed:** `ch29-non-human-identity-engineering.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 29.1; Interactive Figure 29.2 (`ch29-credential-models`) and static table; register rows C29-01…C29-06; Enterprise One identifiers; Gate 11 (editorial rules). No lab (exercises only).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The governance frame is sound: the credential/permission/owner triad, the credential ladder with its bootstrap caveat, lifecycle bound to deployment and contract events rather than HR, and one identity per workload per environment. The OWASP NHI Top 10 (2025) entries, the GitHub Actions OIDC claims and the tj-actions/changed-files facts match their primary sources; NIST IR 8587 is confirmed final (September 2026). Enterprise One scale figures (300 applications, 200 microservices, ~17,000 devices) match `ENTERPRISE_ONE.md`. No ◐ was stated in the text. Counts: **Critical 0 · Major 0 · Minor 2 · Nit 2** (Gate 11 retrofit recorded separately in `ch29-review.md`).

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R29-01 | Minor | §29.5.2 | "a wildcard such as `repo:enterprise-one/*` lets any repository … — or any branch, if environments are not required — assume the production role" conflates two different wildcards: the organisation-level wildcard admits other repositories; a repository-level wildcard (`repo:ORG/REPO:*`) admits any branch or pull-request workflow of that repository. | State both cases separately and say why the production role uses the `environment` form of `sub` with protection rules. |
| R29-02 | Minor | Front matter | `enterprise_one_elements` omits components, boundaries and flows the chapter depicts (C-24, C-25, C-31, C-38, C-29, TB-4, TB-9, LF-03, LF-08, AF-08–AF-13). | Extend the list. |
| R29-03 | Nit | §29.10.1 | Lab list omits Lab 36 (device identity, Chapter 31A) although Table 29.2 names devices. | Add Lab 36. |
| R29-04 | Nit | §29.10.3 | SHA pinning is correctly flagged as "not stated in the CISA alert"; no change. | None. |

Probe points: Table 29.2's "typical credential today" column is Enterprise One's baseline, not an industry statistic (stated in the review record); NHI6 mapped to CI OIDC trust conditions is consistent with OWASP's description of insecure CI/CD and cloud deployment configuration; "quarterly" and "90 days" are labelled Enterprise One policy. Structure: ten parts; four mental models with **Rule:**; Tables 29.1–29.8 captioned in reading order; cross-references to Chapters 30–36, 41–43, 52, 53, 56 resolve.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| OWASP NHI Top 10 2025, NHI1–NHI10 names | ✔ (C29-01) | owasp.org/www-project-non-human-identities-top-10 |
| NIST IR 8587 Final, September 2026 | ✔ re-checked 2026-11-23 | csrc.nist.gov/pubs/ir/8587/final; nist.gov news 2026-09 |
| GitHub Actions OIDC issuer, `sub` forms, `id-token: write` | ✔ (C29-05) | docs.github.com OIDC reference |
| tj-actions/changed-files CVE-2025-30066 window, secret types, v46.0.1, reviewdog CVE-2025-30154 | ✔ (C29-06) | CISA alert 18 Mar 2025 |
| SPIFFE/SPIRE CNCF graduation 20 Sep 2022 | ✔ (C29-04) | cncf.io |
| WIMSE documents are Internet-Drafts, no RFCs | ✔ (C29-02) | datatracker.ietf.org/wg/wimse |

## 4. Claims not verifiable

None outstanding.
