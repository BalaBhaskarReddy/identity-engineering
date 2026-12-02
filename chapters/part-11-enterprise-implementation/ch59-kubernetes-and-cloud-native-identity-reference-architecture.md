---
chapter: "59"
title: "Kubernetes and Cloud-Native Identity Reference Architecture"
part: "XI"
status: COMPLETE
version: 1.0.2
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "SPIFFE/SPIRE internals: Chapter 32; service mesh: Chapter 36; certificate automation and secrets: Chapter 35; cloud workload federation: Chapter 33"
enterprise_one_elements: [C-01, C-10, C-13, C-20, C-21, C-22, C-23, C-25, C-26, C-27, C-28, C-33, C-38, OCLOUD, TB-4, TB-5, TB-8, AF-07, AF-09, AF-10, AF-12, AF-14, AZ-06, AZ-07, LF-06, FS-05, FS-06]
labs: ["42"]
code: [labs/lab-42-cloud-native-reference/src/reference.py, labs/lab-42-cloud-native-reference/k8s/authentication-config.yaml, labs/lab-42-cloud-native-reference/k8s/admission-policy.yaml]
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 59 — Kubernetes and Cloud-Native Identity Reference Architecture

## Chapter overview

A Kubernetes cluster is an identity system in its own right. Its API server authenticates people and pipelines; it issues tokens to every pod; its admission chain decides which workloads may exist; its service accounts become the anchor for workload identity in SPIFFE, in the mesh and in every cloud. Part V explained the pieces — SPIRE, Pod Identity, mTLS, rotation, the mesh. This chapter assembles them into Enterprise One's reference architecture for its EKS clusters: who can talk to the API server and how they authenticate, which identity every pod gets and from where, what admission enforces, how certificates and secrets arrive, how services authenticate and authorise one another, and how all of it is expressed as code that can be tested.

Lab 42 holds the reference as code — an `AuthenticationConfiguration`, a `ValidatingAdmissionPolicy`, the workload, SPIRE and mesh manifests, External Secrets and cert-manager resources, and the Terraform for Pod Identity and cross-cloud trust — and tests it: a teaching model of the API server's JWT authenticator evaluates the authentication configuration with a real CEL implementation, and invariant checks catch regressions. The same configuration also runs on a real cluster: Lab 42's `make kind-admission` and `make kind-authn` targets apply it to a local kind cluster.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the Kubernetes identity model: users, groups, service accounts, bound projected tokens and their issuers.
2. Configure kube-apiserver structured authentication for a workforce IdP and a CI issuer with claim validation, mapping and user validation.
3. Enforce workload identity rules at admission with ValidatingAdmissionPolicy.
4. Assemble workload identity from Kubernetes service accounts, SPIRE, EKS Pod Identity and cross-cloud federation.
5. Place mTLS, mesh authorization, certificate management and external secrets in one architecture with clear ownership.
6. Express and test the reference architecture as code, and operate it.

## 59.1 Why

### 59.1.1 The problem: many identities, one cluster

Enterprise One's production clusters run about 2,000 pods for 200 services (Appendix A, §1.3). Each pod needs an identity for the mesh, for AWS, sometimes for Azure or Google Cloud, sometimes for Vault-style secret stores, and each must get it without a stored secret (AP-04). Engineers and pipelines need access to the API server with strong authentication and least privilege. And the cluster's own control plane must refuse workloads that would subvert all this: pods running as the default service account, pods with automounted API tokens they do not need, images that can change under a tag.

### 59.1.2 What came before, and its limits

**Static kubeconfigs and client certificates.** Long-lived certificates or tokens issued to engineers. *Limit:* no revocation in practice, no MFA, shared between people.

**Long-lived service-account Secrets.** Before Kubernetes 1.24, every service account got a permanent token Secret automatically. *Limit:* never expired, not audience-bound, readable by anyone who could read Secrets.

**Node-level cloud credentials.** Pods inherited the node's instance role. *Limit:* every pod on a node had every permission any of them needed.

**The `--oidc-*` flags.** One OIDC issuer, fixed claim mapping, restart to change. *Limit:* no second issuer for CI, no claim validation logic, no protection against IdP group names colliding with system groups beyond a prefix.

Bound projected tokens (stable since 1.22, with Secret-based tokens no longer auto-generated since 1.24), pod-level cloud identity (IRSA, then EKS Pod Identity), SPIFFE, and structured authentication configuration (stable since Kubernetes 1.34) answer these limits. The architecture uses all of them.

### 59.1.3 Problems being solved

1. Strong, auditable, multi-issuer authentication to the API server for humans (AAL3) and pipelines.
2. One identity per workload, derived from its service account, consumed by SPIFFE, the mesh and every cloud.
3. Admission that refuses workloads violating identity rules.
4. Credentials, certificates and secrets delivered short-lived and rotated without application changes.
5. Everything expressed as code, tested before it reaches a cluster.

## 59.2 Foundations

### 59.2.1 Where this sits

