---
chapter: "5"
title: "Authentication Fundamentals"
part: "II"
status: COMPLETE
version: 0.3.3
standards_checked: 2026-11-13
depth: Focused
omitted_template_sections:
  - "Detailed message exchanges and data formats: each authenticator's protocol is owned by Chapters 6-8 and 10"
  - "Cryptographic foundations: Chapter 4A"
  - "Practical implementation lab: none at this depth; exercises use Labs 01-04 (Chapters 4, 6-8)"
  - "Production deployment, performance and scalability: Chapters 57 and 60"
enterprise_one_elements: [C-01, C-03, C-08, AP-03, AZ-13, TB-2W, TB-2C, TB-8, C-04, C-05, AF-04, AF-05, TB-3]
labs: []
code: []
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.3.0 retrofits the editorial rules of 2026-11-23 (Section 5.2.1 Where this sits with Figure 5.0 (CD-3); Section 5.5.2 expanded into a numbered customer sign-in walkthrough with a real-time phishing failure branch; Section 5.7.3 When not to use it; Foundations subsections renumbered; 0.2.1 archived in archive/ch05-v0.2.1-rules/)"
---

# Chapter 5 — Authentication Fundamentals

## Chapter overview

Authentication answers one question: *is the party presenting this credential the subscriber it claims to be?* Part I placed authentication in the access chain (Chapter 2) and the architecture (Chapter 4). Part II takes it apart. This chapter supplies the vocabulary and the decision rules that the next six chapters apply to passwords, multi-factor methods, passkeys, biometrics, sessions and recovery.

The chapter's organizing claim is that **authentication strength is a property of the whole ceremony, not of a factor**. Two factors that can both be relayed by a phishing proxy are weaker, against the most common modern attack, than one key-based credential bound to the site's origin. NIST SP 800-63B-4 recognises this. Its authenticator assurance levels (AALs) count factors and also require *phishing resistance*: at AAL2 a phishing-resistant option must be offered, and at AAL3 the authenticator must be phishing-resistant.

## Learning objectives

After studying this chapter you will be able to:

1. Classify authenticators by factor (something you know, have or are) and by NIST SP 800-63B-4 authenticator type.
2. Explain the three authenticator assurance levels, what each requires, and how reauthentication limits differ between them.
3. Define phishing resistance precisely, and say which authenticator types provide it and why.
4. Describe the life of an authenticator from binding to revocation, and where each stage fails.
5. Design authentication error handling that does not disclose account state or help an attacker.
6. Weigh usability, accessibility and inclusion as security requirements, not concessions.

## 5.1 Why

### 5.1.1 Historical background

The password arrived with time-sharing: MIT's Compatible Time-Sharing System used one in the 1960s, and it remained the default authenticator for half a century. Two lines of work then ran in parallel.

The first added factors. Hardware one-time-password tokens appeared in the 1980s. The IETF standardised HMAC-based (RFC 4226, 2005) and time-based (RFC 6238, 2011) one-time passwords, which made software authenticators on phones possible (Chapter 7). Public-key smart cards came into wide government use, for example the US Personal Identity Verification (PIV) card under FIPS 201. These were "something you have", combined with a PIN.

The second line questioned the password itself. Bonneau and colleagues' 2012 survey *The Quest to Replace Passwords* compared 35 proposals and found none that beat passwords on every usability, deployability and security criterion at once. That framing — benefits traded against each other, rather than a single "strength" score — still underlies how this book evaluates authenticators. The FIDO Alliance (launched in 2013) and the W3C Web Authentication API (WebAuthn Level 1, 2019) then made origin-bound public-key credentials available in every major browser. Synced passkeys (2022 onwards) made them usable as a password replacement for consumers (Chapter 8).

Standards followed the attacks. NIST SP 800-63-3 (2017) dropped mandatory composition rules and periodic password changes. SP 800-63-4 (final, July 2025) went further: it requires a phishing-resistant option at AAL2, recognises syncable authenticators at AAL2, and sets a 15-character minimum for passwords used alone [NIST-SP-800-63-4].

### 5.1.2 Problems being solved

- **Counting factors is not measuring strength.** "MFA" made of a password and an SMS code is two factors, but a reverse-proxy phishing kit relays both in real time.
- **Authentication is a lifecycle, not an event.** Most account takeovers attack enrolment, recovery or session handling, not the sign-in step.
- **Error handling leaks.** "Unknown user" and "wrong password" as separate messages turn a sign-in page into a username oracle.
- **Strong methods excluded people.** An authenticator that some users cannot operate pushes them to weaker fallbacks, which become the real attack surface.

