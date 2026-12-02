---
chapter: "63"
title: "Future of Authentication and Authorization"
part: "XII"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "Hands-on laboratory: exercises (the emerging mechanisms are exercised in Labs 04, 32, 39, 40, 41; this chapter evaluates them)"
  - "Protocol operation and message formats of each emerging specification: owning chapters (8, 15, 29, 40A, 50, 52A, 60A)"
enterprise_one_elements: [C-03, C-05, C-08, C-15, C-17, C-22, C-25, C-26, C-29, C-30, C-34, C-35, C-36, TB-2C, TB-10, AF-04, AF-05, AF-15, AF-17, AF-18, AZ-09, AZ-12, LF-05, AP-03, AP-10, AP-11, R-02, R-10]
labs: []
code: []
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 63 — Future of Authentication and Authorization

## Chapter overview

Predictions about identity have a poor record. The password has been declared dead many times; federated identity for consumers was expected to sweep the web a decade before it did; decentralized identity has been "two years away" for longer than that. This chapter does not add to that record. It looks at the next five years of authentication and authorization with three disciplines: separate what is **standardised** from what is **drafted** from what is **speculative**; base every statement of fact on a dated source; and, for every forecast, say what evidence would change the author's mind.

The topics are the ones that will change Enterprise One's architecture: passkeys and the trade-offs of synced credentials, account recovery, identity proofing under deepfake and injection attacks, verifiable credentials and wallets, agentic authorization, workload identity standardisation, continuous authorization, externalised authorization and policy as code, post-quantum cryptography, and the next steps of federation.

## Learning objectives

After studying this chapter you will be able to:

1. Classify an emerging identity technology as standardised, drafted or speculative, with a dated source.
2. Explain the trade-offs of synced passkeys and why recovery becomes the primary attack path.
3. Describe how deepfake and injection attacks change identity proofing and what controls exist today.
4. Summarise the state of verifiable credentials, agentic authorization, workload identity, continuous authorization and externalised authorization as of November 2026.
5. Define leading indicators that would justify adopting, piloting or waiting on an emerging technology.
6. Plan the adoption of a draft specification without betting the architecture on it.

## 63.1 Why

### 63.1.1 The problem: architecture lasts longer than predictions

Enterprise One's identity platform will outlive most of the specifications it uses today in their current revisions. Its signing keys, trust anchors and credential choices made in 2026 constrain it in 2031. An architect therefore has to make decisions about technologies whose futures are uncertain: commit too early and the architecture carries a dead draft; commit too late and it carries the risk the new technology would have removed (harvested ciphertext does not wait for a cautious migration plan, Chapter 60A).

### 63.1.2 What came before, and its limits

Two habits have served the industry badly. **Hype-driven adoption** treated each new idea — consumer federation, blockchain identity, behavioural biometrics as a replacement for authentication — as inevitable, and built on it before its standards, its threat model or its users were ready. **Status-quo defence** treated established mechanisms as permanent: SMS one-time passwords stayed long after SIM-swap fraud was routine, and shared secrets between services survived because they worked on the day they were configured.

What replaced both, in the better-run organisations, was evidence-based horizon scanning: a list of technologies with their status, the conditions under which each would be adopted, and the indicators that show whether those conditions are being met. This chapter is that list for Enterprise One, written in November 2026.

### 63.1.3 Problems being solved

- Separating standardised facts from drafts and from forecasts, so that design decisions rest on the right kind of evidence.
- Naming the indicators that would justify a change of plan before the change is needed.
- Identifying where new technology moves risk rather than removing it (recovery, proofing, delegation).

## 63.2 Foundations

### 63.2.1 Where this sits

<!-- html-figure: ch63-where -->
<!-- static-only -->
![Figure 63.0 — Where the emerging standards and threats of the next five years touch the enterprise identity ecosystem (CD-1)](../../diagrams/canonical/CD-1.svg)

Highlighted in the interactive edition: Customers; AI agents; Workloads; MFA and passkeys (C-08); Customer IdP / AS (C-03); Risk engine (C-05); Policy decision (C-15); Token exchange (C-17); SPIRE (C-22); MCP gateway (C-34); Agent runtime (C-35); Private PKI (C-25); HSM / KMS (C-26); Shared Signals (C-30).
<!-- /static-only -->

*Figure 63.0 — Where the emerging standards and threats of the next five years touch the enterprise identity ecosystem (CD-1).*

The future arrives at specific components of CD-1. **Passkeys and recovery** change C-08 and the customer IdP C-03 (AF-04, LF-05; Chapters 8 and 11), with the risk engine C-05 carrying more of the recovery decision as deepfakes degrade remote proofing. **Wallets** add a verifier, C-36 on CD-4, that presents verified claims to C-03 (AF-18; Chapter 50). **Agents** — the population "AI agents" with their runtime C-35 — obtain delegated tokens from token exchange C-17 and call tools through the Model Context Protocol (MCP) gateway C-34 (AF-15, AF-17, AZ-09, TB-10; Chapters 52 and 52A); what crosses is an audience-bound access token carrying the delegating human and the acting agent. **Workloads** receive SVIDs from SPIRE C-22 (Chapter 32), and the Workload Identity in Multi System Environments (WIMSE) drafts may change what those credentials look like on the wire. **Continuous authorization** runs through Security Event Tokens on the Shared Signals hub C-30 (AZ-12; Chapter 40A) and decisions from C-15 through the AuthZEN API (Chapter 27). **Post-quantum migration** starts at custody: the PKI C-25 and HSM/KMS C-26 (TB-9; Chapter 60A).

