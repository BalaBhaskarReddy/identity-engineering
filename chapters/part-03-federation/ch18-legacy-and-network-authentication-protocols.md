---
chapter: "18"
title: "Legacy and Network Authentication Protocols"
part: "III"
status: COMPLETE
version: 0.2.3
standards_checked: 2026-11-21
depth: Focused (shorter)
omitted_template_sections:
  - "Active Directory design, tiering and administration: Chapter 44"
  - "802.1X, EAP-TLS and network access control: Chapter 31A"
  - "Privileged access to directories and network devices: Chapter 43"
  - "Detection engineering for Kerberos and NTLM attacks: Chapter 53"
enterprise_one_elements: [C-01, C-02, C-19, C-32, TB-6, TB-8, AF-03, AF-08, C-08, C-13, C-38, C-29]
labs: ["49"]
code: [labs/lab-49-legacy-kerberos-ldap/src/kerberos_model.py, labs/lab-49-legacy-kerberos-ldap/src/ldap_safe.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 18.2.1 Where this sits with Figure 18.0 (CD-1); new Section 18.5.3 walkthrough of access to a legacy application through the access proxy with Kerberos constrained delegation, and a Kerberoasting failure branch; Section 18.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch18-v0.1.1-rules/)"
---

# Chapter 18 — Legacy and Network Authentication Protocols

## Chapter overview

Beneath the web protocols of this part sits an older layer that still authenticates most enterprise logons, file shares, printers, VPNs and network devices: Kerberos and NTLM in Active Directory, LDAP directories, and RADIUS and TACACS+ for network access and device administration. These protocols were designed for closed networks, shared secrets and symmetric cryptography. They remain essential, and they remain where attackers move laterally once inside: pass-the-hash, NTLM relay, Kerberoasting and golden tickets are standard tradecraft.

