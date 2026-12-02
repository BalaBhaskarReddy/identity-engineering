---
chapter: "56"
title: "Identity Incident Response and Recovery"
part: "X"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "Detection that opens the incident: Chapter 53"
  - "Evidence preservation and regulatory reporting deadlines: Chapter 55"
  - "Planned (non-incident) rotation, disaster recovery and multi-region design: Chapter 60"
enterprise_one_elements: [C-01, C-02, C-03, C-06, C-10, C-13, C-25, C-26, C-29, C-30, C-34, TB-2W, TB-6, TB-7, TB-8, TB-9, AF-06, AF-07, AZ-12, LF-03, LF-09, FS-09, AP-07, AP-09]
labs: ["45"]
code: [labs/lab-45-key-compromise-drill/src/drill.py]
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 56 — Identity Incident Response and Recovery

## Chapter overview

Removing malware from a laptop ends a host incident. Identity incidents do not end that way. A compromised password has produced sessions; the sessions have produced refresh tokens; the refresh tokens produce access tokens that downstream services cache; a stolen signing key produces new tokens on demand, for anyone, until every relying party stops trusting it. The attacker may have registered authenticators, consented applications, added credentials to service principals, changed federation settings and read the keys of the very systems the responders will use to recover.

This chapter is about ending such incidents: classifying them, containing them by cutting trust rather than chasing artefacts, evicting the attacker's persistence, invalidating what was issued, restoring trust in the right order, and learning. It completes the Halyard case — a partner identity provider whose token-signing key was stolen — with a recovery order that Lab 45 checks mechanically, and measures with Lab 45 how long a stolen key keeps working after rotation.

## Learning objectives

After studying this chapter you will be able to:

1. Classify identity incidents and choose the first containment move for each class.
2. Explain why revoking a credential does not revoke what it issued, and invalidate sessions, tokens, tickets, certificates and delegations at scale.
3. Run signing-key and identity-provider compromise playbooks, including rotating twice where systems remember the previous key.
4. Order recovery by dependency so that trust is restored last, and verify the order.
5. Restore federation trust with a partner after compromise, with conditions.
6. Run lessons learned that change controls, not just documents.

## 56.1 Why

### 56.1.1 The problem: identity outlives the intrusion

An identity compromise leaves state everywhere the identity was trusted. Some of that state was created by the attacker (a new authenticator, an OAuth grant, a federated identity provider); some was created legitimately by the identity system on the attacker's behalf (sessions, tokens, tickets); and some is trust that others place in the compromised element (relying parties trusting a key, partners trusting a tenant). A response that resets a password leaves all three.

The scale problem is real. After the CircleCI incident of January 2023, the company's advice to customers was that anyone who stored secrets on the platform during the affected period should "assume they have been accessed" and rotate them — every customer, every secret (Section 56.10.3). After Storm-0558, the question for relying parties was whether a stolen consumer signing key could still be used, and against what. In both cases recovery was an exercise in invalidating issued trust at scale.

### 56.1.2 What came before, and its limits

**Host-centric incident response.** Isolate, reimage, restore from backup. *Limit:* identity state is not on the host. A reimaged laptop does not revoke the refresh token copied from it.

**Password reset as the universal remedy.** *Limit:* resets do not end existing sessions everywhere, do not revoke tokens in all systems, do not remove attacker-registered authenticators, and do nothing against forged artefacts.

**Certificate revocation lists as the universal remedy for keys.** *Limit:* relying parties often do not check revocation, or check it from caches; and a signing key for tokens has no revocation list at all — its "revocation" is removal from every relying party's trust.

Identity incident response treats the identity graph — principals, credentials, sessions, tokens, keys, trust relationships — as the thing to be recovered.

### 56.1.3 Problems being solved

1. **Speed of containment** without destroying the business (cutting one partner trust rather than disabling all federation).
2. **Completeness of eviction:** every persistence mechanism found and removed.
3. **Invalidation at scale:** sessions and tokens ended across hundreds of relying parties.
4. **Correct order:** trust restored only after its prerequisites, so the attacker is not re-admitted.
5. **Proof:** each step evidenced (Chapter 55) for supervisors and auditors.

## 56.2 Foundations

### 56.2.1 Where this sits

<!-- html-figure: ch56-where -->
<!-- static-only -->
![Figure 56.0 — Where identity incident response acts on the attack surface (CD-9)](../../diagrams/canonical/CD-9.svg)

Highlighted in the interactive edition: Kerberoasting, golden ticket; Signing-key theft; Session and token theft; Rogue partner IdP; Prompt injection; Directory and KDC (C-02); HSM / KMS (C-26); Sessions and tokens; Federation broker (C-06); Workforce IdP (C-01); Customer IdP (C-03); MCP gateway (C-34).
<!-- /static-only -->

