---
chapter: "60"
title: "Identity Platform Operations, Migration and Resilience"
part: "XI"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "Incident-driven (emergency) rotation and recovery: Chapter 56"
  - "Key custody mechanics: Chapter 35; certificate mechanics: Chapter 31"
enterprise_one_elements: [C-01, C-02, C-03, C-04, C-06, C-07, C-09, C-13, C-18, C-25, C-26, C-27, C-28, C-29, C-38, TB-2W, TB-2C, TB-8, TB-9, AF-01, AF-04, AF-06, LF-01, LF-03, LF-09, AP-07, AP-09, AP-10, E1-A2, FS-01, FS-08]
labs: ["45"]
code: [labs/lab-45-key-compromise-drill/src/operations.py, labs/lab-45-key-compromise-drill/src/drill.py]
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 60 — Identity Platform Operations, Migration and Resilience

## Chapter overview

An identity platform is the dependency of every other system. When it is slow, everything is slow; when it is down, nobody can sign in — including the people who must fix it. When its keys are rotated carelessly, relying parties break; when they are never rotated, a stolen key works for years. When it is migrated, every application's idea of who a user is may change at once. Operating identity is therefore its own discipline, with its own availability design, key and certificate lifecycle, capacity planning, migration method, testing and cost.

This chapter covers that discipline for Enterprise One. It designs availability and multi-Region operation for the customer IdP (ADR-019), disaster recovery and backup for every identity component, scheduled signing-key rotation, certificate lifecycle and capacity; defines break-glass access that does not depend on the systems it recovers; and migrates Halden Payments — the subsidiary at the centre of Part X — from its AD FS farm to the workforce IdP C-01 in gated waves. Lab 45 tests the migration's claim parity and wave gates, Region failover with key placement and session replication, the re-authentication storm, and (with Chapter 56) rotation behaviour.

## Learning objectives

After studying this chapter you will be able to:

1. Design high availability and multi-Region operation for identity providers, including key placement and session replication.
2. Plan disaster recovery, backup and restore for IdPs, directories, PKI and policy, with tested objectives.
3. Run scheduled signing-key and certificate rotation without breaking relying parties.
4. Size identity services for peak load and for re-authentication storms.
5. Design break-glass access that survives the failure of the identity platform.
6. Migrate users and applications between identity providers in gated waves with claim parity and rollback.
7. Test identity systems with conformance, negative and fuzz testing, and assess operational maturity and cost.

## 60.1 Why

### 60.1.1 The problem: the dependency of everything

Every sign-in, token refresh, API call validation and authorization decision depends on identity services. A ten-minute outage of the customer IdP stops 400,000 daily users (Appendix A, §1.3) from paying; an outage of the workforce IdP stops engineers from reaching the consoles they need to fix it. Identity also changes constantly — keys rotate, certificates expire, vendors change, subsidiaries arrive — and each change can break relying parties silently. The operational question is not whether identity will fail or change, but whether the failure and the change are designed.

### 60.1.2 What came before, and its limits

**On-premises IdPs with clustered servers.** AD FS farms and LDAP replicas behind load balancers. *Limit:* high availability within a site, dependence on the directory and the data centre, manual certificate renewal (AD FS token-signing certificates expiring unnoticed were a classic outage).

**SaaS IdPs as "someone else's problem".** *Limit:* the provider's availability becomes yours; your configuration, keys and break-glass remain your responsibility; and outages of the provider's region or dependency hit everyone at once.

**Big-bang migrations.** Switch the domain's federation on a weekend. *Limit:* every application's claims change at once; problems surface in production for everyone; rollback is untested.

### 60.1.3 Problems being solved

1. Availability objectives met by design, including Region loss.
2. Recovery of identity configuration, keys and data within tested objectives.
3. Rotation of keys and certificates as routine, not incident.
4. Capacity for normal peaks and for storms.
5. Access for responders when the identity platform itself is down.
6. Migration of users and applications with no unplanned authorization change.

## 60.2 Foundations

### 60.2.1 Where this sits

<!-- html-figure: ch60-where -->
<!-- static-only -->
![Figure 60.0 — Where identity platform operations, migration and resilience act on the enterprise identity platform (CD-8)](../../diagrams/canonical/CD-8.svg)

Highlighted in the interactive edition: Workforce IdP (C-01); Customer IdP / AS (C-03); Federation broker (C-06); M2M auth server (C-07); Directory (AD) (C-02); HSM / KMS (C-26); Private PKI (C-25); cert-manager (C-28); Secrets mgmt (C-27); Logging pipeline (C-38); SIEM / ITDR (C-29); API gateway (C-18); Identity Center (C-09); PAM (C-13).
<!-- /static-only -->