This chapter explains how each protocol works, why its weaknesses arise from its design, what changed in 2025–2026 (Microsoft's NTLM phase-out plan, RC4 removal from Kerberos defaults, TACACS+ over TLS 1.3, the BlastRADIUS response), and how to modernise without breaking the business. Lab 49 is a teaching model of Kerberos exchanges and attacks plus LDAP safety checks.

## Learning objectives

After studying this chapter you will be able to:

1. Trace the Kerberos AS, TGS and AP exchanges and say which key protects each ticket.
2. Explain Kerberoasting, AS-REP roasting, golden tickets and their defences.
3. Explain NTLM's challenge-response, pass-the-hash and relay, and the state of its deprecation.
4. Use LDAP safely: TLS, signing and channel binding, filter escaping, bind semantics.
5. Compare RADIUS and TACACS+, and explain BlastRADIUS and the move to TLS transports.
6. Plan a modernisation path for legacy authentication in a hybrid estate.

## 18.1 Why

### 18.1.1 Historical background

Kerberos was designed at MIT's Project Athena in the 1980s [Steiner1988Kerberos]; version 5 was published as RFC 1510 in 1993 and revised as RFC 4120 in 2005. Microsoft adopted it for Active Directory in Windows 2000, keeping the older NTLM challenge-response protocol for compatibility, workgroups and cases Kerberos could not serve. LDAP (current specification RFC 4511, 2006) became the standard directory protocol. RADIUS (RFC 2865, 2000) authenticated dial-up and later VPN, Wi-Fi and 802.1X users; TACACS+, published as Informational RFC 8907 in 2020 after decades of use, controls administrator access to network devices.

2024–2026 brought overdue changes. **BlastRADIUS** (CVE-2024-3596, July 2024) showed that an MD5 chosen-prefix collision lets a network attacker turn a RADIUS reject into an accept. TACACS+ gained a TLS 1.3 transport in RFC 9887 (December 2025). Microsoft announced a three-phase plan to disable NTLM by default and changed Kerberos KDC defaults to stop issuing RC4 service tickets for accounts without explicit settings during 2026 (CVE-2026-20833).

### 18.1.2 Problems being solved

- **Single sign-on inside a network**: one Windows logon, then file shares, intranet sites and databases without passwords (Kerberos).
- **Authentication without a domain controller reachable** or with non-domain systems (NTLM, historically).
- **A central directory** of users, groups and attributes that applications query (LDAP).
- **Centralised network access and device administration**: one place to authenticate VPN, Wi-Fi and switch administrators, with accounting (RADIUS, TACACS+).

## 18.2 Foundations

### 18.2.1 Where this sits

<!-- html-figure: ch18-where -->
<!-- static-only -->
![Figure 18.0 — Where Kerberos, NTLM, LDAP and RADIUS sit in the Enterprise One ecosystem (CD-1)](../../diagrams/canonical/CD-1.svg)

Highlighted in the interactive edition: Employees; Devices; Workforce IdP (C-01); Directory (AD) (C-02); Legacy apps; Access proxy (C-19); PAM (C-13).
<!-- /static-only -->

*Figure 18.0 — Where Kerberos, NTLM, LDAP and RADIUS sit in the Enterprise One ecosystem (CD-1).*

Figure 18.0 highlights the on-premises corner of the ecosystem, behind TB-6. Active Directory C-02 is directory, credential store and Kerberos key distribution center for the on-premises estate; legacy applications authenticate users with Kerberos (falling back to NTLM) or by LDAP bind, and authorize them by AD group (AF-03). Two modern components meet the legacy ones at precise points: the identity-aware access proxy C-19 authenticates users with OpenID Connect against the workforce IdP C-01 and then obtains Kerberos service tickets to the legacy application on their behalf (Section 18.5.3; Chapters 16, 39); and directory synchronisation projects AD identities into C-01 (Chapter 44). Domain controllers are tier-0 assets administered only through the privileged administration plane TB-8 and PAM C-13 (Chapter 43). RADIUS and TACACS+ belong to the network: network access control C-32 authenticates devices with EAP-TLS and TPM-backed certificates (AF-08, Chapter 31A). What crosses these boundaries is a Kerberos ticket, an NTLM challenge response, an LDAP bind or a RADIUS exchange — each older than the protocols of Chapters 12–16 and each with its own attack catalogue (Section 18.9).

### 18.2.2 Before you read

- **Chapter 4A** — symmetric keys, MACs and why password-derived keys are guessable offline.
- **Chapter 6** — password hashing and the gap between a hash and a credential.
- **Chapter 12A** — compare Kerberos tickets with signed tokens: both are bearer artifacts.

### 18.2.3 Key terms

| Term | Meaning |
|---|---|
| KDC | Key Distribution Center: Authentication Service (AS) plus Ticket-Granting Service (TGS); on AD domain controllers |
| TGT | Ticket-Granting Ticket, encrypted with the realm's `krbtgt` key |
| Service ticket | Ticket for one service principal (SPN), encrypted with that service account's key |
| SPN | Service Principal Name, e.g. `HTTP/reports.corp.example` |
| Pre-authentication | Proof of the password (encrypted timestamp) before the KDC replies |
| NT hash | MD4 of the user's password; NTLM's long-term secret |
| LDAPS / StartTLS | LDAP over TLS on its own port / upgrading a plain LDAP connection to TLS |
| RADIUS shared secret | Static secret between a RADIUS client (NAS) and server |
| AAA | Authentication, authorization and accounting |

*Table 18.1 — Key terms — Legacy and Network Authentication Protocols.*

## 18.3 Mental models

### 18.3.1 Kerberos is a ticket office with symmetric keys

The KDC knows every principal's long-term key. Tickets are sealed with the key of the party that will open them: TGTs with `krbtgt`'s key, service tickets with the service's key.

**Rule:** whoever holds a key can forge every ticket sealed with it — protect `krbtgt` as the realm's root and make service keys unguessable.

### 18.3.2 A password-derived key is a password

When a key is derived from a human password, any ciphertext under it is an offline guessing oracle.

**Rule:** service accounts get long random keys (managed service accounts); user accounts keep pre-authentication on.

### 18.3.3 NTLM proves possession of a hash, to anyone, for anything

NTLM authenticates with a response computed from the NT hash, not bound to the target or the channel by default; whoever has the hash, or can relay the exchange, is the user.

**Rule:** reduce NTLM to zero; until then, enforce signing and channel binding everywhere it remains.

### 18.3.4 Network AAA protocols trusted the network

RADIUS over UDP and TACACS+ over TCP protect attributes with MD5-based constructions and shared secrets designed for trusted links.

**Rule:** carry AAA over TLS (or IPsec), require message authentication on every packet, and treat the shared secret as a credential.

## 18.4 Mechanics

### 18.4.1 Kerberos: KDC, TGTs and service tickets

Kerberos runs three exchanges (RFC 4120):

1. **AS exchange.** The client asks the AS for a TGT, proving knowledge of the password with **pre-authentication** — a timestamp encrypted with the key derived from the user's password. The AS returns a TGT, sealed with the `krbtgt` key, and a session key sealed with the user's key.
2. **TGS exchange.** To reach a service, the client sends the TGT, an **authenticator** (its name and a timestamp sealed with the TGT session key) and the target SPN. The TGS returns a **service ticket** sealed with the service account's long-term key and a new session key.
3. **AP exchange.** The client presents the service ticket and a fresh authenticator to the service, which opens the ticket with its own key (from a keytab) — without contacting the KDC — checks the authenticator's time (a tolerance of typically five minutes, which is also Active Directory's default) and a replay cache, and optionally authenticates itself back (mutual authentication).