*Figure 56.0 — Where identity incident response acts on the attack surface (CD-9).*

In canonical diagram CD-9 incident response works on the components that attacks enter. At the federation broker C-06 (TB-7) it disables a partner identity provider's trust — the fastest containment lever for AT-10 — and later restores it (Chapter 17). Against session and token theft (AT-08) it revokes sessions at the identity providers C-01 and C-03 and token families at the authorization servers (Chapter 13), and broadcasts CAEP `session-revoked` through the Shared Signals hub C-30 to every receiver (AZ-12; Chapter 40A). Against signing-key theft (AT-07) it rotates keys held in C-26 (TB-9; Chapter 35) and republishes key sets. Against directory compromise (AT-05) it resets service accounts and `krbtgt` in C-02 (TB-6; Chapter 44). Against agent misuse (AT-14) it suspends delegations at C-34 (Chapter 52A). Every privileged response action runs through C-13 (AF-07, AZ-08; Chapter 43) and is logged for Chapter 55's evidence. What crosses each edge during response is an administrative change or a signed security event.

### 56.2.2 Before you read

- **Chapters 53–55** — the Halyard case, its techniques and its evidence.
- **Chapters 12A, 13, 35** — JWKS, token families, key custody.
- **Chapter 40A** — CAEP and RISC delivery.
- **Chapter 44** — Active Directory, `krbtgt`, service accounts.

### 56.2.3 Key terms

| Term | Meaning |
|---|---|
| Containment | Stopping further harm without yet removing the attacker's footholds. |
| Eviction | Removing every persistence mechanism the attacker created. |
| Invalidation | Ending sessions, tokens, tickets and delegations already issued. |
| Trust restoration | Re-enabling relationships (federation, keys, partner access) after their prerequisites are met. |
| Blast radius | Everything that trusts the compromised element, directly or transitively. |
| Exposure window | Time between compromise and the last moment a stolen artefact is still accepted (Lab 45). |
| Break-glass | Emergency access that does not depend on the systems under recovery (Chapter 60). |
| Out-of-band | Communication and tooling that the attacker cannot observe through the compromised identity system. |

*Table 56.1 — Incident response terms.*

## 56.3 Mental models

### 56.3.1 Revoking a credential does not revoke what it issued

A password is a parent. Its children are sessions; their children are refresh tokens; theirs are access tokens; and access tokens create sessions and cached authorizations in downstream services. Revocation must walk the tree: reset the credential, end the sessions, revoke the token families, and either wait for access tokens to expire or refuse them where it matters.

**Rule:** for every compromised credential, list its descendants and invalidate each generation explicitly.
### 56.3.2 Contain by cutting edges, not by chasing artefacts

A stolen signing key can mint tokens faster than responders can find them. The effective containment is to cut the trust edge: disable the partner IdP at the broker, unpublish the key, block the issuer at the gateway. Artefact-by-artefact revocation comes after.

**Rule:** first cut the trust edge the attacker is using; then clean up what crossed it.
### 56.3.3 Restore trust last, in dependency order

Recovery steps depend on each other. Rotating a token-signing key while the account that can read it is still compromised hands the attacker the new key. Re-enabling a partner trust before the key is rotated re-admits forged assertions. Lab 45 encodes these dependencies and rejects plans that violate them.

**Rule:** restore a trust relationship only after everything that could re-compromise it has been fixed.
### 56.3.4 The attacker is watching the response

If the identity provider itself is compromised, so is everything authenticated by it: chat, ticketing, email, the cloud console. Attackers have read incident channels. Response for control-plane incidents uses out-of-band communication and break-glass identities that do not depend on the compromised system.

**Rule:** when the identity control plane is compromised, coordinate and act through channels it does not control.
### 56.3.5 Rotate twice where systems remember once

Some systems keep the previous key or password deliberately: Active Directory's `krbtgt` account keeps a two-password history, and some relying parties of AD FS retain the previous token-signing certificate. One rotation leaves the stolen value valid. Lab 45's "pinned, keeps previous" relying party accepts forgeries after one rotation and refuses them after two.

**Rule:** know which systems remember the previous secret, and rotate them twice with the propagation wait between.
## 56.4 Mechanics

### 56.4.1 Incident classification