## 5.2 Foundations

### 5.2.1 Where this sits

<!-- html-figure: ch05-where -->
<!-- static-only -->
![Figure 5.0 — Where authentication sits in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Person; Authenticator; Device platform; Browser or app; Workforce IdP (C-01); Customer IdP (C-03); Credential store (C-04); MFA, passkeys (C-08); Risk engine (C-05); Session service; Proofing, recovery; Relying parties.
<!-- /static-only -->

*Figure 5.0 — Where authentication sits in the authentication architecture (CD-3).*

Figure 5.0 is the whole authentication architecture, and this chapter is its overview: Part II takes each highlighted box apart. A person (the claimant) operates an authenticator — a passkey, a security key, a password with an OTP device — on a device platform (Chapters 6, 8, 9), through a browser or app, to a verifier: the workforce IdP C-01 for employees behind TB-2W, or the customer IdP C-03 behind TB-2C (Chapter 16). The verifier checks the authenticator output against the credential store C-04 (customers) or C-01's directory, with MFA and passkey services C-08 (Chapters 7, 8) and the risk engine C-05 scoring the context (Chapter 7). What leaves the verifier is not a password but an *assertion* — an ID token or SAML assertion carrying `acr` and `amr` — that becomes a session at a relying party (Chapters 10, 12, 16) and, through access tokens, reaches APIs across TB-3 (Chapters 13, 14). Two side doors bypass the front one: enrolment and recovery (Chapter 11), and the signals that end sessions early (C-30, Chapter 40A).

### 5.2.2 Before you read

- **Chapter 2** — the difference between identification, authentication and authorization, and the three assurance dimensions (IAL, AAL, FAL).
- **Chapter 4A** — hashes, MACs and signatures, which every authenticator in this part relies on.
- **The [Protocol primer](primer.html)** in the front matter — OAuth 2.0, OpenID Connect, JWTs, `acr` and RFC 9470 step-up, which the walkthrough in Section 5.5.2 uses before Part III teaches them.

### 5.2.3 Key terms

*Table 5.1 — Core terms (NIST SP 800-63-4 usage)*

| Term | Meaning |
|---|---|
| Subscriber / claimant | The subscriber holds the account; a claimant is whoever is currently trying to prove they are the subscriber |
| Authenticator | Something the claimant possesses or controls that is used to authenticate: a password, an OTP generator, a passkey, a smart card |
| Authentication factor | The category of the authenticator: something you know, something you have, something you are |
| Verifier | The party that checks the authenticator output (Chapter 4, Table 4.1) |
| Authenticator assurance level (AAL) | One of three levels of confidence that the claimant controls authenticators bound to the subscriber's account |
| Phishing resistance | The property that an authenticator's output cannot be used by an impostor site to authenticate to the genuine verifier |
| Binding | Associating an authenticator with a subscriber account, at enrolment or later |
| Reauthentication | Repeating authentication during a session, after a time limit or before a sensitive action |
| Step-up | Raising the assurance of a session for a specific action (Chapter 7, RFC 9470) |

## 5.3 Mental models

### 5.3.1 Authentication is evidence, not identity

Authentication produces evidence that the claimant controls an authenticator bound to an account. It does not establish who the person is (that was proofing, Chapter 11) or what they may do (authorization, Part IV).

**Rule:** every authentication decision should be traceable to *which authenticator* produced *which evidence* at *what assurance*.

### 5.3.2 Factors are about independence

Two factors count only when compromising one does not compromise the other. A password and an SMS code typed into the same phishing page fall together.

**Rule:** count factors by how an attacker would have to steal them, not by how many prompts the user sees.

### 5.3.3 Phishing resistance is a property of the protocol

A method is phishing-resistant when the verifier, not the user, binds the response to the genuine site — through origin binding (WebAuthn) or channel binding (client certificates).

**Rule:** if the user can be tricked into handing over the response, the method is not phishing-resistant, whatever its number of factors.

### 5.3.4 Assurance is a ceiling, not a guarantee

An AAL says the strongest assurance an authenticator combination *can* support. A sloppy session, recovery or fallback path drags the effective level down.

**Rule:** the effective assurance of an account equals its weakest path to an authenticated session.

## 5.4 Mechanics

### 5.4.1 Factors and authenticator types

The classic three factors — **knowledge**, **possession** and **inherence** — describe what the claimant must have to succeed. A biometric is not an authenticator on its own in NIST's model: it can only unlock a physical authenticator, never stand alone (Chapter 9). Location, device posture and behaviour are **signals** that inform risk decisions (Chapter 7), not factors.

NIST SP 800-63B-4 describes authenticator *types* rather than products: passwords, look-up secrets, out-of-band devices, single-factor and multi-factor one-time-password devices, and single-factor and multi-factor cryptographic authenticators. A multi-factor authenticator combines two factors in one device. A passkey whose use requires a PIN or biometric unlock on the device is a multi-factor cryptographic authenticator.

### 5.4.2 Authenticator assurance levels

| Level | What it requires (summary) | Reauthentication (NIST SP 800-63B-4) |
|---|---|---|
| AAL1 | One authenticator of any permitted type | Overall limit should be no more than 30 days |
| AAL2 | Two factors — one multi-factor authenticator or two single-factor authenticators; a phishing-resistant option must be offered | Overall limit should be no more than 24 hours; inactivity limit should be no more than 1 hour |
| AAL3 | Two factors, including a phishing-resistant cryptographic authenticator whose key cannot be exported; syncable authenticators are not permitted | Overall limit at most 12 hours; inactivity limit should be no more than 15 minutes |

*Table 5.2 — Authenticator assurance levels.*

The values are the publication's limits. An organisation chooses its own within them, per application (Chapter 2, Figure 2.3, sets Enterprise One's targets). Interactive Figure 5.1 shows the highest level common combinations can reach, and whether they are phishing-resistant.