Listing 18.1 is the TGS of Lab 49's teaching model. Note what it does *not* check: whether the requester is allowed to use the service. Authorization belongs to the service (in AD, using group information carried in the ticket's PAC).

*Listing 18.1 — The TGS exchange in Lab 49's teaching model (excerpt of `labs/lab-49-legacy-kerberos-ldap/src/kerberos_model.py`; Python 3.13; teaching model — not the Kerberos wire protocol)*

```python
def tgs_exchange(self, tgt: bytes, authenticator: bytes, spn: str, now: float) -> dict:
    """TGS-REQ/TGS-REP: any holder of a valid TGT may ask for a ticket to any SPN (authorization is the service's job)."""
    t = unseal(self.keys[f"krbtgt/{self.realm}"], tgt)
    if now > t["end"]:
        raise KrbError("KRB_AP_ERR_TKT_EXPIRED")
    a = unseal(bytes.fromhex(t["key"]), authenticator)
    if a["client"] != t["client"] or abs(a["ts"] - now) > SKEW:
        raise KrbError("KRB_AP_ERR_BADMATCH or SKEW")
    account = self.spns.get(spn)
    if account is None:
        raise KrbError("KDC_ERR_S_PRINCIPAL_UNKNOWN")
    skey = secrets.token_bytes(32)
    ticket = seal(self.keys[account], {"client": t["client"], "key": skey.hex(), "end": t["end"], "spn": spn})
    return {"ticket": ticket, "enc_part": seal(bytes.fromhex(t["key"]), {"key": skey.hex()})}
```

▲ **Attack points.** Because any authenticated user may request a ticket for any SPN, and the ticket is sealed with the service account's password-derived key, an attacker can request tickets and guess the password offline (**Kerberoasting**). Accounts with pre-authentication disabled hand out material for offline guessing to anyone (**AS-REP roasting**). A stolen `krbtgt` key mints TGTs for any user (**golden ticket**); a stolen service key mints service tickets for that service (**silver ticket**). Figure 18.2 steps through these.

**Encryption types and the RC4 change.** Kerberos keys and tickets use AES (RFC 3962, AES with HMAC-SHA1; RFC 8009, AES with HMAC-SHA2) or, historically, RC4-HMAC, whose key is the NT hash. Under Microsoft's changes for CVE-2026-20833, the January 2026 updates added KDC audit events for RC4 use; from the April 2026 updates the default for accounts without an explicit `msds-SupportedEncryptionTypes` value became AES-SHA1 only, with a temporary rollback setting that later updates remove (Microsoft's article gives both April and July 2026 for parts of the enforcement, so check current guidance).

**FAST and PKINIT.** Kerberos armoring (FAST, RFC 6113) wraps the AS exchange in a protected channel derived from another ticket, protecting pre-authentication from offline attack; Active Directory calls it Kerberos armoring. PKINIT (RFC 4556) replaces password pre-authentication with public-key certificates — the basis of smart-card logon and of Windows Hello for Business key trust.

### 18.4.2 Active Directory

Active Directory combines a KDC on every domain controller, an LDAP directory of users, groups, computers and service accounts, DNS, and Group Policy. Its security is concentrated in a few objects — `krbtgt`, domain controllers, and privileged groups — which is why AD is the classic tier-0 asset (Chapter 44). **Group managed service accounts** (gMSA) give services long random passwords rotated by the domain, defeating Kerberoasting (Lab 49). In hybrid estates a synchronisation service (Microsoft Entra Connect or Cloud Sync) projects AD identities into the cloud IdP, making the sync server tier-0 as well.

### 18.4.3 LDAP and LDAPS

LDAP (RFC 4511) is a request/response protocol over TCP: **bind** (authenticate), **search** with a base DN, scope and **filter**, and modify operations. Authentication (RFC 4513) is either a **simple bind** (DN and password, in clear unless TLS is used) or a **SASL bind** (for example GSSAPI with Kerberos). Three rules:

- **Always TLS.** Use LDAPS (TLS from connection start, conventionally port 636) or StartTLS before binding; in AD, require LDAP signing and channel binding so that NTLM or simple binds cannot be relayed or downgraded (Microsoft advisory ADV190023).
- **An empty password is not a login.** RFC 4513 defines a bind with a name and an empty password as an *unauthenticated* bind, which many servers report as success; applications that authenticate users by binding must refuse empty passwords (Lab 49).
- **Escape filter values.** A username such as `*)(objectClass=*` changes a concatenated filter's structure (LDAP injection); RFC 4515 escaping turns it into a literal (Lab 49).

