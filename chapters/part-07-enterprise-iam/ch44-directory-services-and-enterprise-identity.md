---
chapter: "44"
title: "Directory Services and Enterprise Identity"
part: "VII"
status: COMPLETE
version: 0.1.3
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Kerberos, NTLM, LDAP and RADIUS protocol mechanics: Chapter 18"
  - "Federation protocols (SAML, OIDC) and brokers: Chapters 12, 16, 17"
  - "Privileged access controls in depth: Chapter 43"
  - "Directory attack techniques in depth: Chapter 54"
enterprise_one_elements: [C-01, C-02, C-06, C-09, C-11, C-12, C-13, C-19, C-29, C-31, C-37, C-38, AP-01, AP-02, TB-2W, TB-6, TB-8, AF-01, AF-02, AF-03, AF-06, AZ-04, LF-01]
labs: ["49"]
code: [labs/lab-49-legacy-kerberos-ldap/src/directory.py, labs/lab-49-legacy-kerberos-ldap/src/ldap_safe.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 44 — Directory Services and Enterprise Identity

## Chapter overview

Directories are where enterprise identity lives: the accounts, groups, devices and attributes that every other system reads. Active Directory has been the centre of most enterprises for a quarter of a century, and it still authenticates Windows devices and legacy applications with Kerberos and LDAP; Microsoft Entra ID and other cloud directories now hold the identities that sign in to SaaS and cloud platforms; LDAP directories serve Unix systems and applications. Most organisations run several, synchronised, and attackers know that whoever controls the directory controls everything.

This chapter explains Active Directory, Entra ID and LDAP directories as identity stores; directory synchronisation and hybrid identity; federation as the way to stop applications binding to directories; directory design and group management; directory security — tiering, the enterprise access model, hardening; the identity source of truth; and modernisation. Lab 49 — Chapter 18's Kerberos and LDAP lab — now runs a real OpenLDAP server with tiered access controls, TLS-only binds and injection tests. The investigation analyses Zerologon (CVE-2020-1472), a flaw that let an unauthenticated attacker on the network take over a domain controller.

## Learning objectives

After studying this chapter you will be able to:

1. Describe Active Directory, Entra ID and LDAP directories and what each is authoritative for.
2. Design directory synchronisation and choose a hybrid authentication method.
3. Design an OU and group structure for delegation, policy and lifecycle.
4. Apply tiering and the enterprise access model to directory administration.
5. Harden LDAP access: TLS, ACLs, filter escaping, unauthenticated binds.
6. Plan the modernisation of a directory-centred estate.

## 44.1 Why

### 44.1.1 Historical background

Each generation of directory answered the limits of the last. **Per-system user lists** — `/etc/passwd`, application user tables — meant one account per system per person and no way to remove someone everywhere. **X.500** directories offered a global, hierarchical model, but their access protocol was heavy; **LDAP** was the lightweight access protocol that outlived it, and its current specification, a set of documents from RFC 4510 (the road map) to RFC 4519 (schema for user applications), dates from June 2006. **Active Directory** combined an LDAP-accessible directory with Kerberos authentication, group policy and DNS integration, and became the workforce identity store for Windows enterprises: one account to sign in to the device, the file server and intranet applications (Chapter 18).

Cloud services needed something AD could not provide on the internet: an identity provider speaking SAML and OpenID Connect to SaaS. **Cloud directories** filled that role, synchronised from AD; Microsoft announced on 11 July 2023 that Azure Active Directory was becoming **Microsoft Entra ID**. The result in most enterprises is hybrid: AD remains authoritative for what it serves — Windows devices, Kerberos and LDAP applications — while the cloud directory is the IdP for everything modern, and the two are kept consistent by synchronisation. The security story followed the same arc: AD's administrative model was flat enough that compromising one administrator often meant compromising the domain, which Microsoft's tier model and later its enterprise access model addressed (Section 44.4.8).

### 44.1.2 Problems being solved

- **One identity per person** across devices, applications and clouds.
- **Consistent attributes and groups** where many systems need them.
- **Authentication for legacy protocols** (Kerberos, LDAP) alongside federation for modern ones.
- **Containing directory compromise**, the shortest path to total compromise.
- **A path off legacy directories** without breaking what still depends on them.

## 44.2 Foundations

### 44.2.1 Where this sits

<!-- html-figure: ch44-where -->
<!-- static-only -->
![Figure 44.0 — Where directory services sit in the enterprise identity platform (CD-8)](../../diagrams/canonical/CD-8.svg)

Highlighted in the interactive edition: Directory (AD) (C-02); Workforce IdP (C-01); Identity Center (C-09); SCIM services (C-37); IGA / CIEM (C-11); HR system (C-12); PAM (C-13); Workforce; Applications.
<!-- /static-only -->

*Figure 44.0 — Where directory services sit in the enterprise identity platform (CD-8).*

In canonical diagram CD-8, directories are the access layer's stores. Enterprise One's on-premises Active Directory C-02 authenticates Windows devices and legacy applications with Kerberos and LDAP (AF-03, Chapter 18) inside TB-6; Microsoft Entra ID is the workforce IdP C-01, signing employees in to modern applications with OIDC and SAML (AF-01, AF-02; Chapters 12 and 16) and federating to AWS through IAM Identity Center C-09 (Chapter 33). Users and groups flow from the HR system C-12 through IGA C-11 (Chapters 41 and 42) into C-02 — for the identities that need AD — and from C-02 into C-01 by synchronisation; cloud-only identities, including all cloud administrators, are created in C-01 directly. Applications that cannot federate receive accounts through SCIM services C-37 (Chapter 19), and Kerberos-only web applications are reached through the access proxy C-19 rather than the VPN (Chapter 39). Directory administration is the administration plane TB-8, through PAM C-13 (Chapter 43). Authentication and directory changes are logged to C-38 and analysed by C-29, where directory attacks are among the first things detected (Chapter 53). The directories are **targets** of the source of truth, not the source (Section 44.4.9).

### 44.2.2 Before you read

- **Chapter 18** — Kerberos, NTLM and LDAP mechanics, and Lab 49's teaching model.
- **Chapter 41** — lifecycle and the source of truth.
- **Chapter 43** — privileged access and the enterprise access model.
- **Chapter 16** — OIDC sign-in at relying parties.

### 44.2.3 Key terms

| Term | Meaning |
|---|---|
| Directory | A database of identities, groups and other objects optimised for lookups, with access control and replication. |
| Active Directory Domain Services (AD DS) | Microsoft's on-premises directory: domains, forests, domain controllers, Kerberos, LDAP, group policy. |
| Domain controller (DC) | A server holding a writable (or read-only) copy of an AD domain and running its authentication services. |
| Microsoft Entra ID | Microsoft's cloud directory and identity provider (formerly Azure Active Directory). |
| LDAP | Lightweight Directory Access Protocol (RFC 4510–4519). |
| Directory synchronisation | Copying identities, groups and attributes from one directory to another. |
| Hybrid identity | Identities that exist in an on-premises directory and a cloud directory, kept consistent by synchronisation. |
| Password hash synchronisation (PHS) | Hybrid sign-in in which the cloud validates against a synchronised hash of the on-premises password. |
| Pass-through authentication (PTA) | Hybrid sign-in in which on-premises agents validate passwords against AD. |
| Tier 0 / control plane | Systems and accounts that control identity itself (DCs, sync, PAM, identity administrators). |

*Table 44.1 — Directory terms.*

## 44.3 Mental models

### 44.3.1 The directory is a database of trust

Every group membership, every attribute an application reads, every account's password is a decision about access. Whoever can write to the directory can change those decisions.

**Rule:** treat write access to any directory object that confers access as privileged, and log every such write.

### 44.3.2 Tier 0 is anything that can control the directory

Domain controllers, the accounts that administer them, the synchronisation server and its accounts, PAM, backup systems holding directory data, and the workstations used for administration all control the directory, directly or indirectly. Compromise of any one is compromise of all.

**Rule:** identify every system and account that can control the directory, protect it as tier 0, and never let a lower tier administer it.

### 44.3.3 Directories are targets of the source of truth

HR and IGA decide who exists and what they hold; directories store the result. Editing the directory by hand creates state nobody owns.

**Rule:** provision directories from IGA, and treat any directory change that IGA did not make as drift to explain.

### 44.3.4 Federate instead of binding

An application that binds to LDAP with the user's password sees the password, needs network access to the directory, and cannot use passkeys or conditional access. A federated application receives a signed assertion.

**Rule:** move applications from LDAP binds and Kerberos to federation (OIDC, SAML) or behind an identity-aware proxy; keep binds only where nothing else is possible.

### 44.3.5 Groups are policy

A group that grants access to payments systems is an authorization policy written as a list of members. It deserves an owner, a purpose, a review and an expiry — like code.

**Rule:** give every access-granting group an owner and a purpose, keep nesting shallow, and manage membership through IGA.

## 44.4 Mechanics

### 44.4.1 Active Directory

AD DS organises objects into **domains** (replication and policy boundaries) inside a **forest** (the security boundary), served by **domain controllers** that hold the directory, run the Kerberos KDC and answer LDAP. Computers join the domain and authenticate with machine accounts; users sign in with Kerberos (NTLM where Kerberos cannot be used); **group policy** configures devices; **trusts** connect domains and forests. Chapter 18 explains the protocols. For identity engineering, four properties matter: everything authenticates against DCs, so DCs are tier 0; group membership drives access to files, applications and administration; service accounts with service principal names receive Kerberos tickets that any user can request, so weak service-account passwords can be cracked offline (Kerberoasting, Chapter 18); and accounts holding the domain's replication rights ("Replicating Directory Changes" and related extended rights — by default administrators and domain controllers) can imitate a domain controller's replication and retrieve password hashes, including the KRBTGT account's, from any DC (DCSync), so those rights are tier 0. Microsoft is phasing out NTLM (Chapter 18), and LDAP signing and channel binding protect LDAP against relay.

### 44.4.2 Microsoft Entra ID

Entra ID is a cloud directory and identity provider: users, groups, devices, applications (app registrations and service principals), and the policy that governs sign-in — Conditional Access, continuous access evaluation (Chapter 40), Privileged Identity Management (Chapter 43), access reviews and entitlement management (Chapter 42). Applications integrate by federation (OIDC, SAML) rather than by reading the directory with user credentials; programmatic access uses Microsoft Graph with application or delegated permissions — itself an attack surface, as Chapter 41's investigation shows. In a hybrid estate, most users are synchronised from AD; identities that must not depend on AD — cloud administrators, break-glass accounts — are cloud-only.

### 44.4.3 LDAP directories

LDAP directories (OpenLDAP, 389 Directory Server and others) store entries in a tree, described by schemas (RFC 4512, RFC 4519), searched with filters (RFC 4515), and protected by authentication (RFC 4513) and server-specific access controls. Three details recur in incidents. **Filter injection**: filters built by string concatenation let input such as `*` change their meaning; RFC 4515 escaping prevents it (Chapter 18). **Simple binds without TLS** expose passwords; servers can require a protected connection. **Unauthenticated binds**: under RFC 4513, a bind with a name and an empty password is an unauthenticated bind that some servers accept, so applications that "authenticate" users by binding must reject empty passwords. Lab 49 demonstrates all three against a real OpenLDAP 2.6.10 server; Listing 44.1 is the part of its generated configuration that requires TLS for simple binds and keeps tier-0 passwords out of the help desk's reach.

*Listing 44.1 — OpenLDAP configuration generated by Lab 49: TLS required for simple binds; tier-0 passwords writable only by tier-0 administrators (excerpt of `labs/lab-49-legacy-kerberos-ldap/src/directory.py`; slapd 2.6.10; illustrative directory).*

```text
TLSProtocolMin 3.3
security simple_bind=128
...
access to dn.subtree="ou=tier0,ou=people,{BASE}" attrs=userPassword
  by self =xw
  by group.exact="cn=tier0-admins,{G}" =w
  by anonymous auth
  by * none
access to attrs=userPassword
  by self =xw
  by group.exact="cn=helpdesk,{G}" =w
  by group.exact="cn=tier0-admins,{G}" =w
  by anonymous auth
  by * none
```

### 44.4.4 Directory synchronisation

Synchronisation copies objects and attributes between directories. Between AD and Entra ID, Microsoft offers **Microsoft Entra Connect Sync**, a synchronisation server installed on premises, and **Microsoft Entra Cloud Sync**, in which provisioning runs in Microsoft's cloud and lightweight on-premises agents with outbound-only connections bridge to AD — configured in the cloud, with multiple agents for failover and support for disconnected forests. Whichever is used, three rules apply. The synchronisation identity and server (or agents) are **tier 0**, because they can read and write identity data in both directories. **Scope** is explicit: only the OUs and groups that the cloud needs are synchronised, and privileged on-premises accounts are not. **Direction** follows authority: attributes flow from their source (HR via IGA into AD, AD into Entra ID), with write-back limited to what is necessary and documented.

### 44.4.5 Identity federation and hybrid identity

Hybrid sign-in has three methods. With **password hash synchronisation**, Entra ID validates sign-ins against a synchronised hash of the on-premises password and needs no additional on-premises infrastructure. With **pass-through authentication**, agents on premises validate passwords against AD. With **federation**, Entra ID redirects sign-in to another identity provider, such as AD FS. Microsoft recommends using or enabling password hash synchronisation with whichever method is chosen, as a backup when the primary method is unavailable and because its leaked-credential reporting requires it. Enterprise One uses passkeys for the workforce (Chapter 8), so passwords matter mainly for legacy paths; it uses password hash synchronisation and no on-premises federation server, removing a tier-0 server from the internet path. Federation between organisations (partners, Chapter 17) is a different matter from hybrid sign-in.

### 44.4.6 Enterprise directory design

Directory structure should serve **delegation and policy**, not mirror the organisation chart, which changes monthly. Enterprise One's AD has top-level OUs by tier — tier-0 objects (DCs, tier-0 accounts and groups, sync and PAM servers), servers, workstations, users, service accounts, groups — so that delegation and group policy follow tiers; departments are attributes, not OUs. Every object carries the immutable identifier that links it to its source (employee number for people, catalogue identifier for services). Naming is consistent and meaningless to attackers (`adm-` prefixes identify administrator accounts to defenders, which attackers also see; Enterprise One accepts that trade-off for operational clarity). Forest design follows security boundaries: production and non-production identities live in separate forests or tenants — the reasoning AP-02 applies to populations, applied to environments.

### 44.4.7 Group management

Groups come in kinds — security and distribution; in AD, scopes (domain local, global, universal); in Entra ID, assigned and dynamic membership. Enterprise One's rules: access-granting groups are created and populated only by IGA (Chapter 42), each with an owner, a purpose and a review cycle; **dynamic groups** compute birthright from attributes (department, job) and are owned by the IGA team because their rules are policy; nesting is at most one level, because deep nesting hides who has access; groups that grant tier-0 rights contain only tier-0 accounts and are monitored for any change. Groups are also the unit that crosses into the cloud: what is synchronised to Entra ID becomes claims in tokens (Chapter 16), so group sprawl becomes token bloat.

### 44.4.8 Directory security

**Tiering.** Microsoft's AD tier model separated administration into Tier 0 (domain controllers and identity), Tier 1 (servers and applications) and Tier 2 (workstations and users), with the rule that higher-tier credentials never touch lower-tier systems. The **enterprise access model** generalises it: Tier 0 becomes the control plane, Tier 1 splits into management and data/workload planes, Tier 2 into user and application access, and lower planes must not be able to control higher ones. Lab 49's ACLs express the core of it: the help desk can reset staff passwords, not tier-0 administrators' passwords, and cannot change the tier-0 administrators group.

**Hardening.** Patch domain controllers quickly (Section 44.10.3); require LDAP signing and channel binding; phase out NTLM; use group managed service accounts with random, rotated passwords instead of human-chosen service-account passwords; restrict who can log on to DCs and tier-0 systems; administer only from privileged access workstations through PAM (Chapter 43); remove unused accounts and stale trusts; monitor for directory attack signatures — unusual Kerberos ticket requests, replication requests from non-DCs, changes to privileged groups and to the AdminSDHolder object, whose permissions the SDProp process copies every 60 minutes (by default) onto every protected account and group — so an access-control entry planted on AdminSDHolder reappears on all administrator accounts even after it is removed from them (Chapter 54).

**Help-desk processes.** Password and authenticator resets are a directory write performed by people under pressure. Resets for privileged accounts go through tier-0 administrators only, with identity verification that does not rely on knowledge an attacker can collect (Chapter 11).

### 44.4.9 Identity source of truth

Every attribute has one authoritative source (Chapter 41, Section 41.3.2). At Enterprise One: HR (C-12) for employment, department, job, manager and start and end dates; IGA (C-11) for entitlements and access-granting group membership; device management (C-31) for devices; the service catalogue for workloads; the workforce IdP (C-01) for the e-mail address and authentication methods. AD and Entra ID are authoritative for nothing except their own technical attributes. This matters most during incidents: if a directory is compromised, it can be rebuilt from the sources, and drift found by reconciliation is an indicator of compromise as well as of process failure.

### 44.4.10 Enterprise identity modernisation

Modernisation shrinks the directory's attack surface without breaking what depends on it:

1. **Cloud-first identity:** new applications federate to C-01; cloud administrators are cloud-only with PIM; break-glass accounts do not depend on AD.
2. **Application migration:** LDAP-binding and Kerberos web applications move to federation or behind the identity-aware proxy (Chapter 39); each migration removes a reason for network access to DCs.
3. **Protocol retirement:** NTLM phased out; legacy authentication protocols disabled in the cloud.
4. **Device management:** devices joined to the cloud directory and managed by C-31, reducing dependence on group policy.
5. **Shrinking AD:** what remains is the authentication of Windows devices and a list of legacy applications with owners and dates.

Few enterprises can remove AD entirely; the goal is that its compromise no longer means compromise of the cloud.

## 44.5 End-to-end flows

### 44.5.1 Hybrid identity at Enterprise One

Figure 44.1 shows how identities and sign-ins flow through Enterprise One's directories.

```mermaid
flowchart LR
    HR["HR system C-12"] --> IGA["IGA C-11<br/>source of entitlements"]
    IGA -- "users and groups that need AD" --> AD["Active Directory C-02<br/>Kerberos, LDAP, GPO"]
    IGA -- "cloud-only identities and admins" --> EID["Entra ID C-01<br/>workforce IdP"]
    AD -- "Cloud Sync agents (outbound)<br/>scoped OUs, password hash sync" --> EID
    AD -- "Kerberos tickets" --> LEG["Legacy apps (AF-03)"]
    EID -- "OIDC / SAML" --> APPS["Modern apps and SaaS (AF-01, AF-02)"]
    EID -- "SAML" --> AWS["IAM Identity Center C-09"]
    EID -- "SCIM provisioning" --> APPS
    PAM["PAM C-13 (tier 0)"] -. "administers" .-> AD
    PAM -. "activates roles" .-> EID
```
<!-- html-figure: ch44-mmd-1 -->

*Figure 44.1 — Hybrid identity at Enterprise One: IGA provisions AD only where AD is needed; synchronisation flows one way into Entra ID, scoped and with password hash synchronisation; cloud administrators are cloud-only; PAM administers both.*

### 44.5.2 Directory designs against attack paths

Figure 44.2 is interactive in the HTML edition: three directory designs against six attack paths.

<!-- html-figure: ch44-ad-paths -->
<!-- static-only -->
*Figure 44.2 — Directory designs against six attack paths. Interactive in the HTML edition.*

| Attack path | Flat AD | Tiered model + PAWs | Tiering + cloud-first |
|---|---|---|---|
| Help-desk account phished | Compromise | Contained | Contained |
| Kerberoasting a weak service-account password | Compromise | Limited | Contained |
| Unpatched DC (Zerologon) | Compromise | Compromise | Limited (only patching closes it) |
| Synchronisation server compromised | Compromise | Limited | Contained |
| Cloud global administrator synchronised from AD | Compromise | Compromise | Contained |
| Application builds LDAP filters by concatenation | Compromise | Limited | Contained |
<!-- /static-only -->

### 44.5.3 A group change and a help-desk call: a complete walkthrough

A payments analyst, `ana`, needs read access to the legacy settlement-reports application, which authorises by AD group and authenticates with Kerberos behind the access proxy; the same group also grants a SaaS reporting tool through Entra ID. Separately, the help desk takes a call.

1. **Grant (C-11).** Her manager requests the `settlement-reports-read` entitlement in C-11; the owner approves; SoD checks pass (Chapter 42).
2. **Write to AD (C-11 → C-02).** C-11's AD connector adds `ana` to the AD group `g-settlement-reports-read` (in the groups OU, owned by the reports team). The connector's account can modify that OU's groups and nothing in the tier-0 OU.
3. **Synchronisation (C-02 → C-01).** Within minutes, the Cloud Sync agents — outbound only, scoped to the users and groups OUs — synchronise the membership to Entra ID. Tier-0 accounts are outside the scope and never synchronised.
4. **Legacy access (AF-03 via C-19).** She opens the reports application through the identity-aware proxy C-19 (Chapter 39); after OIDC sign-in, the proxy obtains a Kerberos service ticket for her to the application (a product-specific delegation feature; Chapter 18), and the application reads her group from the ticket's authorization data. No LDAP bind with her password happens anywhere.
5. **Modern access (AF-01).** The SaaS reporting tool receives her group in the token from C-01 at her next sign-in, and its SCIM provisioning from C-01 creates her account there.
6. **Records.** C-11 records the grant; C-02's security log records the group change by the connector account; C-01 records the synchronisation and sign-ins; C-29 checks that the AD change has a matching IGA grant — it does.
7. **The help-desk call (C-02, help desk).** At 16:30 a caller claiming to be the infrastructure lead, `adm-tier0-1`, asks the help desk to reset his password and MFA because he is "locked out before a change window". The help-desk operator's directory rights allow password resets for staff accounts only; the reset of a tier-0 account is refused by the directory itself (`insufficientAccessRights`, the behaviour Lab 49 tests on a real OpenLDAP server). The procedure routes tier-0 resets to tier-0 administrators with in-person or video verification against the HR photo (Chapter 11).
8. **Detection (C-29).** The refused attempt on a tier-0 account raises an alert; the security team calls the real `adm-tier0-1` on his known number. He is not locked out.

**Failure branch — the paths that tiering does not close.** Three things would have defeated this design. (a) *A help-desk role with too many rights*: had the help desk group held reset rights on the whole directory, step 7 would have succeeded, and the caller would have had a tier-0 account within minutes — the reason directory ACLs, not help-desk training alone, carry the control. (b) *A synchronised cloud administrator*: if the infrastructure lead's cloud administrator role were assigned to a synchronised account, a compromise of AD would grant control of the cloud tenant; cloud administrators are therefore cloud-only, with PIM (Chapter 43). (c) *A protocol flaw on the DC itself*: no ACL or tier helps when a domain controller can be taken over by an unauthenticated network request — Zerologon (Section 44.10.3) — which only patching closes. Defence in depth for the directory is ACLs and tiering for people and processes, cloud-only separation for the cloud control plane, and patch speed for the servers.

## 44.6 Failure modes

### 44.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Synchronisation outage | Agent or server down, credential expiry | New joiners and changes not in the cloud | Multiple agents; monitoring of sync age; password hash sync as backup sign-in |
| Over-broad sync scope | All OUs synchronised | Privileged and stale accounts in the cloud | Scoped OUs; exclusion of tier-0; review of scope changes |
| DC replication failure | Network, lingering objects | Inconsistent authentication | Replication monitoring; health checks |
| Group sprawl | Groups created ad hoc | Unknown access; token bloat | IGA-created groups only; owners; expiry |
| Hard-coded LDAP binds | Applications with service-account passwords | Credential exposure; outages at rotation | Federation; managed service accounts; inventory |
| Certificate expiry for LDAPS | Server certificate not renewed | Applications fail or fall back to plaintext | Automated renewal (Chapter 35); refuse plaintext |

*Table 44.2 — Operational failure modes of directory services.*

### 44.6.2 Common mistakes

- Synchronising privileged on-premises accounts into the cloud and assigning them cloud administrator roles.
- Treating the synchronisation server as an ordinary server.
- OU structures that mirror the organisation chart.
- Applications authenticating users by LDAP bind over plaintext, or accepting empty passwords.
- Help-desk rights over all accounts.
- Delaying domain-controller patches for change windows.

## 44.7 Trade-offs

### 44.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Sync engine | Connect Sync server · Cloud Sync agents | Cloud Sync where its features suffice (lighter on-premises footprint, outbound only); Connect Sync where required features are only there | Feature differences to verify per estate |
| Hybrid sign-in | PHS · PTA · federation | PHS (with passkeys) unless policy forbids hashes in the cloud | PTA/federation add on-premises tier-0 components |
| Cloud administrators | Synchronised · cloud-only | Cloud-only, always | Separate accounts to manage |
| Application integration | LDAP bind · Kerberos · federation · proxy | Federation; proxy for legacy web; bind only where nothing else works | Migration effort |
| AD structure | OU by organisation · OU by tier and object type | By tier and object type | Departments as attributes |
| Help-desk rights | Directory-wide · tier-scoped | Tier-scoped, enforced by ACLs | Escalation path for tier-0 |

*Table 44.3 — Directory decisions.*

### 44.7.2 Comparison with alternatives

Cloud-only directories avoid on-premises tier 0 entirely but cannot serve Kerberos devices and legacy applications without additional services. LDAP directories are simpler than AD and well suited to Unix estates and applications, but lack AD's device management. A meta-directory or virtual directory can present one view over several stores, at the cost of another component to secure. For most enterprises, hybrid with a shrinking AD is the practical path.

### 44.7.3 When not to use it

- **A directory as the application's authorization database.** Applications that encode fine-grained permissions as hundreds of directory groups make the directory a policy engine it is not; use roles for coarse access and a PDP for decisions (Chapters 22–27).
- **LDAP bind as an authentication method for new applications.** It exposes passwords and excludes passkeys and conditional access; use OIDC or SAML federation.
- **Active Directory for customers or partners.** AD is a workforce directory; use CIAM (C-03) for customers and federation through the partner broker C-06 for partners (AF-06; Chapters 11, 17, 48) — not guest accounts in the workforce directory, which Chapter 17 (Section 17.7.3) rules out.
- **Synchronising everything.** Synchronise only what the cloud needs; keep tier-0 and service accounts on premises.
- **A new on-premises federation server for hybrid sign-in.** It adds an internet-facing tier-0 system; prefer password hash synchronisation (or PTA where hashes cannot leave premises).
- **The directory as source of truth.** It is a target; use HR and IGA as sources, so that a compromised directory can be rebuilt.

## 44.8 Production reality

### 44.8.1 Architecture at Enterprise One

- **AD (C-02):** one production forest, DCs in two data centres and an AWS Region (TB-6); tier-structured OUs; LDAP signing and channel binding required; NTLM auditing towards disablement; group managed service accounts.
- **Entra ID (C-01):** synchronised users and groups from scoped OUs via Cloud Sync agents; password hash synchronisation; cloud-only administrators with PIM; break-glass accounts cloud-only.
- **Provisioning:** IGA connectors write AD groups in delegated OUs; SCIM for SaaS; no manual group edits outside break-glass.
- **Administration:** PAM sessions from PAWs only; tier-0 resets by tier-0 administrators.
- **Modernisation:** 31 applications still bind to LDAP or require Kerberos (illustrative), each with an owner and a migration date.

### 44.8.2 Operations and monitoring

Monitor DC patch age; replication health; sync age and errors; changes to tier-0 groups, sync scope and ACLs; Kerberos service-ticket requests with weak encryption types; LDAP simple binds without TLS (should be zero); help-desk resets by tier; directory changes without IGA records.

## 44.9 Security

| Category | Content |
|---|---|
| Assets | Directory data and password material; DCs; synchronisation identities; tier-0 groups; group policy |
| Threat actors | External attackers seeking domain control; insiders with help-desk or delegated rights; social engineers targeting the help desk |
| Entry points | DC network services; help desk; synchronisation server/agents; LDAP-binding applications; group policy; trusts |
| Trust boundaries | TB-6 on-premises ↔ cloud; TB-8 administration plane; forest boundaries; tier boundaries |
| Attack scenarios | Help-desk social engineering for a privileged reset (Spoofing); Kerberoasting (Elevation of privilege); replication-rights abuse (Information disclosure); DC protocol flaw (Elevation, total); sync compromise to reach the cloud (Elevation); LDAP filter injection (Information disclosure) |
| Preventive controls | Tiering by ACL; cloud-only admins; scoped sync; gMSAs; LDAP TLS, signing and channel binding; patching; federation instead of binds |
| Detective controls | Privileged group changes; unusual ticket requests; replication from non-DCs; changes without IGA records |
| Recovery | Directory recovery from backups and rebuild from sources; credential resets (CISA's Ivanti directive required domain account passwords to be reset twice, Section 39.10.3); trust re-establishment (Chapter 56) |

*Table 44.4 — Directory threat model.*

## 44.10 Practice

### 44.10.1 Practical implementation: Lab 49 (extended)

Lab 49 (`labs/lab-49-legacy-kerberos-ldap/`), built in Chapter 18 as a Kerberos and LDAP teaching model, now also starts a real **OpenLDAP slapd 2.6.10** with generated certificates, random passwords and an illustrative tree, and tests against it with ldap3 and `ldapwhoami`: simple binds refused without TLS (`confidentialityRequired`); anonymous searches return nothing; password hashes never readable; filter injection with `*` enumerates accounts while RFC 4515 escaping does not; the help desk can reset staff but not tier-0 passwords and cannot join the tier-0 group; unauthenticated binds refused; a service account cannot write. 8 new tests (20 in the lab). The directory is OpenLDAP rather than Samba AD or AD, so tiering is expressed as OpenLDAP ACLs. Run `make tools` (installs slapd and ldap-utils if missing) and `make test`.

### 44.10.2 Exercises

1. Add a delegated OU for the reports team to Lab 49 and an ACL that lets its group owner manage membership of the team's groups only.
2. Enable the `memberof` overlay in Lab 49's slapd and use it to answer "which groups is `ana` in?" efficiently.
3. Write the synchronisation scope for Enterprise One: which OUs and groups go to Entra ID, which never do, and why.
4. Inventory ten applications by how they authenticate (bind, Kerberos, federation) and write the migration order.
5. Write the help-desk procedure for privileged account recovery, including how identity is verified without knowledge-based questions.

### 44.10.3 Investigation

Secura's Tom Tervoort disclosed Zerologon (CVE-2020-1472, CVSS 10.0) in September 2020: a flaw in a cryptographic authentication scheme of the Netlogon Remote Protocol that let an attacker with a network connection to a domain controller forge authentication for certain Netlogon functions, set the domain controller's computer password to a known value and take over the domain. Microsoft addressed it in two phases — an initial deployment phase with the updates of 11 August 2020, and an enforcement phase with the updates of 9 February 2021, after which domain controllers reject vulnerable Netlogon secure-channel connections unless a device account is on an explicit allow-list; administrators could enable enforcement earlier with the `FullSecureChannelProtection` registry value. CISA issued Emergency Directive 20-04 on 18 September 2020, requiring federal agencies to apply the August update to all Windows Servers with the domain controller role by Monday, 21 September. Analyse: why no tiering, ACL or MFA control mitigates a flaw like this (Section 44.5.3, failure branch c); what "network connection to a domain controller" means for an architecture in which DCs are reachable from every workstation; why a two-phase fix with an enforcement date exists, and what the allow-list for non-compliant devices costs; what detection would show exploitation; and how directory recovery and rebuilding from sources of truth (Section 44.4.9) fit the response.

### 44.10.4 Architecture challenge

Enterprise One wants its Entra ID tenant to survive a complete compromise of its Active Directory forest. Design the separation: which identities are cloud-only, which synchronised; synchronisation engine, scope and the protection of its identities; how administrators of each side are separated; how devices and legacy applications keep working during an AD rebuild; how break-glass works for each side; and what monitoring detects an AD compromise attempting to reach the cloud.

### 44.10.5 Review questions

1. What is each of AD, Entra ID and an LDAP directory authoritative for at Enterprise One?
2. Name the three hybrid sign-in methods and Microsoft's recommendation about password hash synchronisation.
3. Why is the synchronisation server or agent tier 0?
4. How does the enterprise access model generalise the AD tier model?
5. Name three LDAP security problems Lab 49 demonstrates and their fixes.
6. Why are directories targets, not sources of truth?

## Key takeaways

- Directories are databases of trust: whoever writes them controls access, so every access-granting write is privileged.
- Tier 0 is everything that can control the directory — DCs, synchronisation, PAM, administrators and their workstations.
- Synchronise one way, scoped; keep cloud administrators cloud-only; prefer password hash synchronisation to new federation servers.
- Federate applications instead of binding to LDAP; where binds remain, require TLS, escape filters and refuse empty passwords.
- Directories are targets of HR and IGA; modernisation shrinks AD until its compromise no longer reaches the cloud.

## Further reading

- RFC 4510–4519, the LDAP technical specification, June 2006.
- Microsoft Learn, *Enterprise access model*; *Choose the right authentication method for your Microsoft Entra hybrid identity solution*; *What is Microsoft Entra Cloud Sync?*
- Secura, "Zerologon" whitepaper and blog, September 2020.
- Chapter 18 of this book for Kerberos, NTLM and LDAP mechanics.

## Official references

- IETF RFC 4510, *LDAP: Technical Specification Road Map*, Proposed Standard, June 2006 (with RFC 4511–4519) [RFC4510].
- Microsoft, *Enterprise access model*, Microsoft Learn, accessed 2026-11-23 [MS-EAM].
- Microsoft, *What is Microsoft Entra Cloud Sync?*, Microsoft Learn, accessed 2026-11-23 [MS-CLOUD-SYNC].
- Microsoft, *Choose the right authentication method for your Microsoft Entra hybrid identity solution*, Microsoft Learn, accessed 2026-11-23 [MS-HYBRID-AUTHN].
- Microsoft, *How to manage the changes in Netlogon secure channel connections associated with CVE-2020-1472*, accessed 2026-11-23 [MS-CVE-2020-1472].
- CISA, *Emergency Directive 20-04*, 18 September 2020 [CISA-ED-20-04].
- Secura, *Zerologon*, 11 September 2020 [SECURA-ZEROLOGON].
