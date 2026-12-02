# LABORATORY STRATEGY — Identity Engineering

**Deliverable D · Status:** PROPOSED (Phase 1) · **Version:** 0.1.0 · **Date:** 2026-11-12

This document defines the software, versions, environments, repository structure and chapter mapping for every laboratory in the book. It implements §9 of the authoring instruction.

---

## 1. Principles

1. **Local first.** Every laboratory that does not inherently require a cloud provider runs on a single workstation using containers, and Kubernetes labs run in local `kind` clusters. Cloud laboratories are clearly marked, costed and torn down.
2. **One shared foundation.** Labs build on a common base stack (§3.2) so that the reader sets up the IdP, local certificate authority, DNS and telemetry once.
3. **Reproducible.** Every version is pinned; every lab has an automated validation script; CI rebuilds labs from a clean checkout.
4. **Secure by default.** TLS everywhere, including locally, using the lab CA. No real credentials; secrets are generated at `make init` time and never committed.
5. **Protocol-visible.** Each lab exposes the protocol messages (HTTP traces, decoded tokens, certificate dumps) so the reader can compare them with the chapter's message examples.
6. **Safe offensive content.** Attack demonstrations run only in an isolated lab network against lab-owned targets (§9).
7. **Portable.** Linux, macOS (Apple silicon and Intel) and Windows with WSL2 are supported; images are multi-architecture.

---

## 2. Required software and versions

Versions below are the **baseline pins as of 2026-11-12**. "✔" means the current release line was verified on that date (`RESEARCH_REGISTER.md` §2); "pin at build" means the exact version is fixed when the first lab using it is built and recorded here. Pins are reviewed at the start of each writing wave; a version bump requires re-running every affected lab.

### 2.1 Workstation and tooling

| Software | Baseline | Notes |
|---|---|---|
| Container runtime | Docker Engine / Docker Desktop, or Podman — pin at build | Compose v2 syntax; rootless supported where possible |
| `kind` | Pin at build | Local Kubernetes clusters |
| Kubernetes (lab clusters) | **1.35.x** | Chosen to remain inside both upstream support and Amazon EKS standard support during authoring; upstream latest is 1.37 ✔ |
| `kubectl` | Matching cluster minor ±1 | — |
| Helm | Current major — pin at build | — |
| Terraform | **1.16.x** ✔ | OpenTofu compatibility noted where tested (decision D6) |
| Terraform AWS provider | **6.x** ✔ | Pinned per module |
| AWS CLI | v2 — pin at build | — |
| OpenSSL | 3.5 or later — pin at build | 3.5 adds ML-KEM, ML-DSA and SLH-DSA (needed for Lab 41) — verify at build |
| `step` CLI and `step-ca` | Pin at build | Local certificate authority |
| `jq`, `jwt` decoding tools, `curl`, `httpie` | Current | Protocol inspection |
| Make | GNU Make 4.x | Every lab exposes `make init`, `make up`, `make validate`, `make down`, `make clean` |
| Browsers | Chromium-based and Firefox, current stable | WebAuthn labs use browser virtual authenticators; a hardware security key is optional |
| Mermaid CLI | Pin at build | Diagram rendering (publication pipeline) |

### 2.2 Languages and frameworks

| Software | Baseline | Notes |
|---|---|---|
| Java | **25 (LTS)** | Supported by Spring Boot 4 ✔ |
| Spring Boot | **4.1.x** ✔ (4.2 if released before the first Java lab is built) | Spring Framework 7, Spring Security 7 |
| Spring Authorization Server | Version aligned with Spring Boot — pin at build | Used in Ch 13–15 |
| Java JOSE / WebAuthn libraries | Nimbus JOSE + JWT; a maintained WebAuthn server library — pin at build | — |
| Go | Current stable — pin at build | SPIFFE examples use `go-spiffe` |
| Python | 3.13 or later — pin at build | Detection scripts, agents, MCP servers |
| MCP SDKs | SDK versions implementing protocol revision **2026-07-28** ✔ — pin at build | Ch 52A |

### 2.3 Identity, authorization and platform components