### 18.4.4 NTLM and its security limitations

NTLM is a challenge-response protocol (specified by Microsoft in MS-NLMP). The server sends a challenge; the client returns a response computed from the challenge and the **NT hash** (MD4 of the password); the server, or a domain controller on its behalf, verifies it. NTLMv2 adds client nonces and target information; NTLMv1 is cryptographically weak and Microsoft announced changes to it for Windows 11 24H2 and Windows Server 2025. The limitations follow from the design:

| Limitation | Consequence | Mitigation |
|---|---|---|
| The NT hash is password-equivalent | **Pass-the-hash**: a hash taken from memory or disk authenticates without the password | Credential Guard, tiering, LAPS, no NTLM |
| No binding to target or channel by default | **NTLM relay**: an attacker forwards a victim's exchange to another server | SMB signing, LDAP signing and channel binding, Extended Protection for Authentication on HTTP |
| No mutual authentication | Client cannot verify the server | Kerberos |
| Responses enable offline guessing | Captured exchanges cracked, especially NTLMv1 | Disable NTLMv1; strong passwords; no NTLM |

*Table 18.2 — NTLM and its security limitations.*

Microsoft's plan, published in early 2026: **Phase 1**, enhanced NTLM auditing, available in Windows Server 2025 and Windows 11 24H2 and later; **Phase 2**, in the second half of 2026, IAKerb and a local KDC (pre-release) so that Kerberos works where domain-controller connectivity or local accounts used to force NTLM, and core components trying Kerberos first; **Phase 3**, with the next major Windows Server release and matching client releases, network NTLM blocked by default and re-enabled only by policy. NTLM remains in the operating system for now; Microsoft gave no date for removal or for Phase 3.

Figure 18.1 shows NTLM relay.

```mermaid
sequenceDiagram
    autonumber
    participant V as Victim workstation
    participant A as Attacker host
    participant S as Target server (SMB without signing)
    V->>A: connects (coerced, or poisoned name resolution)
    A->>S: NEGOTIATE (as the victim)
    S-->>A: CHALLENGE (server nonce)
    A-->>V: CHALLENGE (same nonce, relayed)
    V->>A: AUTHENTICATE (response from victim NT hash)
    A->>S: AUTHENTICATE (relayed unchanged)
    S->>S: domain controller validates response, success
    S-->>A: session as the victim
    Note over S: SMB signing, LDAP channel binding or EPA bind the exchange to the channel and break the relay
```
<!-- html-figure: ch18-mmd-1 -->

*Figure 18.1 — NTLM relay. The attacker never learns the password or hash; it forwards the challenge-response between victim and target. Binding the authentication to the session (signing, channel binding) defeats it; removing NTLM removes it.*

### 18.4.5 RADIUS

RADIUS (RFC 2865) runs between a **network access server** (VPN concentrator, Wi-Fi controller, switch acting as 802.1X authenticator) and a RADIUS server, over UDP, protected by a **shared secret**. The client sends Access-Request; the server replies Access-Accept, Access-Reject or Access-Challenge. User passwords in the `User-Password` attribute are hidden with an MD5-based construction; the server authenticates its responses with an MD5-based **Response Authenticator**. In 802.1X, the EAP conversation (for example EAP-TLS with device certificates, Chapter 31A) is carried inside RADIUS.

**BlastRADIUS** (CVE-2024-3596, July 2024) used an MD5 chosen-prefix collision so that a man-in-the-middle between client and server could turn an Access-Reject into a valid Access-Accept. The mitigations were to require the `Message-Authenticator` attribute (HMAC-MD5 over the whole packet) in all requests and responses, and to move RADIUS onto TLS (RadSec). RADIUS over TLS was first published as Experimental RFC 6614 (2012); the IETF RADEXT working group's revision for the standards track, draft-ietf-radext-radiusdtls-bis (revision -18, September 2026), was still an Internet-Draft.

### 18.4.6 TACACS+

TACACS+ (RFC 8907, Informational) separates authentication, authorization and accounting for **device administration**: an administrator logging in to a router is authenticated, each command can be authorized individually, and every command is accounted. It runs over TCP; its "obfuscation" XORs the body with an MD5-derived pad keyed by a shared secret — not encryption by modern standards. **RFC 9887** (December 2025) defines TACACS+ over TLS 1.3, providing real confidentiality, integrity and server (and optionally client) authentication with certificates.

| Aspect | RADIUS | TACACS+ |
|---|---|---|
| Main use | Network access (VPN, Wi-Fi, 802.1X) | Device administration |
| Transport | UDP (TLS/DTLS variants) | TCP; TLS 1.3 per RFC 9887 |
| AAA separation | Authentication and authorization combined | Separate; per-command authorization |
| Body protection | Password attribute only (MD5 hiding) | Whole body obfuscated (MD5 pad); TLS in RFC 9887 |