<!-- html-figure: ch05-aal -->
<!-- static-only -->
*Figure 5.1 — Authenticator combinations, the highest AAL each can reach, and phishing resistance. Interactive in the HTML edition.*

| Combination | Factors | NIST authenticator types | Highest AAL | Phishing-resistant | Why |
|---|---|---|---|---|---|
| Password only | Know | Password | AAL1 | No | Single factor. NIST requires at least 15 characters when a password is the only factor, screening against a blocklist and no composition rules. |
| Password + SMS code | Know + have | Password; out-of-band device (PSTN) | AAL2 | No | Two factors, but the code can be phished in real time and SIM swap or number porting can redirect it. NIST treats the telephone network as a weaker out-of-band channel. |
| Password + authenticator-app code | Know + have | Password; single-factor OTP | AAL2 | No | Two factors. A real-time phishing proxy can relay the code. |
| Password + push approval with number matching | Know + have | Password; out-of-band device | AAL2 | No | Number matching defeats blind push-fatigue approval, but a phishing proxy can still relay the number. |
| Synced passkey with user verification | Have + know or are | Multi-factor cryptographic (syncable) | AAL2 | Yes | Phishing-resistant through origin binding. Syncable authenticators are limited to AAL2, and the sync service must meet NIST's requirements. |
| Device-bound passkey on a platform authenticator with user verification | Have + know or are | Multi-factor cryptographic (non-exportable key) | AAL3 | Yes | Phishing-resistant; the private key cannot leave the device's secure hardware. Reaches AAL3 when the hardware and verifier meet the AAL3 requirements. |
| Hardware security key with PIN (FIDO2) | Have + know | Multi-factor cryptographic (non-exportable key) | AAL3 | Yes | The reference AAL3 authenticator in Enterprise One for privileged access and high-value approvals (Chapter 2, AZ-13). |
| Password + hardware security key without PIN | Know + have | Password; single-factor cryptographic (non-exportable key) | AAL3 | Yes | The phishing resistance comes from the key; the password supplies the second factor. |
| Smart card with PIN, authenticating by mutual TLS | Have + know | Multi-factor cryptographic (non-exportable key) | AAL3 | Yes | Phishing-resistant by channel binding: the client certificate authenticates the TLS connection to the genuine server. |
| Recovery code (look-up secret) | Have (a printed or stored list) | Look-up secret | AAL1 | No | A single factor intended for recovery, not everyday sign-in (Chapter 11). |
<!-- /static-only -->

### 5.4.3 Phishing resistance