| Software | Baseline | Used by |
|---|---|---|
| Keycloak | **26.8.x** ✔ | Labs 01–09, 17, 31, 46, 48, 50, 51 |
| PostgreSQL | Current major — pin at build | Keycloak, SCIM service |
| Mailpit (mail capture) | Pin at build | Email OTP, recovery flows |
| Open Policy Agent | **1.x** (monthly; 1.20+ at research date) ✔ | Labs 11, 13, 15, 16, 27, 29 |
| Cedar (CLI and SDK) | **4.x** ✔ | Lab 14 |
| OpenFGA | Pin at build | Lab 12 |
| SPIRE | **1.15.x** ✔ (1.16.0 released by Nov 2026, register C32-01); Labs 21/23 use a teaching model + py-spiffe 0.4.0 | Labs 21, 23, 24, 30, 33, 42 |
| Istio | **1.31.x** ✔ | Labs 24, 30, 42 |
| cert-manager | Pin at build | Labs 25, 42 |
| External Secrets Operator | Pin at build | Labs 25, 42 |
| HashiCorp Vault (or OpenBao) | Pin at build (decision D5) | Labs 25, 47 |
| Envoy / oauth2-proxy | Pin at build | Labs 16, 26 |
| Samba AD DC | 4.x — pin at build | Labs 49, 43 |
| FreeRADIUS | 3.2.5 + eapoltest 2.10 (Ubuntu 24.04 packages, 2026-11-23) | Lab 36 |
| Software TPM (`swtpm`) and `tpm2-tools` | swtpm 0.7.3, tpm2-tools 5.6, tpm2-openssl 1.2.0 (Ubuntu 24.04 packages, 2026-11-23) | Lab 36 |
| OpenTelemetry Collector | Pin at build | Labs 35, 44 |
| Prometheus / Grafana | Pin at build | Observability across labs |
| OpenSearch (open-source SIEM substitute) | Pin at build | Labs 35, 44 |

### 2.4 Cloud services (AWS)

Amazon EKS (Kubernetes 1.35 in the lab account unless retired), IAM, STS, IAM Identity Center, IAM Roles Anywhere, EKS Pod Identity, AWS KMS, AWS Secrets Manager, AWS Private CA (optional, costed), CloudTrail, Security Hub, Amazon Verified Permissions (optional, Cedar comparison).

---

## 3. Local development environment

### 3.1 Host requirements

| Resource | Minimum | Recommended |
|---|---|---|
| CPU | 4 cores | 8 cores |
| Memory | 16 GB | 32 GB (multi-cluster labs 24, 30, 42) |
| Disk | 60 GB free | 120 GB |
| OS | Linux, macOS 14+, Windows 11 with WSL2 | — |

### 3.2 Base stack (`labs/_base/`)

The base stack is started once with `make base-up` and reused by most labs.

```mermaid
flowchart LR
    subgraph HOST["Workstation"]
        DNS["Local DNS<br/>*.enterprise-one.test"]
        subgraph NET["Docker network e1-lab"]
            PROXY["Envoy edge proxy<br/>TLS termination"]
            KC["Keycloak<br/>idp.enterprise-one.test"]
            PG["PostgreSQL"]
            CA["step-ca<br/>ca.enterprise-one.test"]
            MAIL["Mailpit<br/>mail.enterprise-one.test"]
            OTEL["OpenTelemetry Collector"]
        end
        KIND["kind clusters<br/>(Kubernetes labs)"]
    end
    DNS --> PROXY
    PROXY --> KC
    KC --> PG
    KC --> MAIL
    CA -. "issues TLS certs" .-> PROXY
    CA -. "issues TLS certs" .-> KC
    KC --> OTEL
    KIND --> OTEL
```

*Figure D.1 — Local base stack.*

| Element | Convention |
|---|---|
| Domain | `*.enterprise-one.test` (reserved `.test` TLD, RFC 6761) resolved to `127.0.0.1` by a local resolver or a generated hosts file |
| Certificates | Root and intermediate generated by `make init` into `labs/_base/.pki/` (git-ignored); root installed into the OS and browser trust stores with explicit consent; removal documented in cleanup |
| Secrets | Generated into `labs/_base/.env` (git-ignored) by `make init`; `.env.example` committed with placeholder values only |
| Networks | Each lab joins `e1-lab`; attack labs use an additional isolated network with no egress (§9) |
| Telemetry | All components export logs and traces to the collector; protocol traces are viewable per lab |