*Table 18.3 — TACACS+.*

## 18.5 End-to-end flows

### 18.5.1 Kerberos, and the attacks on it

Figure 18.2 steps through a normal Kerberos logon and service access, then Kerberoasting and a golden ticket, on Enterprise One's on-premises domain (C-02, TB-6).

<!-- html-figure: ch18-kerberos -->
<!-- static-only -->
*Figure 18.2 — Kerberos exchanges and the attacks on them. Interactive in the HTML edition.*

| Step | Normal | Kerberoasting | Golden ticket |
|---|---|---|---|
| 1 | AS-REQ with pre-auth (timestamp sealed with user key) | Attacker logs on as any user | Attacker has stolen the `krbtgt` key (from a DC) |
| 2 | AS-REP: TGT (sealed with `krbtgt` key) + session key | Requests service tickets for SPNs of service accounts | Forges a TGT for any user, offline |
| 3 | TGS-REQ: TGT + authenticator + SPN | Ticket sealed with the service account's password-derived key | Presents it to the TGS, which cannot tell |
| 4 | TGS-REP: service ticket (sealed with service key) | Guesses the password offline; no further KDC traffic | Receives tickets for any service as that user |
| 5 | AP-REQ to service; service opens ticket with its key | Uses the cracked service account | Defence: protect DCs (tier 0), rotate `krbtgt` twice after compromise |
<!-- /static-only -->

### 18.5.2 Modernising a legacy application

Enterprise One's reporting application (AF-03) uses Windows Integrated Authentication (Kerberos, falling back to NTLM). The modernisation sequence: audit NTLM use (Phase 1 events); set the service account to a gMSA with AES only; publish the application through the identity-aware proxy (C-19), which authenticates users with OIDC and phishing-resistant MFA and obtains Kerberos tickets to the backend on their behalf through Kerberos constrained delegation — a capability of some commercial proxies, such as Microsoft Entra application proxy, and not of the Envoy-based proxy used in the labs; then block NTLM to the server; finally, migrate the application to OIDC when it is next rebuilt.

### 18.5.3 A legacy application behind the access proxy: a complete walkthrough

The reporting application after the third step of Section 18.5.2: published through the identity-aware access proxy C-19, with OIDC in front and Kerberos behind (flow AF-03). Which proxy products can perform the Kerberos step is product-specific (Section 18.5.2); the protocol steps are not.

1. **Request.** An employee on a managed laptop opens `https://reports.enterprise-one.example/`. The name resolves to C-19; the application server itself is not reachable from user networks (Section 18.8.1).
2. **Modern authentication.** C-19 has no session for her and runs an OpenID Connect sign-in with the workforce IdP C-01: passkey (Chapter 8, FS-02), Conditional Access on device compliance, ID token validated as in Chapter 16, Section 16.5.3. C-19 now knows her immutable identifier and her on-premises user principal name, synchronised from AD C-02 into C-01 (Chapter 44).
3. **Protocol transition.** The application only understands Kerberos. C-19's service account asks the KDC on C-02 for a service ticket *to itself* on her behalf (the S4U2self extension of Microsoft's MS-SFU protocol) — she never typed a password and never obtained a TGT, which is why this step is called protocol transition.
4. **Constrained delegation.** C-19 then asks the KDC for a ticket to the reporting application's service principal name on her behalf (S4U2proxy). The KDC issues it only because C-19's account is configured for constrained delegation to that one SPN; a request for any other service is refused.
5. **Service access.** C-19 presents the ticket in an AP-REQ (HTTP `Negotiate`) to the reporting application, whose gMSA-held AES key decrypts it. The application sees her as a normal domain user, reads her group memberships from the ticket's authorization data, and authorizes as it always did.
6. **Records.** C-01 logs the OIDC sign-in; C-02 logs the two service-ticket requests (event 4769) naming C-19's account and her user; C-19 logs the request mapping; all reach SIEM/ITDR C-29 through the logging pipeline C-38. A 4769 for this SPN that does *not* come from C-19 is now anomalous, because users no longer reach the server directly.

**Failure branch — Kerberoasting the service account.** An attacker with any domain account requests a service ticket for the reporting application's SPN (Figure 18.2, Kerberoasting column). The ticket is encrypted with the service account's key; offline, the attacker tries to guess the password from which that key is derived. With the original password service account — set by hand in 2016 and never rotated — the guess might succeed and give the attacker the service account. Two changes made in Section 18.5.2 defeat it: the account is a gMSA, whose password is long, random and rotated automatically by AD, so offline guessing is hopeless; and with RC4 disabled the ticket uses AES, removing the cheapest cracking path. Detection remains worthwhile: C-29 alerts on service-ticket requests for this SPN from sources other than C-19, and on any request for RC4 encryption (Chapter 53).