| Class | Example | Severity driver | First containment move |
|---|---|---|---|
| Single credential compromise | A sprayed password with MFA fatigue (Halyard step 2–3) | Privileges of the account | Revoke sessions and families; reset; remove new authenticators |
| Customer account takeover | Stuffing success, recovery abuse (AT-03, AT-04) | Payment capability; number of accounts | Lock and step-up; RISC to RPs; fraud review |
| Privileged account compromise | Administrator session stolen (AT-06) | Scope of administration | Remove elevation (C-13); review changes made |
| Token-signing key compromise | IdP or partner key stolen (AT-07) | Number of relying parties trusting the key | Cut trust or unpublish key; emergency rotation |
| Certificate or CA compromise | Issuing CA key stolen | Certificates chained to it | Remove CA from trust stores; re-issue |
| Identity provider compromise | Attacker controls C-01 administration | Everything federated | Break-glass; out-of-band; freeze configuration |
| Partner IdP compromise | Halyard | Partner roles at Enterprise One | Disable partner trust at C-06 |
| Non-human secret leak | CI or workload secret exposed (AT-11) | What the secret can do | Revoke and rotate; federate instead |
| Agent misuse | Prompt injection drives tool calls (AT-14) | Tools the agent can reach | Suspend delegation at C-34 |

*Table 56.2 — Identity incident classes at Enterprise One.*

Severity combines the class with blast radius. A token-signing key trusted by one internal API is serious; the same key trusted by 300 applications is a control-plane incident.

### 56.4.2 Credential compromise and account takeover

For a workforce credential: (1) revoke the user's sessions at the IdP and emit CAEP `session-revoked` to receivers (Chapter 40A); (2) revoke token families at every authorization server; (3) remove authenticators registered since the compromise and require re-registration through proofed recovery (Chapter 11); (4) reset the credential (or retire the password); (5) review the account's activity window for consents, grants, mailbox rules, new credentials on applications and role changes, and reverse them; (6) monitor. For customers, RISC `account-credential-change-required` informs relying parties; the payments service applies step-up for every sensitive action until recovery completes (AF-05).

### 56.4.3 Signing-key compromise (token issuers)

A JWT signing key is trusted wherever its public half is published. Emergency rotation at Enterprise One means: generate the new key in the issuer's own key store — non-exportable in C-26 where the product signs there, in the Keycloak key provider for the Keycloak issuers (Table 4A.6); activate it and unpublish the compromised key in the same change (no overlap — Section 60.4.6 covers the overlapping scheduled rotation); push a key-revoked notification to relying parties that subscribe; and work through the relying-party inventory for those that cache the key set.

Lab 45 measures the exposure window after the emergency rotation (Figure 56.2):

<!-- html-figure: ch56-exposure -->
<!-- static-only -->
*Figure 56.2 — How long a stolen signing key keeps working after rotation (Lab 45). Interactive in the HTML edition.*

| Relying-party behaviour | Exposure after rotation |
|---|---|
| 24 h JWKS cache | About 23 h |
| 24 h cache + refetch on unknown `kid` | About 23 h — refetch learns new keys, never forgets old ones |
| 1 h cache + refetch | Under 1 h |
| Key-revoked push | None |
| Pinned (one re-pin) | Until an administrator re-pins |
| Pinned, keeps previous | Until the second rotation |
<!-- /static-only -->

Two findings drive Enterprise One's standards. First, refetch-on-unknown-`kid` — the behaviour libraries implement to pick up new keys quickly — does nothing for removal: a relying party only forgets a key when its cache expires. Second, the same 24-hour cache that keeps the stolen key alive also *rejects the new key* for real users if the relying party does not refetch on unknown `kid` (Lab 45 `test_emergency_rotation_breaks_ttl_only_rps_for_legitimate_users`). Enterprise One therefore requires JWKS cache lifetimes of at most one hour for relying parties of C-01, C-03 and C-07, refetch on unknown `kid` with rate limiting, and a subscription to the key-revoked event for high-value relying parties. The key-revoked event is an Enterprise One-defined event type carried over the SSF stream; it is not a CAEP event type.

Access tokens already issued with the compromised key are indistinguishable from forgeries and are treated the same: refused once the key is gone. High-value APIs that introspect (Chapter 45, Table 45.5) refuse them immediately.

### 56.4.4 Certificate and CA compromise

A compromised end-entity certificate is revoked at the CA and published through CRL and OCSP (Chapter 31); because many relying parties check revocation from caches or not at all, short certificate lifetimes are the real bound — SPIFFE SVIDs at Enterprise One live hours, not months (Chapter 32). A compromised issuing CA is removed from trust bundles (SPIRE bundle, mesh trust, cert-manager issuers), a new issuing CA is created under the offline root, and every certificate under the old one is re-issued; automation (cert-manager, SPIRE) makes this hours of work rather than months. A compromised root is a re-rooting project with every relying party's trust store in scope; dual control and offline storage (AP-09) exist to make it improbable.

### 56.4.5 Identity provider compromise

