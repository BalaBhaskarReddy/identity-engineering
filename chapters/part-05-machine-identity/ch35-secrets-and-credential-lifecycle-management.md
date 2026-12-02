---
chapter: "35"
title: "Secrets and Credential Lifecycle Management"
part: "V"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Key management fundamentals and cryptoperiods: Chapter 4A"
  - "PAM vaulting of human privileged credentials: Chapter 43"
  - "Signing-key rotation for IdPs (LF-09): Chapters 12A and 60"
enterprise_one_elements: [C-11, C-13, C-20, C-22, C-23, C-25, C-26, C-27, C-28, C-29, C-33, C-38, AP-04, AP-09, AP-10, TB-4, TB-5, TB-9, AF-07, AF-10, AF-14, LF-09, R-04, R-06, R-12]
labs: ["25"]
code: [labs/lab-25-rotation/src/rotation.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 applies the independent review of 2026-11-23 (ch35-independent-review.md: OpenBao 2.7.0 release date corrected to 23 September 2026; ESO sandbox status, Vault announcement, Kubernetes KMS provider and KMS rotation verified) and retrofits the editorial rules of 2026-11-23: Section 35.2.1 Where this sits with Figure 35.0 (CD-6); Section 35.5.3, a complete walkthrough of a database credential through rotation and a leak (with the alternating-users double-rotation subtlety); Section 35.7.3 When not to use it; Foundations subsections renumbered; 0.1.0 archived in archive/ch35-v0.1.0-prereview/"
---

# Chapter 35 — Secrets and Credential Lifecycle Management

## Chapter overview

Even an organisation that has moved most workloads to attested, short-lived identities (Chapters 32–34) holds secrets: database passwords for systems that support nothing else, third-party API keys, the private keys of CAs and token issuers, encryption keys, and the bootstrap credentials of the identity systems themselves. Each must be stored, distributed, used, rotated, revoked and eventually destroyed without being copied to places it should not be — and without the rotation itself causing outages. This chapter covers secrets management architecture (vaults and cloud secret stores), distribution to workloads (direct API, sidecars and agents, the External Secrets Operator), dynamic secrets, rotation of secrets, certificates and keys, revocation, HSM and cloud KMS key custody, CI/CD and Kubernetes secrets, leakage prevention, and the inventory that ties it together.

Lab 25 implements rotation with overlap — certificate renewal and trust-bundle rollover over real TLS, staged database-secret rotation, dynamic credential leases, signing-key publication and retirement, and leak scanning.

## Learning objectives

After studying this chapter you will be able to:

1. Design a secrets management architecture with clear trust boundaries and key custody.
2. Choose a distribution pattern for workloads and Kubernetes, and know the security properties of each.
3. Use dynamic secrets and leases where systems support them.
4. Rotate secrets, certificates, trust bundles and signing keys with overlap and without outages.
5. Integrate HSMs and cloud KMS for keys that must never leave hardware.
6. Prevent, detect and respond to secret leakage, including in CI/CD.

## 35.1 Why

### 35.1.1 Historical background

Secrets started in configuration files and source code, readable by anyone with access to the repository or the host. Dedicated stores followed: HashiCorp Vault (announced April 2015) popularised centralised secrets with authentication methods, policies, audit and *dynamic secrets* — credentials generated on demand with leases; cloud providers offered managed stores (AWS Secrets Manager with rotation functions, Azure Key Vault, Google Secret Manager) and KMS services backed by HSMs. HashiCorp moved Vault from the MPL to the Business Source License in 2023; the community fork OpenBao, now governed under the Linux Foundation's OpenSSF and licensed MPL 2.0, released version 2.7.0 on 23 September 2026, with patch 2.7.3 on 19 November 2026 (openbao.org release notes). In Kubernetes, Secrets objects were long stored only base64-encoded in etcd, and the External Secrets Operator (ESO) emerged to synchronise secrets from external stores; ESO paused releases in August 2025 because of maintainer burnout while it sought a sustainable governance model as a CNCF sandbox project (accepted July 2022, still at sandbox level), and releases have since resumed on the v2.x line. cert-manager, which automates certificates in clusters, graduated in the CNCF in November 2024.

Leaks kept pace. Secret-scanning reports year after year find millions of credentials in public repositories; CI/CD platforms became concentrated stores of every customer's secrets, as the CircleCI incident of January 2023 showed (Section 35.10.3); compromised build steps exfiltrated environment secrets (tj-actions, March 2025; Chapter 29); and an issuer's signing key that should have been retired was used to forge tokens (Storm-0558; Table 1.1). NIST IR 8587 (September 2026) recommends automated signing-key rotation and short-lived workload credentials.

### 35.1.2 Problems being solved

- **Storage** of secrets and keys with access control, audit and encryption.
- **Distribution** to workloads without copies in images, repositories or logs.
- **Rotation** that is routine, automated and outage-free.
- **Revocation** that is fast and complete when a secret leaks.
- **Key custody** for the keys whose compromise would be catastrophic (CA and token signing keys; TB-9).
- **Visibility:** knowing every secret, its owner, consumers and age.

## 35.2 Foundations

### 35.2.1 Where this sits

<!-- html-figure: ch35-where -->
<!-- static-only -->
![Figure 35.0 — Where secrets and credential lifecycle management sit in the machine identity architecture (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: Secrets management (C-27); HSM / KMS (C-26); Private PKI (C-25); cert-manager (C-28); ledger; EKS Pod Identity (C-23); CI/CD pipeline (C-33).
<!-- /static-only -->

*Figure 35.0 — Where secrets and credential lifecycle management sit in the machine identity architecture (CD-6).*


Figure 35.0 highlights key custody TB-9 and the paths by which the credentials that remain reach workloads. Secrets management C-27 — AWS Secrets Manager with rotation functions, OpenBao for dynamic credentials — stores what cannot yet be eliminated, encrypted under keys in HSM/KMS C-26; the same custody holds the private PKI's CA keys (C-25; Chapter 31), SPIRE's signing keys (Chapter 32) and the database encryption keys of the Keycloak issuers, whose token-signing keys stay in Keycloak's key providers as the recorded exception of Table 4A.6 (LF-09; Chapters 12A and 34). Workloads such as `ledger` read secrets with the role session that EKS Pod Identity C-23 gives them (AF-10; Chapter 33), so the secret store needs no secret of its own to authenticate them; cert-manager C-28 renews certificates in the clusters; pipelines on the CI/CD platform C-33 reach the store through OIDC federation rather than stored keys (AF-14). Every secret and key is an entry in the NHI inventory of the IGA platform C-11 with its owner, consumers and rotation method (Chapter 29), and every read, rotation and KMS operation is logged through C-38 to the SIEM C-29, where secret-scanning findings also arrive. Privileged human access to secrets and to the stores' administration goes through PAM C-13 (AF-07; Chapter 43). The lifecycle discipline this chapter teaches — overlap, staged rollover, revoke-and-rotate by inventory query — applies to every credential that Chapters 30–34 issue.

### 35.2.2 Before you read

- **Chapter 4A** — key types, cryptoperiods (SP 800-57), key states.
- **Chapter 29** — the NHI inventory and credential ladder.
- **Chapter 31** — certificate lifecycle and automated renewal.
- **Chapter 33** — workload federation, the alternative to stored secrets.

### 35.2.3 Key terms

| Term | Meaning |
|---|---|
| Secret | Any value whose disclosure grants access: password, API key, token, private key, encryption key. |
| Secrets manager / vault | A service storing secrets with authentication, authorization, audit and often generation and rotation. |
| Dynamic secret | A credential generated on request with a lease, revoked when the lease ends. |
| Lease | The validity period of a dynamic secret, renewable up to a maximum TTL. |
| Rotation | Replacing a credential with a new one, ideally with an overlap during which both are valid. |
| Staging labels | Version markers in AWS Secrets Manager: `AWSPENDING`, `AWSCURRENT`, `AWSPREVIOUS`. |
| Envelope encryption | Data encrypted with a data key, itself encrypted (wrapped) by a key in KMS or an HSM. |
| HSM | Hardware security module: tamper-resistant hardware that generates and uses keys without exporting them. |
| KMS | Key management service: an API (usually HSM-backed) for key generation, use and policy. |
| External Secrets Operator (ESO) | A Kubernetes operator that synchronises secrets from external stores into Kubernetes Secrets. |

*Table 35.1 — Secrets management terms.*

## 35.3 Mental models

### 35.3.1 The best secret is the one you do not have

Every stored secret must be protected, distributed, rotated and inventoried; every one removed — replaced by federation, attestation or dynamic issuance — removes that work and that risk. Secrets management is the residual discipline for what cannot yet be eliminated.

**Rule:** before storing a secret, ask whether an attested identity (Chapters 32–34) or a dynamic credential can replace it; store it only if not, and record why.

### 35.3.2 Rotation is a state machine with an overlap

A safe rotation creates the new credential, installs it at the relying system, tests it, promotes it, and only later retires the old one. Between the first and last step both must work, and every consumer must be able to pick up the new one (re-read on failure or on change). Rotations without this overlap cause outages; outages cause rotation to be switched off.

**Rule:** implement rotation as idempotent, testable steps with an overlap window longer than the longest consumer cache.

### 35.3.3 Keys that sign trust belong in hardware

CA keys, token-signing keys and the KMS root keys behind envelope encryption are not secrets to be distributed — they are capabilities to be *used* where they live. Storing them in HSMs or KMS with usage logs and separated administration converts "who has the key?" into "who could ask the HSM to sign?", which can be controlled and audited.

**Rule:** keep signing and root encryption keys non-exportable in HSM or KMS, with dual control for roots and every use logged (AP-09).

### 35.3.4 A leaked secret is revoked, not hidden

Deleting a secret from a repository, log or ticket does not un-leak it: copies exist in clones, caches, forks and backups. The only remedy is rotation and revocation, followed by investigation of use.

**Rule:** on any leak, rotate and revoke first, then clean up and investigate — and measure time-to-revoke.

## 35.4 Mechanics

### 35.4.1 Architecture

Figure 35.1 shows Enterprise One's secrets architecture.

```mermaid
flowchart LR
    subgraph TB9["TB-9 key custody"]
        HSM["On-prem HSM pair<br/>offline root CA key, dual control"]
        KMS["AWS KMS C-26<br/>CMKs per domain, key policies"]
    end
    subgraph STORE["Secret stores C-27"]
        SM["AWS Secrets Manager<br/>rotation functions"]
        OB["OpenBao (labs, on-prem)<br/>dynamic DB credentials"]
    end
    KMS -- "envelope encryption" --> SM
    KMS -- "seal / unseal" --> OB
    subgraph K8S["EKS cluster TB-4"]
        ESO["External Secrets Operator"]
        KS["Kubernetes Secret<br/>etcd encrypted with KMS provider"]
        POD["Workload pod"]
        CM["cert-manager C-28"]
    end
    SM -- "Pod Identity role, read one path" --> ESO
    ESO --> KS --> POD
    OB -- "lease via workload identity" --> POD
    CM -- "certificates from issuing CA" --> POD
    CI["CI/CD C-33"] -- "OIDC federation, no stored keys" --> SM
    SCAN["Secret scanning<br/>repos, images, logs, tickets"] -. "findings" .-> SIEM["SIEM C-29"]
```
<!-- html-figure: ch35-mmd-1 -->

*Figure 35.1 — Secrets and keys at Enterprise One: key custody in HSM and KMS (TB-9), secret stores encrypted under KMS, distribution to pods through ESO or direct leases, certificates from cert-manager, CI/CD without stored cloud keys, and scanning feeding the SIEM.*

A secrets manager authenticates callers (preferably with workload identity: an IAM role session, a Kubernetes token, an SVID), authorizes each path or secret by policy, logs every read, encrypts at rest under KMS keys, and supports versions and rotation. The store itself has bootstrap secrets — unseal keys, root tokens, KMS grants — that sit in TB-9 with break-glass procedures.

### 35.4.2 Distribution patterns

| Pattern | How the workload gets the secret | Exposure | Notes |
|---|---|---|---|
| Direct API with workload identity | The application calls the store with its role session or SVID | In process memory | Best properties; application changes; caching required |
| Agent or sidecar | A local agent authenticates and writes the secret to a shared memory volume or renders a file | Pod filesystem (tmpfs) | No code change; agent must be trusted |
| CSI secrets store driver | Mounted as a volume at pod start, optionally synced | Pod filesystem | Refresh semantics vary |
| External Secrets Operator | Synchronised into a Kubernetes Secret on an interval | etcd and every principal who can read Secrets in the namespace | Widest exposure; Kubernetes RBAC and etcd encryption become part of the control |
| Environment variables | Injected at start | Process environment, crash dumps, child processes, CI logs | Avoid for high-value secrets |

*Table 35.2 — Secret distribution patterns.*

Kubernetes Secrets are base64-encoded objects; confidentiality depends on etcd encryption (Enterprise One uses the Kubernetes KMS encryption provider, which envelope-encrypts Secrets with a key held in KMS), RBAC on `get`/`list`/`watch` of Secrets (which many operators and controllers hold), and node security (Secrets mounted into a pod are readable on its node). ESO's convenience — any store, standard Kubernetes consumption — comes with that exposure, so Enterprise One uses it for low- and medium-value secrets and direct leases for database credentials of payment systems.

### 35.4.3 Credential issuance and dynamic secrets

Dynamic secret engines create a credential when a workload asks — a database user with a generated password, a cloud access key, a certificate — return it with a **lease**, and delete it when the lease expires or is revoked. Leases can be renewed only up to a maximum TTL, and all leases under a path can be revoked at once, which turns "rotate the shared password used by 40 services" into "revoke the role's leases". Lab 25's lease manager shows expiry, bounded renewal and revocation by prefix.

### 35.4.4 Rotation of static secrets

For credentials that must remain static at the relying system, rotation follows the four steps of AWS Secrets Manager rotation functions: `createSecret` stores a new version labelled `AWSPENDING` (idempotently); `setSecret` installs it at the database or service after confirming that `AWSCURRENT` is valid and refers to the same resource; `testSecret` uses the pending version; `finishSecret` moves `AWSCURRENT` to the new version, and Secrets Manager labels the old one `AWSPREVIOUS`. With **alternating users**, two database users take turns, so the credential being changed is never the one consumers are using; with a single user, there is a window in which cached consumers fail until they re-read. Listing 35.1 is Lab 25's implementation.

*Listing 35.1 — Alternating-user rotation in four idempotent steps (excerpt of `labs/lab-25-rotation/src/rotation.py`; Python 3.13; teaching code)*

```python
class AlternatingUserRotation:
    """Two database users take turns, so the credential in use is never the one being changed."""

    def __init__(self, db: FakeDatabase, secret: Secret, users: tuple[str, str]):
        self.db, self.secret, self.users = db, secret, users

    def create_secret(self, token: str) -> None:
        if token in self.secret.versions:                              # idempotent, as rotation steps must be
            return
        current = self.secret.get("AWSCURRENT")["user"]
        nxt = self.users[1] if current == self.users[0] else self.users[0]
        self.secret.versions[token] = {"user": nxt, "password": secrets.token_urlsafe(24)}
        self.secret.labels["AWSPENDING"] = token

    def set_secret(self, token: str) -> None:
        cur = self.secret.get("AWSCURRENT")
        if not self.db.login(cur["user"], cur["password"]):
            raise RuntimeError("AWSCURRENT is not valid: abandon rotation")
        pending = self.secret.versions[token]
        self.db.users[pending["user"]] = pending["password"]

    def test_secret(self, token: str) -> None:
        pending = self.secret.versions[token]
        if not self.db.login(pending["user"], pending["password"]):
            raise RuntimeError("AWSPENDING credential does not work: rotation failed, AWSCURRENT unchanged")

    def finish_secret(self, token: str) -> None:
        if self.secret.labels.get("AWSCURRENT") == token:        # already finished: a retry must change nothing
            self.secret.labels.pop("AWSPENDING", None)
            return
        self.secret.labels["AWSPREVIOUS"] = self.secret.labels["AWSCURRENT"]
        self.secret.labels["AWSCURRENT"] = token
        self.secret.labels.pop("AWSPENDING", None)

    def rotate(self, token: str | None = None) -> str:
        token = token or secrets.token_hex(8)
        for step in (self.create_secret, self.set_secret, self.test_secret, self.finish_secret):
            step(token)
        return token
```

Consumers are the other half: they cache the secret (to avoid calling the store per request) and, on an authentication failure, re-read once before failing. Lab 25's `CachingConsumer` survives two rotations without an outage.

### 35.4.5 Certificate, trust-bundle and key rotation

**Certificates** renew before expiry — Lab 25 uses two-thirds of the lifetime with per-instance jitter so that a fleet does not renew in lockstep. **Trust bundles** roll in three phases: distribute the new root or intermediate to every relying party; switch issuance and servers to the new chain; remove the old trust only when nothing presents the old chain. Lab 25 runs this over real TLS and shows the failure when servers switch before clients have the new root. **Signing keys** (token issuers, SPIRE CAs, JWT-SVID keys) follow the same discipline: publish the new public key (JWKS, bundle) at least one verifier cache period before signing with it; sign with the active key; keep the retired key published for the longest token lifetime, then remove it. **Encryption keys** in KMS rotate their key material on a schedule while keeping the previous material for decryption, so ciphertexts never need bulk re-encryption (AWS KMS "Rotate AWS KMS keys"); envelope-encrypted data keys can be re-wrapped lazily.

### 35.4.6 HSM integration and cloud KMS

HSMs (validated under FIPS 140-3 for regulated use) generate keys inside the boundary and perform signing and decryption on request; applications reach them through PKCS #11, KMIP or vendor APIs. Cloud KMS services expose the same operations through IAM-authorized APIs and log every use. Enterprise One's rules: the offline root CA key lives in the on-premises HSM pair with two custodians; issuing CA keys, and the token-signing keys of products that can sign through KMS, live in KMS (or CloudHSM where a regulator requires dedicated hardware) — the Keycloak issuers are the recorded exception (Table 4A.6); KMS key policies separate key administrators from key users; every `Sign`, `Decrypt` and `GenerateDataKey` call is logged to the SIEM.

### 35.4.7 CI/CD and Kubernetes secrets

CI/CD platforms concentrate secrets — deployment credentials, signing keys, registry tokens — and run third-party code. Enterprise One's rules: cloud access through OIDC federation only (Chapter 33); remaining secrets scoped to environments with required reviewers; third-party actions pinned to commit SHAs; no secrets available to workflows triggered by pull requests from forks; secret masking treated as a convenience, not a control (encoded or transformed secrets bypass masking). In Kubernetes: no secrets in manifests or Helm values in Git (sealed or external references only); etcd encrypted with KMS; RBAC denies `list` and `watch` on Secrets to everything except the controllers that need them; service account tokens are bound and short-lived (Chapter 33).

### 35.4.8 Leakage prevention and the machine identity inventory

Prevention: pre-commit and push-time scanning, image scanning, log redaction at the source, short lifetimes so leaks expire. Detection: scanners match provider-specific formats (for example AWS access key IDs beginning `AKIA` or `ASIA`, private key headers) and high-entropy assignments, and, where providers offer it, verify whether a found credential is live. Response: rotate and revoke, find every use since the earliest possible exposure, then remove the copies. The inventory (Chapter 29) records, for each secret: owner, consumers, location, age, rotation method and last rotation — so that "rotate everything the attacker could have read" is a query, not a project.

## 35.5 End-to-end flows

### 35.5.1 Rotating a database password without an outage

Figure 35.2 is interactive in the HTML edition: it steps through alternating-user rotation with two consumers, then the same rotation with a single user and a cached consumer.

<!-- html-figure: ch35-rotation -->
<!-- static-only -->
*Figure 35.2 — Staged rotation of a database credential with alternating users, and the outage window of single-user rotation. Interactive in the HTML edition.*

| Step | Alternating users | Single user |
|---|---|---|
| 1 `createSecret` | New version for `app_b` labelled AWSPENDING | New password for `app` labelled AWSPENDING |
| 2 `setSecret` | `app_b`'s password set; consumers on `app_a` unaffected | `app`'s password changed: cached consumers now fail |
| 3 `testSecret` | Login as `app_b` with the pending password | Login with the pending password |
| 4 `finishSecret` | AWSCURRENT → `app_b`; AWSPREVIOUS → `app_a` | AWSCURRENT → new version |
| 5 Consumers | Keep working on `app_a` until they re-read | Fail until they re-read; outage equals cache TTL unless they retry |
| 6 Next rotation | `app_a` gets a new password; consumers re-read once and succeed | Same window again |
<!-- /static-only -->

### 35.5.2 Responding to a leaked API key

A scanner finds a partner API key in a support ticket. The inventory names the owner (integrations team), the consumers (two services) and the rotation method (vendor console plus Secrets Manager). The on-call engineer creates a new key at the vendor, stores it as a new version, lets the consumers re-read, revokes the old key at the vendor, then queries the vendor's audit log for use of the old key since the ticket was created — and only then redacts the ticket.

### 35.5.3 A database credential from storage to emergency rotation: a complete walkthrough

The walkthrough follows the credential `ledger` uses for its PostgreSQL database on Amazon RDS through a scheduled rotation and then a leak. It crosses the inventory C-11, Secrets Manager (part of C-27), KMS C-26, EKS Pod Identity C-23, the rotation function, the database, the consumers and the logging pipeline C-38.

1. **Registration (C-11, C-27, C-26).** The secret `prod/payments/ledger-db` holds a user name and password; it is encrypted under the KMS key `payments-secrets`, whose key policy lets only Secrets Manager use it on behalf of the payments roles. Its resource policy allows `GetSecretValue` only to `ledger`'s and `ledger-batch`'s roles. The inventory records owner (payments platform team), consumers (those two workloads), strategy (alternating users `ledger_a` and `ledger_b`), schedule (30 days) and the separate administrative secret the rotation function uses to change passwords.
2. **Read path (C-23 → C-27 → C-26).** At start-up `ledger` calls `GetSecretValue` with its Pod Identity session (Section 33.5.3); Secrets Manager decrypts with KMS and returns the `AWSCURRENT` version — say `ledger_a`. `ledger` caches it for 15 minutes and, on a database authentication failure, re-reads once before failing. CloudTrail records the read with the session's tags.
3. **`createSecret` (rotation function).** The schedule invokes the rotation function with a fresh client request token. It creates a new version for the *other* user, `ledger_b`, with a generated password, labelled `AWSPENDING`; repeating the step with the same token changes nothing.
4. **`setSecret`.** The function confirms that the `AWSCURRENT` credential still logs in and refers to the same database, then uses the administrative secret to set `ledger_b`'s password. `ledger`, still on `ledger_a`, is unaffected.
5. **`testSecret`.** The function logs in as `ledger_b` with the pending password. If this fails, rotation stops here and `AWSCURRENT` is unchanged.
6. **`finishSecret`.** `AWSCURRENT` moves to the new version; Secrets Manager labels the old one `AWSPREVIOUS`.
7. **Consumers converge.** Within one cache period `ledger` and `ledger-batch` re-read and switch to `ledger_b`. Nothing failed, because the credential that changed was not the one in use (Figure 35.2).
8. **Records (C-38 → C-29, C-11).** CloudTrail records the rotation and the version-stage changes; the function's logs record each step; C-11 updates "last rotated"; the SIEM alerts on rotation failures, on reads by any principal other than the two roles, and on reads from outside the cluster's network.

**Failure branch — the credential leaks.** Two days later the secret scanner finds `ledger_a`'s password in a debug log shipped to a ticket. (a) *One rotation is not enough.* With alternating users, the leaked password belongs to the `AWSPREVIOUS` user, which still works until the *next* rotation changes it; an immediate rotation would change `ledger_b` and leave `ledger_a`'s leaked password valid. The responder therefore rotates twice in succession — or changes `ledger_a`'s password directly with the administrative secret — and confirms with a login test that the leaked value is dead. (b) *Find every use.* Database audit logs are queried for `ledger_a` sessions from addresses outside the cluster since the log line was written; the inventory says which systems could have read the log. (c) *Remove the copies last.* Only after the credential is dead is the log line redacted and the ticket cleaned — deleting first would destroy evidence without reducing risk. (d) *Fix the cause.* The debug logging that printed the connection string is removed, and the payments team's next step up the credential ladder is evaluated: IAM database authentication or dynamic credentials with leases would leave nothing long-lived to leak (Table 29.3).

## 35.6 Failure modes

### 35.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Rotation outage | No overlap; consumers cache without retry | Application failures | Alternating users or dual secrets; re-read on failure (Lab 25) |
| Secret store outage | Store or KMS unavailable | Workloads cannot start or refresh | Caching with bounded staleness; multi-AZ/region stores; startup without hard dependency where safe |
| Lease storms | Many workloads renew together | Store overload | Jittered renewal; longer leases for stable workloads |
| Lost unseal or break-glass material | Poor custody | Store cannot recover | Split custody, tested recovery |
| Trust bundle removed too early | Rollover phases out of order | TLS failures across services | Phase gates with telemetry: no old-chain handshakes before removal |
| Expired certificate in a forgotten system | Not in inventory | Outage (R-12) | Discovery scanning; expiry monitoring |

*Table 35.3 — Operational failure modes of secrets and credential lifecycle.*

### 35.6.2 Common mistakes

- Secrets in environment variables of CI jobs that run untrusted code.
- One shared secret for many consumers, so rotation requires coordinating all of them.
- Rotation scripts that are not idempotent and leave the system half-rotated after a retry.
- "Rotating" by changing the secret in the store without changing it at the relying system (or the reverse).
- Treating secret masking in logs as protection.
- Keeping signing keys exportable "for backup".
- Deleting a leaked secret from Git history and considering the incident closed.

## 35.7 Trade-offs

### 35.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Secret store | Cloud secrets manager · Vault/OpenBao · both | Cloud store for AWS workloads; OpenBao for on-premises and dynamic DB credentials | Two systems to operate and audit |
| Kubernetes distribution | Direct API · agent/CSI · ESO | Direct or CSI for high-value; ESO for convenience secrets | Code change vs exposure in etcd |
| Static vs dynamic | Rotated static · dynamic leases | Dynamic where the target supports user creation; rotated static otherwise | Target system load |
| Rotation strategy | Single user · alternating users · dual secrets | Alternating users or dual secrets for anything with cached consumers | Two accounts per credential |
| Key custody | Software · KMS · dedicated HSM | KMS by default; HSM for offline roots and regulatory needs | Cost and ceremony |
| Rotation cadence | Fixed (e.g., 30–90 days) · event-driven · both | Both: scheduled plus on owner change, leak or incident | Automation required |

*Table 35.4 — Secrets lifecycle decisions.*

### 35.7.2 Comparison with alternatives

Encrypted files in Git (SOPS, sealed secrets) keep secrets with the code and its review process but distribute decryption keys and make rotation a commit; they suit configuration more than credentials. Vault/OpenBao offer dynamic secrets, PKI and broad authentication methods at the cost of running a critical service; cloud secret stores are managed and integrated with IAM and KMS but provider-specific. Eliminating secrets with workload identity (Chapters 32–34) beats all of them where it is possible.

### 35.7.3 When not to use it

- **A secret store for a credential that can be eliminated.** Vaulting an AWS access key, a CI deploy key or a service-to-service password improves storage but keeps a copyable secret. Where the platform can attest the workload, use workload identity instead (Chapters 32–34); keep the store for what genuinely cannot be federated.
- **Scheduled rotation before consumers can survive it.** Rotating a secret whose consumers cache it without re-reading produces outages, and outages end rotation programmes. Make consumers re-read on authentication failure and adopt alternating users or dual secrets first; then turn on the schedule.
- **Dynamic credentials for targets that cannot absorb them.** Databases with per-user licensing, connection pools that pin credentials, or systems with slow user provisioning suffer from a new user per lease. Use rotated static credentials with alternating users there.
- **The External Secrets Operator for high-value secrets.** Synchronising into Kubernetes Secrets widens exposure to etcd, to every principal with `get` or `list` on Secrets in the namespace and to the node. Use direct reads with workload identity or a CSI driver for payment and signing credentials; keep ESO for convenience secrets.
- **Encrypted files in Git for credentials.** SOPS and sealed secrets suit configuration that changes with code review; for credentials they distribute decryption keys and turn rotation into a commit and redeploy. Use a store with versions and rotation.
- **A dedicated HSM for every key.** HSMs add cost, latency and ceremony; cloud KMS gives non-exportable keys, policies and usage logs for most purposes. Reserve dedicated hardware for offline roots and keys a regulator requires on dedicated devices.
- **Log masking as a control.** Masking catches exact strings; base64, URL encoding or partial printing slips past it (the tj-actions payload was double-encoded). Keep secrets out of the environments of untrusted code instead.

## 35.8 Production reality

### 35.8.1 Architecture at Enterprise One

- **Custody (TB-9):** offline root in the HSM pair; issuing CA keys and custody-capable token-signing keys in KMS, with the Keycloak issuers as the recorded exception (Table 4A.6); key administrators separate from key users; usage logs to the SIEM (AP-09).
- **Stores (C-27):** AWS Secrets Manager with rotation functions for RDS and partner keys; OpenBao for dynamic credentials on-premises and in labs; ESO for low-risk secrets; access by workload identity only.
- **Certificates (C-28):** cert-manager in clusters; SPIRE for SVIDs; ACME for public names; trust-bundle rollovers as change-managed, telemetry-gated procedures.
- **CI/CD (C-33):** OIDC federation; environment-scoped secrets; pinned actions; fork pull requests without secrets.
- **Inventory:** every secret and key in the NHI inventory with owner, consumers, rotation method and last rotation (Chapter 29).

### 35.8.2 Operations, monitoring and performance

Monitor rotation success and failure per secret, secrets older than policy, lease counts and renewal rates, store and KMS latency and throttling, reads by unexpected principals, scanner findings by source and time-to-revoke, certificate expiry by class, and signing-key age. Cache secrets in workloads with bounded staleness; KMS data-key caching reduces calls for envelope encryption. Rotation is a routine change: run it in business hours, observe, and make failure safe (Lab 25's aborted rotation leaves `AWSCURRENT` unchanged).

## 35.9 Security

| Category | Content |
|---|---|
| Assets | Secrets, keys, unseal material, rotation functions, the inventory, scanner findings |
| Threat actors | Attackers harvesting secrets from repositories, CI and logs; malware on engineer devices; insiders with store or KMS admin rights; compromised suppliers |
| Entry points | Repositories, CI jobs, container images, Kubernetes API (Secrets), store APIs, KMS key policies, tickets and chat |
| Trust boundaries | TB-9 (key custody), TB-4 (clusters), TB-5 (accounts) |
| Attack scenarios | Secret harvested from CI or repository (Information disclosure); store admin reads all secrets (Elevation of privilege); signing key exported and used to forge tokens (Spoofing — R-04); rotation disabled after outage (Repudiation of control); Kubernetes `list secrets` abuse (Information disclosure) |
| Preventive controls | Eliminate secrets; workload identity to stores; least-privilege policies; non-exportable keys; etcd encryption; RBAC; scanning; pinned CI dependencies |
| Detective controls | Read anomalies; KMS usage anomalies; scanner findings; rotation failures (Chapter 53) |
| Recovery | Rotate and revoke by inventory query; revoke leases by prefix; re-key and re-issue; incident playbooks (Chapter 56) |

*Table 35.5 — Secrets lifecycle threat model.*

## 35.10 Practice

### 35.10.1 Practical implementation: Lab 25

Lab 25 (`labs/lab-25-rotation/`) implements certificate renewal timing with jitter, a three-phase trust-bundle rollover over real TLS (with the failure when the order is wrong), alternating-user secret rotation with staging labels and caching consumers, refusal when the current credential is broken, idempotent steps, dynamic leases with bounded renewal and revocation by prefix, signing-key publication and retirement, and a leak scanner — 9 tests. The lab implements the rotation logic of cert-manager, Vault/OpenBao and External Secrets Operator in Python; running the products themselves needs a cluster. Run `make test`.

### 35.10.2 Exercises

1. Implement single-user rotation in Lab 25 and measure the outage window for consumers with cache TTLs of 60 s and 600 s, with and without retry.
2. Add a "dual secrets" strategy for an API that accepts two active keys, and compare it with alternating users.
3. Write an ESO `ExternalSecret` manifest for one partner key and the RBAC that limits who can read the resulting Secret; explain what remains exposed.
4. Design the KMS key policy for a token-signing key with separate administrators and a single signing role, and the CloudTrail alert for any other `kms:Sign` caller.
5. Extend the scanner with a verification hook interface and a quarantine queue; describe how to avoid sending candidate secrets to third parties.

### 35.10.3 Investigation

CircleCI's incident report for its January 2023 security incident describes how malware on an engineer's laptop, undetected by antivirus, stole a valid SSO session cookie backed by two-factor authentication on 16 December 2022; the attacker impersonated the employee, escalated to production systems because the employee could generate production access tokens, and on 22 December exfiltrated customer environment variables, tokens and keys, together with encryption keys extracted from a running process. CircleCI began rotating customers' GitHub OAuth tokens on 31 December, alerted customers on 4 January 2023, revoked project and personal API tokens, and advised every customer to rotate all secrets stored in the platform; it also recommended OIDC tokens to avoid storing long-lived credentials. Analyse: why a CI platform is a concentration of other organisations' NHIs; why encryption at rest did not help once keys were taken from a running process; what share of the rotated secrets OIDC federation would have made unnecessary; how an NHI inventory with consumers and rotation methods (Section 35.4.8) changes a customer's response from days to hours; and which controls on the engineer's side (device-bound sessions, Chapter 10; step-up for production access, Chapter 43) would have broken the chain.

### 35.10.4 Architecture challenge

Enterprise One must rotate every credential its payment platform holds within 48 hours after a suspected compromise of its CI system. Design the capability: inventory queries that list affected secrets and keys, ordering (signing keys first or last?), automation per credential type, the overlap strategy for each, communication with partners whose keys must change, verification that old credentials are dead, and how to keep the platform running throughout.

### 35.10.5 Review questions

1. What are the four steps of a Secrets Manager rotation function and the labels each step touches?
2. Why does alternating-user rotation avoid outages for cached consumers?
3. What makes Kubernetes Secrets synchronised by ESO more exposed than secrets read directly by the workload?
4. In what order should a trust-bundle rollover proceed, and what fails if servers switch first?
5. Why should token-signing keys be non-exportable, and how are they rotated?
6. What is the first action on discovering a leaked secret, and why is deletion not enough?

## Key takeaways

- Eliminate secrets where workload identity can replace them; manage the rest with ownership and inventory.
- Rotation is a staged state machine with an overlap; consumers must re-read on failure.
- Dynamic secrets with leases make revocation fast and bulk.
- Keep signing and root keys in HSM or KMS, non-exportable, with every use logged.
- On a leak, rotate and revoke first; investigation and clean-up follow.

## Further reading

- AWS Secrets Manager User Guide — rotation function steps and strategies.
- NIST SP 800-57 Part 1 Rev. 5 — cryptoperiods and key states.
- OpenBao and Vault documentation — dynamic secrets, leases and revocation.
- CircleCI, *CircleCI incident report for January 4, 2023 security incident*.

## Official references

- AWS, *AWS Secrets Manager User Guide — Lambda rotation functions*, accessed 2026-11-23 [AWS-SM-ROTATION].
- NIST SP 800-57 Part 1 Rev. 5, *Recommendation for Key Management*, NIST Final, May 2020 [NIST-SP-800-57-1R5].
- NIST IR 8587, *Protecting Tokens and Assertions from Forgery, Theft, and Misuse*, NIST Final, September 2026 [NIST-IR-8587].
- CNCF, *Cloud Native Computing Foundation Announces cert-manager Graduation*, 12 November 2024 [CNCF-CERTMANAGER-GRAD].
- OpenSSF, *Announcing OpenBao v2.6*, August 2026; OpenBao, *Release notes 2.7.0* (2.7.0: 23 September 2026; 2.7.3: 19 November 2026); InfoQ, *OpenBao 2.7*, November 2026 [OPENBAO-RELEASES].
- CircleCI, *CircleCI incident report for January 4, 2023 security incident*, January 2023 [INC-2023-CIRCLECI].
- IETF RFC 8555, *ACME*, Proposed Standard, March 2019, and RFC 9773, *ACME Renewal Information*, Proposed Standard, June 2025 [RFC8555], [RFC9773].
