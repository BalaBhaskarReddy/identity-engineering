# Lab 22 — AWS EKS workload identity: EKS Pod Identity, IRSA and CI/CD federation (Terraform)

**Chapter:** 33 · **Environment:** AWS (A) planned; validated locally · **Status:** validated on 2026-11-23 — Python 3.13, python-hcl2 8.2.0; 9 tests (8 pass, 1 skipped: `terraform fmt` needs a terraform binary).

**Deviation from the lab plan (recorded):** the plan applies the module to an EKS cluster. No AWS account is available and the terraform binary could not be downloaded (releases.hashicorp.com blocked), so the module is **not applied and not `terraform validate`d**. Instead: the Terraform is parsed with python-hcl2; static checks enforce provider pinning, `required_version`, no credentials in provider blocks and safe web-identity trust conditions; and a teaching evaluator applies the trust and permission policy documents to simulated STS requests built from token claims. Closure: `make validate` (terraform init/fmt/validate) and `terraform plan` against a sandbox account (Enterprise One's Sandbox OU).

## 1. Objective

- **EKS Pod Identity:** role trust for the `pods.eks.amazonaws.com` service principal with `sts:AssumeRole` and `sts:TagSession`, restricted by the documented `aws:RequestTag/kubernetes-namespace` and `aws:RequestTag/kubernetes-service-account` conditions; an `aws_eks_pod_identity_association`; a permission policy using the `aws:PrincipalTag/...` session tags.
- **IRSA:** an IAM OIDC provider for the cluster issuer and a role trusting `sts:AssumeRoleWithWebIdentity` only for `system:serviceaccount:payments:ledger` with `aud` `sts.amazonaws.com`.
- **CI/CD:** a GitHub Actions OIDC provider and a deploy role bound to `repo:enterprise-one/payments-infra:environment:production`.
- **Misconfigurations** (deliberately vulnerable, `terraform/bad/`): wildcard repository `sub`, no conditions at all, any service account in the cluster.

## 2. Structure and commands

```text
lab-22-eks-workload-identity/
├── Makefile                     test (Python), validate (needs terraform)
├── README.md
├── terraform/good/              versions.tf, variables.tf, pod_identity.tf, irsa.tf, github_oidc.tf
├── terraform/bad/               misconfigured.tf (+ shared versions/variables) — laboratory use only
├── src/trust_policy.py          hcl2 loading, expression resolution, IAM subset evaluator, linter
└── tests/test_trust.py          9 tests
```

```sh
cd labs/lab-22-eks-workload-identity
make tools && make test        # Ran 9 tests ... OK (skipped=1 without terraform)
make validate                  # where terraform 1.16.x is installed
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Module hygiene: no lint findings; association names cluster, namespace, service account | Unpinned providers, credentials in code, unsafe trust in the reference module |
| Pod Identity trust: only the EKS service principal; only the tagged namespace/service account | Any AWS service or any association can use the role |
| Session tags gate S3 access | Role reuse across workloads grants their data |
| IRSA trust: only `payments:ledger`, only `aud` `sts.amazonaws.com` | Any pod, or a token minted for another audience, assumes the role |
| GitHub trust: only the production environment of one repository | Branches, pull requests or other repositories deploy to production |
| Linter flags wildcard `sub`, missing `aud`/`sub`, any service account | Misconfigurations reach production unnoticed |
| Wildcard trust admits an attacker-controlled repository's pull request | (demonstrates the impact) |
| Missing claims never match | Absent keys treated as wildcards |

## 4. Limits

The evaluator models only Allow statements with StringEquals/StringLike; real IAM evaluation also includes explicit denies, SCPs, permission boundaries, session policies and resource policies (Chapter 58). Claims are simulated, not minted by EKS or GitHub.