## 18.6 Failure modes

### 18.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Kerberos fails, NTLM fallback | SPN missing or duplicated, IP address used instead of name, DC unreachable | Silent NTLM use (relay exposure) | NTLM auditing; correct SPNs; IAKerb/local KDC (Phase 2) |
| Clock skew | Unsynchronised hosts | `KRB_AP_ERR_SKEW` logon failures | Domain time hierarchy; NTP |
| RC4 removal breaks devices | Old NAS, Linux keytabs, appliances with RC4-only keys | Service tickets refused | Audit events 201–209 first; regenerate keytabs with AES; explicit exceptions with expiry |
| NTLM block breaks applications | Hard-coded NTLM, local accounts | Outages | Phase 1 audit; per-server exceptions; fix applications |
| LDAPS certificate expiry | DC certificates not monitored | Directory-bound apps fail | Certificate monitoring (Chapter 31) |
| RADIUS server unreachable | UDP loss, server outage | No VPN or Wi-Fi | Redundant servers; health checks; TLS transport with keep-alive |
| `krbtgt` rotation errors | Rotated twice too quickly | Tickets invalid; widespread failures | Rotate, wait for replication and ticket lifetime, rotate again |

*Table 18.4 — Operational failure modes — Legacy and Network Authentication Protocols.*

### 18.6.2 Common mistakes

- Service accounts with human-chosen passwords and SPNs (Kerberoastable), often privileged.
- Accounts with pre-authentication disabled "for an old application".
- Unconstrained delegation on servers.
- LDAP simple binds over cleartext; applications that accept empty passwords.
- Concatenated LDAP filters.
- RADIUS shared secrets reused across all network devices and never rotated; no `Message-Authenticator`.
- Treating TACACS+ obfuscation as encryption.
- Assuming "we use Kerberos" means "we do not use NTLM" — without audit data.

## 18.7 Trade-offs

### 18.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Legacy web apps | Keep Kerberos/NTLM · proxy (C-19) with OIDC front end · rewrite to OIDC | Proxy now; rewrite at next major change | Proxy configuration; delegation setup |
| NTLM | Allow · audit · block per server · block by default | Audit now, block per server as dependencies clear, default block when Windows Phase 3 ships | Breakage risk; exception management |
| Service accounts | Password accounts · gMSA · workload identity | gMSA for AD services; workload identity for new services (Part V) | Application support for gMSA |
| Directory access | LDAPS simple bind · SASL/GSSAPI · move to OIDC/SCIM | OIDC for authentication, SCIM for provisioning; LDAPS + signing for remaining reads | Application change |
| Network access AAA | RADIUS/UDP with Message-Authenticator · RadSec · EAP-TLS with device certs | EAP-TLS over RADIUS with Message-Authenticator now; RadSec where supported | Device and server upgrades |
| Device administration | TACACS+ over TCP · TACACS+ over TLS 1.3 · PAM-brokered sessions | TLS 1.3 where devices support RFC 9887; PAM for privileged sessions (Chapter 43) | Device support |

*Table 18.5 — Design decisions — Legacy and Network Authentication Protocols.*

### 18.7.2 Comparison with alternatives

Modern equivalents exist for each role: OIDC and SAML replace Kerberos and NTLM for web applications (Chapters 12 and 16); SCIM and HR-driven provisioning replace LDAP as the integration point for user data (Chapter 19); EAP-TLS with device certificates and identity-aware proxies replace password-based VPN and network authentication (Chapters 31A and 39); privileged access management with short-lived certificates replaces shared device credentials (Chapter 43). Kerberos itself remains sound when configured well — AES keys, armoring, PKINIT, no delegation abuse — and will outlive NTLM by many years.

### 18.7.3 When not to use it

Legacy protocols are not going away soon, and Kerberos in particular remains sound when configured well (Section 18.7.2). They are the wrong choice in these situations:

- **New web applications.** Kerberos and NTLM need line of sight to a domain controller and domain-joined clients, do not cross organisational or internet boundaries, and carry no `acr` the application can require. Use OpenID Connect (Chapter 16), with the access proxy as the bridge while old applications remain.
- **NTLM, anywhere it can be avoided.** It is relayable, has no mutual authentication by default and its hashes are password equivalents; Microsoft is removing it in phases (Section 18.4.4). Audit, then block per server, then by default.
- **LDAP bind as a web application's sign-in.** The application receives the user's password in clear and passes it to the directory; it cannot offer passkeys or phishing resistance and becomes a password-collection point. Use OIDC for authentication; keep LDAP for directory reads, with LDAPS, signing and channel binding.
- **LDAP as the provisioning interface to SaaS.** Use SCIM, which carries lifecycle events, including deactivation, explicitly (Chapter 19).
- **Unconstrained delegation.** Any server trusted for it receives users' TGTs and can impersonate them anywhere in the domain. Use constrained or resource-based constrained delegation, scoped to named services (Section 18.5.3).
- **RADIUS over UDP with password-based EAP methods or without `Message-Authenticator`.** BlastRADIUS showed the integrity gap; passwords in RADIUS are phishable and replayable. Use EAP-TLS with device certificates and require `Message-Authenticator`, moving to RadSec where supported (Section 18.7.1).
- **Password service accounts for new services.** Kerberoasting turns a weak service-account password into the account. Use gMSA for AD services and workload identity for new ones (Part V).

## 18.8 Production reality

### 18.8.1 Architecture at Enterprise One

- **On-premises AD (C-02, TB-6).** Tier-0 domain controllers administered only from privileged access workstations (TB-8); `krbtgt` rotated twice yearly (illustrative) and after any DC compromise; gMSA for all services; RC4 disabled; Kerberos armoring enabled; NTLM audited with a burn-down per server.
- **Legacy applications (AF-03).** Published through the identity-aware proxy (C-19) with OIDC and phishing-resistant MFA in front and Kerberos constrained delegation behind; direct access from user networks blocked.
- **Directory access.** Applications use LDAPS with signing and channel binding; new applications use OIDC and SCIM instead of LDAP.
- **Network access (C-32, AF-08).** 802.1X with EAP-TLS and TPM-backed device certificates; RADIUS with `Message-Authenticator` required on every packet; RadSec to cloud-hosted RADIUS where supported.
- **Network device administration.** TACACS+ over TLS 1.3 on devices that support RFC 9887, through the PAM platform (C-13); per-command authorization and accounting to the SIEM.

### 18.8.2 Operations and monitoring

Monitor NTLM authentications per server and client (Phase 1 auditing), Kerberos RC4 audit events (201–209), service-ticket requests per user for many SPNs (Kerberoasting signal), TGTs with anomalous lifetimes or for non-existent users (golden-ticket signals), changes to privileged groups and delegation settings, LDAP binds without signing, RADIUS packets without `Message-Authenticator`, and TACACS+ command accounting. Detection content belongs to Chapter 53.

## 18.9 Security

| Category | Content |
|---|---|
| Assets | `krbtgt` and service keys; NT hashes; directory data; RADIUS and TACACS+ shared secrets |
| Threat actors | Attackers with a foothold on the internal network; malicious insiders; attackers on network paths to AAA servers |
| Entry points | Domain controllers; workstations holding credentials; LDAP endpoints; RADIUS/TACACS+ paths |
| Trust boundaries | TB-6 (on-premises to cloud), TB-8 (privileged administration) |
| Attack scenarios | Kerberoasting and AS-REP roasting (Information disclosure → Spoofing); golden/silver tickets (Spoofing); pass-the-hash and NTLM relay (Spoofing); LDAP injection (Tampering); BlastRADIUS forgery (Spoofing); credential theft from TACACS+ traffic (Information disclosure) |
| Preventive controls | gMSA and AES; pre-authentication; armoring; DC tiering; NTLM reduction with signing and channel binding; LDAPS and escaping; Message-Authenticator and TLS transports |
| Detective controls | NTLM and RC4 audit events; ticket anomaly detection; privileged-group monitoring (Chapter 53) |
| Recovery | Double `krbtgt` rotation; service account key rotation; credential resets; AD forest recovery plan (Chapter 56) |

*Table 18.6 — Security considerations — Legacy and Network Authentication Protocols.*

## 18.10 Practice

### 18.10.1 Practical implementation: Lab 49

Lab 49 (`labs/lab-49-legacy-kerberos-ldap/`) is a **teaching model**, not Kerberos: JSON sealed with AES-GCM stands in for tickets so the key relationships are visible. Its 12 tests cover a full AS/TGS/AP exchange, pre-authentication and wrong passwords, AS-REP roasting of an account without pre-authentication, Kerberoasting of a weak service password and its failure against a random managed key, a golden ticket minted with the `krbtgt` key, clock skew and replay, tickets for another service, tampered TGTs, RFC 4515 filter escaping against injection, and refusal of cleartext and empty-password binds. A Samba AD domain controller is not part of the lab. Run `make test`.

### 18.10.2 Exercises

