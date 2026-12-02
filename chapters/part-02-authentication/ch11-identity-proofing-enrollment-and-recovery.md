---
chapter: "11"
title: "Identity Proofing, Enrollment and Recovery"
part: "II"
status: COMPLETE
version: 0.3.2
standards_checked: 2026-11-14
depth: Focused
omitted_template_sections:
  - "Lab: none planned for this chapter (exercises only); mechanisms shown in two interactive figures and one Mermaid diagram"
  - "Verifiable credentials, wallets and presentation protocols in depth: Chapters 49-50"
  - "Biometric matching and PAD fundamentals: Chapter 9 (this chapter applies them to proofing)"
  - "AML transaction monitoring and sanctions screening: outside the book's scope"
enterprise_one_elements: [C-01, C-03, C-05, C-08, C-12, C-29, AF-05, TB-2W, TB-2C, TB-8, C-04, C-30, C-38, AZ-12, AF-04]
labs: []
code: []
independent_review: "passed 2026-11-21"
research: "Extended research report wf-da54c58a, 2026-11-14 (register C11-01..C11-12)"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.3.0 retrofits the editorial rules of 2026-11-23 (Section 11.2.1 Where this sits with Figure 11.0 (CD-3); new Section 11.5.4 walkthrough of a high-value customer recovery by repeated proofing with a help-desk social-engineering failure branch; Section 11.7.2 When not to use it, including the passkeys-are-not-magic recovery correction; Foundations subsections renumbered; 0.2.1 archived in archive/ch11-v0.2.1-rules/)"
---

# Chapter 11 — Identity Proofing, Enrollment and Recovery

## Chapter overview

Every authentication control in Part II answers one question: *is this the same person who enrolled?* None of them asks whether the person who enrolled was who they claimed to be, or what happens when they lose every authenticator. Those are the two ends of the identity lifecycle that attackers now prefer. **Identity proofing** establishes that a claimed identity is real and belongs to the applicant; **enrollment** binds authenticators to the proofed account; **recovery** rebinds them when they are lost.

Both ends are under pressure. Remote onboarding faces generative-AI deepfakes injected straight into the capture pipeline. Recovery faces help-desk social engineering: the July 2025 update of the CISA and FBI Scattered Spider advisory describes actors posing as employees to get help desks to reset passwords and move MFA to an attacker's device. A passkey account recovered with two phishable codes is only as strong as those codes. This chapter covers the NIST SP 800-63A-4 proofing model, the 2026 regulatory picture for fintech (EU, India, US), defences against injection and deepfakes, enrollment practice, and recovery that matches the assurance of sign-in.

## Learning objectives

After studying this chapter you will be able to:

1. Explain the three identity assurance levels (IALs), evidence strength and verification pathways in SP 800-63A-4.
2. Design remote proofing that resists presentation, injection and document attacks, and name the standards used to test it.
3. Map proofing to the regulatory regimes a fintech meets: EU AMLR and eIDAS 2.0, RBI V-CIP, US CIP.
4. Bind authenticators at enrollment so that a single loss is not a recovery event.
5. Choose recovery methods by what the user still holds, and harden the help desk.

## 11.1 Why

### 11.1.1 Historical background

Banks proofed customers in branches for centuries; "know your customer" rules turned it into regulation, in the US through the Customer Identification Program rule (31 CFR 1020.220) that followed the USA PATRIOT Act, requiring a bank to "form a reasonable belief that it knows the true identity of each customer". Online banking pushed proofing remote: knowledge-based verification from credit-bureau data, then document scans with selfie matching, then video calls. NIST's 2017 SP 800-63A introduced IALs; Revision 4, final in July 2025, rebuilt them around fraud management, digital evidence and injection attacks, and states that knowledge-based verification "SHALL NOT be used for identity verification". Recovery evolved from security questions — no longer recognised as an authenticator by SP 800-63 — to codes, recovery contacts and re-proofing.

### 11.1.2 Problems being solved

- **Real identities, not synthetic ones.** Fabricated identities built from real and invented data open accounts and borrow; TransUnion estimated US lenders' exposure to suspected synthetic identities at $2.4 billion as of 30 June 2026 (credit available, not realised loss).
- **The right person behind a real identity**, defeating stolen documents, impostors, deepfakes and injected video.
- **Regulatory due diligence** for opening financial accounts, increasingly through digital identity.
- **Recovery without a backdoor**, so the path for a user who lost everything is not the easiest path for an attacker.

## 11.2 Foundations

### 11.2.1 Where this sits