### 3.3 Lab profiles

Each lab enables only the services it needs, using Compose profiles or per-lab Compose files that extend the base stack. Kubernetes labs create clusters with a lab-specific `kind` configuration and tear them down in cleanup.

---

## 4. Kubernetes environment

| Cluster (kind) | Purpose | Labs |
|---|---|---|
| `e1-prod-a` | Primary workload cluster; SPIRE server, Istio | 21, 23, 24, 25, 30, 33, 34, 40, 42 |
| `e1-prod-b` | Second cluster for multi-cluster identity and trust-domain federation | 24, 30, 42 |
| `e1-nonprod` | Separate trust domain (`nonprod.enterprise-one.test`) for federation and isolation exercises | 21, 42 |

Standard add-ons installed by `make k8s-addons`: local registry, metrics server, cert-manager, SPIRE (server + agent DaemonSet + controller manager), Istio (configured to use SPIRE-issued identities in labs 24, 30 and 42), External Secrets Operator, OPA (as Envoy external authorization service), Prometheus and Grafana.

Kubernetes manifests follow `EDITORIAL_GUIDELINES.md` §10 (no `latest` tags, explicit `securityContext`, least-privilege RBAC).

---

## 5. AWS environment

### 5.1 Account structure for labs

Cloud labs run in a **dedicated sandbox account** (or accounts) inside an AWS Organization, in a "Book Labs" organizational unit. Readers without an organization can use a standalone account, with the same guardrails applied as IAM policies where SCPs are unavailable.

| Guardrail | Mechanism |
|---|---|
| Restrict Regions to the lab Region(s) | Service control policy |
| Deny creation of IAM users with long-lived access keys | SCP / IAM policy; human access via IAM Identity Center |
| Protect CloudTrail and log buckets | SCP |
| Budget alarms at low thresholds | AWS Budgets (configured by `terraform/labs-bootstrap`) |
| Mandatory tags `book=identity-engineering`, `lab=<id>` | Tag policy + Terraform default tags |
| Automatic expiry | Scheduled teardown check flags resources older than 24 hours |

### 5.2 Terraform conventions

- Bootstrap module (`terraform/labs-bootstrap`) creates the state bucket (S3 with native lock file), budget, CloudTrail check and an IAM Identity Center permission set for labs.
- Each cloud lab has its own root module with pinned providers and a `make destroy` target followed by a verification script that lists any tagged resources remaining.
- No credentials in code or state outputs; sensitive outputs are marked `sensitive`.

### 5.3 Cost transparency

Each cloud lab states an estimated cost per hour of running time (for example, the EKS control plane is billed per cluster-hour) and the expected total for completing the lab, recalculated at build time from the AWS pricing pages.

| Cloud lab | Main billable resources |
|---|---|
| 22 — EKS workload identity | EKS control plane, small node group |
| 42 — Cloud-native reference deployment | EKS (two clusters), NAT, load balancers, KMS keys, Secrets Manager |
| Optional parts of 25, 33, 58 exercises | Secrets Manager, KMS, IAM Roles Anywhere, Private CA (if chosen) |

---

## 6. Code repository structure

```text
identity-engineering/
├── labs/
│   ├── LAB_STRATEGY.md
│   ├── _base/                      Base stack (compose, DNS, PKI, collector)
│   ├── _shared/                    Shared scripts: validation helpers, token decoder, trace viewer
│   └── lab-NN-<slug>/
│       ├── README.md               The lab text (all 13 required sections)
│       ├── Makefile                init, up, validate, down, clean
│       ├── compose.yaml            Local services (if any)
│       ├── k8s/                    Manifests / Helm values (if any)
│       ├── terraform/              Cloud resources (if any)
│       ├── src/                    Lab-specific code (or references into /code)
│       ├── expected/               Expected output samples (sanitized)
│       └── tests/validate.sh       Automated validation; exits non-zero on failure
├── code/
│   ├── java/                       Maven multi-module: e1-common, e1-resource-server, e1-bff, e1-scim, …
│   ├── go/                         Go modules: spiffe examples, token tools, ssf receiver, …
│   └── python/                     Packages: detections, agents, mcp-server, vc-wallet-sim, …
├── terraform/
│   ├── modules/                    Reusable modules (eks-identity, iam-roles-anywhere, kms, …)
│   ├── labs-bootstrap/
│   └── reference/                  Chapter 59 reference implementation
└── kubernetes/
    ├── base/                       Add-on configuration
    └── reference/                  Chapter 59 manifests
```