When the attacker controls an IdP's administration or its signing material, every relying party is exposed. Enterprise One's playbook for C-01 or C-03:

1. **Out-of-band.** Move coordination to the pre-arranged out-of-band channel; use break-glass identities that do not authenticate through the compromised IdP (Chapter 60).
2. **Freeze.** Lock configuration changes except through the response team; snapshot configuration for comparison.
3. **Find the attacker's changes:** new administrators, new federated identity providers or domains, changed claim rules, new application credentials, conditional-access exclusions, new signing certificates.
4. **Rotate signing material.** For AD FS-based federation, Microsoft's emergency guidance is to create two new token-signing certificates — the first with `-Urgent`, then a second — because Microsoft Entra ID "holds on to information about the previous certificate", and without the second "it might be possible for the old token-signing certificate to authenticate users"; it warns that rotation "might also result in a service outage as trusts update", and that partners must pick up new certificates from metadata or receive them manually.
5. **Revoke refresh tokens and sessions** for all users (Microsoft's guidance uses `Revoke-EntraUserAllRefreshToken`), accepting that everyone signs in again.
6. **Directory.** If the IdP is backed by Active Directory and the directory may be compromised, reset `krbtgt` twice. CISA's eviction guidance explains that the account has a two-password history, so a single reset leaves the old password usable by domain controllers, and recommends waiting at least 10 hours between resets in large environments — longer if ticket lifetimes were extended.
7. **Restore and watch** with heightened detection on the attacker's known techniques.

### 56.4.6 Emergency revocation and token invalidation at scale

| Artefact | How to invalidate | Time to effect | Notes |
|---|---|---|---|
| Password | Reset; or disable password sign-in | Immediate for new sign-ins | Does not end sessions |
| IdP session | Revoke at C-01/C-03 | Immediate at the IdP | Relying-party sessions continue unless told |
| Relying-party sessions | CAEP `session-revoked` (C-30); back-channel logout (Chapter 16) | Seconds to minutes for receivers | Non-receivers keep sessions until they expire |
| Refresh tokens | Family revocation at the AS | Immediate | FS-09 mechanism |
| JWT access tokens | Wait for `exp`; deny-list `jti` or subject at gateways; introspection on high-value APIs | Minutes (Enterprise One: five minutes, ten at most for any API class) | Short lifetimes are the control |
| SAML assertions and SP sessions | Disable trust at the broker; SP session revocation via CAEP where supported | Immediate at the broker | SLO is unreliable for this |
| Kerberos tickets | `krbtgt` double reset (golden tickets); service-account reset (silver) | After ticket lifetime and second reset | Plan the outage |
| Certificates | Revocation plus trust-store removal | Cache-dependent | Short lifetimes bound it |
| Cloud session credentials | Deny policy on sessions issued before a time (AWS); revoke role sessions | Immediate for new calls | Chapter 58 |
| Agent delegations | Suspend at C-34; revoke exchanged tokens at C-17 | Immediate | Chapter 52 |

*Table 56.3 — Invalidating identity artefacts.*

Bulk revocation is itself a risk. Revoking every session in a 10,000-person workforce at 09:00 creates a sign-in storm against C-01 and C-08 and a help-desk queue; Enterprise One staggers bulk revocation by population when the incident allows and pre-warns the service desk.

### 56.4.7 Trust-relationship recovery

Restoring a federation trust after an issuer compromise is a negotiated change, not a toggle. Enterprise One requires of the partner: evidence of eviction (service accounts reset, `krbtgt` reset twice, administrator review), a new signing key generated in an HSM, metadata with only the new certificate, log sharing restored, and a named contact for the next 30 days. Enterprise One then re-pins the certificate at C-06, enables the trust for a pilot group of the partner's users, watches ITDR-05 and the issuance correlation for a week, and widens it. Partner roles may be temporarily narrowed (AZ-10) — for Halden, `partner-finance-admin` requires step-up at Enterprise One for 30 days after restoration.

*Listing 56.1 — The recovery dependencies used to check a plan (excerpt of `labs/lab-45-key-compromise-drill/src/drill.py`; Python 3.13; teaching code).*

```python
RECOVERY_DEPENDENCIES = {
    # action -> actions that must be complete first. Order from Chapter 56, Table 56.4 (Halyard case).
    "cut_partner_trust": [],
    "revoke_sessions_and_families": ["cut_partner_trust"],
    "isolate_adfs_farm": [],
    "reset_service_accounts": ["isolate_adfs_farm"],
    "reset_krbtgt_first": ["isolate_adfs_farm"],
    "reset_krbtgt_second": ["reset_krbtgt_first"],                 # after replication; >= 10 h in large forests
    "rotate_token_signing_first": ["isolate_adfs_farm", "reset_service_accounts"],
    "rotate_token_signing_second": ["rotate_token_signing_first"],
    "repin_broker": ["rotate_token_signing_second"],
    "reset_affected_credentials": ["reset_krbtgt_second", "rotate_token_signing_second"],
    "restore_partner_trust": ["repin_broker", "reset_affected_credentials", "revoke_sessions_and_families"],
    "heightened_monitoring": ["restore_partner_trust"],
}
```

### 56.4.8 Forensic investigation

Forensics in identity incidents answers four questions from the records of Chapter 55: how the attacker got in (initial access), what they created (persistence), what they used (access and data), and what they could have done (exposure). The last matters for regulators and partners: in Halyard, `user101`'s forged session could see settlement reports for Halden's merchants for about twenty minutes; the agent's payout change was denied. Forensics works from preserved, verified records (Section 55.4.10), and treats gaps honestly.

### 56.4.9 Disaster recovery for identity

Some identity incidents become availability incidents: a compromised IdP may need to be rebuilt; a mass revocation may overload it; an emergency rotation may break relying parties. Chapter 60 owns identity disaster recovery — multi-region design, backup and restore of configuration, break-glass — and its Lab 45 extension rehearses scheduled rotation. Incident response depends on it: a team that has never restored the IdP's configuration from code should not discover how during a compromise.

### 56.4.10 Lessons learned

A lessons-learned review produces changes, each with an owner and a date: controls (custody, number matching, managed service accounts), detections (new rules, source connections), playbooks (steps that were missing or wrong), and contracts (partner obligations). It asks what would have ended the chain earliest (Section 54.5.3) and what made response slow. It is blameless about people and specific about systems.

## 56.5 End-to-end flows

### 56.5.1 Recovery order in one figure

Figure 56.1 is interactive in the HTML edition: the right order, trust restored too early, and a single rotation.

<!-- html-figure: ch56-recovery -->
<!-- static-only -->
*Figure 56.1 — Recovering from a partner IdP signing-key compromise: right order, trust restored too early, rotated once. Interactive in the HTML edition.*

| Step | Right order | Trust restored early | Rotated once |
|---|---|---|---|
| 1 | Disable Halden trust at C-06 | Disable trust | Rotate once |
| 2 | Revoke sessions and families (CAEP) | Rotate once; re-enable trust | Old certificate still honoured |
| 3 | Isolate AD FS; reset `svc-adfs` | Attacker re-reads the new key | Rotate again |
| 4 | `krbtgt` reset twice | — | — |
| 5 | Token-signing rotation twice (HSM) | — | — |
| 6 | Re-pin; pilot group | — | — |
| 7 | Monitor; lessons learned | — | — |
<!-- /static-only -->

### 56.5.2 Halyard: containment and recovery — a complete walkthrough

This walkthrough completes the Halyard case after correlation (Section 53.5.2, step 10) and evidence preservation (Section 55.5.3, steps 1–3). It extends flagship scenario FS-09 (Chapter 10, Section 10.5.3; extended in Chapter 53) from one compromised refresh token to invalidation across a partner population. Times are UTC, 7 November 2026 (synthetic).

1. **Declare (C-29 → incident commander).** 04:20: the case is declared a partner-IdP compromise (Table 56.2), severity high. The incident commander opens an out-of-band bridge — Enterprise One's own IdP is not compromised, but Halden's is, and Halden staff join from personal devices verified by phone.
2. **Cut the trust edge (C-13 → C-06).** 04:26: through a C-13 elevation with two-person approval, the identity on-call disables the `halden` identity provider in the broker's partner realm. New Halden sign-ins fail; forged assertions signed with the stolen key are refused because the trust no longer exists. This single change ends the attacker's access path regardless of the key.
3. **Invalidate what crossed the edge (C-06, C-30).** 04:31: C-06 revokes all sessions and refresh-token families of Halden users; C-30 sends CAEP `session-revoked` for each to the partner portal and APIs, which end their sessions. Portal access tokens (five-minute lifetime) age out by 04:36; the settlement API introspects and refuses immediately. The suspension of the support assistant's delegation for ticket T-88412 at C-34 (made at 04:14, Section 53.5.2, step 10) stays in force. This is FS-09 at scale: the family-revocation mechanism of one stolen token, applied to a population.
4. **Contain the partner estate (Halden IT, with Enterprise One).** 05:10: the AD FS farm is isolated from the network except for the response team's access; `user042`'s account is disabled and the attacker's registered authenticator removed; `svc-adfs` and the other roasted service accounts get new random 120-character passwords (moving to gMSA in the remediation plan).
5. **First `krbtgt` reset (Halden AD).** 06:00: the attacker had domain user rights and service-account credentials; golden tickets cannot be excluded. The first reset is made; replication is verified.
6. **Token-signing key, first rotation (Halden AD FS).** 07:30: a new token-signing key is generated in Halden's newly provisioned HSM partition (the remediation that would have prevented step 6 of the attack) and made primary urgently.
7. **Second `krbtgt` reset.** 16:30, more than ten hours after the first, per CISA's guidance; replication verified.
8. **Token-signing key, second rotation.** 16:45: a second new certificate is created, so that no relying party retains the stolen one as "previous" (Lab 45 `test_retains_previous_requires_rotating_twice`). Halden's metadata now contains only the second certificate.
9. **Credentials of affected users.** 17:00: every Halden user whose account was sprayed (140) is required to change their password at next sign-in, and RISC `account-credential-change-required` events are sent; `user101` re-registers her authenticators through proofed recovery.
10. **Check the plan (Lab 45).** Before restoring trust, the incident commander runs the recorded order through `check_plan()`: no violations.
11. **Restore trust (C-06).** 8 November, 10:00: Enterprise One re-pins the new certificate at C-06, enables the Halden IdP for a 20-person pilot group with step-up at Enterprise One for `partner-finance-admin`, and widens to all Halden users after 48 hours without ITDR-05 or ITDR-01b alerts.
12. **Final state.** The stolen key is trusted nowhere; attacker persistence (authenticator, service-account credentials, tickets) is removed; Halden users are signed in with new credentials; partner roles are narrowed for 30 days; Chapter 55's reports are filed; and the migration of Halden users to C-01 (Chapter 60) is brought forward from the second quarter to the first.

**Failure branch — trust restored too early.** Suppose, under business pressure, Halden rotates the token-signing key once at 05:00 — before the farm is isolated and the roasted service accounts are reset (step 4) — and Enterprise One re-pins and restores the trust straight away. `svc-adfs` still has its cracked password. The attacker, still holding it, reads the new key from the farm and resumes forging at 09:00 the next morning. ITDR-05 fires again; the response starts over, now with a second regulatory update. Lab 45's `check_plan()` rejects this order, beginning with "rotate_token_signing_first before isolate_adfs_farm, reset_service_accounts" and "repin_broker before rotate_token_signing_second"; even when the service accounts are reset first, restoring trust after one rotation is rejected with "repin_broker before rotate_token_signing_second" and "missing reset_krbtgt_second" (`test_restoring_trust_before_double_rotation_is_rejected`).

**Failure branch — rotated once.** Suppose step 8 is skipped. A relying party of Halden's AD FS that retains the previous certificate (Halden's own Microsoft 365 tenant, in this scenario) continues to accept assertions signed with the stolen key. The Enterprise One broker is safe — it pins exactly one certificate — but Halden's own estate is not. This is why the Microsoft guidance creates two certificates.

