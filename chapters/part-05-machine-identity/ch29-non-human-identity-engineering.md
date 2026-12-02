---
chapter: "29"
title: "Non-Human Identity Engineering"
part: "V"
status: COMPLETE
version: 0.2.1
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Hands-on laboratory: exercises only (Labs 17-25 in Chapters 30-36 implement the mechanisms)"
  - "Credential mechanics (PKI, SPIFFE, cloud federation, M2M OAuth, secrets): Chapters 31-35"
  - "Agent identities: Chapters 52 and 52A"
enterprise_one_elements: [C-07, C-10, C-11, C-21, C-22, C-23, C-24, C-25, C-27, C-29, C-31, C-33, C-35, C-38, AP-04, AP-08, AP-11, TB-4, TB-5, TB-6, TB-7, TB-9, LF-03, LF-06, LF-07, LF-08, LF-10, AF-08, AF-09, AF-10, AF-11, AF-12, AF-13, AF-14, R-06, R-11]
labs: []
code: []
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 applies the independent review of 2026-11-23 (ch29-independent-review.md) and retrofits the editorial rules of 2026-11-23: Section 29.2.1 Where this sits with Figure 29.0 (CD-6); Section 29.5.3, a complete numbered walkthrough of a pipeline NHI from request to retirement with a wildcard-trust failure branch; Section 29.7.3 When not to use it, including the OAuth-is-not-universal and agent-is-not-a-service-account corrections; Foundations subsections renumbered; 0.1.0 archived in archive/ch29-v0.1.0-prereview/"
---

# Chapter 29 — Non-Human Identity Engineering

## Chapter overview

Most principals in a modern enterprise are not people. Service accounts, OAuth clients, API keys, CI/CD pipelines, Kubernetes workloads, cloud roles, devices and, increasingly, AI agents outnumber employees by a wide margin, and each holds a credential that grants access to something. Chapter 3 classified these principals; this chapter engineers their management: how a non-human identity (NHI) is created, owned, inventoried, credentialed, reviewed, rotated and retired, and why the controls designed for human identities — joiner-mover-leaver processes, MFA, periodic access review — do not transfer without change.

Part V then descends into mechanism: service-to-service trust (Chapter 30), PKI and mutual TLS (31), device identity (31A), SPIFFE and SPIRE (32), cloud workload identity (33), machine-to-machine OAuth (34), secrets and credential lifecycle (35) and service mesh identity (36). This chapter is the governance frame those mechanisms serve, and the place where Enterprise One's NHI inventory, ownership model and risk register are defined.

## Learning objectives

After studying this chapter you will be able to:

1. Distinguish the kinds of non-human identity and the credential each typically holds.
2. Describe the NHI lifecycle and the events that drive it, and explain why it differs from the human joiner-mover-leaver lifecycle.
3. Design an NHI inventory with ownership, purpose, credential and usage attributes.
4. Rank credential models from static secrets to attested, short-lived, federated credentials and choose among them.
5. Map the OWASP Non-Human Identities Top 10 (2025) to preventive and detective controls.
6. Define governance for machine identities: ownership, review, offboarding and human use.

## 29.1 Why

### 29.1.1 Historical background

Machine identities began as an afterthought of human identity systems. Operating systems had service accounts; directories held "application users" with passwords that never expired because nothing could answer a password-change prompt; databases had shared logins written into configuration files. The first generation of web APIs added API keys — bearer strings with no expiry, no audience and frequently no owner. OAuth 2.0's client credentials grant (RFC 6749 §4.4, 2012) gave machines a standard way to obtain tokens, but the client secret it most often relied on was another long-lived shared secret.

Cloud platforms changed the scale and the options. Every virtual machine, function and container needed to call cloud APIs; long-lived access keys proliferated in code, images and CI systems, and leaked. The platforms answered with *platform-attested* identities: instance roles delivered through a metadata service, then Kubernetes-integrated mechanisms (IAM Roles for Service Accounts, EKS Pod Identity, Azure and Google workload identity federation; Chapter 33), and federation of external OIDC tokens so that, for example, a GitHub Actions job can assume an AWS role without any stored key. In parallel, SPIFFE (a CNCF graduated project since September 2022) defined a platform-neutral workload identity and SPIRE an implementation (Chapter 32), and the IETF WIMSE working group began standardising workload identity across systems (Internet-Drafts).

Governance lagged. Breach reports in the 2020s repeatedly trace initial access or lateral movement to a non-human credential: a CI system's stored secrets (CircleCI, January 2023; Chapter 35), a third-party integration's OAuth tokens (Salesloft Drift, August 2025; Chapter 34), a signing key that should have been retired (Storm-0558, 2023; Table 1.1), or secrets exposed by a compromised build step (tj-actions/changed-files, March 2025; Section 29.10.3). OWASP published a Non-Human Identities Top 10 for 2025, and NIST IR 8587 (Final, September 2026) recommends short-lived tokens for workload identities in place of static credentials.

### 29.1.2 Problems being solved

