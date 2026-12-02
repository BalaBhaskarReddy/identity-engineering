---
chapter: "43"
title: "Privileged Access Management"
part: "VII"
status: COMPLETE
version: 0.1.3
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Secrets management for workloads (rotation, dynamic secrets): Chapter 35"
  - "Cloud role federation and permission sets: Chapter 33"
  - "Active Directory tiering and directory attacks: Chapter 44"
  - "Governance of eligibility (requests, certification): Chapter 42"
enterprise_one_elements: [C-01, C-02, C-08, C-09, C-10, C-11, C-13, C-20, C-26, C-27, C-29, C-31, C-38, AP-03, AP-07, AP-09, TB-5, TB-8, AF-07, AZ-08, R-08]
labs: ["47"]
code: [labs/lab-47-jit-pam/src/pam.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 43 — Privileged Access Management

## Chapter overview

Privileged access is access that can change the rules for everyone else: administrator rights on directories, identity providers, cloud control planes, clusters, databases and the security tools themselves. It is the target of almost every serious intrusion, because one privileged credential turns a foothold into control. Privileged access management (PAM) is the set of controls that makes privilege rare, short-lived, attributable and recorded: no standing administrator rights, elevation just in time with approval, credentials kept in a vault and rotated after use, commands limited to what the task needs, sessions recorded, and emergency access that is loud and reviewed.

This chapter explains PAM architecture and each of its parts — privileged accounts, privileged sessions, credential vaulting, just-in-time access, just-enough administration, session recording, break-glass accounts, the privileged identity lifecycle and administrative access monitoring — and shows them in Enterprise One's privileged elevation flow (AF-07, AZ-08). Lab 47 builds a just-in-time broker, a vault that rotates on check-in, command allow-lists and tamper-evident recording of real pseudo-terminal sessions. The investigation analyses the 2022 LastPass breach, in which a privileged engineer's home computer was the way in.

## Learning objectives

After studying this chapter you will be able to:

1. Classify privileged accounts and explain why each class is targeted.
2. Describe PAM architecture: broker, vault, session gateway, recording, discovery.
3. Design just-in-time elevation with eligibility, approval, expiry and AAL3.
4. Apply just-enough administration and privileged access workstations.
5. Design break-glass access that works when everything else fails and is reviewed every time.
6. Monitor administrative access and govern the privileged identity lifecycle.

## 43.1 Why

### 43.1.1 Historical background

Administration used to run on shared accounts: `root`, the local `Administrator`, the database's `sa`, a team's "admin" password in a spreadsheet. Shared accounts made actions unattributable and passwords permanent, and every administrator who left took the passwords with them.

The answers came in layers, each fixing the last one's limits. **Password vaults** stored shared credentials, checked them out to named people and rotated them — attribution and rotation, but administrators still held standing rights. **Jump hosts and session managers** funnelled administrative connections through monitored servers and recorded them — visibility, but the administrator's own laptop, often used for e-mail and browsing, remained the weak point. **Privileged access workstations** separated administration from daily work. **Just-in-time** access then removed standing privilege: administrators are *eligible* for roles and *activate* them for a period, with approval and strong authentication. Microsoft's Privileged Identity Management, for example, provides just-in-time and time-bound access to Entra ID and Azure resource roles, approval-based activation, MFA to activate, justification, notifications, access reviews and audit history, and distinguishes **eligible** assignments (an action such as activation is needed before use) from **active** ones. Standards codified the controls: PCI DSS v4.0.1 limits shared accounts to exceptional, time-bound, approved and attributable use (8.2.2) and requires MFA for all non-console administrative access into the cardholder data environment (8.4.1); NIST SP 800-53 includes privileged accounts (AC-6(5)) and logging the use of privileged functions (AC-6(9)).

### 43.1.2 Problems being solved

- **Standing privilege**: administrator rights held permanently, ready for whoever compromises the account (R-08).
- **Known passwords**: privileged credentials that people have seen, copied and kept.
- **Unattributable actions**: shared accounts and unrecorded sessions.
- **Compromised administration endpoints**: privileged sessions from machines used for e-mail and browsing.
- **Emergency access** that bypasses every control and is never reviewed.

## 43.2 Foundations

### 43.2.1 Where this sits

<!-- html-figure: ch43-where -->
<!-- static-only -->
![Figure 43.0 — Where privileged access management sits in the enterprise identity platform (CD-8)](../../diagrams/canonical/CD-8.svg)

Highlighted in the interactive edition: PAM (C-13); Workforce IdP (C-01); Directory (AD) (C-02); Identity Center (C-09); AWS IAM (C-10); HSM / KMS (C-26); Secrets mgmt (C-27); SIEM / ITDR (C-29); Logging pipeline (C-38); Workforce.
<!-- /static-only -->

*Figure 43.0 — Where privileged access management sits in the enterprise identity platform (CD-8).*

In canonical diagram CD-8, PAM is the governance capability that sits between the workforce and the systems that control everything else. An administrator authenticates to the workforce IdP C-01 with a hardware security key at AAL3 (AP-03, C-08; Chapter 8) from a privileged access workstation enrolled in device management C-31 (Chapter 31A), then asks the PAM platform C-13 to activate an eligible role (AF-07). C-13 applies the approval workflow and just-in-time policy (AZ-08), injects vaulted credentials into recorded sessions to Active Directory C-02 (Chapter 44), databases and clusters C-20, and turns on time-bound AWS access through IAM Identity Center C-09 and IAM C-10 (TB-5; Chapter 33). The vault's keys are held in HSM/KMS C-26 (AP-09; Chapter 35); application secrets that workloads use belong in secrets management C-27, not in PAM (Section 43.7.3). Every elevation, checkout and session goes to the logging pipeline C-38 and to SIEM/ITDR C-29, which alerts on break-glass use and on privileged actions without a PAM session. Eligibility itself is granted and certified by IGA C-11 (Chapter 42) and removed by the lifecycle engine when people move or leave (Chapter 41). All of this is the administration plane, trust boundary TB-8.

### 43.2.2 Before you read

- **Chapter 22** — roles and separation of duties.
- **Chapter 37** — Zero Trust principles; least privilege in scope, time and path.
- **Chapter 35** — secrets and credential lifecycle.
- **Chapter 8** — hardware-bound authenticators and AAL3.

### 43.2.3 Key terms

| Term | Meaning |
|---|---|
| Privileged account | An account whose rights can change security configuration, other accounts' access or large volumes of data. |
| Standing privilege | Privilege that is always active for an account. |
| Zero standing privilege (ZSP) | No account holds privilege until it is activated for a bounded time. |
| Eligible assignment | A role a user may activate, after the required steps, but does not hold until then. |
| Just-in-time (JIT) access | Privilege activated for a limited period on request, with approval or policy. |
| Just-Enough Administration (JEA) | Limiting an administrative session to the commands a task needs; also the name of a PowerShell technology. |
| Credential vaulting | Storing privileged credentials so that they are released only under policy and rotated after use. |
| Privileged access workstation (PAW) | A hardened device used only for administration. |
| Session recording | Capturing the content of privileged sessions for review and evidence. |
| Break-glass account | An emergency account usable when normal privileged access paths are unavailable. |

*Table 43.1 — Privileged access terms.*

## 43.3 Mental models

### 43.3.1 Privilege is an event, not an attribute

An administrator is a person who sometimes performs administrative actions — not a person who is permanently an administrator. Modelling privilege as a bounded event (activate, act, expire) removes the window in which a compromised account is automatically a privileged one.

**Rule:** grant eligibility, not privilege; make every activation time-bound, justified and attributable.

### 43.3.2 The administrator should never know the password

A password that a person has seen can be written down, reused, phished or keylogged. If the session gateway injects the credential and rotates it afterwards, the administrator has nothing to lose.

**Rule:** inject vaulted credentials into sessions and rotate them on check-in; where a person must see a secret, rotate it as soon as the task ends.

### 43.3.3 The workstation is part of the privilege

Strong authentication from a compromised machine still gives the attacker the session. The device from which privilege is exercised must be at least as trustworthy as what it administers.

**Rule:** exercise tier-0 privilege only from privileged access workstations; never from devices that browse the web or read e-mail.

### 43.3.4 Break-glass must be loud, rare and tested

Emergency access exists because the normal path can fail. Unmonitored, it becomes the convenient path; untested, it fails in the emergency.

**Rule:** make every break-glass use alert immediately and require review within a day, and test the procedure on a schedule.

### 43.3.5 Protect the control plane first

The systems that control identity — directories, IdPs, PAM, the policy engine, KMS — control everything else. Microsoft's enterprise access model generalises its earlier Active Directory tier model into a control plane, a management plane and a data/workload plane, with user and application access paths, and requires that lower planes cannot control higher ones (Chapter 44).

**Rule:** apply the strongest privileged controls to the control plane, including to PAM itself.

## 43.4 Mechanics

### 43.4.1 PAM architecture

A PAM platform has five functions, which products package differently:

1. **Discovery**: find privileged accounts and credentials — local administrators, service accounts, SSH keys, cloud root accounts, database administrators — across the estate.
2. **Vault**: store privileged credentials encrypted under keys in an HSM or KMS (C-26), release them under policy, rotate them.
3. **Broker (JIT)**: hold eligibility, process activation requests, approvals and expiry, and grant time-bound rights in target systems (group membership, role assignment, permission set).
4. **Session gateway**: proxy administrative protocols (SSH, RDP, database, Kubernetes API), inject credentials, enforce command policy, record sessions.
5. **Analytics and audit**: alerts, recordings review, reports.

Enterprise One's C-13 is product-neutral in this book; its own administration is tier 0 and protected by the same controls it provides.

### 43.4.2 Privileged accounts

| Class | Examples | Why targeted | Enterprise One control |
|---|---|---|---|
| Personal administrator accounts | `adm-` accounts for directory, IdP, cloud administrators | Direct path to control | Separate from daily accounts; eligibility only; AAL3; PAW |
| Built-in and shared accounts | `root`, local `Administrator`, database `postgres` | Shared, often unrotated | Vaulted; injected; rotated on check-in; PCI DSS 8.2.2 exceptions only |
| Service accounts with privilege | Backup, monitoring, provisioning connectors | Long-lived, broad rights | Replace with workload identity (Chapter 29) or managed accounts; vault and rotate what remains |
| Cloud root and organisation management | AWS root users, management account | Unlimited by design | Hardware MFA, sealed credentials, break-glass only |
| Emergency accounts | Break-glass for IdP and cloud | Bypass normal controls | Section 43.4.8 |
| Identity-plane administrators | IdP, PAM, IGA, PDP, KMS administrators | Control of everyone's access | Tier 0: dual approval, PAW, full recording |

*Table 43.2 — Classes of privileged accounts.*

### 43.4.3 Privileged sessions and workstations

Privileged sessions go through the session gateway, never directly: targets accept administrative connections only from the gateway's addresses and only with credentials the gateway injects. The gateway enforces the grant's scope (which targets, which accounts), command policy (Section 43.4.6) and recording. Administrators connect from **privileged access workstations** — managed, hardened devices with no e-mail or web browsing, enrolled with TPM-backed device certificates (Chapter 31A) and admitted by device-aware policy (Chapter 40). Cloud consoles and APIs are reached through the IdP with activated roles; their audit logs (for example AWS CloudTrail) complement gateway recordings.

### 43.4.4 Credential vaulting

Onboarding a privileged account means the vault sets a new random password that no person sees. From then on: **checkout** only under an active grant whose scope includes the account; **exclusive checkout** so two sessions do not share one credential; **injection** by the gateway where the protocol allows; **rotation on check-in** so that whatever a person saw or a keylogger captured is useless afterwards. The vault's encryption keys live in KMS or HSM (AP-09), not on the vault's servers. Listing 43.1 is Lab 47's check-in.

*Listing 43.1 — Rotation on check-in: the checked-out credential becomes useless (excerpt of `labs/lab-47-jit-pam/src/pam.py`; Python 3.13, cryptography 50; teaching code).*

```python
def checkin(self, grant, target_name, account, now):
    item = self._items[(target_name, account)]
    if item["out"] != grant.id:
        raise PamError("credential was not checked out under this grant")
    new = secrets.token_urlsafe(24)
    item["target"].set_password(account, new)         # rotate: the checked-out value is now useless
    item["blob"], item["out"] = self._seal(f"{target_name}/{account}", new), None
    self.log.append((now, "checkin+rotate", grant.user, f"{target_name}/{account}"))
```

### 43.4.5 Just-in-time access

JIT replaces standing assignment with **eligibility** plus **activation**. An activation request names the role, the duration (bounded by the role's maximum), the justification and a change or incident ticket; it requires strong, fresh authentication (AAL3 with a hardware key at Enterprise One); it is approved by an authorised approver who is not the requester — or, for low-risk roles, auto-approved within policy and announced. On approval the broker grants the right in the target (adds the group, assigns the role or permission set) with an expiry; at expiry it removes it. Microsoft PIM implements this model for Entra roles, Azure resource roles and group membership or ownership (PIM for Groups); Enterprise One applies the same model to AWS permission sets through groups that C-13 toggles and to database and cluster access through the gateway. Expiry in a target is not always revocation: removing the group in IAM Identity Center stops *new* role sessions, but IAM role sessions already obtained through the permission set remain valid until their session duration ends, and AWS's documented way to cut them short is a deny policy naming the user, kept in place until the longest session could have expired. Enterprise One therefore sets each permission set's session duration no longer than the role's maximum activation, and C-13's early-revocation action applies that deny policy.

### 43.4.6 Just-Enough Administration

Even an activated role should allow only the commands the task needs. Mechanisms differ by platform: Windows PowerShell's **JEA** limits users to specific cmdlets, functions and external commands, can run them under virtual accounts or group-managed service accounts on the user's behalf, and records transcripts; on Linux, `sudo` rules with explicit command lists; in Kubernetes, narrowly scoped RBAC roles (Chapter 59); in databases, task-specific roles rather than superuser; at the session gateway, command allow-lists (Lab 47 refuses commands outside the role's list). JEA turns "administrator" into a set of named operations, which is also what makes recordings reviewable.

### 43.4.7 Session recording

Recordings serve three purposes: deterrence, investigation and evidence. To serve the last two they must be complete, attributable and tamper-evident. Lab 47 records a real pseudo-terminal session in the asciicast v2 format and chains a SHA-256 hash over every line, signing the final hash with Ed25519; Listing 43.2 verifies it, and any edit fails verification.

*Listing 43.2 — Verifying a hash-chained, signed session recording (excerpt of `labs/lab-47-jit-pam/src/pam.py`; Python 3.13; teaching code).*

```python
def verify(self, rec: dict) -> bool:
    h = b"\x00" * 32
    for line in rec["cast"].splitlines():
        h = hashlib.sha256(h + line.encode()).digest()
    if h.hex() != rec["final"]:
        return False
    try:
        self.key.public_key().verify(bytes.fromhex(rec["signature"]), h)
        return True
    except InvalidSignature:
        return False
```

In production, recordings go to append-only storage with retention matching audit requirements, the signing key is held in KMS, and recordings are indexed by command so that reviewers can find "every `DROP` on the ledger database" rather than watching hours of video. Recordings capture personal data and sometimes secrets typed on screen; access to them is itself privileged and logged.

### 43.4.8 Break-glass accounts

Break-glass accounts exist for the failure of the normal path: the IdP is down, PAM is down, approvers are unreachable, the conditional-access policy locks everyone out. Enterprise One's design:

- **Few and specific**: two accounts per control plane (IdP tenant, AWS organisation), cloud-only where the plane is in the cloud, not dependent on the systems they recover.
- **Strong, split custody**: hardware security keys and credentials sealed in two physical safes held by different custodians.
- **Loud**: any sign-in raises a critical alert to the security operations centre and the CISO's on-call; every use requires a review within 24 hours (Lab 47).
- **Recorded and rotated**: sessions still recorded where possible; credentials rotated and resealed after use.
- **Tested**: the procedure is exercised quarterly, including the alert.

Break-glass *accounts* are for the failure of C-01 or C-13 themselves. A different, lighter path covers the case where PAM works but no approver can be reached: **emergency activation** of a person's own eligible role inside C-13 — a one-hour grant without approval, a critical alert and a review within 24 hours (Lab 47 calls it `break_glass`). Section 43.7.3 explains why frequent use of it is a design defect, not a procedure.

### 43.4.9 Privileged identity lifecycle

Eligibility for privileged roles is an entitlement like any other, but stricter: requested through IGA with owner approval (Chapter 42), certified by the role owner every six months, removed automatically at a move or departure (Chapter 41), and suspended when the person's personal risk is high (Chapter 40). Personal administrator accounts (`adm-` accounts) are separate identities linked to their owner's primary identity, created and deleted with the eligibility, never used for e-mail. Privileged service accounts follow the non-human lifecycle with a human owner (Chapter 29).

### 43.4.10 Administrative access monitoring

Monitoring looks for privilege used outside its controls: privileged actions in target audit logs without a corresponding PAM session or activation; activations outside change windows or without tickets; break-glass sign-ins; changes to eligibility, approver groups and PAM policy; sessions from devices that are not PAWs; recordings with commands outside the role's normal pattern. NIST SP 800-53's AC-6(9) asks organisations to log the use of privileged functions; the useful part is correlating that log with the grant that should explain it.

## 43.5 End-to-end flows

### 43.5.1 The elevation in one figure

Figure 43.2 is interactive in the HTML edition: just-in-time elevation, emergency activation and five attacks.

<!-- html-figure: ch43-jit -->
<!-- static-only -->
*Figure 43.2 — Just-in-time elevation through PAM: normal, emergency activation and five attacks. Interactive in the HTML edition.*

| Step | Just-in-time elevation | Emergency activation | Attacks |
|---|---|---|---|
| 1 | Activate db-admin, 2 h, ticket, AAL3, from a PAW | Approvers unreachable during an outage | Phished session cannot produce a fresh AAL3 gesture |
| 2 | Approval by an authorised approver, not the requester | 1-hour grant, no approval, critical alert | Self-approval refused |
| 3 | Grant exists until expiry | Session still recorded | Direct connection to the target refused (gateway only; password unknown) |
| 4 | Session through the gateway; credential injected | Credential rotated after use | Keylogged vault password insufficient without managed device and hardware key |
| 5 | Allowed commands only; recorded, hash-chained, signed | Review within 24 hours | Edited recording fails verification |
| 6 | Credential rotated at session end | — | — |
| 7 | Grant expires; recording archived | — | — |
<!-- /static-only -->

### 43.5.2 Standing versus eligible

Enterprise One measures standing privilege directly: the number of identities holding an active privileged role at a random moment outside incidents. The target is zero for human identities in the control plane; Lab 47's broker reports `standing()` for the same purpose.

### 43.5.3 A database administrator fixes the ledger at night: a complete walkthrough

At 01:40 the ledger database's replication lag alarms. The on-call database administrator, `u-dba-1`, must vacuum and re-index two tables on `ledger-db-01` (privileged elevation flow AF-07, decision AZ-08).

1. **Workstation and sign-in (C-31, C-01, C-08).** She opens her privileged access workstation — managed by C-31, TPM-attested, no e-mail or browser for general use — and signs in to C-01 with her `adm-` identity and a hardware security key (AAL3).
2. **Activation request (C-13).** In C-13 she activates her eligible role `db-admin` for two hours, citing incident `INC-20931` and the justification "replication lag; vacuum and reindex ledger_entries". C-13 checks: eligible (granted through IGA, certified in May); duration within the role's four-hour maximum; AAL3 and a PAW device in the token's context.
3. **Approval (C-13).** On-call roles at night use a pre-agreed pattern: the incident commander, an authorised approver, approves from his phone. The request cannot be approved by the requester or by anyone outside the approver group (Lab 47). The grant runs until 03:42.
4. **Session (C-13 gateway → ledger-db-01).** She opens a database session through C-13's gateway. The gateway checks the grant, checks out the vaulted `postgres` credential — unknown to any person since onboarding — and injects it; `ledger-db-01` accepts administrative connections only from the gateway.
5. **Work under command policy.** The role's command policy allows `VACUUM`, `REINDEX`, `ANALYZE` and read queries on system views; a `DROP` or a change to roles would be refused. The session is recorded and hash-chained.
6. **Rotation and expiry (C-13).** She ends the session at 02:25. The gateway checks the credential in, and C-13 rotates the `postgres` password; at 03:42 the grant expires. Nothing she saw during the session is usable tomorrow, and she holds no privilege.
7. **Records (C-13 → C-38 → C-29).** The activation, approval, checkout, recording (with its signed final hash), rotation and expiry go to C-38. C-29 correlates the database's own audit log with the PAM session: every privileged statement in the database log falls inside a recorded session with an approved grant.
8. **Review.** The next morning the incident review links `INC-20931` to the recording; the reviewer checks the commands used against the justification.

**Failure branch — the approver who could not be reached, and the session that was not PAM's.** (a) At 01:45 the incident commander does not answer. Waiting is not acceptable for a payment system, so she uses C-13's emergency activation of her own eligible role (Section 43.4.8): a one-hour grant without approval, a critical alert to the security operations centre and the CISO's on-call, a review due within 24 hours, and the same gateway, recording and rotation (Lab 47). The sealed break-glass accounts are not touched — C-01 and C-13 are working. The review the next day confirms the emergency and records two findings: the approver rota had a gap, and — per Section 43.7.3 — on-call database repair is a candidate for pre-approved self-activation rather than a recurring emergency. (b) A week later, C-29 sees privileged statements in `ledger-db-01`'s audit log at 14:10 with no PAM session. The source is a reporting server whose old maintenance script still connects with a long-forgotten database superuser created before PAM onboarding. Discovery (Section 43.4.1) had missed it because the account was created inside the database, not in the directory. The response is to vault and rotate the account, replace the script's credential with a workload identity and a read-only role (Chapter 35), and add database-level account discovery. Monitoring caught it because it compared the *use* of privilege with the *grants* that should explain it.

## 43.6 Failure modes

### 43.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| PAM outage | Vault or broker unavailable | No privileged access during an incident | HA; break-glass path independent of PAM; tested |
| Approval delay | Approvers unavailable | Slow incident response; pressure for standing access | On-call approver rotas; policy-based auto-approval with alerts for low-risk roles |
| Rotation failure | Target unreachable at check-in | Credential seen by a person stays valid | Retry; mark account "rotation pending"; block new checkouts until rotated |
| Undiscovered accounts | Local accounts, embedded credentials | Privilege outside PAM | Continuous discovery; compare privileged use with grants |
| Recording gaps | Protocols not proxied; direct access left open | Unattributable actions | Gateway-only network access to targets; alerts on direct connections |
| Break-glass rot | Untested credentials, expired keys | Emergency access fails in the emergency | Scheduled tests; key inventory |

*Table 43.3 — Operational failure modes of PAM.*

### 43.6.2 Common mistakes

- Vaulting passwords but leaving administrators with standing group membership.
- Privileged sessions from daily-use laptops.
- Break-glass accounts that depend on the IdP or PAM they are meant to recover.
- Approval workflows that let administrators approve each other's requests in pairs without oversight.
- Recording everything and reviewing nothing.
- Leaving PAM's own administrators outside PAM.

## 43.7 Trade-offs

### 43.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Privilege model | Standing · eligible with self-activation · eligible with approval | Approval for control-plane roles; self-activation with MFA and alert for low-risk operational roles | Approver availability |
| Credential handling | Show password · inject · certificate/ephemeral credentials | Inject where protocols allow; ephemeral certificates (SSH, Chapter 38) where supported | Gateway protocol support |
| Cloud elevation | PAM proxy · native JIT (PIM, permission sets toggled by PAM) | Native mechanisms with PAM orchestration and logs | Several control points |
| Recording scope | All privileged sessions · risk-based | All control-plane and production data sessions | Storage; privacy |
| Command control | None · allow-lists (JEA) | Allow-lists for routine roles; full shells only with dual approval | Role design effort |
| Break-glass custody | Single holder · split custody | Split custody with alerting | Slower access |

*Table 43.4 — Privileged access decisions.*

### 43.7.2 Comparison with alternatives

Native just-in-time features in IdPs and clouds (for example PIM for Entra and Azure roles) cover their own control planes well; PAM suites add vaulting and session control for heterogeneous on-premises systems, databases and network devices. Ephemeral credentials — short-lived SSH certificates, database credentials issued per session by a secrets engine (Chapter 35) — remove the need to rotate shared passwords at all and are preferable where targets support them. Workload identity (Chapters 29–33) removes privileged service-account passwords from PAM's scope altogether.

### 43.7.3 When not to use it

- **Vaulting service-account passwords that could be workload identities.** A vaulted password fetched by a workload is still a long-lived secret; use platform-attested workload identity and short-lived credentials (Chapters 29, 33, 35) and keep PAM for human privilege.
- **Recording sessions that are not privileged.** Recording ordinary users' work raises privacy and labour-law issues and costs storage without security value; limit recording to privileged sessions and say so in policy.
- **Approval for every on-call activation.** Where an approval delay endangers availability, use pre-approved eligibility with self-activation, AAL3, a short maximum duration and an immediate alert — and review afterwards — rather than training people to use break-glass.
- **A PAM proxy in front of cloud control planes with good native controls.** Proxying cloud APIs breaks tooling and duplicates native audit; use native JIT (role activation, permission sets) orchestrated and logged by PAM.
- **Local administrator rights on developer laptops.** PAM sessions are the wrong tool for "install this tool"; use endpoint privilege management or managed software catalogues and keep developers as standard users.
- **PAM as the only protection of the identity plane.** PAM is itself tier 0; its compromise is total. Protect it with separate administrators, PAWs, hardware keys and monitoring, and keep break-glass independent of it.

## 43.8 Production reality

### 43.8.1 Architecture at Enterprise One

- **C-13** in two regions; vault keys in KMS/HSM (C-26); gateways for SSH, RDP, PostgreSQL and the Kubernetes API; recordings to append-only storage, signed with a KMS key.
- **Eligibility** for all human privileged roles (directory, IdP, AWS, clusters, databases, PAM, IGA, KMS); zero standing privilege for human control-plane administrators.
- **Activation:** AAL3 from PAWs; approval for control-plane roles; self-activation with alert for operational roles; maximum durations 2–8 hours by role (illustrative).
- **AWS:** permission sets assigned through groups that C-13 toggles (C-09), with session durations no longer than the activation maximum and a deny-policy action for early revocation; root users sealed (break-glass only).
- **Break-glass:** two accounts per control plane, split custody, critical alerts, quarterly tests.

### 43.8.2 Operations and monitoring

Metrics: standing privileged assignments (target zero); activations per role per week and their durations; activations without tickets; privileged actions without PAM sessions; rotation failures outstanding; break-glass uses and review completion; recordings reviewed against a sample plan.

## 43.9 Security

| Category | Content |
|---|---|
| Assets | Vaulted credentials and vault keys; eligibility and approval policy; recordings and their signing key; PAWs |
| Threat actors | External attackers seeking privilege; malicious administrators; attackers with a foothold on an administrator's device |
| Entry points | Administrator sign-in; approval channel; gateway; vault API; break-glass procedure; PAM administration |
| Trust boundaries | TB-8 administration plane; TB-9 key custody; TB-5 AWS accounts |
| Attack scenarios | Stolen admin session activates a role (Spoofing); approver collusion (Elevation of privilege); keylogger on an endpoint captures vault access (Spoofing — Section 43.10.3); bypass of the gateway to targets (Elevation); recording tampering (Repudiation); PAM compromise (Elevation, total) |
| Preventive controls | Eligibility not standing; AAL3 with hardware keys; PAWs; separate approvers; injection and rotation; gateway-only target access; JEA |
| Detective controls | Privileged use without grants; break-glass alerts; approval anomalies; recordings indexed by command |
| Recovery | Revoke eligibility; rotate all vaulted credentials; rebuild PAWs; review recordings (Chapter 56) |

*Table 43.5 — PAM threat model.*

## 43.10 Practice

### 43.10.1 Practical implementation: Lab 47

Lab 47 (`labs/lab-47-jit-pam/`) implements a just-in-time broker (eligibility, AAL3, justification and ticket, maximum duration, approver who is not the requester, automatic expiry, break-glass with alert and review), a vault (AES-256-GCM under an in-memory key; checkout only under an active grant; exclusive checkout; rotation on check-in) and a recorder that runs a real command in a pseudo-terminal, writes an asciicast v2 recording with a hash chain and an Ed25519 signature, and enforces a command allow-list. 9 tests. The broker is a teaching implementation of what Vault/OpenBao and recorded SSH provide. Run `make test`.

### 43.10.2 Exercises

1. Add dual approval for control-plane roles to Lab 47 (two distinct approvers, neither the requester).
2. Extend the recorder to index commands and produce a review report of all commands matching a pattern.
3. Implement "rotation pending": if rotation fails at check-in, block new checkouts until it succeeds.
4. Write Enterprise One's break-glass test plan, including how you verify that the alert fired.
5. List the privileged accounts in a system you know and classify them with Table 43.2.

### 43.10.3 Investigation

LastPass's updates of December 2022 and February–March 2023 describe a second incident built on the first: using information from an August 2022 compromise, the threat actor targeted a senior DevOps engineer, one of four with access to a corporate vault holding decryption keys. The attacker exploited a remote-code-execution vulnerability in a third-party media software package on the engineer's home computer, installed a keylogger, and captured the engineer's master password as it was typed after MFA, gaining access to the corporate vault and its highly restricted shared folders; with the keys and AWS access keys found there, the attacker reached cloud storage containing production backups, including encrypted customer vault data, until 26 October 2022. LastPass's own update of 1 March 2023 confirms that restricted secrets for cloud-based backup storage were stolen and lists the data taken. Analyse: which PAM principle each step violated (privileged access from a non-PAW device; a typed secret as the only barrier after MFA; standing access to decryption keys held by four people; long-lived cloud access keys inside a vault); how device-bound access to the vault (Chapter 40), hardware-key reauthentication for each checkout, just-in-time access to the key folders, and short-lived cloud credentials (Chapter 33) would have changed the attacker's path; and why "the engineer completed MFA" was not a defence.

### 43.10.4 Architecture challenge

Enterprise One will move from a password-vault-only PAM to zero standing privilege across Active Directory, Entra ID, AWS, Kubernetes and databases within a year. Design the programme: discovery and onboarding order; which roles get approval and which self-activation; the PAW rollout; how emergency access works for each control plane; how recordings are reviewed without watching them all; how eligibility is governed with IGA; and the metrics that show standing privilege falling to zero.

### 43.10.5 Review questions

1. What is the difference between eligible and active assignments?
2. Why should administrators never know vaulted passwords, and what makes that possible?
3. What does a privileged access workstation protect against?
4. What makes a session recording usable as evidence?
5. Name five properties of a good break-glass design.
6. What does administrative access monitoring compare?

## Key takeaways

- Privilege is an event: eligibility plus time-bound activation with AAL3, justification and an independent approver.
- Inject vaulted credentials and rotate on check-in, so that nothing a person saw stays valid.
- Exercise control-plane privilege only from privileged access workstations, with commands limited to the task.
- Record privileged sessions tamper-evidently; make break-glass loud, rare, reviewed and tested.
- Compare privileged use with grants — and protect PAM itself as tier 0.

## Further reading

- Microsoft Learn, *What is Microsoft Entra Privileged Identity Management?* — eligible versus active assignments.
- Microsoft Learn, *Enterprise access model* and *Just Enough Administration overview*.
- NIST SP 800-53 Rev. 5, AC-6 and its enhancements (5) and (9).
- LastPass, "Security Incident Update and Recommended Actions", 1 March 2023.

## Official references

- Microsoft, *What is Microsoft Entra Privileged Identity Management?*, Microsoft Learn, accessed 2026-11-23 [MS-PIM].
- Microsoft, *Just Enough Administration*, Microsoft Learn, accessed 2026-11-23 [MS-JEA].
- PCI Security Standards Council, *PCI DSS v4.0.1*, June 2024, Requirements 8.2.2 and 8.4.1 [PCI-DSS-4.0.1].
- NIST SP 800-53 Rev. 5, AC-6(5), AC-6(9) [NIST-SP-800-53r5].
- LastPass, *Security Incident Update and Recommended Actions*, 1 March 2023 [LASTPASS-2023].