## 56.6 Failure modes

### 56.6.1 Operational failure modes

| Failure | Cause | Consequence | Mitigation |
|---|---|---|---|
| Response through compromised channels | Incident chat authenticated by the compromised IdP | Attacker watches and adapts | Out-of-band channel and break-glass identities, tested |
| Relying-party inventory missing | Nobody knows who trusts the key | Long exposure window | Inventory with JWKS cache settings (Section 56.8.2) |
| Sign-in storm after mass revocation | All users re-authenticate at once | IdP and help desk overload | Staggered revocation; capacity headroom (Chapter 60) |
| Emergency rotation breaks relying parties | TTL-only caches reject the new key | Outage for real users | Refetch on unknown `kid`; short TTLs |
| Persistence missed | Only the obvious credential reset | Re-compromise | Persistence checklist (authenticators, grants, app credentials, federation, mailbox rules) |
| Evidence destroyed by response | Reimaging before collection | Unprovable timeline | Preserve first (Chapter 55) |

*Table 56.4 — Operational failure modes of identity incident response.*

### 56.6.2 Common mistakes

- **Resetting the password and closing the ticket.** Sessions, tokens and authenticators survive.
- **Rotating a key while the account that reads it is compromised.**
- **Rotating once where systems remember the previous value.**
- **Disabling all federation instead of one partner.** Containment should be proportionate.
- **No pre-approved emergency changes.** Waiting for a change board during a key compromise extends the window.

