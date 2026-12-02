# Lab 42 — Cloud-native identity reference deployment (Chapters 58 and 59)

**Objective.** Express Enterprise One's Kubernetes and cross-cloud identity reference architecture as code and test it: kube-apiserver structured authentication for workforce and CI issuers (with real CEL rules), a ValidatingAdmissionPolicy for workload identity, projected audience-bound tokens, SPIRE `ClusterSPIFFEID`, Istio strict mTLS and SPIFFE-principal authorization, External Secrets and cert-manager, EKS Pod Identity in Terraform, and cross-cloud federation to Google Cloud (Workload Identity Federation with an AWS provider) and Microsoft Entra (federated identity credential on a managed identity).

**Prerequisites.** `make tools` (PyYAML, python-hcl2 8.2.0, cel-python 0.5.0, PyJWT). Labs 21–25 and 22 for background. Chapters 33, 58, 59.

**Structure.**

| Path | Content |
|---|---|
| `k8s/authentication-config.yaml` | `AuthenticationConfiguration` (apiserver.config.k8s.io/v1): workforce issuer (AAL3, 1 h, prefixed mapping) and CI issuer (one environment) |
| `k8s/admission-policy.yaml` | `ValidatingAdmissionPolicy` + binding for `tier: prod` namespaces |
| `k8s/workload.yaml` | ServiceAccount and Deployment with a projected token (audience Vault, 600 s) |
| `k8s/spire-mesh.yaml` | `ClusterSPIFFEID`, Istio `PeerAuthentication` STRICT, `AuthorizationPolicy` |
| `k8s/secrets-certs.yaml` | `ExternalSecret` (external-secrets.io/v1), cert-manager `Certificate` |
| `terraform/reference/*.tf` | EKS Pod Identity role and association; GCP workload identity pool and AWS provider; Azure managed identity and federated credential. Illustrative, not production-ready |
| `src/reference.py` | `Authenticator` (teaching model of the API server's JWT authenticator; real CEL); `check_manifests()` RA-01…RA-12; `check_terraform()` RA-20…RA-24 |
| `tests/test_reference.py` | 13 tests (1 skipped without a terraform binary; the email_verified test added by the 2026-11-24 independent review) |

**Commands.** `make tools`, `make test`, `make validate` (needs terraform), `make clean`. **Expected output.** `Ran 13 tests … OK (skipped=1)`.

**Security checks.** AAL2 tokens, long-lived tokens, wrong audience and expired tokens refused; `system:` group injection neutralised by prefixed mapping and refused by `userValidationRules` without it; only the production deployment environment of one repository authenticates as CI; issuer equal to the service-account issuer rejected; regressions (default SA, automount, tag instead of digest, PERMISSIVE mTLS, fail-open admission; wildcard federated subject, missing attribute condition, 12-hour sessions) each produce their RA finding; admission CEL compiles and holds for the reference pod.

**Limits.** No cluster: no kube-apiserver, SPIRE, Istio, ESO or cert-manager runs (Kind and container registries are unavailable). The authenticator is a model using cel-python, not Kubernetes' cel-go. Terraform is parsed, not validated (`terraform validate` needs the binary and provider downloads, unavailable here). Resource arguments were checked on 2026-11-24 against the provider documentation at aws v6.74.0, google v8.12.0 and azurerm v5.15.0; the review corrected `azurerm_federated_identity_credential` to 5.x's `user_assigned_identity_id` (4.x used `parent_id` and `resource_group_name`).

**Cleanup.** `make clean`.

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "EKS, SPIRE, Istio, ESO, cert-manager, OPA" (type A with a Kubernetes rehearsal). Executed here: manifests and Terraform as tested code, real CEL evaluation, invariant checks. Closure: apply `k8s/` to a Kubernetes ≥ 1.34 cluster with SPIRE, Istio 1.32, ESO and cert-manager; `terraform validate` and plan against sandbox accounts.

## Change log

- **2026-11-24.** `terraform fmt -check` on the author's machine rejected `terraform/reference/cross_cloud.tf`: three spaces before the trailing comment on `user_assigned_identity_id` (added in the review edit); fmt writes one. Fixed here and in Listing 58.1. The other `.tf` files passed fmt on the same run.

- **2026-11-24 (kind checks).** Added `kind/` and the targets `make kind-admission` (LV-04: Listing 59.2 applied unchanged to a real API server; five dry-run pods) and `make kind-authn` (LV-05: Listing 59.1 loaded by a real kube-apiserver via `--authentication-config`, a local test issuer for both issuers, seven minted ES256 tokens presented to `kubectl auth whoami`). Rehearsed without Docker in the authoring sandbox (fixture, issuer over strict TLS, token verification, agreement with `src/reference.py` on all seven cases, manifest patch); not yet run against a cluster — results to be recorded here. Generated keys go to `.generated/` only.
- **2026-11-24 (LV-05, first run).** Kubernetes v1.37.0 refused `k8s/authentication-config.yaml`: `claims.groups.map(...)` failed CEL type-checking (claim values are `any`). Fixed with `dyn(claims.groups)`; cel-python evaluates without that check, which is why the lab passed. Listing 59.1 updated to match.
- **2026-11-24 (LV-05, second run).** The script stopped at the manifest patch: after the issuer container bind-mounted the work directory from `/mnt/d`, Python could no longer resolve its working directory (`_path_abspath` → FileNotFoundError). Work files now live in `~/.cache/identity-engineering/kind-authn` (override `IE_KIND_WORK`), so no Windows-drive path is mounted into Docker and no test keys sit in the book folder; the fixture is always called by absolute path from a known directory. Rehearsed from a deleted working directory.
- **2026-11-24 — Validated on a real API server (LV-05).** Kubernetes v1.37.0 (kind, author's machine) loads `k8s/authentication-config.yaml` via `--authentication-config`; `kubectl auth whoami` maps the AAL3 workforce token to `oidc:ana@enterprise-one.example` / `oidc:k8s-readers` and the production CI token to `ci:repo:…:environment:production` / `ci:deployers`; unverified email, AAL2, 2-hour lifetime, wrong audience and non-production CI tokens are refused. 9/9.
- **2026-11-24 — Validated on a real API server (LV-04).** Kubernetes v1.37.0 (kind): `k8s/admission-policy.yaml` applied unchanged; in the bound namespace the default service account, an automounted token and an image by tag are each refused with their own rule's message, a compliant pod is admitted; the same violating pod is admitted in an unbound namespace. 6/6.
