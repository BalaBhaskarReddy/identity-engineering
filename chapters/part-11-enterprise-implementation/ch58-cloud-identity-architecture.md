---
chapter: "58"
title: "Cloud Identity Architecture"
part: "XI"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "Hands-on laboratory: exercises using Lab 42's Terraform and Lab 22's trust-policy evaluator (no dedicated lab)"
  - "Workload federation mechanics (STS web identity, Pod Identity, Roles Anywhere): Chapter 33"
  - "Kubernetes-specific identity: Chapter 59"
enterprise_one_elements: [C-01, C-09, C-10, C-11, C-13, C-23, C-24, C-26, C-29, C-33, C-38, OCLOUD, TB-5, TB-6, AF-07, AF-10, AF-11, AF-14, AZ-07, AZ-08, FS-06]
labs: ["42 (Terraform part)"]
code: [labs/lab-42-cloud-native-reference/terraform/reference/cross_cloud.tf, labs/lab-42-cloud-native-reference/src/reference.py]
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 58 — Cloud Identity Architecture

## Chapter overview

Every cloud provider runs an identity system of its own: AWS IAM with its accounts, roles and policies; Microsoft Entra ID with its tenants, subscriptions and managed identities; Google Cloud IAM with its organisation, projects and service accounts. Each has its own principals, its own way of trusting outside identities, its own policy language and its own logs. An enterprise that uses more than one cloud — and Enterprise One uses all three, AWS for its platform and Azure and Google Cloud for specific workloads — must make the three behave as one estate: one human identity per person, no stored cloud keys for workloads, guardrails no account owner can remove, and one view of who can do what.

This chapter designs that estate. It places cloud identity in Enterprise One's architecture, compares the three providers' models, sets the patterns for humans (federation from C-01, just-in-time privilege) and workloads (federation everywhere, no keys), designs cross-cloud trust, and shows it working with a reporting workload that reaches all three clouds without a single secret. Terraform from Lab 42 illustrates the trust configuration; it is illustrative, not production-ready.

## Learning objectives

After studying this chapter you will be able to:

1. Compare the identity models of AWS, Microsoft Azure and Google Cloud: principals, hierarchy, policy evaluation and federation.
2. Design workforce access to multiple accounts, subscriptions and projects through one IdP and just-in-time elevation.
3. Design keyless workload access within and across clouds using EKS Pod Identity, Microsoft Entra workload identity federation and Google Workload Identity Federation.
4. Apply organisation-level guardrails (SCPs, RCPs and their equivalents) and explain what they cannot do.
5. Monitor cloud identity and govern entitlements across providers (CIEM).
6. Express cross-cloud trust in Terraform with exact conditions, and test it.

## 58.1 Why

### 58.1.1 The problem: three identity systems, one enterprise

A cloud account is a security boundary with its own identity system. Left alone, each account accumulates local users with passwords, access keys handed to scripts, roles trusted by anyone in the account, and administrators nobody remembers appointing. Multiply by hundreds of AWS accounts, dozens of Azure subscriptions and a handful of Google projects and the estate has thousands of identities outside the enterprise lifecycle. When an employee leaves (FS-08), their IdP account is disabled; their IAM user with access keys in account 222222222222 is not.

The breaches of Part X show the cost of static cloud-adjacent credentials. Mandiant attributed the 2024 Snowflake customer-instance thefts to credentials stolen by infostealers — some dating from 2020 — that were still valid because they had not been rotated, on accounts without MFA and without network allow lists. CircleCI's 2023 advice to rotate every secret stored on its platform was advice about static keys. A cloud identity architecture exists to make such keys unnecessary.

### 58.1.2 What came before, and its limits

**Local users per account.** IAM users with passwords and access keys, Azure accounts per subscription, Google service-account keys downloaded as JSON files. *Limit:* outside the lifecycle; long-lived; copied everywhere.

**One federation per account.** SAML federation from the IdP to each AWS account directly. *Limit:* hundreds of trust relationships to maintain, and no central view of who can reach which account.

**Static keys for workloads and pipelines.** Access keys in CI variables and Kubernetes secrets. *Limit:* every copy is a credential; rotation is manual; theft is silent.

Today each provider supports federation for humans (from a central IdP) and for workloads (from OIDC issuers, other clouds or X.509), and organisation-level policy that bounds every account. The architecture's job is to use them consistently.