- **Visibility:** nobody can secure identities they cannot list. Most organisations cannot say how many service accounts, OAuth clients and keys they have.
- **Ownership:** an NHI has no manager and no HR record; without an assigned human or team owner it is never reviewed and never retired.
- **Credential strength:** static secrets that can be copied, pasted and leaked are still the default in many systems.
- **Privilege:** machine identities are granted broad permissions "to make it work" and never narrowed.
- **Lifecycle:** NHIs are created by deployments and automation, not by HR events, so the joiner-mover-leaver machinery never sees them.
- **Accountability:** shared and reused NHIs make it impossible to tell which workload — or which human using a machine credential — did something.

## 29.2 Foundations

### 29.2.1 Where this sits

<!-- html-figure: ch29-where -->
<!-- static-only -->
![Figure 29.0 — Where non-human identity governance sits: every issuer and holder of machine credentials (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: Managed device; Device management (C-31); payments-api; ledger; SPIRE server (C-22); EKS Pod Identity (C-23); Secrets management (C-27); AWS IAM / STS (C-10); IAM Roles Anywhere (C-24); CI/CD pipeline (C-33); On-prem workload; Partner system; M2M auth server (C-07).
<!-- /static-only -->

*Figure 29.0 — Where non-human identity governance sits: every issuer and holder of machine credentials (CD-6).*


Figure 29.0 highlights every place where Enterprise One issues or holds a machine credential, because NHI governance has no single component of its own: it is the record and the rules that span them. Workload credentials come from SPIRE C-22 (X.509-SVIDs and JWT-SVIDs, AF-09; Chapter 32) and travel between services over mutual TLS (AF-12, TB-4; Chapters 30, 31, 36). AWS role sessions come from STS C-10, reached by pods through EKS Pod Identity C-23 (AF-10), by on-premises servers through IAM Roles Anywhere C-24 with a private-PKI certificate (AF-11, TB-6) and by pipelines on the CI/CD platform C-33 with a per-job OIDC token (AF-14, TB-5); Chapter 33 covers all three. Partner systems hold OAuth clients at the M2M authorization server C-07 and receive sender-constrained access tokens (AF-13, TB-7; Chapter 34). Devices receive TPM-backed certificates from device management C-31 (AF-08; Chapter 31A). The secrets that cannot yet be eliminated sit in C-27 (Chapter 35). What this chapter adds is not on the diagram: the NHI records in the IGA platform C-11, built from each issuer's registrations and joined with usage telemetry from C-38 (AP-08), and the lifecycle flows LF-06 (workload onboarding), LF-07 (client registration), LF-08 (partner contract) and LF-10 (agent registration) that create and retire those records. Human identity governance (Chapters 41 and 42) supplies the certification machinery; agents (C-35, Chapters 52 and 52A) add delegation on top of a workload identity.

### 29.2.2 Before you read

- **Chapter 3** — principal taxonomy: workload, device, application, API client and agent identities.
- **Chapter 13** — OAuth clients and the client credentials grant.
- **Chapter 19** — provisioning; Chapter 41 extends lifecycle automation.
- **Chapter 22** — roles; least privilege for machine principals uses the same discipline.

### 29.2.3 Key terms

| Term | Meaning in this book |
|---|---|
| Non-human identity (NHI) | Any principal that is not a natural person: application, service account, OAuth client, API key holder, workload, CI/CD pipeline, device, agent. |
| Workload | Software running for a purpose — a process, container, function or job (Chapter 3). A workload is not a device. |
| Service account | A directory, platform or application account used by software. In Kubernetes, a namespaced API object whose tokens identify pods. |
| Application identity | The identity of an application as an OAuth client or SAML service provider — never a user identity, even when acting for a user. |
| API client | A holder of credentials (API key, client secret, private key) for an API. |
| Automation identity | An identity used by scripts, schedulers, robotic process automation and infrastructure-as-code tools. |
| CI/CD identity | The identity of a pipeline run, ideally a short-lived token issued per job by the CI platform (C-33). |
| Static credential | A credential that is valid until someone revokes it: passwords, API keys, client secrets, access keys. |
| Attested credential | A credential issued after the platform verifies properties of the workload (where it runs, what it is), not after it presents a secret. |
| Identity owner | The accountable human or team for an NHI: approves its permissions, answers its reviews, retires it. |
| NHI inventory | The authoritative register of NHIs with owner, purpose, credentials, permissions, usage and lifecycle state. |

*Table 29.1 — Non-human identity terms.*

## 29.3 Mental models

### 29.3.1 An NHI is a credential, a permission set and an owner

Every non-human identity reduces to three things: what proves it (the credential), what it may do (the permissions bound to it) and who answers for it (the owner). Incidents happen when one of the three is missing or wrong — a credential that leaks because it can be copied, permissions that exceed purpose, an owner who left. Inventory and governance are about keeping all three present and consistent for every NHI.

**Rule:** no NHI exists without a named owning team, a stated purpose and a credential type recorded in the inventory.

### 29.3.2 Prefer proving where you run to presenting what you know

A static secret proves only that the presenter has a copy. An attested credential proves something about the workload — the cluster, namespace and service account of a pod; the repository, branch and environment of a CI job; the instance a process runs on — and is issued fresh and short-lived. The ladder in Section 29.4.3 runs from secrets towards attestation; every step down the ladder removes a class of leak.

**Rule:** where a platform can attest a workload, use a platform-issued, short-lived credential instead of a stored secret (AP-04).

### 29.3.3 Lifecycle events come from deployments, not from HR

Human lifecycles are driven by hire, move and leave events from the HR system (Chapter 41). NHI lifecycles are driven by repository creation, deployments, decommissioning, contract signature and termination with a vendor, team reorganisations and credential expiry. If the NHI process is not wired to those events, NHIs accumulate: the deployment that created a role never deletes it.

**Rule:** bind every NHI's creation and deletion to the system that creates and deletes the thing it serves — the deployment pipeline, the service catalogue, the vendor contract.

### 29.3.4 One workload, one identity

Reusing an identity across workloads — one service account for a whole namespace, one API key shared by three integrations, one CI role for every repository — merges their blast radius and destroys accountability. Splitting identities costs little where credentials are attested and automated, and much where they are static, which is one more reason to automate.

**Rule:** issue one identity per workload per environment, and never share an NHI between workloads, environments or humans.

## 29.4 Mechanics

### 29.4.1 Kinds of non-human identity

| Kind | Examples at Enterprise One | Typical credential today | Target credential | Owning chapter |
|---|---|---|---|---|
| Application (OAuth client, SAML SP) | 300 internal apps registered with C-01 and C-03 | Client secret; SAML signing key | Private Key JWT or mTLS client auth; keys in KMS | 13, 14, 34 |
| Service account (directory, database) | Legacy app accounts in AD; database logins | Password, often non-expiring | Group-managed service accounts; dynamic database credentials | 18, 35 |
| Microservice | 200 services on EKS | Kubernetes SA token; shared secrets | X.509-SVID and JWT-SVID from SPIRE (C-22) | 30, 32 |
| Cloud workload | Pods, functions, instances calling AWS | Access keys (legacy); instance roles | EKS Pod Identity (C-23); IAM Roles Anywhere (C-24) | 33 |
| API client (partner) | Several hundred partner integrations | API key or client secret | Client credentials with Private Key JWT or mTLS, sender-constrained tokens (C-07) | 34 |
| CI/CD pipeline | Pipelines per repository (C-33) | Stored cloud keys and tokens | CI-issued OIDC token federated to AWS (AF-14) | 29, 33 |
| Automation | Schedulers, infrastructure as code, RPA bots | Personal or shared accounts | Dedicated workload identity per job | 29, 43 |
| Device | 17,000 managed devices | Pre-shared Wi-Fi keys; user certificates | TPM-backed device certificate (C-31) | 31A |
| Agent | Enterprise and customer agents (C-35) | — | Workload identity plus bounded delegation | 52, 52A |

*Table 29.2 — Kinds of non-human identity and their credentials.*

Two distinctions matter for design. An **application identity** is not a **workload identity**: the OAuth client "statements-portal" is one logical identity registered with the authorization server, while each of its pods is a workload with its own SVID. And a **device** is not a **workload**: a laptop's TPM-backed certificate identifies hardware (Chapter 31A), while the software running on it has its own identities.

### 29.4.2 The NHI lifecycle

The NHI lifecycle has seven stages; Figure 29.1 shows them with the Enterprise One systems that drive each.

```mermaid
flowchart LR
    R["Request<br/>owner, purpose, data, environment"] --> C["Create<br/>service catalogue, IaC, app registry"]
    C --> K["Credential<br/>attested and short-lived by default"]
    K --> A["Authorize<br/>least privilege, reviewed by owner"]
    A --> O["Operate<br/>usage telemetry to C-38 and C-29"]
    O --> V["Review<br/>owner attests; unused permissions removed"]
    V --> A
    O --> X["Retire<br/>revoke credentials, delete grants, archive record"]
    V --> X
    O -. "owner leaves or team changes" .-> V
```
<!-- html-figure: ch29-mmd-1 -->

*Figure 29.1 — The non-human identity lifecycle at Enterprise One. Creation and retirement are bound to the systems that create and delete the workload (LF-06, LF-07, LF-10); reviews feed back into authorization; owner changes trigger a review rather than orphaning the identity.*

**Request and create.** An NHI is requested as part of creating the thing it serves: a service catalogue entry (LF-06), an application registration (LF-07), an agent registration (LF-10), a partner contract (LF-08). The request records owner, purpose, environment, data classification and the target credential type. Creation is automated from the same source — infrastructure as code creates the IAM role and the EKS Pod Identity association; the service catalogue creates the SPIRE registration entry and the mesh policy.

**Credential.** The default is an attested, short-lived credential (Section 29.4.3). Any exception — a static secret for a vendor that supports nothing else — is recorded with an expiry date, a rotation period and a compensating control (IP restriction, narrow scope, monitoring).

**Authorize.** Permissions are derived from purpose and reviewed by the owner. For AWS, roles are scoped to resources and conditioned on session tags (Chapter 33); for internal APIs, scopes and mesh policies (Chapters 34 and 36).

**Operate.** Every use of an NHI credential emits telemetry — token issuance, role assumption, API calls — tagged with the NHI's inventory identifier (AP-08). Usage data is what makes the review meaningful.

**Review.** Owners attest periodically (quarterly for production, by default) that the NHI is still needed and its permissions still fit; unused permissions identified from telemetry are removed. A change of owner or team reorganisation triggers a review, not a silent transfer.

**Retire.** Decommissioning the workload revokes its credentials, deletes registration entries and role associations, removes grants in other systems (partner allowlists, database users) and archives the inventory record. Retirement is the step most often skipped — OWASP ranks improper offboarding first (NHI1:2025).

### 29.4.3 The credential ladder

| Rung | Credential | Lifetime | Copyable? | Proves | Example |
|---|---|---|---|---|---|
| 1 | Password or API key in configuration | Until revoked | Yes | Possession of a copy | Legacy integration key |
| 2 | Secret in a vault, fetched at run time | Until rotated | Yes, once fetched | Access to the vault | Secrets Manager entry (Chapter 35) |
| 3 | Rotated or dynamic secret | Hours to days | Yes, briefly | Vault authentication | Dynamic database credential |
| 4 | Asymmetric key (Private Key JWT, mTLS) | Key: months; tokens: minutes | Key: only if exported | Possession of a private key | Partner M2M client (Chapter 34) |
| 5 | Platform-attested short-lived credential | Minutes to hours | Token yes, briefly; no long-term secret | Where and what the workload is | EKS Pod Identity, SPIFFE SVID, CI OIDC token |
| 6 | Attested and sender-constrained | Minutes | Useless without the key | Attestation plus key possession | SVID-based mTLS; mTLS- or DPoP-bound tokens |

*Table 29.3 — The non-human credential ladder.*

Every rung still has a *bootstrap* problem: something must prove the workload's identity the first time. Rungs 1–3 bootstrap from a secret placed by a human or a pipeline; rungs 5–6 bootstrap from the platform — the kubelet, the CI system, the hypervisor — so the trust moves to the platform's control plane, which must itself be protected (Chapter 32's "bottom turtle").

### 29.4.4 The NHI inventory

The inventory is the control point for everything else. Its record for each NHI:

| Attribute | Purpose | Source |
|---|---|---|
| Identifier and kind | Join key across systems (SPIFFE ID, client_id, role ARN, key ID) | Issuer |
| Owner (team) and technical contact | Accountability; review routing | Service catalogue / app registry |
| Purpose and environment | Least-privilege reasoning; environment isolation | Request |
| Credential type, issuer and location | Rung on the ladder; rotation and revocation path | Issuer, secret store |
| Credential age and expiry | Detect long-lived and expiring credentials | Issuer |
| Permissions (effective) | Over-privilege detection | IAM, AS, mesh, databases (CIEM in C-11) |
| Last used, by whom, from where | Unused-identity and anomaly detection | Telemetry (C-38, CloudTrail) |
| Third parties with access | Vendor exposure | Contract register |
| Lifecycle state | Active, under review, scheduled for retirement, retired | Governance |

*Table 29.4 — NHI inventory record.*

Discovery feeds the inventory from every issuer: the IdPs' client registries, AWS IAM (roles, users with access keys, trust policies), SPIRE registration entries, Kubernetes service accounts, secret stores, CI platforms, SaaS admin consoles (connected apps and OAuth grants), and code and log scanning for credentials that are not in any store. Discovered identities without an owner go to a triage queue; after a grace period they are disabled.

### 29.4.5 Ownership and governance

Ownership belongs to a team, not a person, with a named technical contact; when the contact leaves, the HR leaver event (LF-03) re-routes ownership to the team lead and triggers a review. Governance applies the same certification machinery as human entitlements (Chapter 42) with different evidence: usage telemetry rather than manager knowledge. Three policies are absolute at Enterprise One:

1. **No human use of NHI credentials** (OWASP NHI10). Humans use their own identities with JIT elevation (Chapter 43); break-glass for a machine identity is recorded and the credential rotated afterwards.
2. **No reuse across environments** (NHI8, NHI9). Production and non-production are separate trust domains (TB-4) and separate AWS accounts (TB-5); an identity never spans them.
3. **No long-lived cloud keys** where a federated alternative exists (NHI7, AP-04): an IAM user with access keys requires a recorded exception with an expiry.

### 29.4.6 Risks: the OWASP Non-Human Identities Top 10 (2025)

| ID | Risk | Primary controls in this book |
|---|---|---|
| NHI1:2025 | Improper Offboarding | Lifecycle bound to deployments; retirement checklist (29.4.2); inventory |
| NHI2:2025 | Secret Leakage | Ladder rungs 5–6; secret scanning; vaults (Chapter 35) |
| NHI3:2025 | Vulnerable Third-Party NHI | Vendor inventory; narrow OAuth scopes; token revocation (Chapter 34) |
| NHI4:2025 | Insecure Authentication | Private Key JWT, mTLS, federation instead of secrets (Chapters 33, 34) |
| NHI5:2025 | Overprivileged NHI | Least privilege, usage-based reviews, CIEM (Chapter 42) |
| NHI6:2025 | Insecure Cloud Deployment Configurations | CI OIDC trust conditions (29.5.2, Chapter 33) |
| NHI7:2025 | Long-Lived Secrets | Short-lived credentials; rotation (Chapter 35) |
| NHI8:2025 | Environment Isolation | Separate trust domains and accounts |
| NHI9:2025 | NHI Reuse | One workload, one identity (29.3.4) |
| NHI10:2025 | Human Use of NHI | JIT for humans; detection of interactive use |

*Table 29.5 — OWASP NHI Top 10 2025 and controls.*

## 29.5 End-to-end flows

### 29.5.1 Onboarding a new microservice (LF-06)

A team adds `statements-renderer` to the service catalogue with owner `channels-team`, purpose "render PDF statements", environment production and data classification confidential. The pipeline then creates, from that one record: a SPIRE registration entry with SPIFFE ID `spiffe://prod.enterprise-one.example/ns/channels/sa/statements-renderer` and Kubernetes selectors (Chapter 32); a mesh AuthorizationPolicy allowing calls only from the statements API (Chapter 36); an IAM role with read access to one S3 prefix and an EKS Pod Identity association for the namespace and service account (Chapter 33); and the inventory record linking all four identifiers. No secret exists anywhere. When the catalogue entry is deleted, the same pipeline deletes all four and marks the record retired.

### 29.5.2 A CI/CD pipeline deploying to AWS (AF-14)

Figure 29.2 is interactive in the HTML edition; it compares credential designs against the incidents an NHI programme must survive. The pipeline case is the most common: a deployment job needs AWS permissions. With stored keys, every repository secret is a long-lived AWS credential, readable by any workflow step — including a compromised third-party action (Section 29.10.3). With OIDC federation, the job requests an ID token from the CI platform (requires the `id-token: write` permission in GitHub Actions), and AWS STS exchanges it for role credentials if the role's trust policy matches the token's claims: issuer `https://token.actions.githubusercontent.com`, audience `sts.amazonaws.com`, and a `sub` such as `repo:enterprise-one/payments-infra:environment:production`. The trust-policy condition on `sub` is the whole authorization decision: a wildcard such as `repo:enterprise-one/*` lets any workflow in any repository of the organisation assume the production role, and a repository-level wildcard such as `repo:enterprise-one/payments-infra:*` lets any branch or pull-request workflow of that repository do so — which is why the production role names the `environment` form of `sub` and the environment carries protection rules (NHI6). Chapter 33 builds and tests these trust policies (Lab 22).

<!-- html-figure: ch29-credential-models -->
<!-- static-only -->
*Figure 29.2 — Credential designs for non-human identities against six NHI incidents. Interactive in the HTML edition.*

| Incident | Static key in config | Vault-fetched secret | Attested, short-lived, federated |
|---|---|---|---|
| Credential committed to a repository | Valid until someone notices | Valid until rotated | Nothing long-lived to commit |
| Compromised build step reads the environment | All secrets exfiltrated | Secrets fetched by the job exfiltrated | Short-lived token, scoped by trust policy |
| Owning team dissolved | Orphaned, still valid | Orphaned, still valid | Retired with the deployment record |
| Third-party integration breached | Shared key valid everywhere | Rotation needed per consumer | Per-integration, revocable, scoped tokens |
| Human uses the NHI for convenience | Undetectable | Detectable at the vault | Not possible without the workload platform |
| Same identity in nonprod and prod | Leak in nonprod reaches prod | Depends on vault paths | Separate trust domains and accounts |
<!-- /static-only -->

### 29.5.3 A pipeline identity from request to retirement: a complete walkthrough

The walkthrough follows one NHI through its whole lifecycle: the identity of the pipeline that applies infrastructure changes to the production payments AWS account (AF-14). It crosses the service catalogue, the IGA platform C-11, the CI/CD platform C-33, AWS STS and IAM C-10, the logging pipeline C-38 and the SIEM C-29.

1. **Request (service catalogue; LF-06).** The payments platform team files a catalogue record: owning team `payments-platform`, a named technical contact, purpose "apply Terraform to the payments production account", environment production, target credential "CI OIDC federation" (rung 5 of Table 29.3). The record receives an inventory identifier in C-11. Nobody creates anything by hand.
2. **Create (infrastructure as code → C-10, TB-5).** The platform pipeline creates the role `payments-infra-deploy` in the production payments account. Its trust policy names the CI platform's OIDC provider and requires, with exact-match conditions, audience `sts.amazonaws.com` and `sub` = `repo:enterprise-one/payments-infra:environment:production`; its permission policy covers only the resources the repository manages, under a permission boundary. The repository's `production` environment requires approval by a second engineer of the owning team. The role ARN, provider and conditions are written back to the inventory record.
3. **Credential (C-33).** A merged change starts the deployment job, which holds the `id-token: write` permission and, once the environment approval is given, requests an ID token from the CI platform's issuer. The token is short-lived and signed by the issuer; it carries `iss`, `aud`, the environment form of `sub`, and claims identifying the repository, ref, workflow and run. No secret is read from anywhere.
4. **Exchange (C-10).** The job calls `AssumeRoleWithWebIdentity` with the token. STS validates the signature against the provider's published keys, checks issuer, audience and expiry, and evaluates the trust-policy conditions. On a match it returns temporary credentials for one role session; on any mismatch it refuses and the job fails.
5. **Use and enforcement (AWS, AZ-07).** Every API call is signed with the session credentials and evaluated by IAM against the role policy, the permission boundary and the organisation's SCPs. CloudTrail records the role assumption — including the federated provider and the token's subject — and each call made under the session.
6. **Telemetry (C-38 → C-11, C-29).** The logging pipeline joins these events to the inventory identifier through the role ARN (AP-08). C-11 updates "last used" and the record of permissions actually exercised; C-29 alerts on failed assumptions of the role and on any assumption whose subject is not the one recorded in the inventory.
7. **Review (C-11).** Each quarter the owning team receives a usage-based review: permissions granted but unused for 90 days are proposed for removal and, if accepted, removed by a change to the same infrastructure code. When the technical contact leaves, the HR leaver event (LF-03) routes ownership to the team lead and opens an out-of-cycle review.
8. **Retire.** When the repository is archived, the catalogue record moves to "retired" and the pipeline deletes the role, its trust policy and the environment, then archives the inventory record. There is no secret to rotate, because none existed.

**Failure branch — a wildcard trust policy.** Suppose step 2 had used `StringLike` with `repo:enterprise-one/*`. An attacker who compromises a third-party action used in an unrelated repository (the pattern of Section 29.10.3), in a workflow that grants `id-token: write`, can request a valid token for that repository and present it to STS. Every authentication check in step 4 passes — the token is genuine — and the role is assumed, because the authorization condition was wrong. Enterprise One stops this at three points. *Prevention:* the policy check in the infrastructure pipeline rejects web-identity trust policies without an exact `aud` condition and an exact, environment-form `sub` (Chapter 33 tests such policies in Lab 22). *Detection:* C-29's rule compares the subject in each assumption event with the repository recorded in the inventory and pages the owner on a mismatch. *Recovery:* the trust policy is corrected, which stops new assumptions; sessions already issued stay valid until they expire, so the responders also revoke active sessions for the role (IAM attaches a policy denying sessions issued before the revocation time) and use CloudTrail to scope what the sessions did (Chapter 56). With stored access keys instead of federation, the same compromise would have yielded a credential valid until someone found and rotated it.

## 29.6 Failure modes

### 29.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Rotation outage | Credential rotated in the store but consumers cached the old one | Service failures, then pressure to stop rotating | Overlapping validity (Chapter 35); consumers reload on change |
| Mass expiry | Many credentials issued together expire together | Simultaneous failures | Jittered lifetimes; automated renewal; expiry monitoring |
| Attestation dependency outage | SPIRE server, CI OIDC issuer or STS unavailable | Workloads cannot obtain credentials | HA issuers; cached credentials with remaining lifetime; regional endpoints |
| Inventory drift | Identities created outside the pipeline | Unowned NHIs | Discovery from every issuer; disable after triage grace period |
| Review fatigue | Owners rubber-stamp hundreds of NHIs | Over-privilege persists | Usage-based recommendations; review by exception |
| Deleted owner record | Team renamed or merged | Reviews route nowhere | Ownership transfer workflow triggered by HR and org events |

*Table 29.6 — Operational failure modes of NHI programmes.*

### 29.6.2 Common mistakes

- Treating service accounts as users: giving them mailboxes, interactive logon rights or MFA exemptions that become attack paths.
- One "integration" service account with broad rights shared by many systems.
- Rotating secrets without knowing every consumer, causing outages that end the rotation programme.
- Trust policies for OIDC federation with wildcards in `sub` or without an `aud` condition.
- Granting third-party SaaS integrations tenant-wide OAuth scopes and never reviewing them.
- Inventories that list identities but not owners, usage or credential age.
- Leaving NHIs out of incident response: after a breach, rotating human passwords but not the service tokens the attacker harvested.

## 29.7 Trade-offs

### 29.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Credential model per NHI | Static secret · vaulted secret · asymmetric key · attested short-lived | Attested where the platform supports it; asymmetric keys for partners and OAuth clients; vaulted secrets only for systems that support nothing else | Platform integration; issuer availability |
| Inventory approach | Spreadsheet · CMDB extension · dedicated NHI platform · built from issuers | Built from issuers into the CMDB for Enterprise One's scale; dedicated platforms where SaaS sprawl dominates | Integration with every issuer |
| Ownership unit | Individual · team · service | Team with named contact | Team directory must be maintained |
| Review cadence | Fixed periodic · usage-triggered · both | Both: quarterly for production plus triggers (owner change, unused 90 days, privilege increase) | Telemetry pipeline |
| Identity granularity | Per workload · per service · per namespace | Per workload per environment | More identities to manage (automated) |
| Third-party access | Shared API key · OAuth client per vendor · federation | OAuth client per vendor with narrow scopes and sender-constrained tokens | Vendor capability |

*Table 29.7 — Non-human identity programme decisions.*

### 29.7.2 Comparison with alternatives

Treating NHIs as a special case of human IGA (same tools, same campaigns) reuses investment but asks managers to certify identities they do not understand; dedicated NHI discovery and posture tools see more issuers and usage, but add another inventory. Enterprise One extends its IGA platform (C-11) with NHI records built from issuer discovery and usage telemetry, so that one governance process covers both populations with different evidence. Eliminating secrets entirely is the direction, not a state: legacy databases, SaaS products and partners will hold static credentials for years, and the programme's measure is the share of NHIs on rungs 5–6 of the ladder.

### 29.7.3 When not to use it

The prescriptions of this chapter have limits; applied blindly they cost more than they return.

- **Human-style certification campaigns for every NHI.** Asking owners to certify hundreds of attested workload identities whose creation and deletion are already bound to the deployment record produces rubber-stamping (Table 29.6). Use automated reconciliation between the catalogue and the issuers and review by exception (unused, ownerless, privilege increase); keep campaigns for static credentials and third-party grants, where human judgement is the control.
- **A service account for an AI agent that acts for people.** A service account records that "the agent" acted, but loses the human who delegated, the scope and duration of the delegation, and who is accountable for the outcome (Chapter 52). Give the agent its own workload identity and carry the delegation in a token that names both the person (subject) and the agent (actor), bound to one audience (AF-15, AF-16; FS-10 in Section 28.5.3).
- **OAuth client credentials as the universal machine credential.** OAuth is the right tool where a machine crosses into another administrative domain or calls an API that needs scopes and audiences — partners at C-07 (Chapter 34). Inside the runtime trust domain, X.509-SVIDs over mutual TLS (Chapters 30–32) need no authorization server; for AWS, platform federation (Chapter 33) is simpler and stronger; for pipelines, the CI platform's own token is the credential (Chapter 34).
- **Per-pod or per-replica identities.** "One workload, one identity" means one identity per workload per environment, not per process. Every replica of `payments-api` holds its own short-lived SVID, but they share one SPIFFE ID and one inventory record; separate identities per replica multiply records without adding accountability.
- **A dedicated NHI inventory beside the CMDB and the IGA platform** when the issuers are few and already integrated. Another inventory is another place to drift; build the records from the issuers into the systems that already route reviews, and add a specialist discovery product only where SaaS sprawl or acquired estates hide identities that the issuers cannot list.
- **Pretending that every vendor can be federated.** A SaaS product that accepts only an API key cannot be moved to rung 5 by policy. The honest control is a recorded exception — vaulted, rotated, IP-restricted, narrowly scoped, monitored, with an expiry date — not a federation project that will never finish.
- **Disabling discovered, unowned NHIs on sight.** Discovery finds identities whose consumers are unknown; disabling them immediately causes outages that end the programme. Observe usage, attempt to find the owner through the systems it touches, and disable after the triage grace period (Section 29.4.4).

## 29.8 Production reality

### 29.8.1 Architecture at Enterprise One

- **Issuers:** SPIRE (C-22) for microservices and agents; EKS Pod Identity and IRSA (C-23) and IAM Roles Anywhere (C-24) for AWS access; the CI platform's OIDC issuer (C-33) for pipelines; the M2M authorization server (C-07) for partner and internal API clients; the private PKI (C-25) and UEM (C-31) for devices.
- **Inventory:** NHI records in the IGA platform (C-11), assembled nightly and on change from each issuer, AWS IAM, Kubernetes, SaaS connected-app lists and secret stores (C-27); each record joined with usage from C-38 and CloudTrail.
- **Policy:** AP-04 (no long-lived workload credentials where attestation exists), AP-11 (agents are principals with bounded delegation), one identity per workload per environment, no human use of NHIs.
- **Risk register:** R-06 (leaked workload or CI secrets) and R-11 (incomplete deprovisioning of workloads and partners) are owned by this programme.

### 29.8.2 Operations, monitoring and performance

Programme metrics: share of NHIs by credential rung; NHIs without owner; credentials older than policy; unused NHIs (no use in 90 days); NHIs with permissions unused in 90 days; third-party integrations with tenant-wide scopes; mean time to revoke an NHI credential after a leak report. Detections: an NHI credential used from a new network or ASN; interactive logon with a service account; role assumption by a CI token from an unexpected repository or branch; bursts of API enumeration by an integration; secret-scanning hits in code, logs and tickets. The issuers' availability is a production dependency: SPIRE, STS and the CI OIDC issuer are monitored with the same objectives as the workloads they serve.

## 29.9 Security

| Category | Content |
|---|---|
| Assets | NHI credentials and signing keys; trust policies and registration entries; the inventory; issuer control planes |
| Threat actors | External attackers harvesting secrets from code, CI and SaaS; compromised suppliers and third-party integrations; insiders using machine credentials to evade attribution |
| Entry points | Repositories, CI logs and environments, container images, SaaS connected apps, metadata services, secret stores |
| Trust boundaries | TB-4 (runtime trust domains), TB-5 (AWS account boundaries), TB-7 (partners), TB-9 (key custody) |
| Attack scenarios | Leaked static secret reused (Spoofing); compromised build step exfiltrates environment secrets (Information disclosure); wildcard OIDC trust lets another repository assume a role (Elevation of privilege); orphaned NHI used after its owner left (Elevation); human uses NHI to avoid audit (Repudiation) |
| Preventive controls | Attested short-lived credentials; one identity per workload; trust-policy conditions; scoped third-party grants; inventory with owners |
| Detective controls | Secret scanning; anomalous NHI use; unused and ownerless NHI reports; interactive use of service accounts (Chapter 53) |
| Recovery | Revoke and rotate NHI credentials by inventory query; disable trust relationships; replay telemetry to scope access (Chapter 56) |

*Table 29.8 — Non-human identity threat model.*

The common thread in NHI incidents is that the credential outlived its purpose or its secrecy. Attackers who obtain one machine credential search the data it reaches for more — GTIG reported the Salesloft Drift actor searching stolen Salesforce data for AWS keys and Snowflake tokens (Chapter 34) — so a single long-lived secret becomes a chain.

## 29.10 Practice

### 29.10.1 Practical implementation

This chapter has no dedicated laboratory. The mechanisms are built in the Part V labs: mTLS with a private CA (Labs 19, 20), SPIRE-style attestation and SVIDs (Lab 21), cloud workload federation trust policies (Lab 22), SVID mTLS with transaction tokens (Lab 23), mesh policies (Lab 24), rotation (Lab 25), M2M OAuth (Labs 17, 18) and TPM-backed device identity with EAP-TLS (Lab 36).

### 29.10.2 Exercises

1. Design the NHI inventory schema for Enterprise One as a JSON Schema, including the attributes of Table 29.4 and lifecycle states, and write three example records (a microservice, a partner client, a CI pipeline).
2. Write a discovery script outline that lists, for one AWS account, IAM users with access keys and their last-used dates, and roles whose trust policies allow `sts:AssumeRoleWithWebIdentity` without an `aud` condition.
3. For each OWASP NHI Top 10 entry, name one detective control and the telemetry source it needs.
4. Write the retirement checklist for a decommissioned microservice, listing every system in Section 29.5.1 that must change.
5. Draft the exception process for a vendor that supports only static API keys: required compensating controls, maximum duration, and review trigger.

### 29.10.3 Investigation

In March 2025 the widely used GitHub Action `tj-actions/changed-files` was compromised (CVE-2025-30066). CISA's alert states that affected use falls between 12 March 2025 00:00 UTC and 15 March 2025 12:00 UTC, that the compromise enabled disclosure of secrets including access keys, GitHub personal access tokens, npm tokens and private RSA keys, that secrets may appear as a double-encoded base64 payload, and that the related compromise of `reviewdog/action-setup@v1` (CVE-2025-30154, 11 March 2025) potentially enabled it; the action was patched in v46.0.1. Analyse: which NHIs were exposed and on which rung of the credential ladder they sat; why pipelines using OIDC federation to cloud providers had less to lose than pipelines with stored keys; what an NHI inventory would need to contain to answer "which secrets must we rotate?" within an hour; why the guidance is to rotate *every* identified secret rather than only those known to be exfiltrated; and how pinning third-party actions to a full commit SHA (a common practice, not stated in the CISA alert) changes the trust relationship with a supplier.

### 29.10.4 Architecture challenge

Enterprise One acquires a smaller bank with 400 service accounts in its own Active Directory, 60 SaaS integrations using API keys, 30 IAM users with access keys and no inventory. Design the 12-month programme to bring these NHIs into Enterprise One's model: discovery order, triage rules for unowned identities, which credentials to federate first, how to avoid outages while rotating unknown consumers, the trust boundary between the two estates during migration, and the metrics that tell the board the risk is falling.

### 29.10.5 Review questions

1. Why does the human joiner-mover-leaver process not manage non-human identities?
2. What three elements does every NHI reduce to, and what goes wrong when each is missing?
3. Explain the credential ladder and the bootstrap problem at each rung.
4. Which attributes must an NHI inventory record hold to support rotation after a leak?
5. Why is a wildcard in a CI OIDC trust policy's `sub` condition an authorization failure, not an authentication failure?
6. Name four OWASP NHI Top 10 risks and a control for each.

## Key takeaways

- Non-human identities outnumber humans; each is a credential, a permission set and an owner, and all three must be present.
- NHI lifecycles are driven by deployments, registrations and contracts; bind creation and retirement to those systems.
- Move NHIs down the credential ladder: from copyable secrets to attested, short-lived and sender-constrained credentials.
- One identity per workload per environment; never shared, never used by humans.
- The inventory — with owner, credential, permissions and usage — is the control point for review, rotation and incident response.

## Further reading

- OWASP, *Non-Human Identities Top 10 — 2025* — each risk with examples and mitigations.
- IETF WIMSE, *Workload Identity Practices* (draft-ietf-wimse-workload-identity-practices) — a survey of how platforms issue workload credentials.
- NIST IR 8587 — token and assertion protection, including short-lived workload credentials and signing-key management.
- CircleCI, *CircleCI incident report for January 4, 2023 security incident* — an NHI-scale rotation exercise (Chapter 35).

## Official references

- OWASP, *Non-Human Identities Top 10 — 2025*, accessed 2026-11-23 [OWASP-NHI-2025].
- IETF, *Workload Identity in a Multi System Environment (WIMSE) Architecture*, draft-ietf-wimse-arch-09, Internet-Draft (WG), 16 Nov 2026, work in progress [I-D.wimse-arch].
- IETF, *Workload Identity Practices*, draft-ietf-wimse-workload-identity-practices-08, Internet-Draft (WG), intended Informational, 30 Oct 2026, work in progress [I-D.wimse-workload-identity-practices].
- NIST IR 8587, *Protecting Tokens and Assertions from Forgery, Theft, and Misuse*, NIST Final, September 2026 [NIST-IR-8587].
- IETF RFC 6749, *The OAuth 2.0 Authorization Framework*, §4.4, Proposed Standard, October 2012 [RFC6749].
- GitHub Docs, *OpenID Connect reference* (Actions OIDC token claims), accessed 2026-11-23 [GITHUB-ACTIONS-OIDC].
- CISA, *Supply Chain Compromise of Third-Party GitHub Action, tj-actions/changed-files (CVE-2025-30066)*, 18 March 2025 [INC-2025-TJ-ACTIONS].
- CNCF, *SPIFFE and SPIRE Projects Graduate from Cloud Native Computing Foundation Incubator*, 20 September 2022 [CNCF-SPIFFE-GRAD].