An authenticator is phishing-resistant when an impostor that relays the conversation cannot reuse its output with the genuine verifier. NIST recognises two mechanisms:

- **Verifier name binding.** The authenticator signs over the identity of the site it is talking to. In WebAuthn, the browser supplies the origin and the authenticator scopes the credential to the relying party ID, so a signature made for `login.enterprise-one.example.evil.test` is useless at `login.enterprise-one.example` (Chapter 8).
- **Channel binding.** The authentication is tied to the secure channel itself, as in mutual TLS with a client certificate on a smart card: a relaying proxy terminates a different TLS session and cannot complete the handshake (Chapter 31).

Codes the user types or approves — SMS, app-generated OTPs, push approvals — are not phishing-resistant, however many factors they add, because the user can be induced to deliver them to the wrong site. Number matching in push approvals stops *blind* approval ("MFA fatigue"), but not a real-time relay (Chapter 7).

### 5.4.4 Authentication protocols and boundaries

An authentication *protocol* moves authenticator output from claimant to verifier and returns a result. Two boundaries matter architecturally:

- **Where verification happens.** In federated sign-in the IdP verifies; relying parties only consume assertions (Chapter 4, Section 4.4.2). Applications should not verify passwords themselves.
- **What the result asserts.** An assertion should carry *how* the subscriber authenticated — the `acr` and `amr` claims in OpenID Connect, `AuthnContextClassRef` in SAML — so a relying party can require a level and request step-up when it is missing (Chapters 7 and 16).

## 5.5 End-to-end flows

### 5.5.1 The credential lifecycle

Authenticators follow the lifecycle of Chapter 2 (Figure 2.4): **binding** at enrolment, **use**, **renewal or replacement**, **suspension**, **revocation** and **recovery** after loss. Each stage needs its own assurance. Binding a new authenticator to an existing account should require authentication at the level the new authenticator will be used for; otherwise an attacker with a weaker credential adds a stronger one and takes the account. Recovery is the weakest stage in most systems. NIST SP 800-63B-4 recognises recovery codes (saved or issued), recovery contacts and repeated identity proofing as recovery methods; Chapter 11 covers them.

### 5.5.2 A sign-in, end to end

A customer opens Enterprise One's app and signs in: the relying party redirects to the customer IdP (C-03); the IdP looks up the account, offers the strongest enrolled authenticator first (a passkey), falls back to password plus OTP only if needed, records the method and resulting AAL, and issues an assertion carrying `acr` and `amr` (Chapter 16). The relying party creates its session (Chapter 10) and later demands step-up, because every payment needs an AAL2 authentication no older than five minutes (Chapter 7). Each later chapter of Part II zooms into one box of this flow.

The same sign-in in numbered steps (flow AF-04, with AF-05 for the step-up), naming the component that acts and what it checks:

1. **Start.** The customer taps *Sign in* in the mobile app (the client). The app sends an OpenID Connect authorization request to the customer IdP C-03 — pushed over the back channel with PAR and protected with PKCE (Chapters 13, 14) — and opens C-03's sign-in page in the system browser.
2. **Identification.** She enters her username. C-03 looks it up in the customer identity store C-04. Whether or not the account exists, the page proceeds identically, so the response does not reveal which usernames are valid (Section 5.6.1).
3. **Risk.** C-03 asks the risk engine C-05 to score the context: device, network, velocity of attempts against this account and across accounts. A high score can require a stronger method or block the attempt; it never substitutes for an authenticator (Section 5.4.1; Chapter 7).
4. **Strongest method first.** C-04 shows that she has a synced passkey. C-03, through MFA and passkey services C-08, sends a WebAuthn challenge for its relying party ID. Her phone's platform authenticator asks for her fingerprint (user verification, Chapter 9) and signs the challenge; the browser has bound the signature to the genuine origin (Section 5.4.3).
5. **Verification.** C-08 verifies the signature with the public key stored in C-04 at enrolment, checks the origin, RP ID and the user-verification flag, and returns success. C-03 records the outcome — method, authenticator type, time, risk score — under her subject identifier (Chapter 2, Section 2.4.8).
6. **Assurance.** A synced passkey with user verification is a multi-factor cryptographic authenticator at AAL2 (Figure 5.1). C-03 sets `acr` to Enterprise One's AAL2 value and `amr` to the methods used.
7. **Assertion and session.** C-03 creates its own session (single sign-on for her other Enterprise One apps; Chapter 10) and returns an authorization code; the app redeems it for an ID token carrying `acr` and `amr` and for a short-lived access token (Chapter 16). The app's session now has an assurance level and an authentication time — both of which age.
8. **Step-up.** Later she pays a new payee. The payments API requires an AAL2 authentication no older than five minutes for payments and payee changes (AF-05, Section 7.8.1); her token's authentication is two hours old, so the API returns an RFC 9470 step-up challenge naming the required `acr` and `max_age` (Chapter 7). Steps 4–7 repeat with a new challenge; the new token satisfies the API.