### 58.1.3 Problems being solved

1. One human identity and lifecycle across every cloud (FS-01, FS-08).
2. Privileged cloud access only just-in-time, approved and recorded (AF-07, AZ-08).
3. No long-lived keys for workloads, pipelines or cross-cloud calls (AP-04).
4. Guardrails that bound what any account, subscription or project can do.
5. One view of effective permissions and their use (CIEM), and one stream of cloud identity telemetry.

## 58.2 Foundations

### 58.2.1 Where this sits

<!-- html-figure: ch58-where -->
<!-- static-only -->
![Figure 58.0 — Where cloud identity sits in the machine identity architecture (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: payments-api; ledger; EKS Pod Identity (C-23); AWS IAM / STS (C-10); AWS APIs; IAM Roles Anywhere (C-24); CI/CD pipeline (C-33); On-prem workload; Other clouds; SPIRE server (C-22); HSM / KMS (C-26); Secrets management (C-27).
<!-- /static-only -->

*Figure 58.0 — Where cloud identity sits in the machine identity architecture (CD-6).*

In canonical diagram CD-6, workloads reach AWS through AWS IAM/STS (C-10): pods through EKS Pod Identity C-23 (AF-10), on-premises servers through IAM Roles Anywhere C-24 with private-PKI certificates (AF-11), and pipelines through the CI platform's OIDC tokens (C-33, AF-14); every AWS API call is then evaluated by IAM (AZ-07) inside the account boundary TB-5 (Chapter 33). This chapter adds the **Other clouds** node (OCLOUD, added to CD-6 for this chapter; Appendix A, §13): Microsoft Azure and Google Cloud accept the same workloads' Kubernetes service-account tokens or signed AWS identity in exchange for short-lived credentials. Humans are not drawn in CD-6: they reach AWS through IAM Identity Center C-09 federated from the workforce IdP C-01 (canonical diagram CD-4; Chapter 17), privileged roles only through the PAM platform C-13 (AF-07, AZ-08; Chapter 43), and their entitlements are governed by C-11 (Chapter 42). Cloud audit logs flow to C-38 and C-29 (Chapters 53, 55). What crosses each edge is a federated token or certificate in, and temporary cloud credentials out.

### 58.2.2 Before you read

- **Chapter 33** — cloud workload identity: STS web identity, EKS Pod Identity, IRSA, IAM Roles Anywhere, Entra and Google federation.
- **Chapter 29** — non-human identity and CI federation.
- **Chapter 43** — just-in-time privileged access.
- **Chapter 47** — multi-cloud identity chaining.

### 58.2.3 Key terms

| Term | Meaning |
|---|---|
| Account / subscription / project | The provider's primary resource and security container (AWS, Azure, Google Cloud). |
| Organisation hierarchy | AWS Organizations (OUs, accounts); Azure management groups and subscriptions under a tenant; Google organisation, folders, projects. |
| SCP / RCP | AWS service control policies (cap principals' permissions) and resource control policies (cap access to resources), applied by AWS Organizations. |
| Managed identity | An Azure identity for a resource, with credentials managed by the platform (system- or user-assigned). |
| Federated identity credential (FIC) | An Entra trust that lets a token from an external issuer authenticate as an application or user-assigned managed identity. |
| Workload Identity Federation | Google Cloud's exchange of external tokens (OIDC, SAML, AWS, Azure) for Google credentials through pools and providers. |
| Workforce Identity Federation | Google Cloud's federation of human users from an external IdP without Google accounts. |
| CIEM | Cloud infrastructure entitlement management: inventory and right-sizing of effective cloud permissions. |

*Table 58.1 — Cloud identity terms.*

## 58.3 Mental models

### 58.3.1 Each cloud is a relying party of your IdP

The enterprise IdP is the source of human identity; each cloud is a relying party that maps federated identities to its own roles. Local cloud users are exceptions with owners and expiry (break-glass, Chapter 60), not a parallel population.

**Rule:** humans authenticate at C-01 and nowhere else; clouds consume the assertion.
### 58.3.2 A workload's identity travels as a token, never as a key

Within a cloud, the platform vouches for its workloads (instance roles, Pod Identity, managed identities). Across clouds, one provider's token becomes another provider's federation input. At no point does a long-lived key need to exist.

**Rule:** if a workload holds a cloud key, find the federation path that removes it.
### 58.3.3 Trust policies are where federation goes wrong

Federation is only as narrow as its conditions: an AWS trust policy's `sub` condition, a Google provider's attribute condition, an Entra FIC's exact subject. A wildcard there trusts everything the issuer can mint. Lab 22 and Lab 42 test these conditions as code.

**Rule:** every federated trust names exactly one subject, or a pattern whose every match you would approve.
### 58.3.4 Guardrails bound, they do not grant

SCPs and RCPs never grant permissions; they set the maximum that account-level policies can grant. They are the controls account owners cannot remove — which is why they hold Enterprise One's non-negotiables (no IAM users with keys, no disabling CloudTrail, data perimeter).

**Rule:** put non-negotiables in organisation guardrails; put grants in accounts.
### 58.3.5 Effective permissions are what matter

A principal's effective access is the intersection of identity policies, resource policies, boundaries, session policies and organisation guardrails — different in each cloud. Reviews of role names miss it; CIEM computes it and compares it with use.

**Rule:** review effective permissions and their use, not role names.
## 58.4 Mechanics

### 58.4.1 The three identity models

| Aspect | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Directory of humans | None by default; IAM Identity Center or federation | Microsoft Entra ID tenant | Cloud Identity / Google Workspace, or Workforce Identity Federation |
| Hierarchy | Organizations: root, OUs, accounts | Tenant, management groups, subscriptions, resource groups | Organisation, folders, projects |
| Workload principal | IAM role (assumed by services, pods, instances) | Managed identity; app registration (service principal) | Service account |
| Policy model | Identity, resource, boundary, session policies; SCPs, RCPs | Azure RBAC role assignments at scope; Entra roles; Azure Policy | IAM allow policies at resource hierarchy; deny policies; organisation policy |
| Inbound workload federation | `AssumeRoleWithWebIdentity` (OIDC), Pod Identity, Roles Anywhere (X.509) | Federated identity credentials on apps and user-assigned managed identities | Workload Identity Federation: pools, providers (OIDC, SAML, AWS, Azure), attribute mapping and conditions |
| Outbound tokens | IAM outbound identity federation: `GetWebIdentityToken` returns short-lived JWTs (announced November 2025) | Entra tokens for managed identities | Google-signed ID tokens for service accounts |
| Privileged elevation | Identity Center permission sets via PAM | Entra Privileged Identity Management | IAM conditions, privileged access workflows |
| Audit | CloudTrail | Entra logs, Azure activity log | Cloud Audit Logs |

*Table 58.2 — Identity models of AWS, Azure and Google Cloud (summary; Chapter 33 details the federation mechanics).*

### 58.4.2 AWS identity architecture

Enterprise One's AWS estate is an AWS Organization with OUs per environment and function (Appendix A, §10.1). Humans enter through IAM Identity Center (C-09), federated from C-01 with users and groups provisioned by SCIM; permission sets map C-11-governed groups to roles per account. Standing access is read-only; privileged permission sets are assigned just-in-time by C-13 (AZ-08) for a time window. Workloads use EKS Pod Identity (Chapter 33, ADR-003), IAM Roles Anywhere on premises and CI OIDC federation; IAM users with access keys are denied by SCP except in a documented break-glass account (Chapter 60).

Guardrails are layered. SCPs cap what principals in member accounts can do (for example, no `iam:CreateAccessKey`, no CloudTrail changes, Regions limited to Region A and B). Resource control policies (introduced November 2024) cap what can be done *to* resources in the organisation regardless of who calls, which Enterprise One uses for a data perimeter: S3 buckets and KMS keys accept requests only from principals in the organisation. Permission boundaries cap roles that teams create for their own workloads.

IAM outbound identity federation lets AWS workloads call external services with short-lived JWTs from STS instead of stored API keys; external services verify them against AWS's published keys, and IAM policies control audiences, lifetime and signing algorithm. Enterprise One uses it for the SaaS analytics integration that previously held a static key.

### 58.4.3 Microsoft Azure identity architecture

Azure's directory is Enterprise One's workforce IdP itself: C-01 is a Microsoft Entra tenant, so humans need no federation into Azure. Subscriptions sit under management groups; Azure RBAC role assignments at management-group scope are governed by C-11, and privileged roles are eligible-only, activated just-in-time through Privileged Identity Management with approval for production (equivalent to C-13's model; Chapter 43).

Workloads in Azure use managed identities. Workloads outside Azure — EKS pods, CI pipelines — use federated identity credentials (Chapter 33): an Entra application or user-assigned managed identity trusts tokens from an external issuer when the token's issuer, subject and audience match the FIC exactly; Microsoft documents the match as case-sensitive, the audience for Microsoft Entra ID as `api://AzureADTokenExchange`, and a maximum of 20 federated identity credentials per application or user-assigned managed identity. Client secrets and certificates on app registrations are disallowed by policy except for vendor applications that cannot federate, which C-11 inventories with owners and expiry.

### 58.4.4 Google Cloud identity architecture

Google Cloud's organisation, folders and projects mirror Enterprise One's analytics usage. Humans federate from C-01 through Workforce Identity Federation, so no separate Google accounts exist for staff; IAM roles are granted to the federated groups. Workloads in Google Cloud use attached service accounts; workloads elsewhere use Workload Identity Federation (Chapter 33): a workload identity pool per environment, a provider per external issuer, attribute mappings in CEL from token claims to Google attributes, and an attribute condition that restricts which external identities may use the provider at all. For AWS, the workload presents a signed `GetCallerIdentity` request rather than a token; Google verifies it with AWS and maps the caller's ARN. Service-account key creation is disabled by organisation policy.

### 58.4.5 Multi-account and multi-subscription identity

Hundreds of accounts multiply roles. Enterprise One standardises: roles are created by account-vending pipelines from templates (Terraform, Lab 22, Lab 42), named by function, and tagged with owner and data class. Cross-account access uses role assumption with external conditions (`aws:PrincipalOrgID`, source account), never shared access keys; role chaining depth is limited because chained sessions shorten maximum duration and lose source context (Chapter 33).

### 58.4.6 Cloud federation for humans

| Cloud | Human path | Group source | Privileged path |
|---|---|---|---|
| AWS | C-01 → IAM Identity Center (SAML; SCIM provisioning) → permission set | C-11 → C-01 groups | C-13 assigns time-boxed permission set (AF-07) |
| Azure | C-01 native | C-11 → Entra groups | PIM activation with approval |
| Google Cloud | C-01 → Workforce Identity Federation (OIDC) | C-11 → C-01 groups mapped by attribute | Time-bound IAM conditions granted through C-13 workflow |

*Table 58.3 — Human access to each cloud.*

### 58.4.7 Workload identity and cross-cloud trust

The pattern is the same everywhere: the source platform vouches for the workload with a short-lived token; the target cloud has a narrow trust for exactly that identity; the exchange returns short-lived target credentials. Listing 58.1 shows Enterprise One's two cross-cloud trusts for the reporting job.

*Listing 58.1 — Cross-cloud trust for the reporting workload: Google Workload Identity Federation with an AWS provider and an Entra federated identity credential (excerpt of `labs/lab-42-cloud-native-reference/terraform/reference/cross_cloud.tf`; Terraform ≥ 1.9, providers pinned in `versions.tf`; illustrative, not production-ready).*

```hcl
# Cross-cloud workload federation (Chapter 58). Illustrative.
# 1. Google Cloud trusts the AWS role of the reporting job: Workload Identity Federation with an AWS provider
#    (the workload presents a signed GetCallerIdentity request).
resource "google_iam_workload_identity_pool" "aws_prod" {
  project                   = var.gcp_project
  workload_identity_pool_id = "aws-prod"
  display_name              = "Enterprise One AWS prod"
}

resource "google_iam_workload_identity_pool_provider" "aws_prod" {
  project                            = var.gcp_project
  workload_identity_pool_id          = google_iam_workload_identity_pool.aws_prod.workload_identity_pool_id
  workload_identity_pool_provider_id = "aws-111111111111"
  attribute_mapping = {
    "google.subject"     = "assertion.arn"
    "attribute.aws_role" = "assertion.arn.extract('assumed-role/{role_name}/')"
  }
  attribute_condition = "assertion.arn.startsWith('arn:aws:sts::111111111111:assumed-role/prod-reporting-export/')"
  aws {
    account_id = var.aws_account_id
  }
}

# 2. Microsoft Entra trusts the EKS service account token of the same workload: a federated identity credential
#    on a user-assigned managed identity. Issuer, subject and audience must match the token exactly.
resource "azurerm_user_assigned_identity" "reporting" {
  name                = "id-reporting-export"
  resource_group_name = "rg-identity-prod"
  location            = "westeurope"
}

resource "azurerm_federated_identity_credential" "eks_reporting" {
  name                      = "eks-prod-a-reporting"
  user_assigned_identity_id = azurerm_user_assigned_identity.reporting.id # azurerm 5.x; 4.x used parent_id + resource_group_name
  issuer                    = var.eks_oidc_issuer
  subject                   = "system:serviceaccount:reporting:reporting-export"
  audience                  = ["api://AzureADTokenExchange"]
}
```

Three details carry the security. The Google provider's `attribute_condition` admits only the `prod-reporting-export` role's sessions from account 111111111111; without it, every principal in the AWS account could obtain Google credentials (Lab 42 finding RA-20). The FIC's subject names one Kubernetes service account; a wildcard is impossible in a FIC's exact match, but a second FIC with a broader subject would be (RA-21). And the audience is fixed, so a token minted for another audience cannot be replayed into Entra.

### 58.4.8 Cloud authorization

Each provider evaluates its own policies (AZ-07); Enterprise One does not try to centralise cloud authorization in C-15. Instead it governs inputs: roles and permission sets are code, reviewed; C-11 owns who is in which group; guardrails bound everything; and CIEM compares granted permissions with CloudTrail, activity-log and audit-log use, proposing removals of unused permissions each quarter. Attribute-based patterns (session tags in AWS, Azure ABAC conditions, Google IAM conditions) are used where they reduce role count without hurting explainability (Chapter 23).

### 58.4.9 Cloud security monitoring

CloudTrail (organisation trail), Entra sign-in and audit logs plus Azure activity logs, and Google Cloud Audit Logs flow to C-38 and are normalised to OCSF (Chapter 55). Identity detections specific to clouds: access-key creation (should never happen outside break-glass), role trust-policy changes, new federation providers, SCP/RCP changes, privileged role activation without a C-13 ticket, cross-account role assumption from unknown accounts, workload federation from unexpected subjects, and GuardDuty-style anomaly findings as enrichment (Chapter 53).

## 58.5 End-to-end flows

### 58.5.1 One workload, three clouds

Figure 58.1 is interactive in the HTML edition.

<!-- html-figure: ch58-crosscloud -->
<!-- static-only -->
*Figure 58.1 — One workload, three clouds: federation instead of secrets, with two failure modes. Interactive in the HTML edition.*

| Step | Federated | No attribute condition | Static key |
|---|---|---|---|
| 1 | Pod Identity → AWS role | Any role in the account presents GetCallerIdentity | Google key in a Kubernetes Secret |
| 2 | Signed GetCallerIdentity → Google STS | Compromised CI role reads analytics | Key used from outside the cluster |
| 3 | Google federated token | Fix: condition on exact role ARN | Disable key creation; federate |
| 4 | Projected token, aud `api://AzureADTokenExchange` | — | — |
| 5 | FIC exact match → Entra token | — | — |
| 6 | Three short-lived credentials | — | — |
<!-- /static-only -->

### 58.5.2 The reporting export and an administrator's change: a complete walkthrough

This walkthrough extends flagship scenario FS-06 (a Kubernetes workload obtains identity and calls an external service; owner Chapter 33, Section 33.5.3) across three clouds, and adds the privileged human path (AF-07). The `reporting-export` job runs nightly on EKS cluster `prod-a`, writes settlement aggregates to S3, publishes them to BigQuery for the analytics team and to Azure Blob Storage for a regulator-facing reporting service.

1. **Pod identity (C-20, C-23 → C-10).** The job's pod runs as service account `reporting/reporting-export`. EKS Pod Identity returns credentials for role `prod-reporting-export` with session tags for namespace and service account (AF-10). The trust policy admits only that namespace and service account (Lab 42, `eks_identity.tf` pattern).
2. **AWS write (C-10, AZ-07).** `PutObject` to the reports bucket is evaluated: identity policy allows, the bucket policy allows the role, the RCP admits organisation principals only, the SCP does not deny. Logged in CloudTrail.
3. **To Google (pod → Google STS).** The job signs an STS `GetCallerIdentity` request with its AWS credentials and sends it, with the target pool provider, to Google's security token service. Google forwards the signed request to AWS, receives the caller ARN `arn:aws:sts::111111111111:assumed-role/prod-reporting-export/…`, applies the attribute mapping (`google.subject = assertion.arn`) and the attribute condition, and returns a federated token; the job exchanges it for a short-lived token of the `bq-loader` service account it is permitted to impersonate.
4. **BigQuery load (Google IAM).** The load job runs as `bq-loader`; Cloud Audit Logs record both the federated principal and the impersonated service account.
5. **To Azure (pod → Entra).** The job reads a projected service account token with audience `api://AzureADTokenExchange` (Chapter 59) and presents it as a client assertion for the user-assigned managed identity `id-reporting-export`. Entra matches issuer (the EKS cluster's OIDC issuer URL), subject (`system:serviceaccount:reporting:reporting-export`) and audience exactly, and issues an access token for Storage.
6. **Blob write (Azure RBAC).** The managed identity holds `Storage Blob Data Contributor` on one container only. Logged in Azure activity and storage logs.
7. **Final state of the job.** Three clouds written, three short-lived credentials (one hour or less), zero stored secrets. C-38 holds CloudTrail, Cloud Audit Logs and Entra sign-in records for one run, correlated by job identifier.
8. **Administrator change (C-01 → C-13 → C-09).** The next morning an SRE must change the reports bucket's lifecycle rule. She requests `prod-storage-admin` for 60 minutes in C-13 with a change ticket; a second engineer approves; C-13 assigns the permission set in IAM Identity Center for the window (AZ-08). She signs in at C-01 with her hardware key (AAL3, AF-07), selects the account in the Identity Center portal, and makes the change; CloudTrail records the role session with her identity as source.
9. **Expiry.** At the end of the window C-13 removes the assignment. Because Identity Center role sessions can outlive assignment removal, C-13 also applies a deny for sessions issued before the removal time (Chapter 43's finding), so the elevated session ends with the window.
10. **Governance (C-11, CIEM).** The quarterly CIEM report shows `prod-reporting-export` used `PutObject` and `GetCallerIdentity` only; the unused `s3:DeleteObject` granted at creation is proposed for removal and removed.

**Failure branch — a broad federation condition.** Suppose the Google provider had no attribute condition (Lab 42 RA-20). An attacker who compromised a CI role in account 111111111111 — the CI trust policy with a wildcard of Chapter 54 — signs `GetCallerIdentity` with that role and obtains Google credentials, and through the impersonation grant reaches BigQuery. The breach moves across clouds with no stolen key at all. Two controls catch it: the attribute condition on the exact role ARN (prevention), and a detection on workload federation from a principal never seen before for that provider (C-29).

**Failure branch — a static key.** Suppose the analytics team had created a Google service-account key and stored it in a Kubernetes secret "temporarily". The key works from anywhere, for years, and leaves no federation trace. Organisation policy that disables key creation prevents it; a detection on key creation catches attempts.

## 58.6 Failure modes

### 58.6.1 Operational failure modes

| Failure | Cause | Consequence | Mitigation |
|---|---|---|---|
| IdP outage | C-01 unavailable | No human access to any cloud | Break-glass accounts per cloud (Chapter 60); Entra backup authentication for existing sessions |
| Federation issuer key rotation | EKS issuer or CI keys rotate | Federation fails if the target caches stale keys | Targets fetch JWKS; monitor federation failures |
| Over-broad guardrail | SCP denies a needed action | Outage in member accounts | Test guardrails in a staging OU; exceptions by tag with expiry |
| Role sprawl | Every team creates roles | Unreviewable permissions | Account vending templates; CIEM |
| Session outlives removal | Long role sessions | Access after deprovisioning | Short sessions; deny by token issue time |
| FIC limit reached | 20 FICs per identity | Cannot add new cluster | One managed identity per workload family |

*Table 58.4 — Cloud identity failure modes.*

### 58.6.2 Common mistakes

- **IAM users "just for this script".** The script will outlive its author.
- **Trusting a whole issuer.** A CI provider or a cluster issuer trusted without a subject condition trusts everyone who can run code there.
- **Assuming SCPs grant.** They only bound.
- **Separate human accounts per cloud.** Three lifecycles, three leaver processes.

## 58.7 Trade-offs

### 58.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| AWS human access | Identity Center; direct SAML per account | Identity Center for many accounts (Enterprise One) | Identity Center is a dependency; session behaviour on removal |
| Google human access | Cloud Identity accounts; Workforce Identity Federation | Federation when Google is secondary (Enterprise One) | Some Google products have feature gaps under workforce federation (check per product) |
| Cross-cloud workload auth | Federation; stored keys; a broker service | Federation always where supported | Per-cloud configuration and testing |
| Guardrail depth | Minimal; data perimeter; deny-by-default | Data perimeter for regulated data | Exceptions process; outage risk |
| CIEM | Product; native analysers; none | Native analysers plus quarterly review; product above a few hundred accounts | Licence vs effort |

*Table 58.5 — Cloud identity decisions (ADR-010).*

### 58.7.2 Comparison with alternatives

A central "credential broker" service that holds cloud keys and hands out short-lived ones was the pre-federation pattern; it concentrates risk in one service that must itself be trusted everywhere. Native federation removes it. Multi-cloud identity products offer one console over three clouds; they help with CIEM and monitoring but do not replace each cloud's own federation and policy.

### 58.7.3 When not to use it

- **Multi-cloud identity for a single-cloud estate.** If everything runs in one cloud, use that cloud's native identity well; cross-cloud federation patterns add nothing.
- **Workforce Identity Federation where users need full Google Workspace features.** If staff use Google Workspace, they need Google accounts; federate into Cloud Identity instead.
- **Resource control policies before an inventory of cross-organisation access.** A data perimeter applied blind breaks legitimate partner and service integrations; inventory first (Access Analyzer-style findings), then enforce.
- **Outbound federation to services that cannot verify AWS's tokens.** If the external service only accepts API keys, outbound federation does not help; keep the key in a secrets manager with rotation (Chapter 35) and push the vendor.
- **Federation for one-off human scripts.** Humans run scripts with their own federated session; creating a workload identity for a person's script hides the person.

## 58.8 Production reality

### 58.8.1 Enterprise One's cloud identity estate

AWS: one organisation, OUs for production, non-production, security, platform and sandbox; Identity Center with about 60 permission sets; SCPs and RCPs managed as code in the security account. Azure: subscriptions under three management groups; PIM for every privileged role. Google Cloud: one organisation with analytics projects; Workforce and Workload Identity Federation; no service-account keys. All human access from C-01; all privileged access through C-13; all logs to C-38.

### 58.8.2 Operations

Federation configurations are Terraform modules (Lab 42) with tests for conditions; changes to trust policies and providers require review by the identity platform team. New accounts are vended with baseline roles and guardrails. Break-glass accounts per cloud are tested quarterly (Chapter 60). CIEM reviews run quarterly per account owner.

## 58.9 Security

| Category | Content |
|---|---|
| Assets | Cloud control planes; role trust policies; federation providers; guardrails; break-glass credentials |
| Threat actors | External attackers with stolen keys or tokens; compromised CI; malicious insiders; compromised workloads |
| Entry points | Static keys; over-broad trust conditions; federation providers; console sessions; vendor integrations |
| Trust boundaries | TB-5 (accounts); cross-cloud federation edges; TB-6 (on-prem to cloud); TB-8 (privileged plane) |
| Attack scenarios | Leaked access key used from anywhere (Spoofing); wildcard trust lets another repository or role assume (Elevation of privilege; Lab 42); guardrail removed by compromised management account (Tampering); session persists after deprovisioning (Elevation) |
| Preventive controls | SCPs denying key creation; exact federation conditions; RCP data perimeter; PAM for privileged access; management account locked down |
| Detective controls | Key creation, trust-policy change, federation from new subjects, guardrail changes (Chapter 53) |
| Recovery | Deny sessions issued before a time; rotate federation provider keys; Chapter 56 playbooks |

*Table 58.6 — Cloud identity threat model.*

## 58.10 Practice

### 58.10.1 Practical implementation: Lab 42's Terraform and Lab 22

Run `make test` in `labs/lab-42-cloud-native-reference/`: the Terraform for EKS Pod Identity and the two cross-cloud trusts parses and passes RA-20…RA-24, and the regression test shows the findings when the attribute condition is removed, the FIC subject is widened and role sessions are lengthened. Lab 22's trust-policy evaluator tests AWS web-identity conditions (Chapter 33). Deviation (recorded): no terraform binary, so `terraform validate` does not run; resource arguments were checked against the provider documentation at aws v6.74.0, google v8.12.0 and azurerm v5.15.0 (independent review, 2026-11-24), which moved the federated identity credential from 4.x's `parent_id` and `resource_group_name` to 5.x's `user_assigned_identity_id`.

### 58.10.2 Exercises

1. Write the SCP that denies `iam:CreateAccessKey` and `iam:CreateUser` everywhere except in the break-glass account, and state how you will test it before attaching it to production OUs.
2. Extend `cross_cloud.tf` with a Google provider for the CI platform's OIDC tokens, with an attribute condition admitting one repository's main branch only, and add a Lab 42 test for it.
3. Map Snowflake 2024's three factors (Chapter 54, exercise 4) to Enterprise One's cloud controls: which control removes each factor for Enterprise One's own SaaS data platforms?
4. Design the CIEM report for an account owner: what it shows, what it proposes, and how the owner accepts or rejects proposals.

### 58.10.3 Investigation: the Snowflake customer-instance campaign (2024)

Read Mandiant's "UNC5537 Targets Snowflake Customer Instances for Data Theft and Extortion" (10 June 2024). Mandiant states that the actor used credentials stolen by infostealer malware, the earliest infection dating to November 2020; that the affected accounts lacked MFA; that credentials had not been rotated; that instances had no network allow lists; that about 165 organisations were potentially exposed; and that it found no evidence that the access stemmed from a breach of Snowflake's enterprise environment. Questions: (a) Which cloud identity pattern of this chapter would have removed the stolen credential's value? (b) Where does a SaaS data platform sit in CD-6 or CD-4, and how should Enterprise One's humans and workloads authenticate to it? (c) What does "shared responsibility" mean for MFA defaults, and which of Enterprise One's controls depend on a SaaS provider's settings?

### 58.10.4 Architecture challenge

A business unit wants to adopt a fourth cloud for GPU capacity. Write the onboarding requirements as an ADR: how humans authenticate, how workloads from EKS reach it without keys (what must the provider support?), which guardrails must exist before production data arrives, how its logs reach C-38, and what you do if the provider supports none of the federation patterns in Table 58.2.

### 58.10.5 Review questions

1. How do AWS, Azure and Google Cloud each accept an external workload's identity?
2. Why does a Google WIF provider need an attribute condition, and what happens without one?
3. What do SCPs and RCPs each bound, and why do neither grant?
4. Why must C-13 also deny old sessions when it removes an Identity Center assignment?
5. What is the risk of a single "credential broker" that holds cloud keys?
6. What does CIEM compare, and with what?

## Key takeaways

- Each cloud is a relying party of C-01 for humans; local cloud users are break-glass exceptions.
- Workloads cross clouds as tokens, never as keys: Pod Identity, Entra FICs and Google WIF chain without secrets.
- Federation is only as narrow as its conditions; test them as code.
- Guardrails bound, accounts grant; put non-negotiables in SCPs and RCPs.
- Govern effective permissions and their use, across providers, with one telemetry stream.

## Further reading

- AWS, "Introducing resource control policies (RCPs)" (November 2024).
- AWS, "Federating AWS identities to external services" (IAM outbound identity federation).
- Microsoft, federated identity credentials overview (Microsoft Graph documentation).
- Google Cloud, "Configure Workload Identity Federation with AWS or Azure VMs".
- Chapter 33 for the mechanics; Chapter 47 for identity chaining across domains.

## Official references

- AWS, What's New: "Introducing resource control policies (RCPs) to centrally restrict access to AWS resources" (Nov 2024) — https://aws.amazon.com/about-aws/whats-new/2024/11/resource-control-policies-restrict-access-aws-resources (accessed 2026-11-24).
- AWS IAM User Guide, "Federating AWS Identities to external services" — https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_outbound.html (accessed 2026-11-24).
- Microsoft Graph, "Overview of federated identity credentials in Microsoft Entra ID" — https://learn.microsoft.com/graph/api/resources/federatedidentitycredentials-overview (accessed 2026-11-24).
- Google Cloud, "Configure Workload Identity Federation with AWS or Azure VMs" — https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-other-clouds (accessed 2026-11-24).
- Google Cloud, Workload Identity Federation — https://docs.cloud.google.com/iam/docs/workload-identity-federation (accessed 2026-11-24).
- Mandiant, UNC5537 — as in Chapter 54.