<!-- html-figure: ch11-where -->
<!-- static-only -->
![Figure 11.0 — Where identity proofing, enrollment and recovery sit in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Person; Authenticator; Browser or app; Proofing, recovery; Workforce IdP (C-01); Customer IdP (C-03); Credential store (C-04); MFA, passkeys (C-08); Risk engine (C-05); SIEM / ITDR (C-29).
<!-- /static-only -->

*Figure 11.0 — Where identity proofing, enrollment and recovery sit in the authentication architecture (CD-3).*

Figure 11.0 highlights the side door of the authentication architecture: the path by which a person first gets an authenticator, and gets a new one after losing it. **Proofing** establishes that the applicant is a real, specific person at an identity assurance level — for customers through the customer IdP C-03's onboarding with document, wallet or in-person evidence (Section 11.4), for employees through the hiring process recorded in the HR system C-12 (Chapters 19, 41). **Enrollment** binds the first authenticators — passkeys through MFA and passkey services C-08 (Chapter 8) — to the account in the customer identity store C-04 or the workforce IdP C-01. **Recovery** replaces lost authenticators, and is where the strength of every sign-in method of Chapters 5–9 is either preserved or quietly discarded. What crosses from here into the rest of Enterprise One is the account's assurance (IAL, recorded with the evidence used) and the set of bound authenticators; what returns is risk from the risk engine C-05, help-desk and recovery events for SIEM/ITDR C-29 (Chapter 53), and — after a recovery — CAEP events that end the old sessions (Chapter 10, Chapter 40A). Wallet-based evidence (OpenID4VP with PID or mDL) is Chapter 50's subject.

### 11.2.2 Before you read

- **Chapter 2** — identity assurance (IAL, AAL, FAL) and the identity lifecycle.
- **Chapter 8** — passkeys; recovery must not undo their phishing resistance.
- **Chapter 9** — biometric metrics (FMR, FNMR, PAD), applied here to face matching against document portraits.

### 11.2.3 Key terms

| Term | Meaning |
|---|---|
| Resolution, validation, verification | Unique identity found; evidence genuine; applicant is its owner |
| IAL | Identity assurance level (1–3) |
| Evidence strength | FAIR, STRONG, SUPERIOR under SP 800-63A-4 |
| Injection attack | Synthetic media fed into the capture pipeline, bypassing the camera |
| Trusted referee | Trained agent who handles applicants the standard process cannot |
| Recovery | Rebinding authenticators to an account after loss |

*Table 11.1 — Key terms — Identity Proofing, Enrollment and Recovery.*

## 11.3 Mental models

### 11.3.1 Proofing is the root of every later authentication

Every sign-in proves "same person as enrolled"; only proofing proves "the person they claimed to be".

**Rule:** record how each account was proofed (IAL, pathway, evidence) and let high-value actions depend on it.

### 11.3.2 Verify signatures, not pictures

Judging a photographed card and a selfie video is an arms race with generative AI; verifying an issuer's signature on wallet data is mathematics.

**Rule:** make signed digital evidence the first route and document flows the logged fallback.

### 11.3.3 Recovery is authentication by another name

Whatever lets a user regain an account lets an attacker take it. The strength of an account is the strength of its weakest recovery path.

**Rule:** for passkey accounts, recover high-value users by repeated proofing, never by knowledge or a single phishable code.

### 11.3.4 The help desk is a protocol with a human in it

A help-desk reset is a recovery method, and social engineering is its exploit.

**Rule:** no reset on caller knowledge alone — verified ID or call-back through a registered channel.

## 11.4 Mechanics

### 11.4.1 The SP 800-63A-4 model

Proofing has three steps: **resolution** (collect core attributes and resolve them to a unique identity), **validation** (check that evidence is genuine and attributes are accurate) and **verification** (confirm the applicant is the person the evidence belongs to). Three assurance levels:

| IAL | Purpose | Delivery |
|---|---|---|
| IAL1 | Supports the real-world existence of the identity and some association with the applicant; limits scaled and synthetic-identity attacks | Any proofing type |
| IAL2 | Adds evidence and rigour against scaled and targeted attacks, basic falsification, evidence theft and social engineering | Any type; verification by a non-biometric, digital-evidence or biometric pathway, recorded per subscriber |
| IAL3 | Adds a trained proofing agent in an on-site attended session and collection of at least one biometric | On-site attended only: co-located agent, or remote agent at a CSP-controlled kiosk |

*Table 11.2 — The SP 800-63A-4 model.*

Proofing types are remote unattended, remote attended (secure video session), on-site unattended (CSP-controlled kiosk) and on-site attended. Exception roles keep the process inclusive: **trusted referees** (trained, certified, reassessed annually, sessions recorded), **applicant references** (vouchers, proofed to the same or higher IAL), and process assistants.

**Evidence strength.** FAIR evidence comes from an issuer with formal procedures (a CIP-regulated bank, a mobile network operator). STRONG adds recurring regulatory oversight and a facial image or other biometric. SUPERIOR adds cryptographically signed attributes and attended enrolment by the issuer — which is what a well-issued mobile driving licence or EUDI Wallet PID provides. IAL2 and IAL3 need one FAIR plus one STRONG, two STRONG, or one SUPERIOR, and every IAL needs at least one government identifier among the core attributes. Figure 11.1 lets you try combinations.

<!-- html-figure: ch11-ial -->
<!-- static-only -->
*Figure 11.1 — Evidence combinations and the IAL they can reach (simplified from SP 800-63A-4). Interactive in the HTML edition.*

| Evidence | Session | Highest IAL |
|---|---|---|
| One FAIR (validatable or with portrait), or one STRONG | Any | IAL1 |
| One FAIR + one STRONG, or two STRONG, or one SUPERIOR | Remote or on-site | IAL2 |
| As for IAL2 | On-site attended, biometric collected and retained | IAL3 |
<!-- /static-only -->

**Fraud management is now mandatory** at every IAL: a documented fraud programme, a privacy risk assessment of each check before it is enabled, a death-records check, analysis of remote channels for risk indicators, error messages that do not let applicants learn which attribute was wrong ("data washing"), insider and collusion controls, and a way to tell relying parties about suspected fraud. SIM-swap and tenure signals, device fingerprinting, velocity checks and real-time shared signals are recommended. Knowledge-based questions may feed fraud scoring but never verify identity.

### 11.4.2 Biometrics and documents in proofing

Proofing compares a live face to the portrait on evidence: one-to-one, at a false match rate of 1 in 10,000 or better and a false non-match rate of 1 in 100 or better; one-to-many de-duplication at a false positive identification rate of 1 in 1,000 or better, with manual review before declining anyone. No demographic group may perform more than 25% worse than the population as a whole; testing follows ISO/IEC 19795-1:2021 and 19795-10:2024 by independent testers with public results, and remote presentation attack detection must reach IAPAR below 0.07 under ISO/IEC 30107-3:2023. Consent is explicit and recorded. Document authentication must hold false acceptance and false rejection at or below 0.1, cross-check machine-readable zone or barcode data against the printed data, and use live capture with document-presence checks. Chapter 9 explains the underlying metrics.

### 11.4.3 Injection attacks and deepfakes

Presentation attacks put an artefact in front of a real camera. **Injection attacks** bypass the camera: a virtual camera driver, an emulator, a hooked app or a man-in-the-middle on the upload feeds a deepfake video or a synthetic document image directly into the pipeline. Liveness detection that only analyses pixels cannot see the difference. Figure 11.2 marks the attack points in a remote unattended flow.

```mermaid
flowchart LR
    A[Applicant device] -->|capture: document + selfie video| B[SDK on device]
    B -->|signed, authenticated channel| C[Proofing service]
    C --> D[Document checks: MRZ vs print, security features, liveness of document]
    C --> E[Face: PAD + match to portrait]
    C --> F[Injection detection: virtual camera, emulator, root, media manipulation]
    C --> G[Fraud signals: death records, SIM swap, device, velocity]
    D --> H{Decision}
    E --> H
    F --> H
    G --> H
    H -->|pass| I[Account created at IAL2, pathway recorded]
    H -->|refer| J[Trusted referee or attended session]
    X1[/Presentation attack: mask, screen replay/] -.-> A
    X2[/Injection: virtual camera, deepfake stream/] -.-> B
    X3[/Tampered upload/] -.-> C
```
<!-- html-figure: ch11-mmd-1 -->

*Figure 11.2 — Remote unattended proofing with attack points (dashed). Each control box maps to an SP 800-63A-4 requirement.*

SP 800-63A-4 makes injection controls mandatory for all remote proofing: detect virtual cameras, emulators and jailbroken devices; analyse all submitted media for manipulation, test those detectors and document their false-negative rates for relying parties; use only authenticated protected channels; and, in remote attended video sessions, use random "human-in-the-loop" cues and train agents to spot manipulated media. Sensor authentication, device attestation and generative-AI signature detection are recommended.

Testing standards have caught up:

| Standard or programme | Covers | Status (Nov 2026) |
|---|---|---|
| ISO/IEC 30107-3:2023 | Presentation attack detection testing (APCER, BPCER, IAPAR) | Published |
| CEN/TS 18099:2024 | Biometric data injection attack detection: instruments, use cases, test method | Technical Specification, approved Oct 2024 for provisional application (via national adoptions) |
| ISO/IEC 25456 | Injection attack detection | Working draft only |
| ETSI TS 119 461 V2.1.1 (Feb 2025) | Identity proofing for trust services, Baseline and Extended levels, with injection-detection requirements | Published; lab-testing deadlines from secondary sources |
| FIDO Document Authenticity and Face Verification certification | Lab-tested document and face verification, including demographic performance and spoof/deepfake resistance | Programmes live since 2022 and 2024 |
| ENISA *Remote ID Proofing — Good Practices* (2024) | Presentation and injection attacks on faces and documents | Published |

*Table 11.3 — Injection attacks and deepfakes.*

For financial institutions in the US, FinCEN's November 2024 alert on deepfake media lists red flags such as third-party webcam plugins and "technological glitches" during live checks, and assigns a SAR key term.

### 11.4.4 Digital evidence: wallets and mobile driving licences

The strongest remote evidence is no longer a photographed card but a **signed credential presented from a wallet**: an ISO/IEC 18013-5 mobile driving licence (proximity), ISO/IEC TS 18013-7:2025 for presentation over the internet with OpenID4VP or the W3C Digital Credentials API (a Technical Specification, not yet an International Standard), or an EUDI Wallet PID. SP 800-63A-4 treats such signed attribute bundles, unlocked by a local activation factor, as SUPERIOR evidence. The applicant's device proves possession; the issuer's signature proves authenticity; no image has to be judged. Chapters 49–50 cover the protocols.

## 11.5 End-to-end flows

### 11.5.1 Enrollment: binding authenticators

The proofing session ends with the first authenticator bound to the account. If binding happens later, the subscriber must return a continuation code (at least 64 bits, hashed, throttled) or match the biometric captured during proofing; confirmation codes sent to addresses need at least six digits and expire within 10 minutes (SMS or voice), 24 hours (email) or 21 days (US postal mail; 30 days outside the contiguous US). The single most useful enrollment rule is that CSPs **should encourage at least two authenticators**: a user with two passkeys who loses a phone signs in with the other one, and no recovery happens at all.

### 11.5.2 Recovery

SP 800-63B-4 recognises four classes of recovery method and requires at least one:

- **Saved recovery codes**: at least 64 bits, stored hashed, throttled, replaced after use.
- **Issued recovery codes**: at least six digits, sent to registered addresses with the expiry limits above; at least two recovery addresses, each confirmed before use.
- **Recovery contacts**: trusted associates who receive codes on the user's behalf.
- **Repeated identity proofing**: for accounts that were proofed.

At AAL2, recovery needs two codes obtained by different methods, one code plus a still-bound single-factor authenticator, or repeated proofing. Every recovery triggers a notification to the subscriber's notification addresses (postal addresses only when no other address is stored, or for AAL3 recovery), with instructions and contact details for disputing it; binding a new authenticator triggers its own notification. At AAL3, an account proofed at IAL3 is recovered only after a successful comparison with the biometric collected during proofing; otherwise the AAL2 rules apply. Security questions are not recognised at all.

There is a gap architects must close themselves: SP 800-63B-4 does not require recovery to be as strong as the authenticator it replaces — its AAL2 options include one recovery code plus a single-factor authenticator. A passkey account recoverable with an emailed code and an SMS code has the phishing resistance of email and SMS. The FIDO Alliance describes recovery methods as "fundamentally forms of authentication" and recommends using a verifiable digital credential for passkey recovery. Figure 11.3 walks through four situations.

<!-- html-figure: ch11-recovery -->
<!-- static-only -->
*Figure 11.3 — Recovery by what the user still holds, with Enterprise One policy additions. Interactive in the HTML edition.*

| Situation | Path | Notification | Cooling-off (illustrative E1 policy) |
|---|---|---|---|
| Lost phone, has a second passkey | Sign in with the other passkey; remove the lost one | Authenticator removed and added | None |
| Has a saved recovery code | Code plus still-bound single-factor authenticator (AAL2) | All addresses | 24 h before payee or limit changes |
| Codes only (email and SMS) | Two issued codes by different channels (AAL2, conforming but phishable) | All addresses; post if needed | 72 h, outbound payments blocked |
| Lost everything, high-value account | Repeated proofing: wallet PID or mDL, or ID plus face match with PAD and injection detection | All addresses plus post | 72 h, payments blocked, call-back |
<!-- /static-only -->

### 11.5.3 The help desk

The help desk is a recovery channel with a human in it, and therefore the one most open to social engineering. The Scattered Spider pattern — call as an employee, ask for a password and MFA reset, enrol the attacker's device — succeeds wherever an agent can reset on what the caller knows. Controls: agents cannot reset MFA or change a phone number on knowledge alone; the caller must present a verified ID with a face check, or be called back through an already registered channel; privileged accounts need dual approval; reset rates are monitored and the desk is red-teamed. Products now support this: Microsoft Entra ID offers account recovery with government-ID verification and face matching through Verified ID, generally available, intended for recovery only.

### 11.5.4 Recovering a high-value account that lost everything: a complete walkthrough

A customer with a large savings balance loses her only phone — which held her single synced passkey's only device, and whose platform account she cannot recover — and has no saved recovery code. This is the last row of Figure 11.3. Each step names the component that acts and what is recorded (flows AF-04, AZ-12).

1. **Request.** On a new phone she opens the app and chooses *I cannot sign in*. The customer IdP C-03 starts its recovery flow and asks the risk engine C-05 to score the context: a device never seen for this account, but her usual country and network.
2. **Route.** C-03 looks up what the account still has: no bound authenticator she can use, no saved code, two registered recovery addresses. Because the account is high-value, Enterprise One policy routes it to repeated proofing rather than to issued codes (Figure 11.3, row 3 versus row 4).
3. **Repeated proofing.** The proofing service offers the strongest evidence first: a presentation of her national wallet's person identification data (OpenID4VP, Chapter 50). Her wallet is on the lost phone, so she uses the fallback: her identity document and a selfie video captured through the proofing SDK (Figure 11.2). The service runs the document checks, presentation-attack detection, injection detection and a one-to-one face match against the document portrait (Sections 11.4.2, 11.4.3), and compares the resulting identity attributes with those recorded in the customer identity store C-04 at her original IAL2 onboarding. Error messages do not reveal which comparison failed.
4. **Binding.** The match succeeds. C-03 revokes every authenticator still bound to the account — including the passkey on the lost phone — and, through MFA and passkey services C-08, runs a registration ceremony that binds a new passkey on the new phone (Chapter 8, Section 8.5). It offers a set of saved recovery codes, stored hashed, so that the next loss is not a proofing event.
5. **Old state ends.** C-03 revokes the account's refresh-token families and sends a CAEP `credential-change` and `session-revoked` event through the Shared Signals hub C-30, so any session an attacker might hold with the lost phone ends at the BFFs and the API gateway (Chapter 40A).
6. **Notification and cooling-off.** C-03 notifies both recovery addresses, and by post because this is a high-value recovery, with a "this was not me" route. Outbound payments are blocked for 72 hours and a call-back to her registered number is scheduled (illustrative Enterprise One policy, Figure 11.3).
7. **Records.** The recovery — route, evidence types, verification outcomes without raw images, new authenticator identifiers — goes through the logging pipeline C-38 to SIEM/ITDR C-29. A new passkey registered immediately after a recovery is a standing detection rule (Chapter 8, Section 8.8.1); here it is expected, and the cooling-off covers the residual risk.
8. **Final state.** One new passkey, fresh recovery codes, old authenticators and sessions revoked, payments re-enabled after the cooling-off and the call-back.

**Failure branch — the help desk.** An attacker who has bought an employee's personal details calls the IT help desk, claims a lost phone, and asks for an MFA reset so he can "enrol the new one" — the Scattered Spider pattern. At step 3's equivalent, the agent's script offers no knowledge-based route: the caller must either complete government-ID verification with a face match (Entra ID's Verified ID recovery) or accept a call-back to the number already registered (Section 11.5.3). He can do neither. Had the account been privileged, a second approver would also be required. The refused attempt is logged; a cluster of such calls for one team is a C-29 detection. If an agent bypasses the script, the attacker binds his own passkey — and the binding notification to the real employee, the registration-after-reset alert and the workforce IdP's session revocation are what remain. The control that fails first in practice is the human one, which is why Enterprise One red-teams the desk and monitors its reset rates.

