# Chapter 33 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 15 spec topics: cloud-native identity, AWS IAM, roles, STS, AssumeRole, OIDC federation, IRSA, EKS Pod Identity, Kubernetes service accounts, Azure workload identity, Google WIF, cross-account, cross-cloud, credential isolation, short-lived credentials. |
| 2 Technical accuracy | Pass (self), ◐ | Pod Identity trust, tags, target roles ✔ (C33-01); IRSA trust ✔ (C33-02); Kubernetes bound tokens ✔ (C33-03); Capital One/IMDSv2 ✔ (C33-04); Entra FIC ✔ (C33-05); Google WIF ✔ (C33-06); GitHub OIDC ✔ (C29-05). ◐: IRSA (2019) and Pod Identity (2023) launch years; the EKS Auth service's API name not stated; CloudWatch `MetadataNoToken` metric and session revocation from prior knowledge. Correction during drafting: an `aws:SourceAccount` condition in the Pod Identity trust policy was replaced by the documented `aws:RequestTag/...` conditions. |
| 3 Security | Pass (self) | Threat-model Table 33.5; attack points in 33.3.1, 33.4.3 and Figure 33.2. |
| 4 Diagrams | Pass | Mermaid 33.1 (Pod Identity sequence) parses; interactive 33.2 (trust-policy configurations × requesters, cards) with static table. |
| 5 Implementation | Pass | Lab 22: 9 tests (8 pass, 1 skipped without terraform). Listing 33.1 (HCL) verbatim (checked by script), Listing 33.2 verbatim (listing.py OK). Deviation: no AWS account and no terraform binary — parsed with python-hcl2, not validated or applied. |
| 10 Independent review | **Not yet run** | — |

## Independent review — disposition (v0.2.0, 2026-11-23)

Review: `ch33-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 3, Nit 1). Pre-review copy: `archive/ch33-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R33-01 | Fixed: §33.8.1 — Roles Anywhere certificates only from the dedicated CA, never the services CA. |
| R33-02 | Fixed: all five ◐ items verified and stated precisely (§33.1.1, §33.4.1, §33.4.4, §33.8.2, Table 33.5). Register C33-01/C33-02 notes updated. |
| R33-03 | Fixed: metadata extended. |
| R33-04 | No change. |

Lab 22: 9 tests pass, 1 skipped (no terraform binary — recorded deviation, unchanged). Listings 33.1 (HCL) and 33.2 verbatim. Mermaid 1/1. No ◐ remains.

## Rules retrofit (2026-11-23)

**Added or changed**

- Section 33.2.1 Where this sits: Figure 33.0, CD-6 highlight (`ch33-where`; WLB, C-23, C-10, AWS, C-33, C-24, ONPREM, C-27) and a paragraph naming the three federation paths and what crosses (projected token, CI OIDC token, certificate → role session → signed API calls), with C-09 and SPIRE as distinct neighbours. Former 33.2.1–33.2.2 renumbered (no references elsewhere).
- Section 33.5.3 (new, flagship FS-06): eight numbered steps — provisioning of role, trust, permissions and association; pod start with the injected token and variables; credential request; `AssumeRoleForPodIdentity`; role assumption with session tags; the S3 + KMS call evaluated by IAM (AZ-07); CloudTrail records and detections; expiry; failure branch: another workload on the same node (agent maps tokens to associations; IMDSv2 hop limit; token isolation), node-root escalation and recovery with session revocation. N.5 prose 83 → 848 words.
- Section 33.7.3 When not to use it: generic OIDC federation where a native mechanism exists; shared roles for sensitive data; cloud roles as service-to-service identity; Roles Anywhere for workloads with platform identity; workload federation for a vendor's software; long sessions.
- Metadata: version 0.2.0, status, `editorial_rules: 2026-11-23`, revision note.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 33.1.1 (access keys, instance profiles and IMDS, node-wide roles), 33.1.2 |
| Rule 1 — where to use / not use | 33.7.1 (Table 33.4); 33.7.3 |
| Rule 2 — N.2.1 Where this sits | 33.2.1, Figure 33.0 (CD-6) |
| Rule 2 — shown in an Enterprise One flow | 33.5.3 (FS-06; AF-10, AZ-07) |
| Rule 3 — canonical diagrams only for architecture | Figure 33.0; 33.1 sequence, 33.2 comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 33.5.3 |
| Rule 4 — flagship scenario | Owner of FS-06 — complete in 33.5.3; Chapter 59 extends |
| Rule 5 — When not to use it | 33.7.3 (six) |
| Rule 5 — belief corrections | None owned; OAuth-not-universal (Ch 34) consistent |

**Independent-style check of the new text only**

- Pod Identity steps restate the verified AWS page (action, audience, variables, agent address) and C33-01 (tags, trust conditions); IMDSv2 hop limit restates §33.8.1; session revocation as verified. One unverified claim (EKS Auth checking pod existence) removed before completion.
- Identifiers: C-10, C-20, C-23, C-24, C-27, C-29, C-33, C-38, AF-10, AF-11, AF-14, AZ-07, LF-06, TB-4, TB-5, TB-6.

**Status: COMPLETE (v0.2.0)**