<!-- html-figure: ch59-where -->
<!-- static-only -->
![Figure 59.0 — Where the Kubernetes identity reference architecture sits in the machine identity architecture (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: payments-api; ledger; SPIRE agent; SPIRE server (C-22); EKS Pod Identity (C-23); cert-manager (C-28); AWS IAM / STS (C-10); AWS APIs; Other clouds; Private PKI (C-25); HSM / KMS (C-26); Secrets management (C-27); CI/CD pipeline (C-33).
<!-- /static-only -->

*Figure 59.0 — Where the Kubernetes identity reference architecture sits in the machine identity architecture (CD-6).*

In canonical diagram CD-6 the runtime trust domain TB-4 contains Enterprise One's EKS clusters (C-20): workloads such as `payments-api` and `ledger`, the per-node SPIRE agents and the SPIRE server C-22 that issues X.509-SVIDs under the private PKI C-25 (AF-09; Chapter 32), EKS Pod Identity C-23 that federates pods into AWS IAM C-10 (AF-10; Chapter 33), and cert-manager C-28 for non-SPIFFE certificates (Chapter 35). Workloads call one another over the mesh C-21 with SVIDs (AF-12, AZ-06; Chapter 36), reach other clouds by federation (OCLOUD; Chapter 58), and read the secrets that cannot yet be eliminated from C-27 through External Secrets. Outside CD-6: engineers authenticate to the API server with tokens from the workforce IdP C-01, privileged cluster roles are granted just-in-time through C-13 (AF-07; Chapter 43), the CI platform C-33 deploys with its own OIDC tokens (AF-14), and the API server's audit log flows to C-38 (Chapter 55). What crosses each edge: OIDC ID tokens into the API server, projected service-account tokens out of it, SVIDs from SPIRE, STS credentials from AWS.

### 59.2.2 Before you read

- **Chapter 3** — Kubernetes service accounts and bound tokens.
- **Chapters 32, 33, 35, 36** — SPIRE, cloud workload identity, certificate and secret automation, the mesh.
- **Chapter 58** — cloud identity and cross-cloud federation.

### 59.2.3 Key terms

| Term | Meaning |
|---|---|
| Normal user | A human or external identity authenticated by the API server; Kubernetes has no user objects. |
| Service account | A namespaced Kubernetes identity for pods; the anchor for workload identity. |
| Bound projected token | A service-account JWT obtained through the TokenRequest API, with audience, expiry and binding to a pod. |
| Service-account issuer | The `iss` of the cluster's service-account tokens, published with discovery and JWKS for external verifiers (IRSA, Entra FICs, Google WIF). |
| `AuthenticationConfiguration` | Structured authentication configuration for JWT authenticators (`apiserver.config.k8s.io/v1`). |
| ValidatingAdmissionPolicy | In-process admission rules written in CEL (`admissionregistration.k8s.io/v1`). |
| `ClusterSPIFFEID` | SPIRE controller manager resource that registers workloads matching selectors with a SPIFFE ID template. |
| Pod certificates | Kubernetes-native X.509 issuance to pods through `PodCertificateRequest` and a projected volume (GA in 1.37). |

*Table 59.1 — Kubernetes identity terms.*

## 59.3 Mental models

### 59.3.1 The service account is the workload's name everywhere

Every downstream identity of a pod derives from its namespace and service account: the SPIFFE ID (`/ns/payments/sa/payments-api`), the Pod Identity association, the Entra FIC subject (`system:serviceaccount:payments:payments-api`), the mesh principal. Two workloads sharing a service account share every identity.

**Rule:** one service account per workload, never `default`, and every external trust names it exactly.
### 59.3.2 The API server is a relying party with its own policy

Structured authentication makes kube-apiserver a configurable relying party: it validates issuer and audience, checks claims with CEL, maps claims to username and groups with prefixes, and validates the resulting user. It is the cluster's front door and deserves the rigour of any RP (Chapter 16).

**Rule:** treat the API server's authentication configuration as RP configuration — exact issuers, exact audiences, prefixed mappings, explicit claim rules.
### 59.3.3 Admission is identity policy at birth

Once a pod is running with an identity, it is too late to ask whether it should have one. Admission checks the pod spec before it exists: named service account, no automounted token, pinned image, allowed namespaces.

**Rule:** enforce workload identity rules at admission, fail closed.
### 59.3.4 Tokens should be minted for one audience

A projected token minted for Vault cannot be replayed to AWS or Entra, because each verifier checks its own audience. Automounted API tokens, minted for the API server, are useful only to pods that call the API server — which most do not.

**Rule:** request each token for exactly the audience that will verify it; mount none by default.
### 59.3.5 The reference is code, and code is tested

A reference architecture on slides drifts from the clusters within a quarter. Expressed as manifests and Terraform with invariant tests, it stays checkable, and every deviation is a failing test.

**Rule:** the reference architecture is a repository with tests, not a diagram.
## 59.4 Mechanics

### 59.4.1 The Kubernetes identity model

Kubernetes authenticates requests with one or more authenticators (client certificates, bearer tokens including service-account tokens, JWT authenticators for external issuers, webhooks) and produces a user with a username, UID, groups and extra attributes. Authorization (RBAC at Enterprise One) then decides on that user. Service accounts are namespaced objects; their tokens are JWTs signed by the cluster's service-account key, obtained by the kubelet through the TokenRequest API and projected into pods with an audience, expiry and binding to the pod and node. Since Kubernetes 1.24 no permanent token Secrets are generated automatically. The cluster's service-account issuer publishes discovery and JWKS, which is how AWS (IRSA), Entra FICs and Google WIF verify those tokens (Chapters 33, 58).

### 59.4.2 Human and pipeline authentication: structured authentication configuration

Structured authentication configuration (`--authentication-config`, `apiserver.config.k8s.io/v1`) has been stable since Kubernetes 1.34 and was first available in 1.29. It allows several JWT authenticators — the documented maximum is 64 — each with an issuer `url` that must be unique and must not conflict with `--service-account-issuer`, `audiences` (with `audienceMatchPolicy: MatchAny` when several are listed), `claimValidationRules`, `claimMappings` (username, groups, uid, extra — by claim and prefix, or by CEL expression) and `userValidationRules`. Combining `--authentication-config` with any `--oidc-*` flag is a misconfiguration: the API server reports an error and exits. The file is reloaded automatically when it changes, and should be replaced atomically.

Listing 59.1 is Enterprise One's configuration for production clusters: the workforce IdP for engineers and a CI issuer for deployments.

*Listing 59.1 — Structured authentication for production clusters (`labs/lab-42-cloud-native-reference/k8s/authentication-config.yaml`; Kubernetes ≥ 1.34; illustrative values, not production-ready).*

```yaml
# Lab 42 — kube-apiserver structured authentication (apiserver.config.k8s.io/v1, stable since Kubernetes 1.34).
# Illustrative values for Enterprise One; not production-ready. Passed with --authentication-config (never
# together with --oidc-* flags). Evaluated by src/reference.py with a real CEL implementation (cel-python).
apiVersion: apiserver.config.k8s.io/v1
kind: AuthenticationConfiguration
jwt:
- issuer:
    url: https://login.enterprise-one.example/workforce
    audiences:
    - kubernetes-prod
    audienceMatchPolicy: MatchAny
  claimValidationRules:
  - expression: "has(claims.acr) && claims.acr == 'aal3'"
    message: cluster access requires an AAL3 (hardware-key) sign-in
  - expression: "claims.exp - claims.iat <= 3600"
    message: tokens for cluster access live at most one hour
  - expression: "!has(claims.email_verified) || claims.email_verified == true"
    message: an email claim marked unverified cannot become a username
  claimMappings:
    username:
      expression: "'oidc:' + claims.email"
    groups:
      # Claim values are typed 'any' in the API server's CEL environment; dyn() is needed before .map().
      expression: "dyn(claims.groups).map(g, 'oidc:' + g)"
    uid:
      claim: oid
  userValidationRules:
  - expression: "!user.username.startsWith('system:')"
    message: username must not use the reserved system prefix
  - expression: "user.groups.all(g, !g.startsWith('system:'))"
    message: groups must not use the reserved system prefix
- issuer:
    url: https://token.actions.ci.enterprise-one.example
    audiences:
    - kubernetes-prod-deploy
  claimValidationRules:
  - expression: "claims.sub == 'repo:enterprise-one/platform-deploy:environment:production'"
    message: only the production deployment environment may deploy
  claimMappings:
    username:
      expression: "'ci:' + claims.sub"
    groups:
      expression: "['ci:deployers']"
  userValidationRules:
  - expression: "user.username.startsWith('ci:')"
    message: pipeline identities stay in the ci prefix
```

The workforce authenticator requires an AAL3 sign-in (`acr == 'aal3'`, matching Enterprise One's hardware-key policy for administrators; the claim name and value depend on the IdP and are illustrative), caps token lifetime at one hour, refuses an email explicitly marked unverified, maps users and groups with an `oidc:` prefix so that an IdP group can never be read as a Kubernetes `system:` group, and refuses any user or group that still starts with `system:`. The CI authenticator admits exactly one repository's production environment. Lab 42's `Authenticator` evaluates these rules with cel-python against tokens signed by per-run keys: AAL2 and long-lived tokens are refused; a `system:masters` group from the IdP becomes the harmless `oidc:system:masters`; with the prefix removed, the user-validation rule refuses it (`test_system_group_injection_neutralised_by_prefix_and_refused_without_it`); a pull-request token from another repository is refused.

The email rule is not optional decoration. The Kubernetes documentation requires that when `username.expression` uses `claims.email`, `claims.email_verified` must appear in the username expression, an `extra` mapping or a claim validation rule; without it the API server rejects the configuration. The rule here has the semantics of the check Kubernetes applies automatically for `username.claim: email` — an absent claim passes, an explicit `false` is refused (written with `has()` because cel-python 0.5.0 does not parse CEL's optional-field syntax). The `dyn()` in the groups mapping is required for a different reason: the API server declares JWT claim values as CEL type `any`, and its type checker refuses to iterate over `any`. Kubernetes 1.37 rejected `claims.groups.map(...)` at startup on a kind cluster (observed on a kind cluster in November 2026); cel-python, which evaluates without that static check, accepted both forms — a lab model is not the server, which is why the listing was also loaded by a real API server. The workforce IdP may not issue `email_verified` at all, so at Enterprise One the `email` claim must be an attribute C-01 controls — sourced from HR through C-11 and not editable by users — and the immutable object identifier `oid` is mapped as the UID.

Authentication grants nothing by itself. RBAC binds `oidc:` groups governed by C-11 to roles: read-only for engineers by default; `cluster-admin` never bound to a human group — elevation goes through C-13, which creates a time-boxed RoleBinding (AF-07, AZ-08).

### 59.4.3 Service-account security

The reference rules: one service account per workload; `automountServiceAccountToken: false` on service accounts and pods; tokens requested as projected volumes with an explicit audience and an expiry of at most one hour (Lab 42 uses 600 seconds for Vault); RBAC for service accounts that call the API server limited to the verbs and resources needed; no `Secret`-type service-account tokens. These are enforced at admission (Section 59.4.9) and checked in Lab 42 (RA-02, RA-03, RA-06).

### 59.4.4 Workload identity: one name, four credentials

| Credential | Issued by | Audience / verifier | Lifetime | Chapter |
|---|---|---|---|---|
| X.509-SVID `spiffe://prod.enterprise-one.example/ns/<ns>/sa/<sa>` | SPIRE C-22 | Peer services, mesh C-21 | about an hour, rotated at half-life | 32 |
| AWS role session | EKS Pod Identity C-23 → STS | AWS APIs | up to the role's maximum (1 h at Enterprise One) | 33 |
| Projected service-account token | kube-apiserver | Vault-style stores, Entra FIC, Google WIF | ≤ 1 h | 33, 58 |
| Pod certificate (optional) | Kubernetes `PodCertificateRequest` and a signer | TLS peers | ≤ 24 h for core signers; ≤ 91 days for others | 59.4.7 |

*Table 59.2 — The credentials a pod may hold, all derived from its service account.*

### 59.4.5 EKS identity: IRSA and EKS Pod Identity

EKS offers two pod-to-AWS paths (Chapter 33). **IRSA** registers the cluster's service-account issuer as an IAM OIDC provider and trusts it in each role's trust policy, conditioned on the token's `sub` and `aud`; the pod exchanges its projected token with `AssumeRoleWithWebIdentity`. **EKS Pod Identity** trusts a single service principal (`pods.eks.amazonaws.com`) with `sts:AssumeRole` and `sts:TagSession`, and an association binds a role to a namespace and service account; sessions carry tags such as `kubernetes-namespace` and `kubernetes-service-account` that trust and permission policies can test. Enterprise One uses Pod Identity by default and IRSA where a feature requires it (ADR-003). Lab 42's `eks_identity.tf` narrows the trust to one namespace and service account; RA-23 fails any trust that does not.

### 59.4.6 SPIFFE/SPIRE, Istio and Envoy

SPIRE (Chapter 32) attests nodes and workloads and issues SVIDs. The SPIRE controller manager registers workloads from Kubernetes resources: Enterprise One's `ClusterSPIFFEID` selects namespaces labelled `enterprise-one.example/tier: prod` and templates the ID as `spiffe://{{ .TrustDomain }}/ns/{{ .PodMeta.Namespace }}/sa/{{ .PodSpec.ServiceAccountName }}` (fields `spiffeIDTemplate`, `namespaceSelector`, `ttl` of the controller manager's v1alpha1 API). Istio (Chapter 36; 1.32, current in November 2026) consumes SPIRE-issued identities in Envoy proxies; `PeerAuthentication` in STRICT mode requires mTLS for every workload; `AuthorizationPolicy` allows calls by SPIFFE principal, method and path (AZ-06). mTLS authenticates the peer; the authorization policy and, for business decisions, C-15 still decide (Chapter 31's correction).

### 59.4.7 Certificate management

cert-manager issues ingress and non-SPIFFE certificates from Enterprise One's issuing CA (C-25) with automatic renewal and `rotationPolicy: Always` so renewals get new keys (RA-11). Kubernetes 1.37 made pod certificates and cluster trust bundles generally available: a pod can request an X.509 certificate through a projected volume; the kubelet generates the key according to the requested key type, creates a `PodCertificateRequest` for the named signer, and writes the issued chain; the signer controller sets `status.beginRefreshAt` to tell the kubelet when to refresh. The Kubernetes project states that signers shipped in core will issue certificates with a maximum lifetime of 24 hours and that other signers may issue up to 91 days, and that no signer ships in core yet, so a third-party signer is required. Enterprise One evaluates pod certificates as an alternative to SPIRE for clusters without a mesh; SPIRE remains the reference because it spans on-premises workloads and federation (ADR-003).

### 59.4.8 External Secrets

For secrets that cannot yet be eliminated (database passwords for legacy engines, third-party API keys), External Secrets Operator syncs values from AWS Secrets Manager (C-27) into Kubernetes Secrets with a refresh interval, authenticating to AWS with its own Pod Identity role (Chapter 35). The target Secret is readable only by the workload's service account; the source secret is rotated by the secrets manager. The `external-secrets.io/v1` API is used.

### 59.4.9 Policy enforcement: admission as identity policy

ValidatingAdmissionPolicy (generally available since Kubernetes 1.30) runs CEL validations inside the API server, without a webhook. Enterprise One's `workload-identity-baseline` policy, bound to `tier: prod` namespaces with `failurePolicy: Fail`, requires a named service account, no automounted token and digest-pinned images; Lab 42 compiles each expression with cel-python and checks the reference pod passes and a `busybox:latest` pod fails.

*Listing 59.2 — The workload identity admission policy (`labs/lab-42-cloud-native-reference/k8s/admission-policy.yaml`; Kubernetes ≥ 1.30; illustrative, not production-ready).*

```yaml
# Lab 42 — identity rules enforced at admission (admissionregistration.k8s.io/v1, GA since Kubernetes 1.30).
# Illustrative; not production-ready.
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: workload-identity-baseline
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
    - apiGroups: [""]
      apiVersions: ["v1"]
      operations: ["CREATE", "UPDATE"]
      resources: ["pods", "pods/ephemeralcontainers"]   # debug containers are added through the subresource
  validations:
  - expression: "has(object.spec.serviceAccountName) && object.spec.serviceAccountName != 'default'"
    message: every pod runs as a named service account (SPIFFE ID and IAM role derive from it)
  - expression: "has(object.spec.automountServiceAccountToken) && object.spec.automountServiceAccountToken == false"
    message: no automounted API token; request audience-bound projected tokens explicitly
  - expression: "object.spec.containers.all(c, c.image.contains('@sha256:'))"
    message: images are pinned by digest (attestation selectors rely on it)
  - expression: "!has(object.spec.initContainers) || object.spec.initContainers.all(c, c.image.contains('@sha256:'))"
    message: init container images are pinned by digest
  - expression: "!has(object.spec.ephemeralContainers) || object.spec.ephemeralContainers.all(c, c.image.contains('@sha256:'))"
    message: ephemeral (debug) container images are pinned by digest
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: workload-identity-baseline-prod
spec:
  policyName: workload-identity-baseline
  validationActions: ["Deny", "Audit"]
  matchResources:
    namespaceSelector:
      matchLabels:
        enterprise-one.example/tier: prod
```

Policies that need external data or mutation (image signature verification against a registry, injecting projected volumes) use a policy engine webhook (Chapter 26's OPA, or Kyverno-style engines) with the same fail-closed rule.

### 59.4.10 Terraform implementation

The cluster, its OIDC provider, Pod Identity associations and cross-cloud trusts are Terraform (Lab 42, Lab 22), applied by the platform pipeline with plan review. Lab 42 parses the modules with python-hcl2 and enforces RA-20…RA-24 (attribute conditions, exact FIC subjects, one-hour sessions, narrowed Pod Identity trust, pinned providers). The modules are illustrative: they omit the state backend, tagging and guardrails a production module needs.

## 59.5 End-to-end flows

### 59.5.1 A deployment and a request

Figure 59.1 is interactive in the HTML edition.

<!-- html-figure: ch59-pod -->
<!-- static-only -->
*Figure 59.1 — A deployment and a request through the Kubernetes identity reference architecture. Interactive in the HTML edition.*

| Step | Normal | Admission refuses | Group injection |
|---|---|---|---|
| 1 | CI OIDC token authenticated (issuer, audience, CEL rule, mapping) | Pod with default SA and `:latest` | Workforce token with `system:masters` group |
| 2 | RBAC: `ci:deployers` may deploy | Denied by VAP | Mapped to `oidc:system:masters` |
| 3 | VAP admits | — | User rule refuses unprefixed `system:` |
| 4 | SPIRE issues SVID | — | — |
| 5 | mTLS call allowed by AuthorizationPolicy | — | — |
| 6 | Pod Identity credentials for AWS | — | — |
<!-- /static-only -->

Figure 59.2 shows the sequence of a CI deployment and the pod's first credentials.

```mermaid
sequenceDiagram
    participant CI as CI pipeline (C-33)
    participant API as kube-apiserver (C-20)
    participant KL as kubelet
    participant P as payments-api pod
    participant SA as SPIRE agent
    participant SPS as SPIRE server (C-22)
    participant PIA as EKS Pod Identity (C-23)
    CI->>API: POST Deployment, Bearer CI OIDC token
    Note over API: JWT authenticator: issuer, aud kubernetes-prod-deploy, CEL claim rule, username ci:..., user rule
    Note over API: RBAC ci:deployers, then ValidatingAdmissionPolicy
    API-->>CI: 201 Created
    KL->>API: TokenRequest for SA payments-api, aud vault, 600 s
    API-->>KL: projected token (bound to pod)
    SA->>KL: workload attestation (pod UID, SA, namespace)
    SA->>SPS: fetch SVID for registration entry
    SPS-->>SA: X.509-SVID spiffe://prod.enterprise-one.example/ns/payments/sa/payments-api
    P->>PIA: AWS SDK credential request via the node's Pod Identity agent
    PIA-->>P: role session with kubernetes-namespace and kubernetes-service-account tags
    alt pod uses default SA or tag image
        API-->>CI: 403 denied by workload-identity-baseline
    end
```
<!-- html-figure: ch59-mmd-1 -->

*Figure 59.2 — A CI deployment and the pod's first credentials: authentication, RBAC, admission, projected token, SVID and Pod Identity, with the admission refusal.*

### 59.5.2 payments-api from commit to call: a complete walkthrough

This walkthrough extends flagship scenario FS-06 (owned by Chapter 33, Section 33.5.3) from "a workload obtains identity and calls an external service" to the full lifecycle in the reference architecture, and passes through FS-05 (service-to-service, owner Chapter 30) at step 8.

1. **Merge and build (C-33).** A change to `payments-api` merges to main; the pipeline builds the image, signs it and pushes it by digest.
2. **Authenticate to the cluster (C-33 → C-20).** The deploy job, running in the protected `production` environment, obtains an OIDC token from the CI platform with audience `kubernetes-prod-deploy` and presents it to the API server. The CI authenticator matches the issuer, checks the audience, evaluates `claims.sub == 'repo:enterprise-one/platform-deploy:environment:production'`, maps the user to `ci:repo:…` and group `ci:deployers`, and the user rule confirms the `ci:` prefix.
3. **Authorize (RBAC).** `ci:deployers` has a RoleBinding allowing `apps/deployments` updates in namespace `payments` only.
4. **Admit (ValidatingAdmissionPolicy).** The pod template names service account `payments-api`, sets `automountServiceAccountToken: false` and pins the image by digest: all three validations pass. The API server's audit log records the request with the CI user (to C-38).
5. **Schedule and project (kubelet → API server).** The kubelet requests a projected token for `payments-api` with audience `https://vault.enterprise-one.example` and expiry 600 seconds, bound to the pod.
6. **SPIFFE identity (SPIRE agent → C-22).** The SPIRE agent attests the workload (namespace, service account, pod) and obtains the X.509-SVID `spiffe://prod.enterprise-one.example/ns/payments/sa/payments-api` registered by the `ClusterSPIFFEID`; the Envoy sidecar receives it through SDS (Chapter 36).
7. **AWS identity (C-23 → C-10).** The application's AWS SDK obtains Pod Identity credentials for role `prod-payments-api`; the trust admitted the session only because the `kubernetes-namespace` and `kubernetes-service-account` tags matched.
8. **Service call — FS-05 (C-21).** `payments-api` calls `ledger` `POST /v1/postings` over mTLS; `ledger`'s sidecar verifies the SVID chain to the trust domain and the `AuthorizationPolicy` allows principal `prod.enterprise-one.example/ns/payments/sa/payments-api` for that method and path (AZ-06); `ledger` itself validates the transaction token for business context (Chapter 30).
9. **Secret and certificate (C-27, C-28).** The database password arrives through External Secrets; the edge certificate for `payments.enterprise-one.example` is renewed by cert-manager with a new key.
10. **Human access (C-01 → C-13 → C-20).** An SRE investigating latency runs `kubectl` with a token from C-01 (AAL3, `oidc:` mapping) and has read-only access; for a restart she requests a time-boxed `payments-operator` RoleBinding through C-13, approved, logged and removed after 30 minutes.
11. **Final state.** One workload with four short-lived credentials derived from one service account; every request attributable to a human or pipeline identity; nothing long-lived in the cluster except the trust configuration itself.

**Failure branch — a pod that should not get an identity.** A developer applies a debug pod in `payments` with the default service account and `busybox:latest`. The ValidatingAdmissionPolicy refuses it (named service account required; image not pinned). Had the policy been `failurePolicy: Ignore` and the API server unable to evaluate it, the pod would have received a SPIFFE ID for `sa/default` — matching nothing in the mesh policy, but able to read any Secret the default account could — which is why RA-10 fails any fail-open identity policy.

**Attack branch — group injection.** An attacker who controls a group name in the workforce IdP (a compromised group administrator) creates a group called `system:masters` and adds a stolen account to it. The token's `groups` claim contains `system:masters`; the mapping turns it into `oidc:system:masters`, which RBAC binds to nothing. If someone later "simplifies" the mapping to `claims.groups`, the user validation rule refuses the request (Lab 42). Two independent controls, each tested.

## 59.6 Failure modes

### 59.6.1 Operational failure modes

| Failure | Cause | Consequence | Mitigation |
|---|---|---|---|
| IdP outage | C-01 down | No human `kubectl` | Break-glass client certificate in a sealed procedure (Chapter 60); CI unaffected |
| Authentication config error | Bad CEL or issuer URL | API server refuses to start or authenticator fails | Lab 42-style tests in CI; staged rollout per cluster; atomic file replacement |
| Admission policy too strict | Validation blocks system workloads | Deployments fail | Bind to labelled namespaces; audit mode first (`validationActions: [Audit]`) |
| SPIRE server unavailable | Control-plane failure | New pods get no SVID; existing SVIDs expire after TTL | HA SPIRE (Chapter 32); SVID TTL longer than recovery objective |
| Service-account issuer key rotation | Cluster key rotates | External verifiers reject tokens until JWKS refresh | Verifiers refetch JWKS; overlap |
| Pod Identity agent failure | Node agent down | No AWS credentials on that node | DaemonSet health; pods fail fast |

*Table 59.3 — Kubernetes identity failure modes.*

### 59.6.2 Common mistakes

- **Pods on the default service account.** Every external trust that names it trusts every such pod.
- **Automounted tokens everywhere.** Most pods never call the API server.
- **`cluster-admin` bound to an IdP group.** Every member is a cluster owner on every sign-in.
- **Unprefixed group mapping.** IdP group names collide with Kubernetes system groups.
- **Mutable image tags.** Attestation selectors and admission checks become meaningless.

## 59.7 Trade-offs

### 59.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Human authentication | Cloud provider IAM authenticator; structured JWT authentication with the IdP | Structured authentication for direct IdP policy (AAL3, groups); cloud IAM mapping where the provider requires it | Configuration per cluster |
| Pod-to-AWS | EKS Pod Identity; IRSA | Pod Identity by default; IRSA for features that need it | Two patterns to support |
| Service identity | SPIRE; mesh CA; pod certificates | SPIRE (spans on-prem and federation, ADR-003); pod certificates for mesh-less clusters | SPIRE operations |
| Admission | VAP; webhook engine | VAP for spec checks; webhook for external data | Two systems |
| Secrets | External Secrets; CSI driver; application fetch | External Secrets for legacy secrets; federation instead where possible | Secrets in etcd (encrypted, Chapter 35) |

*Table 59.4 — Reference architecture decisions.*

### 59.7.2 Comparison with alternatives

Cloud-provider-only identity (Pod Identity plus mesh CA) is simpler and confined to one cloud; it cannot give on-premises workloads and partners the same identity namespace. A webhook-only admission design concentrates logic in one engine but adds a network dependency to every pod creation. Pod certificates now offer a Kubernetes-native alternative to SPIRE for certificates within a cluster; they lack SPIRE's node attestation plugins, federation and non-Kubernetes coverage.

### 59.7.3 When not to use it

- **SPIRE for a single small cluster without a mesh or external consumers.** Kubernetes service-account tokens plus pod certificates (or cert-manager) are enough; SPIRE's operational cost buys nothing.
- **Structured JWT authentication where the platform team cannot test CEL.** A misconfiguration can lock out every human; with no CI tests, prefer the provider's authenticator with conservative mappings.
- **A service mesh only to get mTLS.** If no service needs mesh authorization, libraries with SVIDs give mTLS without sidecars (Chapter 36's correction).
- **Admission policies written in audit mode and never switched to deny.** Audit-only policies document problems; they do not prevent them. Switch to deny with a date, or delete them.
- **External Secrets for credentials that can be federated.** Syncing a cloud key into a Secret preserves the key; replace it with Pod Identity or workload federation.

## 59.8 Production reality

### 59.8.1 Architecture at Enterprise One

Four EKS clusters (prod A, prod B, non-prod, platform; Appendix A, §10.2), each with the same authentication configuration (per-cluster audiences), VAP bindings, SPIRE agents under a nested SPIRE server per cluster (ADR-003), Istio 1.32, External Secrets and cert-manager. Configuration is a Git repository with Lab 42-style tests; changes roll out non-prod first, then prod B, then prod A.

### 59.8.2 Operations

Kubernetes versions are upgraded within the support window (three minor versions supported; 1.37 current in November 2026). Authentication and admission changes have their own change class with two approvals. API server audit logs at `Metadata` level for all requests and `RequestResponse` for RBAC and identity objects flow to C-38. Detections: `cluster-admin` bindings, new JWT authenticators, admission policy changes, service-account token requests for unusual audiences, exec into production pods (Chapter 53).

### 59.8.3 Upgrades and deprecations

Structured authentication replaced the `--oidc-*` flags on all clusters when they reached 1.34; the migration was a configuration translation tested by Lab 42's authenticator model before rollout. Pod certificates are under evaluation since 1.37 (Section 59.4.7).

## 59.9 Security

| Category | Content |
|---|---|
| Assets | API server and etcd; service-account signing key; authentication configuration; RBAC; admission policies; SPIRE server keys; workload credentials |
| Threat actors | Attackers with a foothold in a pod; compromised CI; malicious insiders with cluster roles; compromised IdP group administrators |
| Entry points | API server endpoint; pod escape to node; CI tokens; IdP groups; admission webhooks |
| Trust boundaries | TB-4 (runtime trust domain); TB-5 (to AWS); TB-8 (privileged cluster access) |
| Attack scenarios | Group injection via IdP (Elevation of privilege); stolen projected token replayed to another audience (Spoofing — refused by audience); pod on default SA inherits broad permissions (Elevation); admission bypass by fail-open (Tampering); node compromise yields all pods' tokens on that node (Information disclosure) |
| Preventive controls | Prefixed mappings and user rules; audience-bound tokens; VAP fail closed; no `cluster-admin` for humans; node isolation; short token lifetimes |
| Detective controls | Audit log rules (Section 59.8.2); SPIRE registration changes; unexpected token audiences |
| Recovery | Rotate the service-account signing key (verifiers refetch); revoke RoleBindings; re-register workloads; Chapter 56 |

*Table 59.5 — Kubernetes identity threat model.*

## 59.10 Practice

### 59.10.1 Practical implementation: Lab 42

Lab 42 (`labs/lab-42-cloud-native-reference/`) holds the reference as code and runs 13 tests (one skipped without terraform): structured authentication evaluated with real CEL (AAL3 rule, lifetime rule, unverified email, audience, expiry, group injection, CI environment restriction, issuer uniqueness), invariant checks over manifests and Terraform with regression tests, and admission CEL compiled and evaluated against the reference pod. Deviation (recorded): no cluster (Kind and container registries unavailable); the authenticator is a teaching model using cel-python rather than the API server's cel-go.

### 59.10.2 Exercises

1. Add an `extra` mapping to the workforce authenticator that carries the user's `acr` into `extra["enterprise-one.example/acr"]`, and write an RBAC-independent check that a webhook authorizer could apply to it.
2. Add a VAP validation that forbids `hostNetwork: true` in `tier: prod` namespaces, and a Lab 42 test for it.
3. Write the `ClusterSPIFFEID` for agents (Chapter 52) in namespace `agents`, with a template that includes the agent registry identifier from a pod label. What must admission guarantee about that label?
4. Migrate a cluster from `--oidc-*` flags to the configuration in Listing 59.1: list the flags you remove and the equivalent fields.

### 59.10.3 Investigation: IngressNightmare (CVE-2025-1974) and a service account that could read every Secret

Read the Kubernetes project's post "Ingress-nginx CVE-2025-1974: What You Need to Know" (kubernetes.io blog, 24 March 2025). The post states that CVE-2025-1974, rated 9.8 CVSS, "allows anything on the Pod network to exploit configuration injection vulnerabilities via the Validating Admission Controller feature of ingress-nginx"; that "by default, ingress-nginx has access to all Secrets cluster-wide", so exploitation can often lead to complete cluster takeover; that, combined with the other vulnerabilities fixed the same day, anything on the Pod network "has a good chance of taking over your Kubernetes cluster, with no credentials or administrative access required"; that ingress-nginx v1.12.1 and v1.11.5 fix all five vulnerabilities; and that, where an upgrade is not immediately possible, turning off the controller's Validating Admission Controller feature significantly reduces the risk.

No token leaked and no authentication was bypassed in the usual sense: the attacker's code ran inside a legitimate workload, and the workload's own service-account identity carried the damage. Questions, answering only from the post and its linked advisories: (a) Which identity did the attacker effectively obtain, and which of this chapter's service-account rules (Section 59.4.3: one account per workload, RBAC limited to the verbs and resources needed) bounds what that identity can read? (b) The vulnerable component is an admission webhook. Compare it with Section 59.4.9's in-process ValidatingAdmissionPolicy: which attack surface does a VAP not have, and which network control would have kept "anything on the Pod network" away from a webhook that must remain? (c) Which API server audit-log records (Section 59.8.2) would show a controller's service account reading Secrets it never read before, and which Chapter 53-style detection would you write over them? (d) After patching, which credentials must be treated as exposed (Chapter 56: list the descendants of the compromised identity), and in what order would you rotate them?

### 59.10.4 Architecture challenge

Enterprise One adds a fifth cluster on premises, without EKS, to run Halden's settlement engine near its database. Design its identity: API server authentication (same IdP?), workload identity (SPIRE nested under the same trust domain or a separate one federated?), access to AWS (IAM Roles Anywhere with SPIFFE-compatible certificates?), mesh policy across the boundary, and admission. Record the trust-domain decision against ADR-003.

### 59.10.5 Review questions

1. What fields of an `AuthenticationConfiguration` JWT authenticator prevent group injection, and how?
2. Why can `--authentication-config` and `--oidc-*` flags not be combined?
3. Which identities does a pod derive from its service account, and what does each verifier check?
4. What does EKS Pod Identity's trust policy need to be narrow, and how does Lab 42 test it?
5. What did Kubernetes 1.37 make generally available for X.509 identity, and what is still required to use it?
6. Why should identity admission policies fail closed?

## Key takeaways

- The service account is the workload's name in SPIFFE, the mesh and every cloud; one per workload, never `default`.
- The API server is a relying party: exact issuers and audiences, CEL claim rules, prefixed mappings, user validation.
- Enforce identity rules at admission and fail closed.
- Mint every token for one audience and mount none by default.
- Keep the reference architecture as tested code; Lab 42 is its executable form.

## Further reading

- Kubernetes documentation, "Authenticating" — structured authentication configuration.
- Kubernetes blog, "Kubernetes v1.37: Pod Certificates and Cluster Trust Bundles" (28 August 2026).
- Kubernetes blog, "Validating Admission Policy Is Generally Available" (24 April 2024).
- SPIRE controller manager API (`ClusterSPIFFEID`) and Istio's SPIRE integration guide.

## Official references

- Kubernetes, Authenticating (structured authentication configuration, stable since v1.34) — https://kubernetes.io/docs/reference/access-authn-authz/authentication/ (accessed 2026-11-24).
- Kubernetes, ValidatingAdmissionPolicy — https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/ (accessed 2026-11-24).
- Kubernetes blog, Pod Certificates and Cluster Trust Bundles (v1.37) — https://kubernetes.io/blog/2026/08/28/kubernetes-v1-37-pod-certificates-and-cluster-trust-bundles/ (accessed 2026-11-24).
- Kubernetes blog, "Ingress-nginx CVE-2025-1974: What You Need to Know" (24 March 2025) — https://kubernetes.io/blog/2025/03/24/ingress-nginx-cve-2025-1974/ (accessed 2026-11-24).
- SPIRE controller manager API v1alpha1 — https://pkg.go.dev/github.com/spiffe/spire-controller-manager/api/v1alpha1 (accessed 2026-11-24).
- AWS EKS Pod Identity documentation — as in Chapter 33.