## 11.6 Failure modes

### 11.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Vendor detector ageing | New deepfake and injection tools outpace a vendor's models | Fraud passes undetected | Contract for continuous testing (CEN/TS 18099, FIDO); multi-vendor option; monitor fraud outcomes |
| High false rejection | Poor lighting, worn documents, demographic gaps | Applicants abandon or flood referees | Retry guidance; trusted-referee capacity; demographic monitoring |
| Proofing-service outage | Vendor or wallet ecosystem unavailable | No onboarding | Fallback provider or deferred onboarding with limits |
| Recovery-channel failure | Old phone number, closed email account | Users cannot recover | Two recovery addresses, saved codes, re-proofing route |
| Notification fatigue | Many security notices | Users ignore the one that matters | Few, specific notifications with clear "not me" action |
| Retention breaches | Raw images kept longer than needed | Large privacy liability | Keep evidence references and outcomes; delete media per policy |

*Table 11.4 — Operational failure modes — Identity Proofing, Enrollment and Recovery.*

### 11.6.2 Common mistakes

- Using knowledge-based questions to verify identity or recover accounts.
- Liveness without injection detection.
- Accepting a selfie flow when a signed wallet credential was available, and not recording why.
- Error messages that reveal which attribute failed.
- Binding a single authenticator and making every lost phone a recovery event.
- Recovering passkey accounts by email link alone.
- Help-desk scripts that reset MFA after a few personal questions.
- No notification or cooling-off after recovery.