## 56.7 Trade-offs

### 56.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Containment scope | Cut one trust edge; disable a population; disable all federation | The narrowest edge that stops the attacker's path | Wider scope = more business disruption |
| Speed vs completeness of rotation | Emergency (no overlap); scheduled (overlap) | Emergency when the key is known stolen | Outage for relying parties that cannot refetch |
| Bulk revocation timing | Immediate for all; staggered | Immediate for the compromised population; staggered for precautionary scope | Storm vs exposure |
| Automated containment | Automatic session revocation; human-approved trust cuts | Automate per-user revocation; humans cut trust edges | Mis-fires vs delay |
| Rebuild vs clean | Rebuild the IdP or directory; clean in place | Rebuild when persistence cannot be bounded | Weeks of work vs residual doubt |

*Table 56.5 — Incident response decisions.*

### 56.7.2 Comparison with alternatives

Against "rebuild everything", targeted recovery is faster and riskier: it relies on finding every persistence mechanism. Against "wait and watch", immediate containment loses intelligence about the attacker but ends harm. Enterprise One's default for partner-IdP compromise is immediate edge cut, targeted eviction, and rebuild only if persistence cannot be bounded within 48 hours.

### 56.7.3 When not to use it

- **`krbtgt` resets for cloud-only incidents.** If the attacker never had domain access, a double reset causes outage risk for no benefit. Reset service accounts and directory secrets the attacker actually touched.
- **Emergency key rotation for a suspected but unconfirmed exposure of a key in an HSM.** If the HSM audit shows only the IdP signed, schedule a normal rotation (Chapter 60) instead of breaking relying parties.
- **Mass password resets as reassurance.** Resetting 10,000 passwords after a single-user compromise trains users to accept reset prompts — a phishing gift — and does not touch tokens. Reset the affected population.
- **Disabling all federation.** Cut the compromised partner's edge; leave the other 499 partners working.
- **Rebuilding the IdP when configuration is in code and diffable.** Restore known-good configuration and rotate secrets; rebuild only if you cannot prove what changed.

