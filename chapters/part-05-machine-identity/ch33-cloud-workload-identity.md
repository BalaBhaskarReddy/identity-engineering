---
chapter: "33"
title: "Cloud Workload Identity"
part: "V"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "AWS organisation design, SCPs and permission boundaries: Chapter 58"
  - "EKS platform operations: Chapter 59"
  - "Multi-cloud federation patterns in depth: Chapter 58"
enterprise_one_elements: [C-09, C-10, C-20, C-22, C-23, C-24, C-25, C-26, C-27, C-29, C-33, C-38, AP-04, TB-4, TB-5, TB-6, AF-10, AF-11, AF-14, AZ-07, LF-06, R-06, ADR-003]
labs: ["22"]
code: [labs/lab-22-eks-workload-identity/src/trust_policy.py, labs/lab-22-eks-workload-identity/terraform/good/pod_identity.tf]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 applies the independent review of 2026-11-23 (ch33-independent-review.md: on-premises certificate source corrected to the Roles Anywhere CA; all previously unverified items confirmed — IRSA September 2019, Pod Identity November 2023, AssumeRoleForPodIdentity, MetadataNoToken, AWSRevokeOlderSessions) and retrofits the editorial rules of 2026-11-23: Section 33.2.1 Where this sits with Figure 33.0 (CD-6); Section 33.5.3, the flagship walkthrough FS-06 with a same-node failure branch; Section 33.7.3 When not to use it; Foundations subsections renumbered; 0.1.0 archived in archive/ch33-v0.1.0-prereview/"
---

# Chapter 33 — Cloud Workload Identity

## Chapter overview

Workloads call cloud APIs constantly — reading objects, publishing messages, fetching secrets, decrypting with KMS. Every one of those calls needs a cloud credential, and for a decade the default was an access key pasted into configuration. Cloud providers now offer something better: short-lived credentials obtained by proving where a workload runs — an instance, a Kubernetes service account, a CI job — and exchanging that proof with the provider's token service. This chapter covers the AWS mechanisms Enterprise One uses (IAM roles, STS, AssumeRole and AssumeRoleWithWebIdentity, IAM Roles for Service Accounts, EKS Pod Identity, IAM Roles Anywhere), Kubernetes service account tokens as the identity they build on, the equivalent Azure and Google Cloud mechanisms, and cross-account and cross-cloud identity.

Lab 22 writes Terraform for EKS Pod Identity, IRSA and GitHub Actions federation and tests the trust policies against simulated token claims — including the misconfigurations that turn federation into an open door.

## Learning objectives

After studying this chapter you will be able to:

1. Explain IAM roles, STS and the AssumeRole family, and what a role session is.
2. Describe Kubernetes bound service account tokens and why they replaced secret-based tokens.
3. Compare IRSA and EKS Pod Identity and choose between them.
4. Write and test trust policies for OIDC federation (Kubernetes, CI/CD) with correct `sub` and `aud` conditions.
5. Explain Azure workload identity federation and Google Cloud Workload Identity Federation in the same model.
6. Design cross-account and cross-cloud identity with credential isolation and short lifetimes.

## 33.1 Why

### 33.1.1 Historical background

AWS IAM users with access keys were the first cloud workload credential: long-lived, copyable, and routinely leaked through code repositories and images. Instance profiles let EC2 instances obtain role credentials from the instance metadata service (IMDS) without stored keys — but any process on the instance, or any attacker who could make the instance fetch a URL, could read them. The Capital One breach of 2019 used a server-side request forgery through a misconfigured web application firewall to reach the metadata service and read credentials of a role with excessive S3 permissions (Section 33.10.3); AWS introduced IMDSv2, with session tokens obtained by PUT requests, in November 2019.

Containers made instance-level roles too coarse: every pod on a node shared the node's role. AWS added IAM Roles for Service Accounts (IRSA, September 2019), federating each EKS cluster's service account token issuer as an OIDC provider so that pods could call `AssumeRoleWithWebIdentity` with their projected tokens; then EKS Pod Identity (November 2023), in which the EKS Auth service assumes the role for the pod and adds session tags describing it. IAM Roles Anywhere extended role sessions to on-premises workloads with X.509 certificates from a private CA. Azure replaced its pod-managed identity with workload identity federation on Microsoft Entra ID, and Google Cloud built Workload Identity Federation on RFC 8693 token exchange. CI/CD platforms became OIDC issuers, so that a GitHub Actions job can assume a role with no stored secret.

### 33.1.2 Problems being solved

- **No stored cloud keys** in code, images, CI systems or configuration (AP-04, R-06).
- **Per-workload credentials**, not per node or per account.
- **Short-lived sessions** that expire without revocation.
- **Attribution:** every API call traceable to a workload through role session names and tags.
- **Cross-account and cross-cloud access** without sharing keys between environments.

## 33.2 Foundations