**CI** (per pull request): formatting and lint (Java, Go, Python, Terraform, Kubernetes manifests, Rego, Cedar), unit tests, policy tests, `terraform validate` and plan against a mock backend, and a nightly job that runs every local lab's `make up validate down` in a clean runner. Cloud labs run on demand.

---

## 7. Laboratory template

Every lab README contains the sections required by §9 of the authoring instruction, in this order:

1. **Objective** — what the reader will be able to demonstrate.
2. **Prerequisites** — chapters, prior labs, base stack.
3. **Architecture** — Mermaid diagram with Enterprise One component IDs.
4. **Required software** — with versions from §2.
5. **Directory structure**.
6. **Complete configuration** — every file needed, shown or referenced.
7. **Source code** — complete; nothing left as an exercise unless the step is labelled as an exercise.
8. **Commands** — in order, copy-pasteable.
9. **Expected output** — sanitized samples, including decoded tokens and protocol traces.
10. **Validation** — `make validate`, plus what it checks.
11. **Security checks** — negative tests that must fail (for example, replayed DPoP proof rejected, wrong audience rejected, expired SVID rejected).
12. **Troubleshooting** — common failure symptoms and fixes.
13. **Cleanup** — `make down` / `make clean` / `make destroy`, and how to verify nothing remains (including removal of the lab root CA from trust stores when the reader finishes the book).

---

## 8. Lab-to-chapter mapping

Labs 01–35 are the mandatory laboratories of §9 of the authoring instruction. Labs 36–51 are added so that every Part has hands-on work and every supplementary chapter has a lab. "Env": **L** = local containers, **K** = local Kubernetes (kind), **A** = AWS.