*Figure 60.0 — Where identity platform operations, migration and resilience act on the enterprise identity platform (CD-8).*

In canonical diagram CD-8, operations act on the access layer and on custody. The customer IdP C-03 and its store C-04 run in two AWS Regions (E1-A2; ADR-019); the workforce IdP C-01 is a SaaS service whose resilience features and limits Enterprise One must design around; the broker C-06 and the M2M authorization server C-07 follow C-03's pattern (Chapters 17, 34). Signing keys live in C-26 where the product can sign there (the Keycloak issuers' keys are the recorded exception of Table 4A.6), certificates come from C-25 through cert-manager C-28, and the remaining secrets from C-27 (Chapters 31, 35); their rotation is the lifecycle flow LF-09. The directory C-02 is backed up and recoverable as a forest (Chapter 44). Relying parties that validate tokens — the API gateway C-18 above all — determine how rotation behaves (Chapter 45). Break-glass identities for C-01, AWS (C-09/C-10) and C-13 sit outside the systems they recover (TB-8; Chapter 43). Logs of every operational change flow to C-38 and C-29 (Chapter 55). Halden's migration moves users from a partner IdP behind C-06 (AF-06) to C-01 (AF-01), driven by C-11's lifecycle (FS-01, FS-08). What crosses each edge: keys and JWKS documents, certificates, replicated session and credential data, assertions during migration, and the logs of each change.

### 60.2.2 Before you read

- **Chapters 31 and 35** — PKI, key custody, rotation mechanics.
- **Chapter 56** — emergency rotation and recovery (this chapter covers the planned counterpart).
- **Chapters 17 and 41** — federation and the lifecycle (for the migration).

### 60.2.3 Key terms

| Term | Meaning |
|---|---|
| RTO / RPO | Recovery time objective; recovery point objective (data loss tolerated). |
| Active-active / active-passive | Both Regions serve traffic / one serves, one stands by. |
| Key placement | Where a signing key's private half is usable (which Region, which HSM). |
| Scheduled rotation | Publish the new key, wait at least one relying-party cache lifetime, sign with it, retire the old one after the longest token lifetime. |
| Break-glass | Emergency accounts and procedures independent of the systems they recover. |
| Claim parity | The same user receives equivalent claims from old and new IdP for each application. |
| Staged rollout | Moving selected groups of users to a new authentication method before the whole domain (Microsoft Entra feature for federation-to-cloud migration). |
| Re-authentication storm | Load created when many users must sign in again at once. |

*Table 60.1 — Operations and migration terms.*

## 60.3 Mental models

### 60.3.1 A Region you cannot sign tokens in is a Region you cannot fail over to

Replicating databases and running instances in Region B achieves nothing if the signing key is usable only in Region A. Availability of identity is availability of keys.

**Rule:** place a usable, published signing key wherever you expect to issue tokens.
### 60.3.2 Publish before you sign; retire after the last token expires

Relying parties cache key sets. A key used before it is published to their caches breaks them; a key removed while tokens signed with it are alive breaks users. The scheduled rotation's timing comes from those two lifetimes.

**Rule:** new key published at least one cache lifetime before first use; old key kept at least one token lifetime after last use.
### 60.3.3 Break-glass must not depend on the glass

Emergency access that authenticates through the IdP it is meant to recover is not emergency access.

**Rule:** break-glass identities live outside the failure domain they recover, and are tested on a schedule.
### 60.3.4 A migration is an authorization change

Moving a user from AD FS to C-01 changes, for every application, the claims that drive authorization: subject formats, group names, attribute sources. Users notice lost access; nobody notices gained access.

**Rule:** test claim parity per application before each wave, and treat every difference as a decision.
### 60.3.5 The storm is the design load

Normal peaks are predictable. The load after a failover without sessions, a mass revocation or a certificate fix is everyone at once. Systems sized only for the normal peak fail exactly when recovery needs them.

**Rule:** size identity services for the re-authentication storm you will cause.
## 60.4 Mechanics

### 60.4.1 Identity platform availability and high availability

Objectives (illustrative): customer authentication 99.95% monthly, token endpoint p99 under 300 ms; workforce sign-in per the SaaS provider's commitment plus Enterprise One's controls; M2M token issuance 99.95%. Within a Region, each IdP runs as several stateless instances behind a load balancer across three availability zones, with the session and credential store (C-04, PostgreSQL for Keycloak) in a multi-AZ configuration. Dependencies are classified: hard (database, KMS for signing), soft (risk engine C-05 — if unavailable, apply the conservative default of step-up for sensitive actions; AP-07), and none (analytics). Each hard dependency is itself highly available or the IdP caches what it needs (for example, signing cannot be cached, so the key store is a hard dependency).