## 11.7 Trade-offs

### 11.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Evidence route | Wallet/mDL · document + selfie · in person | Wallet first (AMLR Art. 22(6)(b) recognises eID; AMLA's draft RTS harmonises remote verification); documents as a justified fallback | Wallet availability varies by country |
| Remote unattended vs attended | Automated · video agent | Automated with injection detection; attended for referrals and regulated V-CIP | Agent cost; scheduling |
| Vendor strategy | Single vendor · orchestration of several | Orchestration for large or multi-country onboarding | Integration and contract complexity |
| Recovery for high-value accounts | Codes · repeated proofing | Repeated proofing | Friction for genuine users |
| Cooling-off after recovery | None · hours · days | Days before payee changes and limit increases for high-value accounts | Customer complaints |
| Help-desk reset authority | Agent discretion · verified ID only | Verified ID or call-back only | Support time |

*Table 11.5 — Design decisions — Identity Proofing, Enrollment and Recovery.*

### 11.7.2 When not to use it

Proofing and recovery are where identity programmes overspend on some accounts and underspend on others:

- **Remote document-and-selfie proofing when a signed digital credential is available.** A wallet PID or mDL carries issuer-signed attributes that do not need presentation-attack or injection detection. Use the wallet first, and record why when falling back to documents (Section 11.7.1).
- **Proofing at all for low-risk products.** Rate alerts or a newsletter do not need IAL2; collecting identity evidence for them creates a privacy liability and retention duty for nothing. Proof when a regulated product or a risk decision requires it (Chapter 2, DIRM).
- **Repeated proofing for every lost phone.** It is slow, costly and excludes people; most losses are solved by a second bound passkey or a saved recovery code (Figure 11.3, rows 1–2). Reserve repeated proofing for high-value accounts that have lost everything.
- **Email-link or SMS-only recovery for passkey accounts — passkeys are not magic.** A passkey account whose recovery is an emailed link has the phishing resistance of email. The recovery path, not the sign-in, becomes the takeover route; Chapter 8 makes the full correction. Require two independent methods, notification and cooling-off, or repeated proofing.
- **Knowledge-based verification at any step.** Answers are discoverable, purchasable or guessable, and SP 800-63-4 recognises them neither for proofing nor for recovery.
- **Face matching without presentation-attack and injection detection.** A liveness check that a virtual camera can feed is worse than none, because it is trusted. Where the vendor cannot evidence injection detection and continuous testing (Section 11.6.1), use attended verification or a wallet credential instead.
- **Help-desk resets on what the caller knows.** Knowledge of an employee's details is exactly what a social engineer has. Verified ID with a face check, or call-back to a registered channel, or no reset (Section 11.5.3).