| Lab | Title | Chapter(s) | Env | Builds on | Key components |
|---|---|---|---|---|---|
| 01 | Build an identity provider using Keycloak | 4 | L | Base | Keycloak, PostgreSQL, realm-as-code |
| 02 | Implement password authentication (Argon2id, breached-password screening) | 6 | L | 01 | Keycloak password policy, Spring Security encoders |
| 03 | Implement MFA (TOTP, push with number matching simulated, step-up) | 7 | L | 01 | Keycloak OTP, RFC 9470 challenge |
| 04 | Implement passkey registration and login | 8 | L | 01 | WebAuthn RP (Java), virtual authenticators |
| 05 | OAuth authorization code flow with PKCE (+ hardening: PAR, DPoP, RFC 9207) | 13, 14 | L | 01 | Spring Authorization Server or Keycloak; Java client and RS |
| 06 | OpenID Connect login (RP in Java and Go; back-channel logout) | 16 | L | 05 | ID token validation, JWKS caching |
| 07 | SAML SSO (SP-initiated and IdP-initiated; signature validation) | 12 | L | 01 | Spring Security SAML2 SP, Keycloak SAML IdP |
| 08 | Configure enterprise federation (broker with two upstream IdPs, home realm discovery) | 17 | L | 06, 07 | Keycloak brokering |
| 09 | Secure session management (cookies, renewal, revocation, distributed logout) | 10 | L | 06 | Spring Session, Redis |
| 10 | Build RBAC authorization (hierarchies, SoD constraint) | 22 | L | 06 | Spring Security, IdP groups |
| 11 | Implement ABAC | 23 | L | 10 | OPA |
| 12 | Build a ReBAC model | 24 | L | — | OpenFGA |
| 13 | Implement OPA and Rego (with policy tests) | 26 | L | 11 | OPA, Regal lint |
| 14 | Implement Cedar authorization (with schema validation) | 26 | L | 13 | Cedar CLI/SDK |
| 15 | Build a centralized policy decision service (AuthZEN interface) | 27 | L | 13, 14 | PDP service, decision logs |
| 16 | Implement fine-grained API authorization | 45 | L | 15 | Envoy gateway, ext_authz, RS |
| 17 | Implement client credentials OAuth | 34 | L | 05 | M2M client, AS |
| 18 | Implement Private Key JWT client authentication | 34 (introduced in 14) | L | 17 | JWKS-registered client |
| 19 | Implement mTLS between services | 31 | L | Base | step-ca, Java/Go services |
| 20 | Build a certificate authority laboratory (root, intermediate, CRL, OCSP) | 31 | L | Base | step-ca or OpenSSL CA |
| 21 | Implement SPIFFE/SPIRE (attestation, X.509- and JWT-SVIDs, federation) | 32 | K | 20 | SPIRE, go-spiffe |
| 22 | Implement AWS EKS workload identity (EKS Pod Identity and IRSA) | 33 | A | — | EKS, IAM, Terraform |
| 23 | Implement service-to-service authentication (SVID mTLS + token propagation) | 30 | K | 21 | SPIRE, services |
| 24 | Configure Istio strict mTLS (with SPIRE identities, multi-cluster) | 36 | K | 21 | Istio |
| 25 | Implement automated certificate rotation (cert-manager, Vault, ESO) | 35 | K | 20 | cert-manager, Vault/OpenBao, ESO |
| 26 | Implement an identity-aware API gateway / access proxy | 39 | L | 06 | Envoy + OIDC, oauth2-proxy |
| 27 | Implement workload authorization (PE/PA/PEP mapping) | 38 | K | 15, 23 | OPA, mesh |
| 28 | Implement device-aware access policies | 40 | L | 26, 36 | Posture signal → PDP |
| 29 | Implement dynamic authorization (risk-driven session re-evaluation) | 40 | L | 15, 28 | PDP, risk signals |
| 30 | Implement service mesh Zero Trust (default deny, identity-based policies) | 39 | K | 24 | Istio AuthorizationPolicy |
| 31 | Implement OpenID Federation (trust anchor, intermediate, leaf, trust marks) | 20 | L | 06 | Federation entity statements |
| 32 | Implement verifiable credential issuance and verification (OpenID4VCI, OpenID4VP, SD-JWT VC, status list; DID resolution part A) | 50, 49 | L | 05 | Issuer, wallet simulator, verifier |
| 33 | Implement secure AI agent identity | 52 | K | 21 | Agent with SVID |
| 34 | Implement delegated agent authorization (token exchange with actor claims) | 52 | K | 33, 50 | Token exchange service, PDP |
| 35 | Build identity threat detection | 53 | L | 44 | Detection rules over identity telemetry |
| 36 | Device identity and attestation (TPM-backed certificate, EAP-TLS) | 31A | L | 20 | swtpm, FreeRADIUS, EST |
| 37 | Cryptographic workbench for identity engineers | 4A | L | — | Python/Java crypto APIs |
| 38 | JWT and JOSE: build, validate and break | 12A | L | — | Three-language JOSE examples; deliberately vulnerable validator |
| 39 | Shared Signals: transmitter, receiver, CAEP session revocation | 40A | L | 06 | SSF implementation |
| 40 | Securing an MCP server and gateway | 52A | K | 34 | MCP SDK, RFC 9728 metadata, gateway PEP |
| 41 | Post-quantum hybrid TLS and an ML-DSA test PKI | 60A | L | 20 | OpenSSL 3.5+, hybrid groups |
| 42 | Cloud-native identity reference deployment with Terraform | 59 | A (+K rehearsal) | 21–25 | EKS, SPIRE, Istio, ESO, cert-manager, OPA |
| 43 | Safe identity attack range (spraying, Kerberoasting, token replay, JWT attacks, OAuth redirect abuse) | 54 | L (isolated) | 49, 05, 38 | Isolated network, lab targets only |
| 44 | Identity telemetry pipeline (common event schema, CloudTrail sample ingestion) | 55 | L | Base | OpenTelemetry, OpenSearch |
| 45 | Signing-key compromise and IdP recovery drill | 56, 60 | L | 06, 39 | Key rotation, JWKS cache behaviour, session revocation |
| 46 | Joiner-mover-leaver automation with SCIM | 41, 19 | L | 01 | SCIM 2.0 server, HR simulator |
| 47 | Just-in-time privileged access with session recording | 43 | L | 01, 25 | JIT workflow, Vault/OpenBao, recorded SSH |
| 48 | SPA with Backend-for-Frontend (RFC 10017) | 46 | L | 05, 09 | BFF (Spring), SPA |
| 49 | Legacy directory lab: Kerberos and LDAP with Samba AD | 18, 44 | L | Base | Samba AD DC, Kerberos clients |
| 50 | Token exchange and cross-domain identity chaining | 15 | L | 05 | Two authorization servers, RFC 8693 + RFC 7523 |
| 51 | Multi-tenant identity and tenant-scoped authorization | 48 | L | 08, 12 | Keycloak organizations/realms, OpenFGA |