**Failure branch — the fallback is phished.** Another customer never enrolled a passkey and signs in with password plus OTP. She follows a link in a text message to `login.enterprise-one.example.evil.test`, a reverse-proxy phishing kit that relays everything to the genuine C-03 (Section 5.4.3). At step 2 the kit forwards her username; at step 4 it forwards her password and, a moment later, the OTP from her app — both valid, both accepted. At step 7 C-03 issues a session cookie *to the proxy*, which keeps it. Two factors were counted and neither resisted the relay. What limits the damage is downstream, and it is weaker than prevention: C-05 may score the proxy's network and device as anomalous at step 3; adding a payee forces the step-up of step 8, so the kit must keep her engaged and relay a second OTP within five minutes — a hurdle, not a barrier; and the payee change triggers a notification to her registered channels (Chapter 11). Each of these depends on detection or on the victim noticing in time. That is why Enterprise One records the `amr` of every sign-in, monitors the share of phishable sign-ins (Section 5.8.2), and keeps offering passkey enrolment to customers on the fallback (Section 5.8.1). Had the customer used her passkey at step 4, the authenticator would have signed for the attacker's origin and C-08 would have rejected the signature — the attack ends at the verifier rather than at the payment.

## 5.6 Failure modes

### 5.6.1 Errors and failure handling

- **Uniform responses.** The same message, status code and comparable timing for unknown account and wrong authenticator.
- **Throttling, not lockout alone.** NIST requires limits on failed attempts. Hard lockout lets an attacker lock users out at will; throttling, risk-based challenges and notification are better defaults.
- **Fail closed.** If a factor's verifier is unavailable, the step fails; it does not silently skip the factor (Chapter 2, Section 2.4.3).
- **Record every outcome**, with the reason kept server-side for detection (Chapter 53), not shown to the claimant.

### 5.6.2 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Lockout storms | Fixed lockout after N failures, attacked at scale | Legitimate users locked out (denial of service) | Throttling with backoff instead of hard lockout (Chapter 6) |
| Authenticator outage | SMS gateway, push service or IdP unavailable | Nobody can complete MFA | Second authenticator type; documented break-glass for staff |
| Clock skew | Devices or servers drift | OTP and assertion validation fails | NTP everywhere; small validation windows |
| Silent downgrade | Fallback offered whenever the strong method fails | Users routinely sign in at a lower AAL | Record the method used; alert on downgrade rates; step-up for sensitive actions |
| Inaccessible methods | Users without smartphones, with disabilities | Exclusion, help-desk load, unsafe workarounds | Offer at least two accessible methods per assurance level |

*Table 5.3 — Operational failure modes — Authentication Fundamentals.*

### 5.6.3 Common mistakes

- Treating any two factors as equivalent "MFA".
- Allowing a new authenticator to be added after authenticating with a weaker one.
- Distinct error messages for unknown users and wrong passwords.
- Hard lockout as the only defence against guessing.
- One phishing-resistant authenticator per user, so that losing it forces a weak recovery path.
- Ignoring the session: strong sign-in followed by a long-lived bearer cookie.

## 5.7 Trade-offs

### 5.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Primary method | Passkeys · password + MFA · federated sign-in | Passkeys for new deployments; federation when another IdP owns the user | Migration effort; dependency on the federating IdP |
| Target AAL per application | AAL1 · AAL2 · AAL3 | From the risk assessment (Chapter 2): AAL2 for most fintech user access, AAL3 for administration and high-value approval | Friction and hardware cost rise with level |
| Phishing resistance | Required · preferred | Required for staff and administrators now; for customers as passkey coverage allows | Users without capable devices need a path |
| Fallback methods | Few, strong · many, convenient | Few, and step-up-protected | Support load |
| Build vs buy the authentication service | IdP product · in-house | Product, with configuration as code (Chapter 4) | Vendor lock-in |