## 56.8 Production reality

### 56.8.1 Playbooks and roles

Enterprise One keeps a playbook per class of Table 56.2, each with roles (incident commander, identity on-call, directory on-call, partner liaison, legal, communications), pre-approved emergency changes (disable a partner IdP; revoke a population's sessions; emergency key rotation), the commands or console paths, and the evidence each step must leave. Playbooks are exercised: the Halyard drill (Lab 45 plus a tabletop) runs twice a year.

### 56.8.2 Relying-party inventory

Every relying party of C-01, C-03, C-06 and C-07 is registered (LF-07) with its validation library, JWKS cache lifetime, refetch behaviour, whether it introspects, whether it receives CAEP, and an owner. The inventory turns Figure 56.2 from a lab result into a per-incident exposure estimate.

### 56.8.3 Out-of-band and break-glass

An out-of-band bridge (telephony and a messaging workspace authenticated by a separate identity provider), printed contact lists, and break-glass identities for C-01, C-10 and C-13 are maintained and tested quarterly (Chapter 60, Section 60.4.10).

## 56.9 Security

| Category | Content |
|---|---|
| Assets | Playbooks; break-glass credentials; out-of-band channels; pre-approved emergency changes; case data |
| Threat actors | The same attacker, still present; insiders exploiting emergency powers; social engineers impersonating responders |
| Entry points | Incident chat; ticketing; emergency change process; help desk during mass resets |
| Trust boundaries | TB-8 (privileged plane); TB-7 (partner coordination); TB-9 (key rotation) |
| Attack scenarios | Attacker reads the incident channel (Information disclosure); impersonates a responder to the help desk (Spoofing); abuses emergency change to add persistence (Elevation of privilege); triggers mass revocation as a distraction (Denial of service) |
| Preventive controls | Out-of-band channels; responder verification by call-back; emergency changes through C-13 with two-person approval; break-glass use alerts |
| Detective controls | Alerts on break-glass use and emergency changes; review of all changes made during the incident |
| Recovery | Post-incident review of every emergency change; rotation of break-glass credentials after use |

*Table 56.6 — Threat model of the incident response process.*

## 56.10 Practice

### 56.10.1 Practical implementation: Lab 45

Lab 45 (`labs/lab-45-key-compromise-drill/`), part one, runs an emergency rotation against four relying-party behaviours and measures exposure; shows the new key breaking TTL-only relying parties; shows "keeps previous" relying parties needing two rotations; checks Halyard's recovery plan against its dependencies; and counts family revocations. 11 tests. Deviation (recorded): in-process issuer and relying-party models on a simulated clock rather than Keycloak, Lab 06's RP and Lab 39's receiver.

### 56.10.2 Exercises

1. Add a relying party that introspects every request to Lab 45 and measure its exposure. What does it cost in latency and AS load at Enterprise One's 8,000 requests per second (Appendix A, §1.3)?
2. Extend `RECOVERY_DEPENDENCIES` with "remove attacker authenticators" and "review OAuth grants". Where do they belong in the order?
3. Write the playbook for a compromise of C-07's signing key (M2M tokens for 500 partners). Which partners can refetch keys automatically, and how would you find out?
4. Plan bulk revocation for 10,000 employees. C-01's normal volume is about 40,000 workforce authentications per day (Appendix A, §1.3, illustrative). What peak rate results if everyone signs in again within one hour, and how would you stagger it?

### 56.10.3 Investigation: CircleCI (January 2023)

Read CircleCI's "CircleCI incident report for January 4, 2023 security incident". CircleCI states that malware was deployed to an engineer's laptop on 16 December 2022 and was not detected by its antivirus; that the malware executed session-cookie theft, enabling the attacker to impersonate the employee with a valid, 2FA-backed SSO session and reach a subset of production systems; that unauthorized access began on 19 December and exfiltration occurred on 22 December; that customer environment variables, tokens and keys were taken, and that encryption keys were extracted from a running process; and that customers who stored secrets during the period should assume they were accessed and rotate them. CircleCI added step-up authentication for employees with production access, restricted production access, and added detections for the malware's behaviours.

Questions: (a) Which artefact let the attacker bypass 2FA, and which Enterprise One control (Chapters 10, 14) would have bound it? (b) Why could CircleCI not revoke its customers' secrets itself, and what does that imply for Enterprise One's use of CI platforms (Chapter 29: federation instead of stored secrets)? (c) Draft Enterprise One's response if its CI provider published this report tomorrow: which secrets would need rotating (AF-14 uses OIDC federation; which secrets remain?), in what order, and how would you prove completion? (d) What does "assume they have been accessed" mean for Chapter 55's evidence?

### 56.10.4 Architecture challenge

Design the response to a compromise of Enterprise One's own customer IdP signing key (C-03), trusted by the mobile app, 100 APIs and the BFF (Chapter 46). Specify containment (what edge can you cut without stopping all customers?), invalidation (2,000,000 customers' sessions — all, or a subset?), rotation (JWKS behaviour of each consumer class), customer communication, and how DPoP binding (AF-04) changes the attacker's ability to use tokens it forges. Record the order and check it with Lab 45's `check_plan()` after adding your steps.