Chapters without a dedicated lab (for example 1–3, 5, 9, 11, 21, 25, 28, 29, 37, 42, 47, 57, 58, 61–64) include **exercises** that extend existing labs or are design exercises (architecture reviews, ADR writing, threat modelling).

---

## 9. Safety rules for attack demonstrations

- Attack labs (38 vulnerable validator, 43 attack range, parts of 07, 12A and 54 exercises) run only on an isolated Docker network with **no external egress** and only against lab-owned services.
- Deliberately vulnerable components are labelled in code and README, excluded from the reference implementation, and never published as images.
- No phishing infrastructure targeting real domains, no real credential corpora, no techniques against third-party services. Credential-stuffing demonstrations use a generated synthetic corpus.
- Each attack step is paired with the detection (Ch 53) and the preventive control (owning chapter) that defeats it; validation asserts that the defended configuration blocks the attack.

---

## 10. Validation, acceptance and maintenance

- A lab is accepted when it passes the lab acceptance checklist in `QUALITY_CHECKLIST.md`, including a clean-environment run by someone (or an independent agent) other than its author.
- `tests/validate.sh` checks both positive paths (the flow works) and the negative security checks of §7 item 11.
- Pins in §2 are re-verified at the start of each writing wave; changes are logged in the change log below and affected labs are re-run.

| Date | Change |
|---|---|
| 2026-11-12 | Baseline strategy, version pins and 51-lab mapping created. |


## Recorded deviations (2026-11-13)