*Table 5.4 — Design decisions — Authentication Fundamentals.*

### 5.7.2 Usability, accessibility and inclusion

Inclusion is a security requirement because people who cannot use the strong method end up on the weak one. Design choices that keep the strong path open:

- support more than one phishing-resistant authenticator, so loss of one is not a downgrade;
- support platform authenticators with screen readers and do not rely on a single biometric modality (Chapter 9);
- avoid CAPTCHAs that block assistive technology; use rate limiting and risk signals instead;
- keep proofing and recovery alternatives — trusted referees, in-person options — for people without documents or smartphones (Chapter 11).

### 5.7.3 When not to use it

Strong authentication is necessary, but it is applied in the wrong places as often as it is missing:

- **High assurance on low-risk paths.** Demanding AAL2 or AAL3 to browse product pages or read public rates adds friction that pushes users to the convenient fallback, and the fallback becomes the real attack surface. Choose the AAL per path from the risk assessment (Chapter 2, Section 2.4.11.3) and raise it with step-up where the action needs it (Chapter 7), rather than at the front door for everything.
- **Each application authenticating users itself.** An application that verifies passwords holds a credential store it must protect, cannot offer passkeys without its own WebAuthn stack, and cannot be part of a single revocation. Use federated sign-in to the population's IdP (Section 5.4.4; Chapters 16, 17); the application then validates assertions, which is a smaller and better-understood problem.
- **Hard lockout as the defence against guessing.** It turns credential stuffing into a denial-of-service tool against your own users. Use throttling with backoff, breached-password screening and risk challenges (Section 5.6.1, Chapter 6).
- **Counting factors as the measure of strength.** Password plus SMS is two factors and is phishable in real time; a single passkey with user verification is one device and is not. Specify *phishing resistance* and *AAL*, not "MFA" (Section 5.4.3).
- **Human authentication models for machines.** AAL, factors and user verification describe people. Workloads and devices authenticate by attestation and keys under platform custody (Part V); forcing an "MFA" requirement on a service account produces a shared OTP seed in a configuration file.
- **Knowledge questions as an authenticator or recovery method.** "Mother's maiden name" is public knowledge for many people, and SP 800-63B-4 does not recognise knowledge-based questions as an authenticator. Use recovery codes, a second bound authenticator or re-proofing (Chapter 11).

## 5.8 Production reality

### 5.8.1 Architecture at Enterprise One

| Population | Default | Higher assurance | Fallback and recovery |
|---|---|---|---|
| Workforce (C-01, TB-2W) | Device-bound passkey on a managed laptop: AAL2 by policy, phishing-resistant | Hardware security key with PIN for privileged access (TB-8) and payment approvals (AZ-13): AAL3 | Second registered passkey; help-desk recovery with identity proofing (Chapter 11) |
| Customers (C-03, TB-2C) | Synced passkey (AAL2) offered at registration; password plus OTP accepted | Step-up to a passkey for payments (Chapter 7) | Recovery codes; re-proofing for high-risk changes |
| Partners (TB-7) | Partner's own MFA, asserted at a contractual AAL2 minimum | — | Partner's process |

*Table 5.5 — Architecture at Enterprise One.*

The design follows AP-03: phishing-resistant by default for the workforce and mandatory for privileged access, and offered to customers with risk-based step-up.

### 5.8.2 Operations and monitoring

Track the authentication mix (share of sign-ins by authenticator type), failures by reason, throttling events, new authenticator bindings, recovery volume and step-up rates. A falling share of phishing-resistant sign-ins, or a rise in recovery, often shows a usability problem before it shows an attack (Chapters 53 and 55).

## 5.9 Security

*Table 5.6 — Threats to authentication*