For the SaaS workforce IdP, resilience features matter. Microsoft documents a backup authentication system for Entra ID that handles authentications for supported applications when the primary service is unavailable or degraded: users can keep working with applications they accessed in the last three days from the same device, when no interactive authentication is required, for home-tenant members, provided Conditional Access resilience defaults are not disabled; it does not cover web applications that authenticate with OpenID Connect and request access tokens, or SP-initiated SAML web applications, and it relies on the revocation state at the last backup. Enterprise One's design consequence: the workforce IdP's resilience covers continuity of existing work, not new sign-ins, and Enterprise One's own OIDC web applications must expect to be affected.

### 60.4.2 Multi-Region architecture

C-03 runs active-active in Region A and Region B (ADR-019, resolving Appendix A, §12's open item). Each Region has its own signing key, generated by that Region's Keycloak key provider and excluded from cross-Region replication (a Region-local key, not a replicated one), and both public keys are in the JWKS that every relying party fetches; tokens carry the `kid` of the Region that issued them. The credential and profile store replicates asynchronously with conflict rules (last-writer-wins for profile fields; credential changes serialised through the home Region of the user); sessions replicate asynchronously, so a Region loss loses in-flight sessions (RPO greater than zero). Lab 45 tests the consequences: a Region with its own published key keeps issuing after failover; a Region without a usable key cannot; without session replication every user signs in again.

The alternative, one key shared by both Regions, would let them sign with one `kid`. Enterprise One rejected it for C-03 because a compromise of either Region's key store then compromises both, and Chapter 56's response would have to rotate everywhere; Region-local keys let a compromise in one Region be contained by unpublishing one key.

### 60.4.3 Disaster recovery

| Component | Failure | Strategy | RTO / RPO (illustrative) |
|---|---|---|---|
| C-03 customer IdP | Region loss | Active-active; DNS and gateway shift | minutes / in-flight sessions |
| C-03 | Data corruption (bad migration, ransomware) | Point-in-time restore of C-04 into an isolated environment; replay | hours / minutes |
| C-01 workforce IdP | Provider outage | Provider resilience; break-glass for administration | provider-dependent |
| C-06, C-07 | Region loss | As C-03 | minutes |
| C-02 Active Directory | Forest compromise or corruption | Forest recovery from offline backups (Chapter 44); `krbtgt` resets | days / last good backup |
| C-25 PKI | Issuing CA loss | Re-issue from offline root; automation re-enrols | hours |
| C-26 keys | HSM failure | HSM cluster with replication; offline backups of wrapped keys under dual control | hours |
| C-14/C-15 policy | Bad bundle | Signed bundle rollback; PDPs keep last good bundle | minutes |
| C-38 logs | Collector loss | Persistent queues; replay | minutes / none |

*Table 60.2 — Disaster recovery for identity components.*

Recovery is rehearsed: a C-03 Region failover every quarter in production during low traffic, a point-in-time restore into an isolated account twice a year, and an AD forest recovery exercise yearly (in a lab, from production backups).

### 60.4.4 Backup and restore

What to back up for identity: configuration (as code in Git — realms, clients, policies, authentication configuration; Chapters 4, 25, 59), data (C-04 users, credentials, consents; C-02 directory; C-11 governance records), keys (wrapped exports from HSMs under dual control, never plaintext; KMS keys are not exported — their availability is the provider's), and logs (C-38, Chapter 55). Restores are tested by restoring, not by checking that backups exist. Backups of credential stores are as sensitive as the store: encrypted, access-controlled through C-13, and covered by the same retention rules.

### 60.4.5 Key management

Every signing and encryption key has an inventory entry (AP-10): owner, purpose, algorithm, location (HSM, KMS, Region), creation date, rotation schedule, consumers (relying parties) and the procedure for emergency rotation (Chapter 56). Root and CA keys are under dual control (AP-09). Key usage is logged (Chapter 55). The inventory is also the starting point for post-quantum migration (Chapter 60A).

### 60.4.6 Signing-key rotation

Scheduled rotation (LF-09) for the JWT-signing keys of C-03 and C-07 follows the publish–wait–sign–wait–retire sequence. C-01's keys are rotated by its vendor on the vendor's schedule; Enterprise One's part is that every relying party follows the published key set rather than pinning a key (Table 4A.6). With Enterprise One's relying-party standard of a JWKS cache of at most one hour (Appendix A, §13) and access tokens of five minutes (ten at most for any API class):

1. **Day 0:** generate the new key in the issuer's key provider (Table 4A.6); publish it in the JWKS alongside the current key.
2. **Day 0 + at least one cache lifetime (Enterprise One waits 24 hours, to cover non-compliant relying parties):** start signing with the new key.
3. **After the longest token lifetime plus margin (Enterprise One: 24 hours):** remove the old key from the JWKS; schedule its destruction after the audit retention for signatures.

Lab 45 demonstrates both failure directions: a relying party that cached the key set before publication rejects tokens signed with a key activated before its cache expired (`test_scheduled_rotation_publishes_before_signing`), and the emergency path of Chapter 56 shows what removal without overlap costs. SAML signing certificates follow the same logic with metadata instead of JWKS, but relying parties that pin certificates need coordinated updates; Enterprise One publishes the next certificate in metadata 30 days ahead. Cadence: JWT signing keys every 90 days (illustrative), SAML certificates annually, with automation and monitoring of the next-key state.

### 60.4.7 Certificate lifecycle

Certificates are issued automatically (ACME for public TLS, cert-manager and SPIRE internally; Chapters 31, 32, 35), with lifetimes chosen to make renewal routine and expiry visible: public TLS as short as the CA/Browser Forum schedule requires, internal service certificates days, SVIDs hours. Every certificate is in an inventory (C-25's issuance records, cert-manager resources, SPIRE entries); expiry monitoring alerts at 30, 14 and 3 days for anything not automatically renewed; renewal failures are alerts, not log lines (R-12).

### 60.4.8 Token revocation at operational scale

Revocation mechanisms are Chapter 13's and Chapter 56's; operationally, two questions matter. Latency: how long between a revocation and the last accepted token (Chapter 56, Table 56.3) — bounded by token lifetimes and by which relying parties receive CAEP. Load: revocation lists, introspection and SSF delivery must be sized; at Enterprise One's 8,000 API requests per second, introspection on every call would be 8,000 calls per second against C-03, which is why only payment execution introspects (Chapter 45, Table 45.5).

### 60.4.9 Performance, scalability and capacity planning

Capacity planning starts from Appendix A, §1.3 (illustrative): ~60 customer authentications per second sustained peak, ~250 per second burst; ~300 M2M tokens per second; ~8,000 API requests per second validated at C-18. Two loads are designed in addition. The **storm**: Lab 45's model shows that 400,000 customers re-authenticating within 30 minutes is about 222 per second — over ten times a normal peak hour's average — which drives instance counts with headroom (`test_storm_dwarfs_normal_peak`). The **cryptographic cost**: signature verification at the gateway scales with requests; signing at the AS scales with issuance; post-quantum algorithms change both (Chapter 60A). Load tests use synthetic users against a production-like environment before every major version and before peak seasons.

### 60.4.10 Break-glass access

Break-glass accounts exist for C-01 (two cloud-only emergency administrator accounts excluded from Conditional Access policies that depend on other systems, authenticated with hardware keys held in separate safes), for AWS (a root-user procedure per management account and a break-glass role in the security account), for Kubernetes (a sealed client-certificate procedure, Chapter 59) and for C-13 itself. Their use alerts immediately (Chapter 53); credentials are rotated after every use; they are tested quarterly by signing in and performing a harmless action, with the test logged. They are distinct from C-13's emergency activation, which assumes C-13 works (Chapter 43).

### 60.4.11 Migration strategies

**Legacy modernisation.** Kerberos- and LDAP-dependent applications move behind the identity-aware proxy C-19 with OIDC (Chapter 39) or are rewritten to OIDC; NTLM is retired application by application (Chapter 44).

**Vendor migration (IdP to IdP).** The method is the same whether the source is AD FS, Okta or another IdP: inventory every relying party and its claim rules; establish the target configuration per application; prove claim parity; move users in gated waves; keep rollback possible until the last wave; defederate; retire. Microsoft documents this for two sources relevant to Enterprise One. For **AD FS**, staged rollout moves selected groups to cloud authentication (password hash synchronisation or pass-through authentication) before the domain is converted. For **Okta**, Microsoft's tutorial configures password hash synchronisation and seamless SSO, enables staged rollout for a pilot group ("wait about 30 minutes for the feature to take effect"), configures Okta to reach Okta-hosted applications through Entra during transition, and finally converts the domain to managed authentication (`Update-MgDomain -AuthenticationType "Managed"`); it lists legacy protocols and hybrid-join flows as unsupported during staged rollout and does not describe a rollback after defederation — which is why Enterprise One's gates sit before it.

*Listing 60.1 — Claim parity between the old and the new IdP for one application (excerpt of `labs/lab-45-key-compromise-drill/src/operations.py`; Python 3.13; teaching code).*

```python
def parity(app: str, old: dict, new: dict, ignore: frozenset = frozenset({"iat", "exp", "jti", "sid", "auth_time"})) -> list[str]:
    """Differences between the identity an application received from the old IdP and from the new one for the
    same user. Every difference is a potential authorization change at cutover (Chapter 60, Section 60.5.3)."""
    diffs = []
    for k in sorted((set(old) | set(new)) - ignore):
        a, b = old.get(k), new.get(k)
        if isinstance(a, list) and isinstance(b, list):
            if sorted(a) != sorted(b):
                diffs.append(f"{app}: {k} {sorted(set(a) - set(b))} lost, {sorted(set(b) - set(a))} gained")
        elif a != b:
            diffs.append(f"{app}: {k} {a!r} -> {b!r}")
    return diffs
```

### 60.4.12 Testing identity systems

Identity systems are tested at four levels. **Conformance**: OpenID certification suites for OIDC and FAPI profiles (Chapters 16, 20) run against C-03 in CI before every upgrade. **Negative testing**: every security check has a test that the bad case is refused — the style of every lab in this book (wrong audience, replayed code, unbound token, forged assertion). **Fuzz testing**: token parsers, SAML processors and SCIM endpoints are fuzzed for crashes and inconsistent acceptance; JWT and XML parsing are classic sources of authentication bypass (Chapters 12, 12A). **Configuration tests**: authentication configurations, policies and trust policies as code with tests (Labs 13, 22, 42).

### 60.4.13 Operational maturity

| Level | Characteristics |
|---|---|
| 1 Ad hoc | Manual configuration; rotation by incident; no inventory; break-glass undocumented |
| 2 Managed | Runbooks; scheduled rotation; certificate monitoring; backups exist |
| 3 Defined | Configuration as code; tested restores; capacity plans; break-glass tested; migration method documented |
| 4 Measured | Objectives with error budgets; drills with measured RTO/RPO; relying-party inventory with cache behaviour |
| 5 Optimising | Chaos and failover in production; automated rotation with canaries; continuous conformance |

*Table 60.3 — Identity operations maturity (Enterprise One's self-assessment: level 3 overall, level 4 for C-03).*

### 60.4.14 Cost optimisation

Cost drivers: per-user licensing for SaaS IdPs (workforce), compute and database for self-hosted CIAM, KMS/HSM operations, log ingestion (Chapter 55), and multi-Region duplication. Levers that do not reduce security: token lifetimes tuned so signing volume is sensible (not seconds); verification at the gateway with cached keys rather than introspection for every call; consolidating rarely used SaaS applications onto SSO tiers that are already licensed; archiving logs after the hot period. Levers that do reduce security, and are refused: dropping multi-Region for C-03, extending token lifetimes to cut issuance, removing break-glass testing.

## 60.5 End-to-end flows

### 60.5.1 The Halden migration in one figure

Figure 60.1 is interactive in the HTML edition.

<!-- html-figure: ch60-migration -->
<!-- static-only -->
*Figure 60.1 — Migrating Halden from AD FS to C-01: waves with gates, and a rollback. Interactive in the HTML edition.*

| Step | Waves | Rollback |
|---|---|---|
| 1 | Inventory 23 relying parties; parity per app | Early wave loses `Finance-Admins` |
| 2 | Identities synchronised; apps configured; passkeys | Error rate 3% > 1% gate |
| 3 | Pilot 50 via staged rollout | Wave removed from staged-rollout group |
| 4 | Gate: 0.4% errors, parity clean | Fix claim; rerun parity; resume |
| 5 | Early → general → privileged last | — |
| 6 | Defederate; AD FS read-only 30 days; retire | — |
<!-- /static-only -->

### 60.5.2 Resilience designs compared

Figure 60.2 compares three C-03 designs against five failures (Lab 45).

<!-- html-figure: ch60-dr -->
<!-- static-only -->
*Figure 60.2 — Customer IdP (C-03) designs against five failures (Lab 45). Interactive in the HTML edition.*

| Failure | Active-passive, keys in A | Active-passive, key per Region | Active-active, replicated |
|---|---|---|---|
| Region A lost | B cannot sign | Minutes; in-flight sessions lost | Traffic shifts |
| Key unavailable in B | Outage | B signs with its key | Each Region signs |
| Sessions not replicated | All re-authenticate | RPO > 0 | Sessions continue |
| Storm | Undersized | Sized for normal peak | Headroom |
| Both Regions lost | Outage | Outage; break-glass | Degraded |
<!-- /static-only -->

### 60.5.3 Halden from AD FS to C-01: a complete walkthrough

This walkthrough follows Halden's 400 users (illustrative) from the partner IdP behind C-06 to Enterprise One's workforce IdP C-01, brought forward after Halyard (Chapter 56, step 12). It extends FS-01 (joiner, owner Chapter 19) — each Halden user is effectively re-joined into Enterprise One's lifecycle — and FS-08 (leaver), because the old identities must be retired everywhere.

1. **Inventory (migration team, C-06, Halden AD FS).** AD FS's relying-party trusts list 23 applications: the Enterprise One broker C-06, Halden's Microsoft 365 tenant, 14 SaaS applications and 7 internal web applications. For each, the team records protocol, claim rules (Halden's AD FS issues `upn`, Windows group names and an `employeeID`), and owner.
2. **Lifecycle (C-12 → C-11 → C-01, LF-01).** Halden's HR feed joins Enterprise One's HR system C-12; C-11 creates Enterprise One identities for the 400 users with birthright access and maps Halden's AD groups to Enterprise One roles; C-01 accounts are created, initially without access to applications.
3. **Target configuration (C-01).** Each application is configured on C-01 (OIDC where possible, SAML otherwise), with claim rules designed to reproduce what the application needs. Halden's domain is added to C-01's tenant as a domain federated to Halden's AD FS farm, with password hash synchronisation from Halden's AD; this is what lets staged rollout (Section 60.4.11) move users group by group to cloud authentication and lets step 9 convert the domain. The broker relationship disappears for these users: after migration they are workforce users of C-01, not partner users of C-06 (ADR-004).
4. **Parity (Lab 45).** For a test user per role, the team captures the claims each application received from AD FS and from C-01 and runs `parity()`. The partner portal shows two differences: `sub` changes from a SID to C-01's pairwise identifier (decision: the portal maps users by `employeeID`, so it is accepted after a portal change), and `Finance-Admins` is missing because the C-11 mapping is incomplete (decision: fix before any wave).
5. **Authenticators (C-08).** Users enrol device-bound passkeys at C-01 during a supervised session; push MFA from Halden's adapter is not carried over (it was Halyard's weak point).
6. **Pilot (staged rollout, 50 users).** The pilot group — Halden IT staff — is moved; C-06's Halden IdP trust stays in place for everyone else. Gate after one week: sign-in error rate 0.4% (threshold 1%), no open parity items → proceed (`wave_decision`).
7. **Early wave (10%).** Forty users, including finance. On day two the error rate reaches 3%: a SaaS expense application expects a group claim C-01 does not send. The gate trips: the wave is removed from the staged-rollout group and those users sign in through AD FS again the same afternoon (rollback). The claim rule is fixed; parity is rerun; the wave resumes on day four.
8. **General and privileged waves.** The remaining users move in two waves; Halden's 12 administrators move last, with a zero-error gate and AAL3 hardware keys from day one.
9. **Defederation and leavers (FS-08).** Once every application trusts C-01, Halden's AD FS trust at C-06 is disabled and the domain is converted. AD FS remains read-only for 30 days for evidence (Chapter 55), then the farm is decommissioned and its token-signing keys — including the HSM keys created during Halyard's recovery — are destroyed with dual control. Halden AD accounts are disabled by C-11 as their C-01 counterparts are confirmed (LF-03).
10. **Final state.** 400 users on C-01 with passkeys, one lifecycle, one set of logs, one set of detections; Halden's attack surface from Part X (AD FS, push MFA, roastable service accounts behind a federation trust) no longer exists.

**Failure branch — gained access nobody noticed.** In a variant of step 4, a claim rule on C-01 maps Halden's group `IT-Support` to the Enterprise One role `it-support`, which in Enterprise One includes help-desk factor-reset rights for all workforce users — rights Halden's help desk never had over Enterprise One staff. Users do not complain about access they gained; only parity in both directions ("lost" and "gained") and C-11's toxic-combination checks catch it. Lab 45's `parity()` reports gained items for this reason.

**Failure branch — Region loss during the migration.** On the night of the general wave, Region A of C-03 fails (unrelated to the migration, which concerns C-01). C-03 fails over: Region B signs with its own published key (Lab 45 `test_region_with_its_own_published_key_keeps_issuing`); about 2% of customer sessions in flight are lost and those customers sign in again; the migration's own runbook is unaffected because C-01 is a separate plane (ADR-004).

## 60.6 Failure modes

### 60.6.1 Operational failure modes

| Failure | Cause | Consequence | Mitigation |
|---|---|---|---|
| Certificate expiry | Manual renewal missed | Outage of SSO or APIs | Automation; expiry alerts; inventory |
| Key activated before publication | Rotation steps out of order | Relying parties reject valid tokens | Publish–wait–sign; canary relying parties |
| Old key removed too early | Short overlap | Users with live tokens rejected | Wait ≥ longest token lifetime |
| Failover without key | Key only in primary | No tokens in secondary | Region-local published keys (ADR-019) |
| Storm after failover | No session replication; undersized | Cascading failure | Replication; capacity for storm; queueing and backoff in clients |
| Break-glass fails | Untested; depends on IdP | No access in outage | Quarterly tests; independence |
| Migration parity miss | Claim rule omitted | Lost or gained access | Parity both directions; gates; rollback |

*Table 60.4 — Identity operations failure modes.*

### 60.6.2 Common mistakes

- **Testing backups by checking they exist.**
- **One signing key replicated everywhere "for simplicity".** Compromise scope is every Region.
- **Break-glass accounts protected by the same Conditional Access that fails in the outage.**
- **Migrating by domain, not by user group.** No pilot, no rollback.

## 60.7 Trade-offs

### 60.7.1 Decisions

| Decision | Options | Enterprise One's choice | Cost |
|---|---|---|---|
| C-03 topology | Active-passive; active-active | Active-active with Region-local keys (ADR-019) | Roughly double the tier; replication conflicts |
| Key placement | Multi-Region key; Region-local keys | Region-local | Two keys in every relying party's JWKS |
| Session replication | None; async; sync | Async | In-flight session loss on failover |
| Rotation cadence | Yearly; quarterly; monthly | 90 days for JWT keys (illustrative) | Operational load; automation required |
| Migration method | Big bang; waves with gates | Waves with gates | Months of dual running |
| Break-glass | None; cloud-only accounts; hardware-key accounts in safes | Hardware-key accounts, tested quarterly | Physical process |

*Table 60.5 — Operations decisions.*

### 60.7.2 Comparison with alternatives

Active-passive is cheaper and simpler and accepts minutes of outage and a failover decision under pressure; for a workforce-only IdP with existing-session resilience it can be enough. Active-active pays for continuous availability with replication complexity. For migrations, big-bang switches are faster and have no dual-running cost; they are acceptable only for small populations with few applications and a tested rollback.

### 60.7.3 When not to use it

- **Active-active for internal tools with relaxed objectives.** The broker for 500 partners or an internal-only IdP can be active-passive with a tested failover; replication complexity is not free.
- **Monthly key rotation without automation.** Manual rotation at high frequency causes the outages it intends to prevent; automate first, then shorten.
- **Wave migrations for a handful of users.** Twenty users on three applications can move in one supervised change with a rollback plan.
- **Multi-Region keys where compromise containment matters more than simplicity.** Use Region-local keys; use multi-Region keys only when relying parties cannot handle several `kid` values (and fix them).
- **Self-hosting an IdP to save licence cost without operations capacity.** The savings disappear in the first unplanned outage at 03:00.

## 60.8 Production reality

### 60.8.1 Operating model

Each platform team (Chapter 57) owns runbooks, objectives and drills for its components. A monthly operations review covers objectives, incidents, rotations due, certificate expiries, capacity forecasts and drill results. Changes to keys, certificates, authentication flows and federation are a separate change class with canary relying parties and automated rollback where possible.

### 60.8.2 Drills

Quarterly: C-03 Region failover; break-glass sign-in for each cloud and IdP; scheduled key rotation in non-production with Lab 45-style checks of relying-party behaviour. Twice yearly: point-in-time restore of C-04 into an isolated account; Halyard-style key-compromise tabletop (Chapter 56). Yearly: AD forest recovery in a lab.

### 60.8.3 Migration programme

Halden's migration took 14 weeks from inventory to decommissioning (illustrative): four weeks of inventory and parity, one week pilot, eight weeks of waves, one week of defederation and retirement. The same method is the template for the next acquisition (Chapter 57's architecture challenge).

## 60.9 Security

| Category | Content |
|---|---|
| Assets | Signing keys and their backups; break-glass credentials; replication channels; migration claim rules; configuration repositories |
| Threat actors | Attackers exploiting rotations and migrations (moments of change); insiders with operational access; supply-chain compromise of IdP software |
| Entry points | Backup stores; break-glass procedures; dual-running federation trusts during migration; change pipelines |
| Trust boundaries | TB-9 (keys); TB-8 (break-glass, operations); TB-2W/TB-2C (separate planes) |
| Attack scenarios | Steal key backups (Information disclosure); abuse break-glass (Elevation of privilege); exploit dual-running trust (old IdP left trusted after migration; Spoofing); tamper with claim rules to gain access in migration (Tampering) |
| Preventive controls | Wrapped key backups under dual control; break-glass in safes with alerts; old trust removed on schedule; claim rules reviewed with parity |
| Detective controls | Break-glass use alerts; changes to trusts and claim rules; sign-ins through the old IdP after cutover |
| Recovery | Chapter 56 playbooks; restore configuration from code |

*Table 60.6 — Operations and migration threat model.*

## 60.10 Practice

### 60.10.1 Practical implementation: Lab 45

Lab 45 (`labs/lab-45-key-compromise-drill/`) part two adds `operations.py` with 8 tests: claim parity (lost, gained and changed claims), wave planning and gates, two-Region failover with key placement and session replication, and storm capacity. Part one's 11 tests (Chapter 56) include the scheduled-rotation test cited in Section 60.4.6. Deviation (recorded): in-process models with illustrative numbers, not a deployed IdP.

### 60.10.2 Exercises

1. Write the runbook for C-03's quarterly Region failover, including the go/no-go criteria and how you prove the RPO afterwards.
2. Extend `IdPDeployment` with a multi-Region key option and write the test that shows its compromise scope.
3. Plan the rotation of C-07's M2M signing key used by 500 partners, of whom 40 pin keys instead of fetching JWKS. What is your timeline and communication?
4. Use `plan_waves()` for an acquisition of 3,000 users and 120 applications; how many pilots would you run, and how do you choose the applications in each wave?

### 60.10.3 Investigation: a signing key that outlived its era

The Cyber Safety Review Board's report on the Storm-0558 intrusion (published April 2024; Chapters 53 and 55) refers to the stolen key as the "2016 MSA key" — a consumer signing key whose name records its year of creation, used to forge tokens in 2023. Questions, answering only from the report or its summaries: (a) What does the report say about how long the key had been in use and whether it should have been rotated? (b) Which of Section 60.4.5's inventory fields would have made the key's age visible? (c) Design Enterprise One's control that alerts when any signing key exceeds its rotation schedule. (d) How does Section 60.4.6's publish–wait–sign–retire sequence make frequent rotation safe enough to do?

### 60.10.4 Architecture challenge

Design the workforce identity resilience for a full-day outage of C-01's provider. Which work continues under the provider's backup authentication (and which of Enterprise One's applications are excluded by its documented limits)? What break-glass access do responders have to AWS, Kubernetes and C-13? Would you run a secondary IdP for critical operations staff, and how would you keep it from becoming a second attack surface? Record the decision as an ADR.

### 60.10.5 Review questions

1. Why is a signing key's location part of an IdP's availability design?
2. Give the order and timing rule of a scheduled signing-key rotation.
3. What does Microsoft's Entra backup authentication system cover, and what does it not?
4. Why must claim parity be checked for gained as well as lost access?
5. What makes a break-glass account fit for purpose?
6. How large is a re-authentication storm relative to a normal peak at Enterprise One, and what follows for capacity?

## Key takeaways

- Identity availability is key availability: place a published signing key wherever you issue tokens.
- Rotate on schedule with publish–wait–sign–wait–retire; automate before shortening.
- Size for the storm; test restores, failovers and break-glass on a schedule.
- Migrations are authorization changes: parity in both directions, gated waves, rollback before defederation.
- Separate planes keep one component's bad day from becoming everyone's.

## Further reading

- Microsoft Learn, "Migrate Okta federation to Microsoft Entra ID-managed authentication" and "Migrate to cloud authentication using Staged Rollout".
- Microsoft Learn, "Microsoft Entra backup authentication system".
- AWS KMS developer guide, multi-Region keys.
- Chapter 56 and Lab 45 for the emergency counterpart of every procedure here.

## Official references

- Microsoft Learn, Migrate Okta federation — https://learn.microsoft.com/entra/identity/enterprise-apps/migrate-okta-federation (accessed 2026-11-24).
- Microsoft Learn, Staged Rollout — https://learn.microsoft.com/entra/identity/hybrid/connect/how-to-connect-staged-rollout (accessed 2026-11-24).
- Microsoft Learn, Backup authentication system — https://learn.microsoft.com/entra/architecture/backup-authentication-system (accessed 2026-11-24).
- AWS KMS, multi-Region keys — https://docs.aws.amazon.com/kms/latest/developerguide/multi-region-keys-overview.html (accessed 2026-11-24).
- CSRB, Review of the Summer 2023 Microsoft Exchange Online Intrusion — as in Chapter 53.