### 56.10.5 Review questions

1. Why does a password reset not end an identity incident?
2. What is the first containment move in a partner-IdP compromise, and why does it work regardless of the stolen key?
3. Why does refetch-on-unknown-`kid` not shorten the exposure window after an emergency rotation?
4. Which systems in Enterprise One's estate require rotating twice, and why?
5. Name three persistence mechanisms an identity attacker leaves, and how each is removed.
6. When should the identity provider be rebuilt rather than cleaned?

## Key takeaways

- Identity incidents leave state across sessions, tokens, keys and trust relationships; recover the identity graph, not the host.
- Contain by cutting the trust edge in use, then invalidate what crossed it.
- Restore trust last, in dependency order, and check the order mechanically.
- Rotate twice where systems remember once; reset `krbtgt` twice with propagation time between.
- Short token lifetimes, short JWKS caches and push signals bound the exposure window more than any heroic response.
- Respond through channels the attacker cannot see.

## Further reading

- Microsoft, "Emergency rotation of the AD FS certificates" — two-certificate rotation, refresh-token revocation and partner updates.
- CISA Eviction Strategies Tool, countermeasure CM0050 "Reset Kerberos Ticket Granting Ticket (KRBTGT) Password Twice".
- Microsoft, "Active Directory Forest Recovery — Reset the krbtgt password".
- CircleCI, January 2023 incident report — secret rotation at scale.

## Official references

- Microsoft Learn, "Emergency rotation of the AD FS certificates" — https://learn.microsoft.com/entra/identity/hybrid/connect/how-to-connect-emergency-ad-fs-certificate-rotation (accessed 2026-11-24).
- CISA, Eviction Strategies Tool, CM0050 — https://www.cisa.gov/eviction-strategies-tool/info-countermeasures/CM0050 (accessed 2026-11-24).
- Microsoft Learn, "AD Forest Recovery — Resetting the krbtgt password" — https://learn.microsoft.com/windows-server/identity/ad-ds/manage/ad-forest-recovery-resetting-the-krbtgt-password (accessed 2026-11-24).
- CircleCI incident report — https://circleci.com/blog/jan-4-2023-incident-report (accessed 2026-11-24).
- OpenID CAEP 1.0 and RISC 1.0 (OpenID Final) — https://openid.net/specs/ (accessed 2026-11-24).
- RFC 7009 (OAuth 2.0 Token Revocation, Proposed Standard); RFC 7517 (JSON Web Key) — https://www.rfc-editor.org/.