| Threat (STRIDE) | Example | Control | Chapter |
|---|---|---|---|
| Credential guessing and stuffing (Spoofing) | Password spraying across many accounts | Length and blocklists, throttling, breached-password screening, MFA | 6 |
| Real-time phishing relay (Spoofing) | Adversary-in-the-middle kit relays password and OTP | Phishing-resistant authenticators | 7, 8 |
| MFA fatigue (Spoofing) | Repeated push prompts until the user approves | Number matching, rate limits, phishing-resistant methods | 7 |
| SIM swap (Spoofing) | Attacker ports the victim's number and receives SMS codes | Avoid PSTN codes; carrier protections; phishing-resistant methods | 7 |
| Downgrade through enrolment or recovery (Elevation of privilege) | Weak recovery adds an attacker's authenticator | Bind new authenticators at the level they will be used | 11 |
| Session theft after authentication (Spoofing) | Stolen session cookie bypasses all factors | Device-bound sessions, short lifetimes, revocation | 10 |
| Account enumeration (Information disclosure) | Different error messages reveal valid usernames | Uniform responses | 5.6.1 |
| Lockout abuse (Denial of service) | Attacker triggers lockouts at scale | Throttling and risk challenges instead of hard lockout | 5.6.1 |

## 5.10 Practice

### 5.10.1 Exercises

1. **Classify.** For each sign-in method used at your organisation, record its NIST authenticator type, the factors involved, whether it is phishing-resistant, and the highest AAL it can reach (use Figure 5.1).
2. **Lab link.** In Lab 01's workforce realm, inspect what Keycloak puts in `acr` and `amr` (if anything) for a password sign-in, and decide what a relying party could infer from it.
3. **Recovery audit.** Write down every way a user at your organisation can regain access after losing all authenticators. Which is the weakest, and what AAL does it effectively grant?

### 5.10.2 Investigation

Pick one public account-takeover incident in which MFA was in place (for example the 2022 Uber breach after MFA push fatigue). Identify the authenticator types involved, which factor fell first, and the earliest point at which a phishing-resistant method or a different fallback policy would have stopped the attack.

### 5.10.3 Architecture challenge

Enterprise One must offer sign-in to three populations — retail customers (many on older Android phones), corporate treasury users approving payments, and contractors without company devices. Define for each the authenticator combinations offered, the AAL reached, the fallback and its protection, and the evidence you would show an auditor that the effective assurance matches the target.

### 5.10.4 Review questions

1. Why is a password plus an SMS code AAL2 yet not phishing-resistant?
2. Name the two mechanisms NIST recognises for phishing resistance and give one authenticator that uses each.
3. Why may syncable authenticators be used at AAL2 but not at AAL3?
4. What reauthentication limits does SP 800-63B-4 set at AAL2 and AAL3?
5. Why should binding a new authenticator require authentication at that authenticator's level?
6. What should a sign-in page return for an unknown username, and why?
7. Why is accessibility a security property?

## Key takeaways

- Strength is a property of the ceremony: count factors, and also ask whether the output can be relayed.
- SP 800-63B-4 requires a phishing-resistant option at AAL2 and a phishing-resistant, non-exportable key at AAL3; syncable authenticators stop at AAL2.
- Enrolment, recovery and sessions are where most takeovers happen; give each the assurance of the credential it protects.
- Uniform errors, throttling and fail-closed verification are part of authentication, not extras.
- Inclusive design keeps people on the strong path.

## Further reading

- NIST SP 800-63B-4, *Authentication and Authenticator Management* — the AAL requirements, reauthentication limits, phishing-resistance definitions and recovery methods summarized here; read the normative text before setting policy.
- Bonneau, Herley, van Oorschot and Stajano, *The Quest to Replace Passwords* (IEEE S&P 2012) — the benefit-by-benefit evaluation framework this part of the book uses.
- W3C, *Web Authentication Level 3* — the origin-binding mechanism behind verifier name binding (Chapter 8).

## Official references

Status checked on 2026-11-13. Full entries are in the bibliography.

| Key | Reference | Status |
|---|---|---|
| [NIST-SP-800-63-4] | NIST SP 800-63-4, *Digital Identity Guidelines* (with 63A-4, 63B-4, 63C-4), July 2025 | NIST Final |
| [RFC4226] / [RFC6238] | HOTP, December 2005; TOTP, May 2011 | Informational |
| [W3C-WEBAUTHN-3] | Web Authentication Level 3, W3C Recommendation, 25 August 2026 | W3C Recommendation |
| [RFC9470] | OAuth 2.0 Step Up Authentication Challenge Protocol, September 2023 | Proposed Standard |
| [Bonneau2012Quest] | Bonneau, J., Herley, C., van Oorschot, P. C., Stajano, F. "The Quest to Replace Passwords", IEEE S&P 2012 | Peer-reviewed paper |

*Table 5.7 — Official references — Authentication Fundamentals.*