1. Extend Lab 49 with a silver ticket: forge a service ticket with only the service account's key, and explain why the KDC never sees it.
2. Write a query (in your SIEM's language, against Windows security events) that flags a user requesting service tickets for more than ten distinct SPNs in five minutes. What false positives do you expect?
3. Design the NTLM burn-down for 400 servers using Phase 1 audit data: categories, owners, exception process and target dates.
4. Write the RADIUS client configuration policy for Enterprise One's 2,000 network devices: secret length and uniqueness, rotation, `Message-Authenticator`, and RadSec adoption.
5. Explain why rotating `krbtgt` once is not enough after a domain compromise.

### 18.10.3 Investigation

Study **BlastRADIUS** (CVE-2024-3596) using the researchers' site and Cloudflare's write-up "RADIUS/UDP vulnerable to improved MD5 collision attack". Explain: what the Response Authenticator is computed over and why an MD5 chosen-prefix collision lets a man-in-the-middle forge an Access-Accept; why the attack needs a position between client and server; why requiring `Message-Authenticator` in every packet mitigates it; and which Enterprise One network-access paths (VPN, Wi-Fi, device administration) would have been exposed, and how RadSec and TACACS+ over TLS change that.

### 18.10.4 Architecture challenge

Enterprise One's acquired regional bank (Chapter 17) runs a separate AD forest with 120 Kerberos and NTLM applications, RC4-only service accounts on old appliances, and RADIUS over UDP for its VPN. Design the 12-month plan to bring it to Enterprise One's baseline: trust between forests or migration, the RC4 and NTLM burn-down sequence aligned with Microsoft's 2026 changes, which applications to proxy, rewrite or retire, VPN replacement with an identity-aware proxy, and the detection coverage needed while legacy protocols remain.

### 18.10.5 Review questions

1. Which key seals a TGT, and which seals a service ticket? What follows for each key's protection?
2. Why does Kerberoasting work, and what makes it fail?
3. Why is the NT hash password-equivalent, and how does relay differ from pass-the-hash?
4. What are the three phases of Microsoft's NTLM plan, and what is the state of Phase 3?
5. Why must an LDAP-authenticating application refuse empty passwords?
6. What did BlastRADIUS exploit, and what are the mitigations?

## Key takeaways

- Kerberos is sound when its keys are: protect `krbtgt`, use random service keys and AES, keep pre-authentication.
- NTLM is password-equivalent and relayable; audit, bind and remove it as Microsoft's phases arrive.
- LDAP needs TLS, signing, escaping and correct bind semantics.
- RADIUS and TACACS+ were designed for trusted networks; require message authentication and move to TLS.
- Modernise by fronting legacy apps with an identity-aware proxy and rebuilding on OIDC and SCIM over time.

## Further reading

- RFC 4120 §1–§3 — the Kerberos exchanges as specified, including the role of the authenticator and replay cache.
- Microsoft, *Advancing Windows security: Disabling NTLM by default* and KB5073381 — the 2026 roadmap for NTLM and RC4.
- Goldberg, Haller, Heninger et al., *RADIUS/UDP Considered Harmful* (USENIX Security 2024) — the BlastRADIUS paper behind Section 18.4.5.

## Official references

- IETF, RFC 4120 *The Kerberos Network Authentication Service (V5)* [RFC4120]; RFC 6113 *Kerberos Pre-Authentication Framework (FAST)* [RFC6113]; RFC 4556 *PKINIT* [RFC4556].
- Microsoft, [MS-NLMP] *NT LAN Manager (NTLM) Authentication Protocol* [MS-NLMP]; *Advancing Windows security: Disabling NTLM by default* (Windows IT Pro Blog, 2026) [MS-NTLM-2026]; KB5073381 *Kerberos KDC usage of RC4 … CVE-2026-20833* [MS-KB5073381].
- IETF, RFC 4511 *LDAP: The Protocol* [RFC4511]; RFC 4513 *LDAP: Authentication Methods and Security Mechanisms* [RFC4513]; RFC 4515 *LDAP: String Representation of Search Filters* [RFC4515].
- IETF, RFC 2865 *RADIUS* [RFC2865]; RFC 6614 *TLS Encryption for RADIUS*, Experimental [RFC6614]; draft-ietf-radext-radiusdtls-bis-18 (work in progress) [I-D.radext-radiusdtls-bis].
- IETF, RFC 8907 *The TACACS+ Protocol*, Informational [RFC8907]; RFC 9887 *TACACS+ over TLS 1.3* [RFC9887].
- BlastRADIUS researchers, https://blastradius.fail/, and Cloudflare, *RADIUS/UDP vulnerable to improved MD5 collision attack*, July 2024 [BLASTRADIUS-2024].
- Steiner, J., Neuman, C., Schiller, J., *Kerberos: An Authentication Service for Open Network Systems*, USENIX 1988 [Steiner1988Kerberos].