| Lab | Principle or acceptance item | Deviation | Closure |
|---|---|---|---|
| 01 | Principle 4: TLS everywhere, including locally | Runs over plain HTTP on the loopback interface | Move to the shared TLS base stack before publication |
| 01 | Acceptance: runs locally in containers | Container path (`make up`) written but not executed in the authoring environment (no container runtime); distribution path validated | Execute the compose path before Chapter 4 is marked COMPLETE |
| 10 | Spring Security + IdP groups | Python teaching engine following INCITS 359 components | Implement in Spring Security when the Java lab track is built |
| 11 | OPA (as planned) | None for the engine (real OPA v1.22.4); PEP is Python and calls `opa eval` per decision | — |
| 12 | OpenFGA server | Real OpenFGA engine via the CLI's embedded `fga model test`; consistency tokens shown with a labelled Python teaching model | Run against an OpenFGA server when containers are available |
| 13 | OPA + Regal lint | Regal not used; `opa check --strict` and `opa fmt` instead | Add Regal to CI |
| 14 | Cedar CLI and SDK | cedarpy (Python bindings to the Rust Cedar engine) instead of the CLI | — |
| 15 | PDP service | Python teaching service over loopback HTTP, illustrative PEP credentials, not AuthZEN-conformance-tested | mTLS/workload identity in Chapter 30 labs |
| 17 | Keycloak M2M realm | Python teaching AS (Lab 05 → Lab 18 → Lab 17) over real HTTPS with optional client certificates | Repeat against a Keycloak client-credentials realm when containers are available |
| 18 | Separate Private Key JWT lab | Extends Lab 05 (subclass) instead of duplicating its verifier; adds jwks_uri cache, rollover, bounded refresh, expiring replay cache | — |
| 19, 20 | step-ca and Java/Go services | Python `cryptography` CA and Python TLS services; validation cross-checked with `openssl verify`/`openssl ocsp`; real TLS 1.3 | Repeat with step-ca when release downloads are possible |
| 21 | SPIRE on kind | Labelled teaching model: real Unix-socket Workload API with SO_PEERCRED attestation; SVIDs validated with py-spiffe 0.4.0; JSON lines instead of gRPC; join token only | Run with SPIRE 1.15/1.16 binaries (join_token + unix attestors), then on kind |
| 22 | EKS cluster, terraform apply | Terraform parsed with python-hcl2, linted and evaluated with a teaching IAM-subset evaluator; terraform binary and AWS account unavailable | `make validate` and `terraform plan` in the Sandbox OU |
| 23 | SPIRE on Kubernetes, HTTP services | SVIDs from Lab 21's model; JSON lines over real TLS 1.3; TTS requester passed as an argument | With Lab 21's closure |
| 24 | Istio clusters with SPIRE, multi-cluster | Manifests validated by a checker; requests evaluated by a labelled teaching model of Istio's documented semantics | Apply to an Istio 1.32 cluster (Lab 42) |
| 25 | cert-manager, Vault/OpenBao, ESO | Rotation logic implemented in Python; trust-bundle rollover exercised over real TLS | Repeat with the tools on a cluster (Lab 42) |
| 36 | swtpm, FreeRADIUS, EST | Real swtpm 0.7.3, tpm2-tools 5.6, tpm2-openssl 1.2.0, FreeRADIUS 3.2.5, eapol_test 2.10; EK pre-registered (no EK certificate chain); attestation endpoint outside RFC 7030 (labelled); EAP-TLS supplicant with a software key (wpa_supplicant's TPM engine path failed) | Validate EK certificates; supplicant with OpenSSL provider support |
| 26 | Envoy + OIDC filter or oauth2-proxy | Python identity-aware proxy over real TLS 1.3 with client certificates; bearer ID token instead of the OIDC redirect flow; illustrative IdP key and inventory | Repeat with Envoy/oauth2-proxy and Lab 01's Keycloak when binaries can be fetched |
| 27 | Kubernetes, OPA and mesh (K) | PE is the real OPA binary (Rego trust algorithm); PA, PEP and data sources are in-process Python teaching code | Deploy PE/PA/PEP as services on Lab 42's cluster |
| 28 | Posture from Labs 26/36 into a PDP | Real OPA policy; illustrative device inventory stands for UEM and Lab 36's attestation result | Feed from a UEM API and Lab 36 |
| 29 | Lab 15 PDP with risk signals | Re-uses Lab 28's policy (real OPA) in an in-process resource server; CAEP-shaped dictionaries instead of SETs | Consume Lab 39's SETs over HTTPS |
| 30 | Istio AuthorizationPolicy on a cluster (K) | Generated manifests checked with Lab 24's checker and evaluated with Lab 24's teaching model; NetworkPolicy teaching evaluator | Apply to an Istio 1.32 cluster (Lab 42) |
| 39 | SSF implementation with Lab 06's RP | Python transmitter and receiver over real TLS 1.3 with ES256 SETs; no PUT, no OAuth for management, synchronous delivery | Interoperability test against a vendor SSF transmitter |
| 46 (Ch 41 extension) | JML automation with approvals, reviews and retention | Lifecycle engine in-process over Lab 46's SCIM provider; approvals as method calls, no workflow engine | With Lab 01's Keycloak and an HR simulator over HTTP |
| 47 | Vault/OpenBao and recorded SSH | Python teaching PAM: AES-256-GCM vault under an in-memory key, real PTY sessions recorded as hash-chained, signed asciicast v2; in-memory target | Repeat with OpenBao and an SSH session gateway |
| 49 (Ch 44 extension) | Samba AD domain controller | Real OpenLDAP slapd 2.6.10 (apt) with tiered ACLs and TLS-only binds; Kerberos remains the teaching model | Samba AD when containers can run |
| 16 | Envoy gateway with ext_authz | Python gateway PEP (JWT/opaque validation, RFC 9728, challenges, rate limits) calling the real OPA 1.22.4 for the AZ-02 decision; 9 Rego + 17 Python tests | Envoy + ext_authz when binaries can be obtained |
| 48 | BFF (Spring), SPA | Python BFF reusing Lab 05's AS and Lab 09's cookie helper; SPA and injected script modelled; RFC 8252 redirect checks; 13 tests | Spring BFF + Keycloak when runnable |
| 51 | Keycloak organizations/realms, OpenFGA | Python teaching model of tenant resolution, per-tenant issuer validation, lifecycle and data isolation; real OpenFGA model tests (fga 0.9.0); 12 tests | Keycloak Organizations when Keycloak runs |
| 32 | Issuer, wallet simulator, verifier (OpenID4VCI, OpenID4VP, SD-JWT VC, status list; DID resolution part A) | In-process protocol shapes around the real `sd-jwt` 0.10.4 reference library; Token Status List teaching implementation; did:key/did:web resolver with injected fetcher; 13 tests | HTTP services and HAIP conformance when an EUDI reference stack can run |
| 33 | Agent with SVID | Agent registry with owners, ceilings, pinned images and lifecycle; SVIDs from Lab 21's SPIRE teaching model; no running LLM agent; 8 tests | Real SPIRE and an agent runtime |
| 34 | Token exchange service, PDP | Lab 50's AS with consent store and actor tokens from JWT-SVIDs; PDP logic inside the tool gateway; 10 tests | AuthZEN PDP (Lab 15) wiring |
| 40 | MCP SDK, RFC 9728 metadata, gateway PEP | Real MCP Python SDK 2.3.0 server over streamable HTTP (in-process ASGI test client); gateway, CIMD and ID-JAG checks as a teaching library; 15 tests | Deployed gateway proxy and an authorization server |
| 35 | Detection rules over identity telemetry | Python rules over OCSF-shaped events from Lab 44's synthetic Halyard and benign fixtures; correlation and CAEP/RISC payloads; 11 tests | Port rules to the SIEM query language on the Lab 44 OpenSearch path |
| 43 | Isolated network, lab targets only | In-process range reusing Labs 05, 07, 22, 35, 38; Kerberoasting and pass-the-hash as labelled teaching models; no container network; 15 tests | Rerun spray and roasting against Lab 49's Samba AD on an isolated network |
| 44 | OpenTelemetry, OpenSearch | Real OpenTelemetry Python SDK 1.45.2 with in-memory exporter; Python hash-chained evidence store instead of OpenSearch; synthetic (not downloaded) CloudTrail sample; 12 tests | OTLP exporter to a collector and an OpenSearch index on the base stack |
| 45 | Key rotation, JWKS cache behaviour, session revocation | In-process issuer and relying-party models on a simulated clock (real ES256 signatures); key-revoked push is an Enterprise One-defined event; 11 tests (Chapter 56) + 8 tests for Chapter 60 (migration parity and waves, two-Region failover, storm capacity) | Run the timeline against Keycloak (Lab 01), Lab 06's RP and Lab 39's receiver |
| 41 | OpenSSL 3.5+, hybrid groups | Real ML-KEM-768 and ML-DSA from pyca/cryptography 50.0.1 (bundled OpenSSL 4.0.2); real ML-DSA X.509 chain; RFC 10024 key-share layout and combiner modelled outside TLS (system OpenSSL 3.0.13 has no ML-KEM); no composite certificates; 12 tests | `openssl s_client/s_server -groups X25519MLKEM768` with OpenSSL ≥ 3.5 |
| 42 | EKS, SPIRE, Istio, ESO, cert-manager, OPA (type A + K rehearsal) | Manifests and Terraform as tested code: structured-authentication teaching model with real CEL (cel-python 0.5.0), invariant checks RA-01…RA-24, admission CEL evaluation; no cluster, no terraform binary; provider arguments checked against the provider docs at aws v6.74.0, google v8.12.0, azurerm v5.15.0 (2026-11-24 review: FIC uses `user_assigned_identity_id` in 5.x); 13 tests (1 skipped) | Apply to Kubernetes ≥ 1.34 with SPIRE, Istio 1.32, ESO, cert-manager; terraform validate/plan in sandbox accounts |

> **2026-11-24, Lab 41:** the recorded closure condition (`openssl s_client/s_server -groups X25519MLKEM768` with OpenSSL ≥ 3.5) was met on the author's machine via `make tls-hybrid` (OpenSSL 3.5.9) — LOCAL_VALIDATION LV-09.