## 11.8 Production reality

### 11.8.1 Regulation for fintech onboarding

| Jurisdiction | Instrument | What it requires or allows (status Nov 2026) |
|---|---|---|
| EU | eIDAS 2.0, Regulation (EU) 2024/1183 | Each Member State provides an EUDI Wallet by the end of 2026 (24 December 2026 computed from Article 5a; several states late); private relying parties required to use strong user authentication, including banks, must accept wallets on request by December 2027 |
| EU | AMLR, Regulation (EU) 2024/1624, applies from 10 July 2027 | Article 22(6)(b): eID at assurance level substantial or high and relevant qualified trust services are valid identity verification. AMLA's final draft CDD RTS (finalised and submitted to the Commission on 1 October 2026; not yet adopted) sets harmonised requirements for non-face-to-face verification and electronic identification; firms should expect to justify remote document checks where eID was available |
| EU | EBA/GL/2022/15, applies from 2 October 2023 | Remote onboarding guidelines: pre-implementation assessment, document authenticity, liveness and matching, outsourcing; operative until AMLA replaces them |
| India | RBI (Commercial Banks – KYC) Directions, 2025 (28 Nov 2025, consolidated Oct 2026) | V-CIP "on par with face-to-face CIP": bank-premises infrastructure, end-to-end encryption, IPs outside India blocked, geo-tagged recordings, liveness/spoof detection and face matching, trained officials, randomised questions, concurrent audit before activation; Aadhaar OTP e-KYC accounts limited until full CDD within one year. The directions contain no deepfake-specific V-CIP provision (checked November 2026) |
| US | 31 CFR 1020.220 (CIP) | Name, date of birth, address and identification number before account opening; documentary and/or non-documentary verification; no technology prescribed |

