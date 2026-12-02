# Chapter 35 — Independent technical review

**Chapter reviewed:** `ch35-secrets-and-credential-lifecycle-management.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 35.1; Interactive Figure 35.2 (`ch35-rotation`) and static table; Listing 35.1; Lab 25 (9 tests); ◐ items (ESO maturity and versions, OpenBao 2.7 date, Vault origin, Kubernetes KMS provider and KMS rotation); register C35-01…C35-05; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** Secrets Manager's four rotation steps and labels, the alternating-users rationale, distribution patterns and their exposure, lease semantics, certificate/trust-bundle/signing-key rollover discipline, KMS/HSM custody rules, CI/CD and Kubernetes secret rules and the CircleCI investigation are accurate. The ◐ pass found one factual error: OpenBao 2.7 was dated "November 2026" from a news article; the project's release notes give 2.7.0 on 23 September 2026 (2.7.3 on 19 November 2026). Listing 35.1 verbatim; Lab 25 passes 9/9; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R35-01 | Minor | §35.1.1, Official references, BIBLIOGRAPHY (◐ C35-05) | "OpenBao … reached version 2.7 in November 2026" — wrong month: 2.7.0 was released 23 September 2026; November is the 2.7.3 patch and the InfoQ article. | Correct the date everywhere; cite the release notes. |
| R35-02 | Minor | §35.1.1 (◐ C35-02) | ESO's "current maturity" left open. | Verified: CNCF sandbox since 26 July 2022, still sandbox; releases resumed on the v2.x line. State it. |
| R35-03 | Minor | Front matter | `enterprise_one_elements` omits C-11, C-20, C-22, C-23, C-29, C-38, TB-4, TB-5, AF-07, AF-10, AF-14. | Extend. |
| R35-04 | Nit | §35.1.1, §35.4.2, §35.4.5 (◐) | Vault origin year, the Kubernetes KMS provider and KMS rotation semantics stated from prior knowledge. | Verified: Vault announced 28 April 2015; Kubernetes "Using a KMS provider for data encryption"; AWS KMS rotation keeps prior key material for decryption. Mark ✔. |

Probe points: the claim that ESO widens exposure to etcd and to principals with Secret read rights follows from Kubernetes RBAC semantics; secret masking is correctly described as a convenience (encoded secrets bypass it — the tj-actions payload was double-encoded, C29-06); AKIA/ASIA prefixes are correct. Tables 35.1–35.5 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| OpenBao 2.7.0 released 23 Sep 2026; 2.7.3 on 19 Nov 2026 | ✔ verified 2026-11-23 (**correction**) | openbao.org/community/release-notes/2-7-0/ |
| ESO accepted to CNCF 26 Jul 2022 at sandbox level; still sandbox | ✔ verified 2026-11-23 | cncf.io/projects/external-secrets/ |
| Vault announced 28 Apr 2015 | ✔ verified 2026-11-23 | hashicorp.com/blog/vault-announcement; TechCrunch 28 Apr 2015 |
| Kubernetes KMS encryption provider for Secrets at rest | ✔ verified 2026-11-23 | kubernetes.io/docs/tasks/administer-cluster/kms-provider/ |
| AWS KMS rotation retains prior key material | ✔ verified 2026-11-23 | docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html |
| Secrets Manager rotation steps; cert-manager graduation; CircleCI | ✔ (C35-01, C35-03, C35-04) | AWS docs; cncf.io; circleci.com |

## 4. Claims not verifiable

None outstanding.
