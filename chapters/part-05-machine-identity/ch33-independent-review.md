# Chapter 33 — Independent technical review

**Chapter reviewed:** `ch33-cloud-workload-identity.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 33.1; Interactive Figure 33.2 (`ch33-trust-policies`) and static table; Listings 33.1 (HCL, checked against `terraform/good/pod_identity.tf`) and 33.2 (Python, `tools/listing.py`); Lab 22 (9 tests, 1 skipped without terraform); ◐ items (IRSA and Pod Identity launch years, EKS Auth API name, `MetadataNoToken`, session revocation); register C33-01…C33-06, C29-05; ADR-003; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The trust-policy model (STS validates the token; the trust policy's conditions decide which tokens), IRSA and Pod Identity mechanics and their comparison, session tags and cross-account target roles, Kubernetes bound-token behaviour, GitHub OIDC subjects, and the Entra and Google federation descriptions match their primary sources. The Capital One investigation is accurate. All five ◐ items were confirmed against AWS primary documentation. One consistency error with Chapter 31 was found. Listings verbatim; Lab 22 passes (9, 1 skipped for the absent terraform binary, recorded); Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R33-01 | Minor | §33.8.1 | "IAM Roles Anywhere with the dedicated issuing CA as trust anchor; certificates from SPIRE's upstream chain or cert-manager" contradicts Figure 31.1 (a separate Roles Anywhere CA) and would let a services-CA certificate (for example an SVID) become AWS credentials if the anchor were widened to accept it. | Certificates come only from the Roles Anywhere CA; say why. |
| R33-02 | Minor | §33.1.1, §33.4.1, §33.4.4, §33.8.2, Table 33.5 (◐) | Launch years, the EKS Auth action, `MetadataNoToken` and session revocation stated from prior knowledge. | Verified and made specific: IRSA September 2019; Pod Identity November 2023; `AssumeRoleForPodIdentity`; token audience `pods.eks.amazonaws.com`, agent at `169.254.170.23`; `MetadataNoToken` counts IMDSv1 calls; `AWSRevokeOlderSessions` with `aws:TokenIssueTime`. |
| R33-03 | Minor | Front matter | `enterprise_one_elements` omits C-25, C-26, C-27, C-29, C-38, LF-06. | Extend. |
| R33-04 | Nit | §33.7.2 | "OIDC federation only where no native mechanism exists (ADR-003)" — ADR-003 records Pod Identity by default, IRSA where required, Roles Anywhere on-premises; the attribution is fair. | None. |

Probe points: the static table of Figure 33.2 matches Lab 22's evaluator outcomes (wildcard admits the fork PR, other repository and other service account; missing `aud` admits a token minted for another audience); `StringLike` with `*` is correctly attributed to AWS documentation as a convenience; Pod Identity tags are transitive (C33-01). Tables 33.1–33.5 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| IRSA launched 4 September 2019 | ✔ verified 2026-11-23 | aws.amazon.com what's-new 2019/09 "Amazon EKS adds support to assign IAM permissions to Kubernetes service accounts" |
| EKS Pod Identity launched November 2023 | ✔ verified 2026-11-23 | aws.amazon.com what's-new 2023/11 "Amazon EKS introduces EKS Pod Identity" |
| Agent calls `AssumeRoleForPodIdentity`; token audience `pods.eks.amazonaws.com`; env vars; agent `169.254.170.23` | ✔ verified 2026-11-23 | docs.aws.amazon.com/eks/latest/userguide/pod-id-how-it-works.html |
| `MetadataNoToken` counts IMDS calls without a token (IMDSv1) | ✔ verified 2026-11-23 | docs.aws.amazon.com EC2 "Transition to using IMDSv2" |
| Revoke active sessions: `AWSRevokeOlderSessions`, deny on `aws:TokenIssueTime` | ✔ verified 2026-11-23 | docs.aws.amazon.com IAM "Revoke IAM role temporary security credentials" |
| Pod Identity trust, tags, target roles; IRSA trust; bound tokens; Entra FIC; Google WIF | ✔ (C33-01…C33-06) | AWS, Kubernetes, Microsoft Learn, Google Cloud docs |

## 4. Claims not verifiable

None outstanding. (During the retrofit, a sentence asserting that EKS Auth checks the pod still exists was withdrawn as unverified.)