*Table 11.6 — Regulation for fintech onboarding.*

The direction is the same everywhere: from judging images to verifying signed digital identity, with document-and-selfie flows kept as a monitored fallback.

### 11.8.2 Architecture at Enterprise One

- **Customer onboarding (C-03, TB-2C).** EU customers: EUDI Wallet PID through OpenID4VP as the first route from the end of 2026, recorded as SUPERIOR evidence and the digital-evidence pathway; document-plus-selfie as a justified fallback with CEN/TS 18099-tested injection detection, ISO/IEC 30107-3 PAD and FIDO-certified document and face components; every fallback logged with its reason so that the choice can be justified under the AMLR and AMLA's RTS. India: V-CIP under the RBI Directions with in-premises infrastructure and data in India. US: CIP data plus document or mDL verification.
- **Fraud programme (risk engine C-05).** Death-records, SIM-swap, device and velocity checks; synthetic-identity scoring at application; fraud findings shared with relying parties over Shared Signals (Chapter 40A).
- **Enrollment.** Two passkeys encouraged at onboarding (platform plus a second device or security key); saved recovery codes issued; the proofing pathway and evidence references stored with the account.
- **Customer recovery.** As Figure 11.3. High-value and business accounts recover only by repeated proofing; every recovery triggers notifications, a cooling-off period, and a step-up (AF-05) for the first payment.
- **Workforce (C-01, HR C-12).** HR-driven joiner proofing on site at IAL2; recovery by Entra Verified ID face check or attended re-proofing; administrators (TB-8) hold two security keys and recover only in person with dual approval.
- **Help desk.** Verified-ID or call-back only; no knowledge-based resets; reset events streamed to detection (SIEM/ITDR C-29).