### 33.2.1 Where this sits

<!-- html-figure: ch33-where -->
<!-- static-only -->
![Figure 33.0 — Where cloud workload identity sits in the machine identity architecture (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: ledger; EKS Pod Identity (C-23); AWS IAM / STS (C-10); AWS APIs; CI/CD pipeline (C-33); IAM Roles Anywhere (C-24); On-prem workload; Secrets management (C-27).
<!-- /static-only -->

*Figure 33.0 — Where cloud workload identity sits in the machine identity architecture (CD-6).*


Figure 33.0 highlights the paths by which Enterprise One's workloads reach AWS without stored keys, all ending at AWS IAM and STS C-10 across the account boundary TB-5. Pods in the EKS clusters C-20 such as `ledger` obtain role sessions through EKS Pod Identity C-23 (AF-10), on the strength of a projected service account token that the cluster's control plane issues (TB-4); pipelines on the CI/CD platform C-33 present a per-job OIDC token to `AssumeRoleWithWebIdentity` (AF-14; the lifecycle of that identity is Section 29.5.3); on-premises servers exchange a certificate from the dedicated issuing CA of the private PKI for a session through IAM Roles Anywhere C-24 (AF-11, TB-6; Chapter 31). Every resulting API call to S3, KMS and the other AWS services is decided by IAM (AZ-07) on the session's role, tags, boundaries and SCPs (Chapter 58), and recorded in CloudTrail for the logging pipeline C-38 and the SIEM C-29. Secrets management C-27 is shown because the secrets that remain (Chapter 35) are themselves fetched with these sessions. Workforce access to AWS is a different path — people federate through IAM Identity Center C-09 from the workforce IdP (Chapter 17) — and service-to-service identity inside the cluster is SPIRE's (Chapter 32), whose JWT-SVIDs can also be federated to Azure or Google Cloud as external tokens (Section 33.4.8). This chapter owns flagship scenario FS-06 — a Kubernetes workload obtains identity and calls an external service — walked through in Section 33.5.3; Chapter 59 extends it.

### 33.2.2 Before you read

- **Chapter 29** — NHI lifecycle and the credential ladder.
- **Chapter 16** — OIDC tokens and discovery, which cloud federation reuses.
- **Chapter 15** — token exchange (RFC 8693), the model behind Google's STS.
- **Chapter 32** — SPIFFE identities, which can also federate to clouds as JWT-SVIDs.

### 33.2.3 Key terms

| Term | Meaning |
|---|---|
| IAM role | An AWS identity with permission policies and a trust policy saying who may assume it; it has no long-term credentials. |
| Trust policy | The role's resource policy naming principals allowed to call `sts:AssumeRole*`, with conditions. |
| Role session | Temporary credentials (access key ID, secret, session token) returned by STS, with a name, tags and an expiry. |
| AssumeRoleWithWebIdentity | STS operation exchanging an OIDC token from a federated provider for a role session. |
| IAM OIDC provider | An IAM resource registering an external OIDC issuer (an EKS cluster, GitHub Actions) as a federated principal. |
| Projected service account token | A Kubernetes token issued by the TokenRequest API for a pod, with an audience and expiry, mounted as a file and rotated by the kubelet. |
| IRSA | IAM Roles for Service Accounts: projected token → `AssumeRoleWithWebIdentity` for the role annotated on the service account. |
| EKS Pod Identity | EKS Auth service assumes a role mapped to a (cluster, namespace, service account) association and returns credentials with session tags. |
| Session tags | Key-value tags attached to a role session, usable in policy conditions as `aws:PrincipalTag/<key>`. |

*Table 33.1 — Cloud workload identity terms.*

## 33.3 Mental models

### 33.3.1 A trust policy is an authorization policy on tokens

When a role trusts a federated OIDC provider, STS validates the token's signature, issuer and expiry; everything else — *which* tokens from that issuer may assume the role — is decided by the trust policy's conditions on claims such as `sub` and `aud`. An issuer signs tokens for every service account in a cluster and every repository on GitHub; a trust policy without precise conditions trusts all of them.

**Rule:** every web-identity trust policy conditions `aud` exactly and `sub` exactly (StringEquals, no wildcards) on the one workload the role is for.

### 33.3.2 The platform vouches; the policy decides

IRSA and EKS Pod Identity differ in who presents the workload's identity to AWS. In IRSA the pod presents its own token, and the trust policy matches the token's `sub`. In Pod Identity the EKS Auth service — an AWS service principal — vouches for the pod and attaches session tags; the association (cluster, namespace, service account → role) and optional trust conditions on those tags decide. In both, the cluster's control plane is the root of the workload's identity.

**Rule:** know which component vouches for the workload in each mechanism, and protect it as part of the trust boundary (TB-4/TB-5).

### 33.3.3 Sessions are the unit of attribution

CloudTrail records the role session, not the pod. Session names and tags (cluster, namespace, service account, pod) are what make "which workload did this?" answerable, and what allow attribute-based permissions shared safely by many workloads.

**Rule:** propagate workload attributes into role sessions (session tags) and use them in both permissions and detections.

### 33.3.4 One environment, one account, one issuer

Cross-environment trust is the most common way a non-production compromise becomes a production breach. Production roles trust only production clusters' issuers and production CI environments; cross-account access goes through explicit role chaining with conditions on session tags.

**Rule:** never let a non-production issuer, cluster or repository appear in a production trust policy.

## 33.4 Mechanics

### 33.4.1 IAM roles, STS and the AssumeRole family

STS issues role sessions through `AssumeRole` (an AWS principal assumes a role, possibly in another account), `AssumeRoleWithWebIdentity` (an OIDC token from a federated provider), `AssumeRoleWithSAML` (a SAML assertion, used by workforce federation through IAM Identity Center, C-09) and service-specific APIs such as the EKS Auth API's `AssumeRoleForPodIdentity`, which the Pod Identity agent calls. A session's permissions are the intersection of the role's permission policies with any session policy, bounded by permission boundaries and organisation SCPs (Chapter 58). Sessions expire; the default and maximum durations are configured per role (Lab 22's deploy role sets a one-hour maximum).

### 33.4.2 Kubernetes service account tokens

Kubernetes issues service account tokens through the TokenRequest API. Since v1.22 pods receive a short-lived, automatically rotating token in a projected volume; since v1.24 Kubernetes no longer creates long-lived Secret-based tokens automatically, and the feature gate that stopped them went GA and was removed in v1.27. Tokens are **bound**: deleting the pod invalidates its token for TokenReview at once, although an external OIDC validator keeps accepting it until `exp`. Tokens carry an audience that every consumer must check; since v1.33 (beta, on by default) kubelets may request tokens only for audiences referenced by pods on their node. The cluster publishes its issuer's OIDC discovery document and JWKS, which is what lets AWS, Azure and Google validate the tokens. An illustrative projected token's claims:

```json
{"iss": "https://oidc.eks.eu-west-1.amazonaws.com/id/EXAMPLE0000000000000000000000000",
 "sub": "system:serviceaccount:payments:ledger", "aud": ["sts.amazonaws.com"],
 "exp": 1795433600, "iat": 1795430000,
 "kubernetes.io": {"namespace": "payments", "serviceaccount": {"name": "ledger", "uid": "…"}, "pod": {"name": "ledger-7d9f…", "uid": "…"}}}
```

*Illustrative value — not a real token; shape per Kubernetes bound tokens.*

### 33.4.3 IRSA

With IRSA, the cluster's issuer is registered as an IAM OIDC provider; a role's trust policy allows `sts:AssumeRoleWithWebIdentity` for that provider with conditions `<provider>:sub` = `system:serviceaccount:<namespace>:<service-account>` and `<provider>:aud` = `sts.amazonaws.com`; the service account is annotated `eks.amazonaws.com/role-arn`; a mutating webhook mounts a projected token with that audience and sets environment variables so the SDK calls STS. AWS's documentation shows `StringLike` with `*` to admit every service account in a namespace — a convenience that widens the role to every workload there.

### 33.4.4 EKS Pod Identity

With EKS Pod Identity, the role trusts the service principal `pods.eks.amazonaws.com` for `sts:AssumeRole` and `sts:TagSession`; an association maps cluster, namespace and service account to the role; EKS injects into the pod a projected service account token with audience `pods.eks.amazonaws.com` and the environment variables `AWS_CONTAINER_CREDENTIALS_FULL_URI` (the node-local agent at `169.254.170.23`) and `AWS_CONTAINER_AUTHORIZATION_TOKEN_FILE`; the agent serves credentials to the SDKs, obtained from the EKS Auth service with `AssumeRoleForPodIdentity`, which assumes the role and attaches six transitive session tags — `eks-cluster-arn`, `eks-cluster-name`, `kubernetes-namespace`, `kubernetes-service-account`, `kubernetes-pod-name`, `kubernetes-pod-uid`. Trust policies can restrict on `aws:RequestTag/kubernetes-namespace` and `aws:RequestTag/kubernetes-service-account`; permission policies use `${aws:PrincipalTag/...}`. Tags are on by default and can be disabled if policies become too large (`PackedPolicyTooLarge`). Since June 2025, associations can name a target role in another account, and EKS performs the role chaining. Lab 22's module (excerpt):

*Listing 33.1 — EKS Pod Identity association (excerpt of `labs/lab-22-eks-workload-identity/terraform/good/pod_identity.tf`; Terraform, AWS provider ~> 6.0; parsed and checked by Lab 22, not applied).*

```hcl
resource "aws_eks_pod_identity_association" "ledger" {
  cluster_name    = var.cluster_name
  namespace       = var.namespace
  service_account = var.service_account
  role_arn        = aws_iam_role.ledger_pod_identity.arn
}
```

| Property | IRSA | EKS Pod Identity |
|---|---|---|
| Who calls STS | The pod (SDK with projected token) | EKS Auth service, via the node agent |
| Per-cluster IAM setup | One OIDC provider per cluster; trust policy names its issuer | None; the service principal is the same for all clusters |
| Mapping | Service account annotation + trust policy `sub` | Association (cluster, namespace, service account → role) |
| Session attributes | Session name only | Six transitive session tags for ABAC |
| Cross-account | Role chaining by the application, or a provider per account | Target role in the association (since June 2025) |
| Works outside EKS | Any cluster whose issuer AWS can reach | EKS only |

*Table 33.2 — IRSA and EKS Pod Identity.*

### 33.4.5 Trust policy evaluation

Lab 22 evaluates trust policies against simulated requests (Listing 33.2): an Allow statement must match the principal, the action and every condition; a condition on a key the request does not carry does not match; otherwise the request is implicitly denied.

*Listing 33.2 — A teaching evaluator for the IAM policy subset used by Lab 22 (excerpt of `labs/lab-22-eks-workload-identity/src/trust_policy.py`; Python 3.13)*

```python
def evaluate(statements: list[dict], principal: tuple[str, str], action: str, context: dict) -> tuple[bool, str]:
    """Implicit deny unless some Allow statement matches principal, action and every condition.
    Any matching Allow suffices, so a statement whose conditions fail does not stop later statements.
    Explicit Deny statements are not modelled: the trust policies of Lab 22 contain none."""
    first_failure = None
    for s in statements:
        if s["effect"] != "Allow" or action not in s["actions"]:
            continue
        if not any(p["type"] == principal[0] and principal[1] in p["identifiers"] for p in s["principals"]):
            continue
        failed = [c["variable"] for c in s["conditions"] if not _match(c["test"], context.get(c["variable"]), c["values"])]
        if not failed:
            return True, "allowed"
        first_failure = first_failure or f"condition not satisfied: {failed[0]}"   # keep looking; report if none allows
    return False, first_failure or "no statement allows this principal and action (implicit deny)"
```

### 33.4.6 CI/CD federation

GitHub Actions issues OIDC tokens from `https://token.actions.githubusercontent.com` to jobs with the `id-token: write` permission; `sub` encodes the repository and the trigger — `repo:ORG/REPO:environment:NAME` when the job uses an environment, otherwise `ref:refs/heads/BRANCH`, `ref:refs/tags/TAG` or `pull_request` — and can be customised, for example to use stable `repository_id` values; for repositories created after 15 July 2026 the default format embeds owner and repository IDs. Enterprise One's production deploy roles require `environment:production`, which GitHub can protect with required reviewers; Lab 22 shows the same role refusing a feature branch, a pull request and another repository, and a wildcard variant admitting an attacker's pull request.

### 33.4.7 Azure and Google Cloud

**Microsoft Entra ID workload identity federation** adds a *federated identity credential* to an application or user-assigned managed identity: issuer, subject and audience values that must match the external token case-sensitively. The workload presents the external token as a `client_assertion` in a client credentials request and receives an Entra access token. Supported sources include Kubernetes clusters (AKS and others), GitHub Actions, Google Cloud, AWS and SPIFFE. **Google Cloud Workload Identity Federation** uses *workload identity pools* (one per environment is recommended) and *providers* for each external IdP; *attribute mappings* written in CEL map token claims to `google.subject` (required, at most 127 characters), `google.groups` and up to 50 custom attributes; an *attribute condition* (CEL) rejects tokens that do not match; the Security Token Service performs an RFC 8693 exchange; access is granted directly to `principal://…/subject/<value>` or `principalSet://…` identifiers, or through service-account impersonation. In both, the same rule as AWS applies: the mapping and condition are the authorization decision.

### 33.4.8 Cross-account, cross-cloud and on-premises

Cross-account access (TB-5) uses role chaining: the workload's session assumes a role in the target account whose trust policy names the source role and conditions on transitive session tags (for Pod Identity, the cluster and namespace). Cross-cloud access federates one provider's tokens into another — for example, an EKS projected token or a JWT-SVID as the external token for Entra ID or Google WIF. On-premises workloads use IAM Roles Anywhere (C-24, AF-11): a trust anchor (Enterprise One's dedicated issuing CA, Chapter 31) and a profile mapping certificates to roles; the workload signs a session request with its certificate's key.

## 33.5 End-to-end flows

### 33.5.1 A pod reading statements with EKS Pod Identity (AF-10)

Figure 33.1 compares the two EKS flows.

```mermaid
sequenceDiagram
    autonumber
    participant Pod as ledger pod (SA payments/ledger)
    participant Agent as EKS Pod Identity agent (node)
    participant Auth as EKS Auth service
    participant STS as AWS STS / IAM
    participant S3 as Amazon S3
    Pod->>Agent: SDK credential request + projected SA token
    Agent->>Auth: Exchange token for role credentials (cluster, token)
    Note over Auth: Validate token, find association prod-a/payments/ledger
    Auth->>STS: AssumeRole + TagSession (pods.eks.amazonaws.com)
    Note over STS: Trust policy - service principal, RequestTag namespace and SA
    STS-->>Auth: Session with tags eks-cluster-name, kubernetes-namespace, kubernetes-service-account
    Auth-->>Agent: Temporary credentials
    Agent-->>Pod: Temporary credentials
    Pod->>S3: GetObject ledger/2026-11.pdf
    Note over S3: Permission policy - PrincipalTag namespace payments and SA ledger
    S3-->>Pod: object
    Note over Pod,STS: IRSA instead - Pod calls STS AssumeRoleWithWebIdentity directly, trust policy matches token sub and aud
```
<!-- html-figure: ch33-mmd-1 -->

*Figure 33.1 — EKS Pod Identity (AF-10): the EKS Auth service vouches for the pod and tags the session; IRSA, noted at the end, has the pod present its own token to STS. TB-4 to TB-5.*

### 33.5.2 Testing trust policies

Figure 33.2 is interactive in the HTML edition: choose a trust-policy configuration and see which requesters can assume the role.

<!-- html-figure: ch33-trust-policies -->
<!-- static-only -->
*Figure 33.2 — Four trust-policy configurations against six requesters, as evaluated by Lab 22. Interactive in the HTML edition.*

| Requester | Exact `sub` and `aud` | `sub` with wildcard | No `aud` condition | No conditions |
|---|---|---|---|---|
| Intended workload (ledger SA / production environment) | Allowed | Allowed | Allowed | Allowed |
| Other service account in the namespace | Denied | Allowed | Denied | Allowed |
| Pull request from a fork of the repository | Denied | Allowed | Denied | Allowed |
| Another repository in the organisation | Denied | Allowed | Denied | Allowed |
| Intended `sub`, token minted for another audience | Denied | Denied | Allowed | Allowed |
| Any token from the same issuer | Denied | Partly | Denied | Allowed |
<!-- /static-only -->

### 33.5.3 FS-06 — a Kubernetes workload obtains identity and calls an external service: a complete walkthrough

This is the book's flagship walkthrough FS-06. The `ledger` service in cluster `prod-a` reads a monthly statement file from an S3 bucket encrypted with a KMS key, in the Payments-prod account. Figure 33.1 shows the message sequence; the steps say what each component checks.

1. **Provisioning (catalogue → infrastructure as code → C-10, C-23).** From `ledger`'s catalogue record (LF-06), the pipeline creates the role `ledger-pod-identity`, whose trust policy allows `sts:AssumeRole` and `sts:TagSession` only for the service principal `pods.eks.amazonaws.com`, with conditions on `aws:RequestTag/kubernetes-namespace` = `payments` and `aws:RequestTag/kubernetes-service-account` = `ledger`; a permission policy allowing `s3:GetObject` on `statements/*` when `aws:PrincipalTag/kubernetes-namespace` is `payments`; and the Pod Identity association (`prod-a`, `payments`, `ledger` → role) of Listing 33.1. The bucket policy and the KMS key policy allow that role. Lab 22's linter has checked the trust policy in CI.
2. **Pod start (C-20).** The `ledger` pod is scheduled with service account `ledger`. Because an association exists, EKS adds a projected service account token with audience `pods.eks.amazonaws.com` and the two environment variables that point the AWS SDK's container credential provider at the node-local Pod Identity agent (`169.254.170.23`) and at the token file. The kubelet obtains and rotates the token through the TokenRequest API; it names the pod and is bound to it (Section 33.4.2).
3. **Credential request (pod → agent).** On its first AWS call the SDK sends the token to the agent. The pod holds no AWS secret at any point.
4. **Exchange (agent → EKS Auth).** The agent calls `AssumeRoleForPodIdentity` with the token. The EKS Auth service validates it — signature by the cluster's issuer, audience and expiry — and looks up the association for (`prod-a`, `payments`, `ledger`).
5. **Role assumption (EKS Auth → STS).** EKS Auth assumes the role as `pods.eks.amazonaws.com`, attaching the six transitive session tags (cluster ARN and name, namespace, service account, pod name and UID). STS evaluates the trust policy: the principal and both `RequestTag` conditions match. It returns credentials for a session; the agent returns them to the SDK, which caches them until shortly before expiry.
6. **The external call (pod → S3 → KMS; AZ-07).** The SDK signs `GetObject statements/2026-11.pdf` with the session credentials. IAM evaluates the role's permission policy (the `PrincipalTag` condition matches), the permission boundary, the SCPs of the account and the bucket policy; because the object is encrypted with a KMS key, S3 asks KMS to decrypt on the session's behalf, and the KMS key policy is evaluated for the same principal. The object is returned over TLS.
7. **Records (CloudTrail → C-38 → C-29).** CloudTrail records the role assumption by `pods.eks.amazonaws.com` with the session tags, the KMS `Decrypt` and, with data events enabled for the bucket, the `GetObject` — each under the same role session. The logging pipeline joins them to the catalogue record through the role ARN and tags; C-29 alerts on assumptions of this role from any other cluster or namespace, and on reads outside `statements/`.
8. **Expiry.** No revocation is needed in normal operation: the session expires, the SDK fetches a new one through steps 3–5, and when the pod is deleted its token is no longer refreshed and expires.

**Failure branch — another workload on the same node.** An attacker gains code execution in the `reporting` pod scheduled on the same node. (a) It calls the Pod Identity agent with its *own* token: it receives `reporting`'s role session, which has no access to the statements bucket — the agent maps tokens to associations, not callers to whatever they ask for. (b) It tries the node's instance role through IMDS: IMDSv2 with a hop limit of one prevents a pod's network namespace from obtaining the session token (Section 33.8.1). (c) It cannot read `ledger`'s projected token, which is mounted only into `ledger`'s pod. If the attacker escapes to root on the node, the boundary moves: every projected token on that node can be read, so every role associated with a pod on that node can be assumed — the same node-level blast radius as SPIRE (Section 32.5.3). Detection: the role's session tags name a pod; CloudTrail shows `ledger`'s role used for calls that do not match the catalogue's expected pattern, or from a source outside the cluster's network. Recovery: cordon the node; revoke active sessions for each affected role (IAM's `AWSRevokeOlderSessions` deny on older `aws:TokenIssueTime`); let new sessions be issued only to pods on healthy nodes; investigate with the session tags (Chapter 56). High-value roles run on dedicated node pools so that a node holds few of them.

## 33.6 Failure modes

### 33.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Credential fetch failures | Pod Identity agent down; STS throttling | Pods cannot call AWS | Agent health checks; SDK retries with backoff; regional STS endpoints |
| Token audience mismatch | Projected token audience not `sts.amazonaws.com` | `InvalidIdentityToken` | Webhook-managed tokens; tests |
| Issuer unreachable or rotated | Cluster recreated; OIDC provider stale | IRSA fails for the new cluster | Infrastructure as code creates provider and trust together |
| Session tag policy too large | Many tags and policies | `PackedPolicyTooLarge` | Disable unused tags; simplify policies |
| Pod deleted, token still valid externally | OIDC validation ignores binding | Short window of use | Short token lifetimes; network controls |
| Clock skew | Node or CI runner time wrong | Tokens rejected | NTP |

*Table 33.3 — Operational failure modes of cloud workload identity.*

### 33.6.2 Common mistakes

- `StringLike` with `*` on `sub` (any service account, any repository) or no `aud` condition (NHI6:2025).
- Leaving IMDSv1 enabled, or letting pods reach the node's instance role through IMDS.
- One role shared by many workloads without session-tag conditions.
- Production roles trusting non-production clusters or repositories.
- Long-lived IAM users for CI "because federation was hard to set up".
- Granting the GitHub OIDC provider trust to `pull_request` subjects on public repositories.

## 33.7 Trade-offs

### 33.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| EKS mechanism | EKS Pod Identity · IRSA | Pod Identity by default (session tags, no per-cluster provider, cross-account targets); IRSA where Pod Identity is unavailable or for non-EKS clusters | Pod Identity is EKS-only; IRSA needs a provider per cluster |
| Role granularity | Per workload · shared role with ABAC | Per workload for sensitive data; shared with tags for uniform low-risk access | Role count vs policy complexity |
| CI subject binding | Branch · environment · custom claims (IDs) | Environment with protection rules; immutable IDs where repos are renamed | Environment configuration |
| On-premises workloads | IAM Roles Anywhere · SPIRE JWT-SVID federation · access keys | Roles Anywhere with private CA (C-24) | PKI operations |
| Cross-account | Role chaining · resource policies · Pod Identity target roles | Target roles for EKS; chaining with tag conditions elsewhere | Trust policy sprawl |
| Session duration | 15 min · 1 h · 12 h | One hour; less for deployment roles | Re-assumption frequency |

*Table 33.4 — Cloud workload identity decisions.*

### 33.7.2 Comparison with alternatives

Access keys in a secret store (Chapter 35) work everywhere and are still static secrets. Instance roles are simple but node-wide. Generic OIDC federation (IRSA, GitHub, SPIFFE) works across platforms and puts the whole authorization decision in a trust policy that must be written precisely. Provider-native attestation (EKS Pod Identity, Azure managed identities, GKE's integrated federation) reduces configuration and binds identity to the provider's control plane. Enterprise One uses provider-native mechanisms inside AWS and OIDC federation only where no native mechanism exists (ADR-010).

### 33.7.3 When not to use it

- **Generic OIDC federation where the provider has a native mechanism.** IRSA, GitHub-style federation and JWT-SVID federation put the whole authorization decision in a trust policy that must be written exactly; on EKS, Pod Identity needs no per-cluster provider and gives session tags. Use the provider-native mechanism inside one cloud and generic federation only where none exists (ADR-010).
- **A shared role with tag-based permissions for sensitive data.** Session tags make one role safe for many uniform, low-risk workloads; for payments and customer data the policy becomes hard to review and one mistake exposes everything. Use one role per workload there.
- **Cloud roles as service-to-service identity.** A role session authenticates a workload to AWS, not to another workload; using SigV4 or AWS credentials between internal services couples them to one provider and loses the peer identity mTLS provides. Use SVIDs between services (Chapters 30 and 32).
- **IAM Roles Anywhere for workloads that already have a platform identity.** Roles Anywhere exists for hosts with no platform token; for EKS pods and CI jobs it adds a PKI dependency for nothing.
- **Workload federation for a vendor that runs its own software in your account.** A third party's product calling your APIs from its infrastructure needs an explicit cross-account role with an external ID or its own OAuth client (Chapter 34), not a trust policy on a token issuer you do not control.
- **Long session durations to avoid "too many" STS calls.** SDKs cache sessions and refresh them before expiry; twelve-hour sessions only lengthen the window after a theft. Keep one hour or less.

## 33.8 Production reality

### 33.8.1 Architecture at Enterprise One

- **EKS (C-20, C-23):** EKS Pod Identity for all new workloads; IRSA retained for two legacy add-ons; IMDSv2 required with a hop limit that prevents pods from reaching instance credentials.
- **On-premises (C-24, TB-6):** IAM Roles Anywhere with the dedicated Roles Anywhere issuing CA as trust anchor (Figure 31.1); each host's certificate is issued by that CA through automated enrollment, never by the services CA that anchors SPIRE, so that an SVID cannot be exchanged for AWS credentials.
- **CI/CD (C-33, AF-14):** GitHub Actions OIDC; one deploy role per repository and environment; `environment:production` with required reviewers; no IAM users with access keys (exceptions recorded with expiry, Chapter 29).
- **Accounts (TB-5):** workloads in Payments-prod; cross-account access through Pod Identity target roles or chaining with `aws:PrincipalTag/eks-cluster-name` conditions; SCPs deny `iam:CreateAccessKey` outside a break-glass path (Chapter 58).

### 33.8.2 Operations, monitoring and performance

STS calls are cached by SDKs until shortly before expiry, so credential traffic is small; the Pod Identity agent caches per pod. Monitor `AssumeRoleWithWebIdentity` and Pod Identity assumptions in CloudTrail by role, `sub` and session tags; alert on assumptions of production roles from unexpected clusters, repositories or environments; on IAM users with active keys; on IMDSv1 usage (the CloudWatch metric `MetadataNoToken` counts IMDS calls made without a session token); and on trust-policy changes. Lab 22's linter runs in CI on every Terraform change.

## 33.9 Security

| Category | Content |
|---|---|
| Assets | Role sessions; trust policies; OIDC providers; cluster issuers and their keys; CI OIDC configuration |
| Threat actors | Attacker in a pod or CI job; attacker exploiting SSRF; malicious contributor opening pull requests; insider editing trust policies |
| Entry points | IMDS; projected token files; CI workflows; IAM APIs; cluster control plane |
| Trust boundaries | TB-4 (cluster), TB-5 (accounts), TB-6 (on-premises to AWS) |
| Attack scenarios | SSRF to IMDS steals instance credentials (Information disclosure); wildcard `sub` lets another repository deploy (Elevation of privilege); token for another audience accepted (Spoofing); pod reads another pod's projected token on a shared node (Spoofing); non-production cluster trusted by production (Elevation) |
| Preventive controls | IMDSv2 and hop limits; exact trust conditions; per-workload roles; session tags in policies; separate accounts and issuers; Lab 22 linting |
| Detective controls | CloudTrail anomaly rules on assumptions; IMDSv1 metrics; trust-policy change alerts (Chapter 53) |
| Recovery | Revoke active sessions (IAM attaches `AWSRevokeOlderSessions`, denying sessions whose `aws:TokenIssueTime` precedes the revocation); tighten trust; rotate cluster issuer keys if compromised (Chapter 56) |

*Table 33.5 — Cloud workload identity threat model.*

## 33.10 Practice

### 33.10.1 Practical implementation: Lab 22

Lab 22 (`labs/lab-22-eks-workload-identity/`) contains Terraform for an EKS Pod Identity role, association and tag-based permissions; an IRSA OIDC provider and role; and a GitHub Actions deploy role — plus a deliberately vulnerable module with three classic trust-policy mistakes. Python tests parse the Terraform with python-hcl2, lint it, and evaluate the trust and permission policies against simulated token claims; 9 tests (one skipped where no terraform binary is installed). The module is parsed and checked without an AWS account; `make validate` runs `terraform fmt` and `terraform validate` where Terraform is installed, and nothing is applied.

### 33.10.2 Exercises

1. Add an IAM Roles Anywhere trust anchor and profile to Lab 22 and a test that the profile's role trust policy requires a specific certificate subject.
2. Write a cross-account target role for the Pod Identity association and a trust condition on `aws:PrincipalTag/eks-cluster-name`; test it with tags from `prod-a` and `nonprod`.
3. Extend the linter to flag GitHub trust policies that accept `pull_request` subjects.
4. Map Lab 22's IRSA role to an equivalent Azure federated identity credential and a Google WIF provider with attribute condition; write both as Terraform.
5. Write a CloudTrail query (any SIEM dialect) that finds production role assumptions whose web-identity `sub` is not in an allowlist.

### 33.10.3 Investigation

In 2019 an attacker exploited a server-side request forgery in Capital One's ModSecurity-based web application firewall on AWS to relay requests to the EC2 instance metadata service, obtained credentials for the role attached to the instance, and — because that role had excessive permissions — listed and read private S3 buckets, exfiltrating data from over 100 million credit card applications; AWS later added IMDSv2. Analyse: which property of IMDSv1 made SSRF sufficient; how IMDSv2's PUT-obtained session token and hop limit change the attack; why least privilege on the role would have limited the impact more than any network control; how EKS Pod Identity or IRSA reduce the blast radius compared with node instance roles; and which CloudTrail signals (role credentials used from an IP outside AWS or the expected VPC, unusual `ListBuckets`) would have detected the theft.

### 33.10.4 Architecture challenge

Enterprise One's analytics team wants its EKS workloads to read data in a Google Cloud BigQuery project owned by a partner. Design the identity path without any stored keys: which token the pod presents (projected token, JWT-SVID or AWS-issued), the Google WIF pool, provider, attribute mapping and condition, the principal identifier granted access, how the partner restricts access to exactly these workloads, how Enterprise One revokes access, and how both sides attribute queries to workloads.

### 33.10.5 Review questions

1. What does STS validate in `AssumeRoleWithWebIdentity`, and what is left to the trust policy?
2. Why did Kubernetes move from Secret-based to projected service account tokens?
3. Compare IRSA and EKS Pod Identity in who calls STS and what session attributes exist.
4. What `sub` value should a production deploy role require for GitHub Actions, and why not a branch?
5. What is an attribute condition in Google WIF and why is it essential?
6. How does IMDSv2 mitigate SSRF-based credential theft?

## Key takeaways

- Cloud workload identity exchanges platform-attested proof for short-lived role sessions; no keys are stored.
- A web-identity trust policy is an authorization policy: condition `sub` and `aud` exactly.
- EKS Pod Identity vouches for pods and adds session tags; IRSA lets pods present their own tokens.
- Azure federated credentials and Google WIF mappings and conditions follow the same logic.
- Keep environments, accounts and issuers separate; chain roles explicitly with tag conditions.

## Further reading

- Amazon EKS User Guide — *EKS Pod Identity* (roles, session tags, target roles) and *IAM roles for service accounts*.
- Kubernetes documentation — *Service Accounts* (bound tokens, TokenRequest, legacy token history).
- Microsoft Learn — *Workload identity federation*; Google Cloud — *Workload Identity Federation*.
- AWS Security Blog — the November 2019 announcement of IMDSv2.

## Official references

- AWS, *Amazon EKS User Guide*: EKS Pod Identity role and session tags; IAM roles for service accounts, accessed 2026-11-23 [AWS-EKS-PODID], [AWS-EKS-SA].
- AWS, *Amazon EKS Pod Identity simplifies the experience for cross-account access*, June 2025 [AWS-EKS-PODID-XACCT].
- Kubernetes, *Service Accounts* (concepts), accessed 2026-11-23 [K8S-SA].
- GitHub, *OpenID Connect reference*, accessed 2026-11-23 [GITHUB-ACTIONS-OIDC].
- Microsoft, *Workload identity federation* (Microsoft Entra Workload ID), accessed 2026-11-23 [MS-ENTRA-WIF].
- Google Cloud, *Workload Identity Federation*, accessed 2026-11-23 [GCP-WIF].
- IETF RFC 8693, *OAuth 2.0 Token Exchange*, Proposed Standard, January 2020 [RFC8693].
- AWS Security Blog, *Add defense in depth against open firewalls, reverse proxies, and SSRF vulnerabilities with enhancements to the EC2 Instance Metadata Service*, November 2019 [AWS-IMDSV2-2019].