### 63.2.2 Before you read

This chapter applies Chapters 8, 11, 40A, 50, 52, 52A and 60A, and the standards map of Chapter 61. It does not re-explain mechanisms; each topic links to its owner.

### 63.2.3 Key terms and evidence classes

| Term | Meaning |
|---|---|
| **Standardised** | A final standard (RFC, OpenID Final, W3C Recommendation, FIDO Proposed Standard, NIST Final) or a law in force, with a dated source. |
| **Drafted** | A draft specification, a pending law, chartered work without a draft, or products shipping a pre-standard version. |
| **Speculative** | A forecast. In this chapter every forecast is labelled *Forecast (author's opinion)* and is not a statement of fact. |
| Leading indicator | Observable evidence that precedes a change (a working-group last call, a platform shipping a feature by default, a supervisor's guideline). |
| Synced passkey | A passkey whose private key is copied between a user's devices by a credential provider (Chapter 8). |
| Injection attack | Feeding synthetic or replayed media into a capture pipeline so that it bypasses the camera (Chapter 11). |

*Table 63.1 — Evidence classes and terms used in this chapter.*

## 63.3 Mental models

### 63.3.1 Deployment and standards overtake each other

Some technologies are deployed before their standards settle (agent authorization in 2025–2026), others are standardised long before deployment follows (OpenID Connect for consumers took years). Neither order predicts success. What predicts it is whether the parties who must change — platforms, relying parties, users — gain more than it costs them.

**Rule:** judge adoption by who must change and what they gain, not by the existence of a standard.
### 63.3.2 Every stronger credential moves the attack to recovery

Phishing-resistant authentication removes the cheapest attack; attackers move to the path that issues new credentials. The future of authentication is mostly the future of recovery and proofing.

**Rule:** design recovery to the assurance of sign-in, or the sign-in's assurance is fiction.
### 63.3.3 Authorization is becoming continuous and external

Authorization decisions are moving out of application code into decision services (AuthZEN) and out of the moment of sign-in into the whole session (Continuous Access Evaluation Profile (CAEP)). The direction is clear; the pace is set by how many enforcement points can consume external decisions and events.

**Rule:** make every new enforcement point able to ask for a decision and to receive a revocation.
### 63.3.4 Agents are delegation at machine speed

An agent is a principal acting for someone else (Chapter 52). Every delegation problem the book has discussed — scope, expiry, consent, accountability, revocation — becomes harder when the delegate acts thousands of times a day and can be instructed by the content it reads.

**Rule:** treat agent authorization as delegation with tighter bounds, never as a service account with a model attached.
### 63.3.5 Cryptographic change takes a decade

Algorithms are standardised in years and replaced across an enterprise in a decade, because trust anchors, hardware and relying parties move slowly (Chapter 60A).

**Rule:** start cryptographic migrations when the standard is final, not when the threat is imminent.
## 63.4 Mechanics: the outlook by topic

Each topic gives what is standardised, what is drafted, the author's forecast and the indicators that would change it. Figure 63.1 summarises all of them.

### 63.4.1 Passkeys: ubiquity and the synced-credential trade-off

**Standardised.** WebAuthn Level 3 became a W3C Recommendation on 25 August 2026; CTAP 2.2 (July 2025) and CTAP 2.3 (February 2026) are FIDO Proposed Standards; the FIDO Credential Exchange Format 1.0 is a Proposed Standard (document dated 9 March 2026). NIST SP 800-63B-4 permits syncable authenticators at AAL2 but not at AAL3 (Chapter 8).

**Drafted.** The Credential Exchange Protocol, which would let users move passkeys between providers over a defined protocol, is a FIDO working draft (October 2024). WebAuthn Level 4 is chartered work with no First Public Working Draft. Post-quantum passkeys exist only as an individual IETF draft for ML-DSA in WebAuthn and a vendor public beta not intended for production (Chapter 60A, Section 60A.4.7).

**Evidence of adoption.** The FIDO Alliance's Passkey Index (15 October 2026), drawn from fifteen consumer services, reports that 36% of successful sign-ins at those services used a passkey, up from about 26% in 2025; that passkey sign-ins succeeded 93% of the time against 78% for traditional MFA; and that they were nearly three times faster. The FIDO Alliance separately estimates that about 7 billion passkeys are in use worldwide; the post that announces the estimate does not describe its method. Both are industry-association figures from self-selected participants, useful as direction and not as a population statistic.

**Trade-off.** Synced passkeys solve the device-loss problem by moving the private key into a credential provider's account. That makes the provider account the recovery path: whoever can take over the provider account can use every passkey in it. For Enterprise One's customers that is acceptable at AAL2 with risk-based step-up for payments (AF-05); for its administrators it is not, which is why they hold device-bound keys at AAL3 (AP-03, Chapter 43).

**Forecast (author's opinion).** By 2030, passkeys will be the default first sign-in method at most large consumer services, and passwords will persist as a fallback for a long tail of users and relying parties; the share of *accounts without any password* will grow much more slowly than the share of *sign-ins with a passkey*. Credential exchange between providers will become routine for consumers only after the protocol, not just the format, is final and shipped by the major platforms.

**What would change my mind.** Major platforms removing password fallback by default for new accounts; relying parties publishing account-takeover rates that show recovery fraud *falling* after passkey rollout rather than shifting; the Credential Exchange Protocol reaching Proposed Standard with platform implementations.

### 63.4.2 Account recovery: the new weakest link

**Standardised.** SP 800-63B-4's recovery rules and the FIDO Alliance's recovery guidance (September 2025) describe recovery methods and their assurance (Chapter 11). There is no protocol standard for recovery; it is product design.

**Evidence.** CISA's advisory on Scattered Spider (AA23-320A, updated 29 July 2025) documents social engineering of IT help desks to obtain password and MFA resets (Chapters 1 and 11); the technique targets recovery, not authentication.

**Forecast (author's opinion).** Over the next five years, the majority of successful account takeovers against organisations with phishing-resistant authentication will go through recovery and help-desk paths rather than through sign-in. Recovery will increasingly use re-proofing with high-assurance digital evidence (wallet credentials, Section 63.4.4) where it is available.

**What would change my mind.** Incident data from organisations with mature passkey deployments showing session theft after sign-in (Chapter 10) overtaking recovery abuse as the leading takeover path — which is plausible, because infostealers target sessions regardless of authenticator.

### 63.4.3 Identity proofing under deepfakes and injection

**Standardised.** CEN/TS 18099:2024, a technical specification of the European Committee for Standardization (CEN), specifies biometric data injection attack detection and test methods; European Telecommunications Standards Institute (ETSI) TS 119 461 V2.1.1 sets identity-proofing requirements for trust service components; NIST SP 800-63A-4 sets proofing assurance (Chapter 11). The FIDO Alliance's biometric requirements (review draft of version 5.0, September 2026) extend certification to injection attacks for face verification (Chapter 9).

**Evidence.** FinCEN's alert FIN-2024-Alert004 (13 November 2024) reported an increase in suspicious-activity reports describing suspected deepfake media, particularly fraudulent identity documents used to circumvent identity verification and authentication, and gave red-flag indicators for financial institutions.

**Forecast (author's opinion).** Remote proofing that relies only on a document image and a selfie will become insufficient for high-value accounts within this period, not because detection fails everywhere but because the cost of a convincing synthetic attempt keeps falling while detectors must be retested continuously. Proofing will shift toward cryptographically verifiable evidence — chip reads of identity documents, wallet credentials — with image-based flows as a monitored fallback, which is already Enterprise One's design in Chapter 11.

**What would change my mind.** Independent test results (not vendor claims) showing injection-attack detection keeping pace across successive generations of synthetic-media tools; or wallet adoption stalling so that verifiable evidence is unavailable for most customers.

### 63.4.4 Verifiable credentials and wallets

**Standardised.** The W3C Verifiable Credentials Data Model 2.0 and Bitstring Status List (May 2025) are Recommendations; SD-JWT is RFC 9901 (November 2025); OpenID4VCI 1.0, OpenID4VP 1.0 and the OpenID4VC High Assurance Interoperability Profile (HAIP) 1.0 are OpenID Finals (2025); ISO/IEC 18013-5 defines the mobile driving licence. eIDAS 2.0 requires each EU Member State to provide a wallet by the end of 2026 and requires private relying parties that must use strong user authentication — banks among them — to accept wallets at the user's request by December 2027 (Chapter 11).

**Drafted.** SD-JWT VC is in Internet Engineering Steering Group (IESG) evaluation (revision -27, 16 November 2026); the Token Status List is in the RFC Editor queue; the W3C Digital Credentials API is a Working Draft; DID 1.1 is a Candidate Recommendation; the IETF Secure Patterns for Internet CrEdentials (SPICE) working group's CBOR-based selective-disclosure and identity drafts are approaching the IESG (Chapter 61).

**Forecast (author's opinion).** In the EU, wallet *acceptance* by regulated relying parties will be near-universal by 2028 because it is mandated; wallet *use* by customers will lag acceptance and vary widely by Member State. Outside regulated identification, verifiable credentials will grow in narrow, high-value uses (age, professional qualifications, onboarding) before general sign-in. Workforce single sign-on will not move to wallets in this period.

**What would change my mind.** Member-State wallet usage figures showing majority adoption in the first year; or major platforms shipping the Digital Credentials API by default with relying parties using it beyond the EU's mandated cases.

### 63.4.5 Agentic authorization

**Standardised.** OAuth 2.0 token exchange (RFC 8693) and protected resource metadata (RFC 9728), on which agent delegation and the MCP authorization model rest, are Proposed Standards. Two stable project releases sit beside them, neither a standards-body specification: the Model Context Protocol's current revision is 2026-07-28, governed under the Linux Foundation, and the Agent2Agent protocol reached its first stable version, 1.0, in 2026 under the Linux Foundation (Chapter 52A).

**Drafted.** The Identity Assertion JWT Authorization Grant (ID-JAG), behind MCP's enterprise-managed authorization extension, is a working-group draft at revision -06 (31 October 2026). Transaction Tokens are at revision -11. NIST's National Cybersecurity Center of Excellence (NCCoE) published a concept paper on software and AI agent identity and authorization in February 2026 — a concept paper, not guidance. Individual SCIM drafts propose agent resource types and governance extensions (June–November 2026), none adopted by the working group.

**Forecast (author's opinion).** Enterprise agent authorization will converge on the pattern this book uses: agents as workload principals, delegated user authority through token exchange or an ID-JAG-like grant issued under the organisation's control, and a gateway that enforces per-tool policy. The weak point for the next five years is not token formats but *intent*: binding what a human approved to what an agent does, especially for high-risk actions. Human approval for high-risk actions (AZ-09) will remain necessary longer than vendors suggest.

**What would change my mind.** ID-JAG or an equivalent reaching RFC with broad identity-provider support; standardised representations of approved intent (parameters bound into tokens, as rich authorization requests do for payments) adopted by agent platforms; and published evidence that prompt-injection defences reduce successful tool misuse to rates acceptable for payments.

### 63.4.6 Workload identity standardisation

**Standardised.** SPIFFE specifications under the CNCF (graduated project), X.509 and JWT SVIDs, and cloud-provider workload federation (vendor features) are in production use (Chapters 32–33). Kubernetes pod certificates — a project feature, not a standard — are generally available in Kubernetes 1.37 (Chapter 59).

**Drafted.** The IETF WIMSE working group's architecture is at revision -09 (16 November 2026), with drafts for workload identifiers, credentials, proof tokens, mutual TLS and HTTP signatures; SPIFFE's WIT-SVID profile of the WIMSE workload identity token is incubating (Chapter 29).

**Forecast (author's opinion).** SPIFFE identifiers and X.509 SVIDs will remain the dominant in-cluster workload credential; WIMSE's main effect will be a standard way to carry workload identity across HTTP intermediaries and between organisations, adopted first by service meshes and API gateways.

**What would change my mind.** A WIMSE credential document reaching RFC with implementations in two or more major meshes, or a cloud provider accepting WIMSE tokens natively for federation.

### 63.4.7 Continuous authorization

**Standardised.** The OpenID Shared Signals Framework, CAEP and Risk Incident Sharing and Coordination (RISC) are OpenID Finals (August 2025); SCIM's Security Event Token profile is RFC 9967 (May 2026) (Chapters 19, 40A).

**Drafted.** Interoperability Profiling for Secure Identity in the Enterprise (IPSIE), the OpenID working group profiling enterprise SaaS for session control, provisioning and signals, has working-group drafts only, with no Implementer's Draft as of 24 November 2026.

**Forecast (author's opinion).** The mechanism is settled; adoption will be driven by enterprise buyers writing SSF/CAEP receiver support into SaaS contracts, and by IPSIE once it has an Implementer's Draft. By 2030 most large SaaS providers that sell to regulated enterprises will receive session-revocation events; few smaller ones will.

**What would change my mind.** An IPSIE Implementer's Draft with a certification programme; or, negatively, a year in which major SaaS providers ship proprietary revocation APIs instead of SSF receivers.

### 63.4.8 Externalised authorization and policy as code

**Standardised.** The AuthZEN Authorization API 1.0 is an OpenID Final (January 2026). OPA is a CNCF graduated project, OpenFGA incubating and Cedar a sandbox project (Chapters 24–27).

**Forecast (author's opinion).** AuthZEN will become the default interface between enforcement points and decision services in new enterprise designs, much as SCIM became the default for provisioning, because it lets PDPs be replaced. Policy as code will be routine for high-risk decisions; it will not replace roles for the majority of entitlements (Chapter 22's correction stands).

**What would change my mind.** Major API gateways and SaaS platforms shipping AuthZEN-compatible enforcement by default (positive), or the ecosystem fragmenting into product-specific decision APIs (negative).

### 63.4.9 Post-quantum cryptography

**Standardised.** FIPS 203, 204 and 205 (August 2024); NIST IR 8547 final (27 October 2026: quantum-vulnerable public-key algorithms deprecated after 2030, disallowed after 2035); RFC 10024 (hybrid ML-KEM key agreement in TLS 1.3), RFC 9964 (ML-DSA in JOSE and COSE) and RFC 10073 (composite ML-DSA). For US federal high-value and high-impact systems, Executive Order 14412 and OMB M-26-15 set post-quantum key establishment by 31 December 2030 and signatures by 31 December 2031 (Chapter 60A).

**Drafted.** ML-DSA in TLS 1.3 authentication; JOSE composite signatures; XML Signature identifiers (individual draft); FIPS 206 (FN-DSA), for which no initial public draft had been found as of 24 November 2026.

**Forecast (author's opinion).** Hybrid key agreement will be the default on most public TLS connections well before 2030; post-quantum *signatures* in identity tokens will lag because token size and relying-party libraries are the constraint, not the standards. Enterprise One's sequencing (ADR-020: transport, then trust anchors, then token signing) remains right.

**What would change my mind.** A credible public demonstration of cryptanalytic progress against RSA or elliptic-curve keys at meaningful sizes (accelerate everything); or a structural weakness found in ML-KEM or ML-DSA (slow signature migration, keep hybrids).

### 63.4.10 The next steps of federation

**Standardised.** OpenID Federation 1.1 is an OpenID Final (2026); FAPI 2.0 is final; RFC 9700 and RFC 10017 consolidate OAuth security practice (Chapters 14, 20, 46).

**Drafted.** OAuth 2.1 remains a working-group draft (revision -17, 31 October 2026); Identity Chaining is in the RFC Editor queue.

**Forecast (author's opinion).** Federation between enterprises will move slowly from bilateral metadata exchange toward trust frameworks (OpenID Federation) in sectors that already have a central authority — open banking, research and education, public sector — and remain bilateral elsewhere. OAuth 2.1's publication, when it comes, will change little in practice because its content is already final in other documents.

**What would change my mind.** A large commercial federation (for example a payment scheme) adopting OpenID Federation for thousands of participants.

### 63.4.11 Privacy-preserving authentication

**Standardised.** Selective disclosure (SD-JWT, RFC 9901; mdoc) and pairwise subject identifiers (OpenID Connect) exist and are used (Chapters 16, 50, 51).

**Drafted.** BBS signatures, the basis of the best-known unlinkable credential schemes, are an Internet Research Task Force (IRTF) Crypto Forum Research Group draft (draft-irtf-cfrg-bbs-signatures-12, September 2026) — research-group work in progress, not a standard (Chapter 51).

**Speculative.** Broader use of zero-knowledge proofs and unlinkable credential schemes in mainstream identity flows is, as of this writing, a research and pilot topic; no scheme of that kind is part of the final specifications Enterprise One uses.

**Forecast (author's opinion).** Unlinkability will be pushed by regulation and wallet design (age verification without identification is the first mass use case) rather than by enterprise demand.

**What would change my mind.** A final standard for unlinkable credentials adopted in a major wallet's default flows.

### 63.4.12 The horizon in one figure

<!-- html-figure: ch63-horizon -->
<!-- static-only -->
*Figure 63.1 — The horizon board: what is standardised, drafted or speculative, by topic (November 2026). Interactive in the HTML edition (filter by topic).*

| Topic | Standardised | Drafted | Speculative (forecast) |
|---|---|---|---|
| Passkeys | WebAuthn L3 (Aug 2026); CTAP 2.2, 2.3; CXF 1.0; SP 800-63B-4 syncable at AAL2 only | CXP; WebAuthn L4 (chartered); ML-DSA passkeys (individual draft, beta) | Passkeys default first sign-in by 2030; passwords persist as fallback |
| Recovery | SP 800-63B-4 recovery rules; FIDO recovery guidance (white paper, Sep 2025) | — | Most takeovers via recovery and help desk |
| Proofing | CEN/TS 18099; ETSI TS 119 461; SP 800-63A-4 | FIDO biometric requirements v5.0 (review draft) | Image-only proofing insufficient for high value |
| Wallets and VCs | VCDM 2.0; SD-JWT (RFC 9901); OpenID4VCI/VP, HAIP; eIDAS 2.0 deadlines | SD-JWT VC; Token Status List (RFC Editor queue); DC API; DID 1.1; SPICE drafts | EU acceptance near-universal by 2028; usage lags |
| Agents | RFC 8693; RFC 9728; MCP 2026-07-28 and A2A 1.0 (stable project releases, not standards) | ID-JAG -06; Txn-Tokens -11; NCCoE concept paper; SCIM agent drafts (individual) | Convergence on exchange + gateway; intent binding is the gap |
| Workloads | SPIFFE; pod certificates (Kubernetes feature, GA in 1.37) | WIMSE drafts; WIT-SVID | WIMSE for cross-boundary use; SVIDs remain in-cluster |
| Continuous authorization | SSF, CAEP, RISC (Aug 2025); RFC 9967 | IPSIE (WG drafts only) | Contract-driven SaaS adoption |
| Externalised authorization | AuthZEN 1.0 (Jan 2026) | — | AuthZEN default PEP–PDP interface |
| Post-quantum | FIPS 203–205; IR 8547; RFC 10024, 9964, 10073; EO 14412 dates | ML-DSA in TLS; FIPS 206 (no draft found) | Hybrid KEM default before 2030; token signatures lag |
| Federation | OpenID Federation 1.1; FAPI 2.0; RFC 9700, 10017 | OAuth 2.1 -17; Identity Chaining (RFC Editor queue) | Trust frameworks in sectors with a central authority |
| Privacy | SD-JWT; mdoc; pairwise identifiers | BBS signatures (IRTF CFRG draft -12) | Unlinkability driven by regulation and wallets |
<!-- /static-only -->

## 63.5 End-to-end flows

### 63.5.1 A deepfake-assisted recovery attempt in 2027: a complete walkthrough

This walkthrough is set in 2027 and is illustrative: it uses Enterprise One's recovery design from Chapter 11 and the controls of this chapter, with attacker capabilities of the kind FinCEN's alert describes. The target is a customer, Ines, whose only passkey was on a phone that was stolen.

1. **Trigger (attacker → C-03).** An attacker who holds Ines's stolen phone (locked) and personal data bought from a breach starts recovery at Enterprise One's web channel, claiming device loss. C-03 starts LF-05 and asks C-05 for a risk assessment: new device, new network, a recovery request within 24 hours of a data-breach notification for the same email domain — high risk.
2. **Route choice (C-03, C-05).** Because risk is high and the account can move money, C-03 offers only re-proofing routes, never knowledge questions or one-time codes to the registered phone (Chapter 11). Two routes are offered: present a wallet person-identification credential, or document-and-selfie proofing.
3. **Wallet route attempted (attacker → C-36).** The attacker chooses the wallet route. The verifier C-36 sends an OpenID4VP request (AF-18); a valid presentation requires the holder's device-bound key and the wallet's user authentication. The attacker has no access to Ines's wallet and abandons the route. The attempt is logged with its reason.
4. **Document-and-selfie route (attacker → proofing service).** The attacker submits a forged document image and a synthetic face video *injected* into the capture pipeline through a virtual camera. The proofing component runs presentation-attack and injection-attack detection tested to CEN/TS 18099, and a document check that prefers the chip read where the device supports it.
5. **Detection (proofing service → C-03, C-05).** Injection detection flags the virtual capture device; the document has no readable chip and its image fails a template check. The proofing result is "fail — suspected injection"; C-03 denies recovery and C-05 raises the account's risk level.
6. **Signals (C-03 → C-29, C-30).** C-03 emits an Open Cybersecurity Schema Framework (OCSF) account-change attempt and a proofing-failure record to C-38/C-29 (Chapter 55); C-29's rule for recovery attacks opens a case; C-30 sends a RISC `recovery-activated` event to the relying parties that consume Enterprise One's stream, so that they can apply their own recovery-fraud checks (Chapter 40A).
7. **Customer contact (C-03).** Ines receives a notification on her email and in the branch-app channel she still has on her tablet: a recovery was attempted and refused. She re-proofs with her wallet credential the next day, enrols a new passkey on her tablet and a second on a security key (Chapter 11's two-passkey advice).
8. **Final state.** The attacker gained nothing; Ines's account has two new passkeys; the recovery attempt, its route, its proofing result and the case are on record.

**Failure branch — the detector misses.** Suppose the injection detector has not been retested against the latest synthetic-media tool and passes the video (Chapter 11's "vendor detector ageing" failure mode). Recovery succeeds and the attacker enrols a passkey. Enterprise One's design still limits the loss: every recovery starts a cooling-off period during which payees cannot be added; the first payment after recovery requires step-up (AF-05) with the new passkey *and* a risk check that sees the recovery; notifications go to every channel on file; and C-29 correlates "recovery via fallback route" with "new payee attempt" (Chapter 53). Ines sees the notification and calls; the fraud team reverses the recovery, revokes the attacker's passkey and sessions (AZ-12), and Enterprise One reports the attempt to its financial intelligence unit as its anti-money-laundering obligations require. The post-incident review adds the tool to the detector test set and lowers the risk threshold above which document-and-selfie recovery is offered at all. The lesson of the branch is the lesson of the chapter: when proofing degrades, the controls after recovery carry the weight.

<!-- html-figure: ch63-recovery -->
<!-- static-only -->
*Figure 63.2 — A deepfake-assisted recovery attempt: wallet route, injection detected, and detector missed. Interactive in the HTML edition.*

| Step | Injection detected | Detector misses |
|---|---|---|
| 1 | Recovery request; C-05 rates high risk | Same |
| 2 | Re-proofing routes only | Same |
| 3 | Wallet route abandoned (no holder key) | Same |
| 4 | Injected video flagged; chip absent; template fails | Injected video passes |
| 5 | Recovery denied; case opened; account-at-risk signal | Recovery succeeds; attacker enrols a passkey |
| 6 | Ines re-proofs with wallet; two new passkeys | Cooling-off blocks new payee; first payment step-up; notification; Ines calls |
| 7 | — | Recovery reversed; sessions and passkey revoked; detector test set updated |
<!-- /static-only -->

### 63.5.2 Adopting a draft: ID-JAG for enterprise agents

How Enterprise One moves from watching a draft to depending on it, using ID-JAG (Chapter 52A) as the example; the steps after November 2026 are illustrative.

1. **Watch (Chapter 61).** The inventory row records `draft-ietf-oauth-identity-assertion-authz-grant-06` with its dependents (C-01 as IdP, C-17, C-34, AF-15, AF-17).
2. **Indicators.** The architecture review board (ARB) defines three: working-group last call; support in C-01's product; support in two MCP clients used internally.
3. **Pilot behind the gateway.** One internal tool accepts ID-JAG-derived tokens through C-34 for a read-only use, with the revision pinned and the classic token-exchange path (AF-15) kept as fallback.
4. **Decision.** When two of three indicators are met, the ARB accepts an ADR for read-only tools; write tools wait for RFC publication and a test suite.
5. **Measure.** KPIs from Chapter 62: delegations bounded (100%), approvals per approver per day, misuse detections.

**Failure branch — the incompatible revision.** If a later revision changes a claim the pilot relies on, the pinned revision and the fallback path mean the pilot breaks alone; the ADR's reopening condition ("incompatible revision before RFC") triggers a review rather than an outage.

## 63.6 Failure modes

### 63.6.1 Failure modes of adopting the future

| Failure | Cause | Effect | Prevention |
|---|---|---|---|
| Betting on a draft | Building a critical path on a draft revision | Breakage on incompatible revisions; lock-in to a vendor's pre-standard version | Pin, isolate, fallback path, indicators (Section 63.5.2) |
| Waiting too long | Treating "not urgent" as "later" for long-lived risks | Harvested traffic, expiring deadlines (Chapter 60A) | Start when the standard is final |
| Moving risk, not removing it | Strong sign-in with weak recovery | Takeover through recovery and help desk | Recovery at sign-in assurance (Section 63.3.2) |
| Trusting vendor statistics | Adoption or detection claims without method | Decisions on unrepresentative data | Ask for method; prefer independent tests and own telemetry |
| Agent autonomy ahead of controls | Agents given write tools before intent binding and approval exist | Prompt-injected financial actions (AT-14) | Human approval for high-risk tools (AZ-09); gateway policy |
| Proofing monoculture | One vendor's detector for all onboarding | Single model failure becomes a fraud wave | Continuous testing; second vendor or verifiable evidence route |

*Table 63.2 — Failure modes of adopting emerging identity technology.*

### 63.6.2 Common mistakes

- Citing adoption figures without saying who measured them and over which population.
- Presenting a forecast as a fact, or a draft as a standard.
- Removing password fallback before recovery is designed.
- Treating MCP or A2A support in a product as evidence of secure authorization.
- Planning post-quantum signatures for short-lived tokens before relying parties can verify them.

## 63.7 Trade-offs

### 63.7.1 Decisions

| Technology | Enterprise One's position (Nov 2026) | Choose to move faster when | Cost of moving now |
|---|---|---|---|
| Synced passkeys for customers | Adopt (default), with step-up for payments | — | Recovery design; provider-account dependence |
| Device-bound keys for administrators | Adopt (required) | — | Hardware logistics |
| Wallet credentials for onboarding and recovery | Pilot now; mandatory acceptance by Dec 2027 | Member-State wallets in use by customers | Verifier operations; trust lists |
| ID-JAG for enterprise agents | Pilot behind C-34, read-only | Last call and IdP support (Section 63.5.2) | Revision churn |
| WIMSE credentials | Watch | A credential draft reaches RFC with mesh support | Early implementation work |
| AuthZEN between PEPs and PDP | Adopt (Chapter 27) | — | PDP latency engineering |
| SSF/CAEP receivers in SaaS | Adopt where offered; require in contracts | IPSIE Implementer's Draft | Contract leverage needed |
| Hybrid post-quantum key agreement | Adopt at the edge (ADR-020 wave 1) | — | Middlebox compatibility |
| Post-quantum token signatures | Watch | Relying-party library support; size budget | Token size, cookie limits |

*Table 63.3 — Enterprise One's positions on emerging technologies.*

### 63.7.2 Comparison with alternatives

An organisation can be a **leader** (adopt drafts early, shape standards, accept rework), a **fast follower** (adopt at final status with production references) or a **laggard** (adopt when forced). Enterprise One is a fast follower by policy, with two exceptions: it leads where its regulation creates the need (FAPI 2.0, wallet acceptance) and where the risk is time-dependent (hybrid key agreement).

### 63.7.3 When not to use it

- **Wallets for workforce single sign-on.** The workforce already has managed devices and phishing-resistant passkeys; a wallet adds a verifier and trust lists without reducing risk. Use device-bound passkeys and the workforce IdP.
- **Autonomous agents on payment paths.** Until intent binding and prompt-injection defences are proven, agents should execute payments only with per-transaction human approval bound to the payment's parameters (AZ-09, AZ-13), as in FS-10.
- **Post-quantum signatures on short-lived tokens now.** Tokens that live minutes gain nothing from quantum-resistant signatures today and pay in size; start with key agreement and long-lived trust anchors (Chapter 60A).
- **Removing customer passwords before recovery is redesigned.** Removing the password moves attackers to recovery; redesign recovery first (Chapter 11).
- **Behavioural or "continuous biometric" authentication as a replacement for credentials.** These are risk signals, useful inside a risk engine (C-05); they do not authenticate on their own. Use them as signals, with explicit privacy assessment (Chapter 51).
- **Building on unadopted individual drafts.** An individual Internet-Draft — for example the agent extensions proposed for SCIM — has no working-group consensus; prototype with it if useful, but do not ship dependencies on it.

## 63.8 Production reality

### 63.8.1 The horizon review at Enterprise One

Twice a year, the identity architecture function presents the horizon board (Figure 63.1) to the ARB with changes since the last review, the indicators of Table 63.3 and any proposed change of position. The review is short because the standards watch (Chapter 61) does the continuous work; the horizon review decides positions.

### 63.8.2 Budget and capacity

Enterprise One reserves a fixed share of the identity platform teams' capacity (illustrative: 10%) for pilots of drafted technologies, so that adoption decisions are made on its own evidence rather than on vendor statements. A pilot without indicators and an exit plan is not funded.

### 63.8.3 Telemetry as the source of truth

The most reliable evidence about the future of authentication at Enterprise One is its own telemetry: passkey sign-in share, recovery volumes and routes, proofing failure reasons, agent delegations and approvals (Chapter 62's KPIs). Industry figures are context; internal trends decide.

## 63.9 Security

| Category | Content |
|---|---|
| Assets | Recovery and proofing paths; synced-credential provider accounts; agent delegations; long-lived trust anchors |
| Threat actors | Fraud groups using synthetic media; help-desk social engineers; prompt-injection authors targeting agents; adversaries harvesting encrypted traffic |
| Entry points | Recovery flows (LF-05); capture pipelines for proofing; credential-provider accounts; agent tool inputs (TB-10); classical key exchange on long-lived data paths |
| Trust boundaries | TB-2C (customer plane); TB-10 (agents); TB-9 (custody) |
| Attack scenarios | Injected deepfake passes proofing (Spoofing); provider-account takeover exposes synced passkeys (Spoofing); prompt injection causes an agent to act beyond intent (Elevation of privilege); harvest-now-decrypt-later (Information disclosure) |
| Preventive controls | Recovery at sign-in assurance; verifiable evidence routes; injection-tested proofing; device-bound keys at AAL3; gateway policy and human approval for agents; hybrid key agreement |
| Detective controls | Recovery-abuse and new-payee correlation (Chapter 53); proofing failure analytics; agent misuse rules; fallback-to-classical TLS monitoring (Chapter 60A) |
| Recovery | Reverse recovery and revoke credentials (Chapter 56); retest detectors; rotate trust anchors per ADR-020 |

*Table 63.4 — Emerging threat model for the next five years.*

## 63.10 Practice

### 63.10.1 Practical implementation: exercises over the labs

The emerging mechanisms of this chapter are exercised in earlier labs: Lab 04 (passkeys), Lab 32 (SD-JWT VC and OpenID4VC shapes), Lab 39 (Shared Signals), Lab 40 (MCP authorization, CIMD, ID-JAG checks) and Lab 41 (post-quantum algorithms). For each, identify which component would change if the draft it uses changed incompatibly.

### 63.10.2 Exercises

1. Pick three rows of Figure 63.1 and re-check their status today. Did any move between classes?
2. Write "what would change my mind" indicators for a technology this chapter does not cover (for example device-bound session credentials, Chapter 10).
3. Using the FIDO Passkey Index figures, explain why "36% of sign-ins" does not mean "36% of users".
4. Redesign step 4 of Section 63.5.1 for a market where no wallet exists and chip reading is unavailable. What do you give up?

### 63.10.3 Investigation: FinCEN's deepfake alert against Enterprise One's proofing

Read FinCEN alert FIN-2024-Alert004 (13 November 2024) and its red-flag indicators. Questions: (a) Which indicators can Enterprise One's proofing pipeline and risk engine (C-05) observe automatically, and which need a human? (b) Which of Chapter 11's controls address each indicator, and which indicator has no control? (c) What telemetry would let Enterprise One measure whether deepfake attempts are increasing in its own traffic?

### 63.10.4 Architecture challenge

Design Enterprise One's authentication and authorization for 2030 under two scenarios: (A) wallets are widely used by EU customers and ID-JAG is an RFC with broad support; (B) wallet use is low and agent authorization remains fragmented. For each, state the architecture changes, the indicators that would tell Enterprise One which scenario it is in by 2028, and the decisions that are right in both.

### 63.10.5 Review questions

1. What distinguishes "standardised", "drafted" and "speculative" in this chapter?
2. Why do synced passkeys make the credential provider account a recovery path?
3. What did FinCEN's 2024 alert report, and what controls does Enterprise One use against injection attacks?
4. What is the status of ID-JAG and of MCP's current revision, and why does Enterprise One pilot rather than adopt?
5. Why does Enterprise One start post-quantum migration with key agreement rather than token signatures?
6. Name one indicator that would change the author's forecast on passkeys.

## Key takeaways

- Separate standardised, drafted and speculative; date every status; label every forecast.
- Passkeys are winning sign-in; recovery and proofing are where attacks move.
- Wallet acceptance is mandated in the EU by December 2027; usage will lag acceptance.
- Agent authorization is converging on delegation through exchange and a gateway; binding approved intent is the open problem.
- Continuous and externalised authorization are standardised; adoption depends on enforcement points.
- Post-quantum migration is a decade of work whose start is now; signatures in tokens come last.

## Further reading

- FIDO Alliance, *Passkey Index 2026* (15 October 2026) — methodology in the full report.
- FinCEN, *FIN-2024-Alert004* — red-flag indicators for deepfake media.
- Chapters 8, 11, 40A, 50, 52A and 60A — the mechanisms behind each forecast.

## Official references

- FIDO Alliance, "Passkey Index 2026": https://fidoalliance.org/passkey-index-2026/ ; "7 billion passkeys and counting" (15 October 2026): https://fidoalliance.org/7-billion-passkeys-and-counting-the-next-chapter-of-passwordless-authentication/ (accessed 2026-11-24).
- FIDO Alliance specifications download (CTAP 2.2, 2.3; Credential Exchange): https://fidoalliance.org/specifications/download/ (accessed 2026-11-24).
- FinCEN, "FinCEN Issues Alert on Fraud Schemes Involving Deepfake Media Targeting Financial Institutions" (13 November 2024): https://fincen.gov/news/news-releases/fincen-issues-alert-fraud-schemes-involving-deepfake-media-targeting-financial (accessed 2026-11-24).
- IETF Datatracker — SPICE and SCIM working-group documents (accessed 2026-11-24); ID-JAG, Transaction Tokens, WIMSE, SD-JWT VC as cited in Chapters 29, 30, 50 and 52A.
- OpenID Foundation — IPSIE specifications page (accessed 2026-11-24); AuthZEN, SSF, CAEP, RISC, OpenID4VC and OpenID Federation as cited in Chapters 20, 27, 40A and 50.
- NIST IR 8547, FIPS 203–205, and EO 14412 / OMB M-26-15 — as cited in Chapter 60A.
- CISA, Scattered Spider advisory AA23-320A (updated 29 July 2025) — as cited in Chapter 11.