### 11.8.3 Operations and monitoring

Track fallback rate from digital evidence to document flows, referral rate to trusted referees, injection and PAD detections by attack type, demographic performance of matching (the 25% rule), recovery volume by method, recoveries followed within days by payee changes or large transfers, and help-desk reset counts per agent.

## 11.9 Security

| Threat | Control | Residual risk |
|---|---|---|
| Synthetic identity | Fraud programme; bureau and synthetic scores; one government identifier; de-duplication | Thin-file identities that age slowly |
| Stolen genuine documents | Face match to portrait with PAD; signed digital evidence | Look-alike impostors near the FMR |
| Deepfake injection | Injection detection (virtual camera, emulator, root), media manipulation analysis, signed capture, random cues in video | New attack tools before detectors adapt |
| Forged documents | Document authentication, MRZ/print cross-check, document liveness; prefer signed credentials | High-quality forgeries of weak documents |
| Data washing (probing which attribute failed) | Uninformative errors; velocity limits | — |
| Help-desk social engineering | No knowledge-based resets; verified ID or call-back; dual approval | Insider collusion |
| SIM swap against SMS recovery | SIM-swap signal; two channels; cooling-off; prefer saved codes and passkeys | Users with phone-only recovery |
| Weak recovery undermining passkeys | Recovery by repeated proofing for high-value accounts; two passkeys at enrollment | Low-value accounts recover with codes |
| Insider proofing fraud | Collusion controls, recorded referee sessions, dual control | — |

*Table 11.7 — Threats and controls — Identity Proofing, Enrollment and Recovery.*

## 11.10 Practice

### 11.10.1 Practical implementation

There is no lab for this chapter. Points for implementers: keep proofing results as evidence references and outcomes, not raw images, unless retention is legally required; record the IAL, pathway, evidence types and vendor versions with the account; integrate proofing vendors through an internal API so that vendors can be replaced when detectors age; treat the proofing service's decisions as security events (Chapter 53); and test the recovery flows with the same rigour as sign-in, including red-team calls to the help desk.

### 11.10.2 Exercises

1. Use Figure 11.1 to find every evidence combination that reaches IAL2 without a biometric pathway. Which would Enterprise One accept for EU customers after December 2027, and why?
2. Draft the decision table for the Enterprise One onboarding service: inputs (evidence type, injection signals, fraud score), outputs (accept, refer, reject) and the reason codes logged to justify each route under the AMLR.
3. Write the help-desk script for a workforce caller who has lost both security keys. Map each step to the Scattered Spider techniques it defeats.
4. A customer recovers with two codes (email and SMS) and requests a new payee an hour later. Design the controls and the customer messages.
5. Compare RBI V-CIP requirements with SP 800-63A-4 remote attended proofing. Which requirements does each have that the other lacks?

### 11.10.3 Investigation

Read the CISA/FBI Scattered Spider advisory (AA23-320A, updated July 2025). For each initial-access technique involving the help desk or MFA enrolment, identify the recovery or enrolment control from this chapter that would have stopped it, and the evidence an auditor would need to see that the control works.

### 11.10.4 Architecture challenge

Enterprise One will accept EUDI Wallet PID for EU onboarding from 2027 while keeping document-and-selfie onboarding for customers without wallets. Design the onboarding service: evidence routing, vendor and wallet integrations, how the IAL, pathway and fallback reason are recorded for AMLA, how injection-attack signals feed fraud decisions, and how the same evidence supports later recovery by repeated proofing.

### 11.10.5 Review questions

1. What do resolution, validation and verification each establish?
2. What distinguishes FAIR, STRONG and SUPERIOR evidence, and why does a wallet PID qualify as SUPERIOR?
3. Why is liveness detection alone insufficient against deepfakes, and what does injection detection add?
4. What are the four SP 800-63B-4 recovery classes, and what must happen after every recovery?
5. What gap remains between SP 800-63B-4 recovery rules and passkey phishing resistance, and how do you close it?
6. Which help-desk practice did the Scattered Spider actors exploit?

## Key takeaways

- Authentication is only as good as the proofing behind the account and the recovery that can replace it.
- Prefer signed digital evidence (wallets, mDLs) over judging images; keep document flows as a logged fallback.
- Remote proofing needs injection detection and a fraud programme, not just liveness.
- Bind two authenticators at enrollment; most "recoveries" then disappear.
- Recover high-value accounts by repeated proofing, notify every time, add cooling-off, and never reset on knowledge.

## Further reading

- NIST SP 800-63A-4 — the proofing model, evidence strengths, fraud and injection-attack requirements; and SP 800-63B-4's account-recovery requirements (authenticator event management).
- ENISA, *Remote ID Proofing — Good Practices* (2024) — attack-by-attack guidance for remote document and face flows.
- FIDO Alliance, *Passkeys and Verifiable Digital Credentials* (September 2025) — why recovery is a form of authentication.
- CISA and partners, AA23-320A (*Scattered Spider*) — the help-desk techniques Section 11.5.3 defends against.

## Official references

- NIST SP 800-63A-4, *Digital Identity Guidelines: Identity Proofing and Enrollment*, July 2025 [NIST-SP-800-63A-4]; SP 800-63B-4 (recovery) [NIST-SP-800-63B-4].
- CEN/TS 18099:2024, *Biometric data injection attack detection* [CEN-TS-18099]; ISO/IEC 30107-3:2023 [ISO-30107-3]; ISO/IEC 19795-10:2024 [ISO-19795-10].
- ETSI TS 119 461 V2.1.1 (2025-02), *Policy and security requirements for trust service components providing identity proofing* [ETSI-TS-119461].
- ENISA, *Remote ID Proofing — Good Practices*, March 2024 [ENISA-RIDP-2024].
- FIDO Alliance, Document Authenticity and Face Verification certification programmes [FIDO-IDV]; *Passkeys and Verifiable Digital Credentials*, September 2025 [FIDO-VDC-2025].
- Regulation (EU) 2024/1183 (eIDAS 2.0) [EU-2024-1183]; Regulation (EU) 2024/1624 (AMLR) [EU-2024-1624]; EBA/GL/2022/15 [EBA-GL-2022-15].
- Reserve Bank of India, *(Commercial Banks – Know Your Customer) Directions, 2025* [RBI-KYC-2025].
- 31 CFR 1020.220 [US-CIP]; FinCEN Alert FIN-2024-Alert004 [FINCEN-DEEPFAKE-2024].
- ISO/IEC 18013-5:2021 and ISO/IEC TS 18013-7:2025 [ISO-18013-5] [ISO-18013-7].
- CISA and partners, Advisory AA23-320A, *Scattered Spider*, updated 29 July 2025 [CISA-AA23-320A].
