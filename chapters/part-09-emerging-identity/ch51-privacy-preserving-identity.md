---
chapter: "51"
title: "Privacy-Preserving Identity"
part: "IX"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "SD-JWT, status lists and wallet protocols: Chapter 50"
  - "Identity proofing data and retention for onboarding: Chapter 11"
  - "Regulatory frameworks in full: Chapter 61"
  - "Hands-on laboratory: exercises only (selective disclosure and linkability in Lab 32)"
enterprise_one_elements: [C-03, C-04, C-05, C-29, C-36, C-38, RP, REC, P-CUST, TB-2C, AF-04, AF-18, AP-08]
labs: []
code: [labs/lab-32-verifiable-credentials/src/vc.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 51 — Privacy-Preserving Identity

## Chapter overview

Identity systems collect the most sensitive data an organisation holds: names, birth dates, addresses, government identifiers, faces, device fingerprints, and a record of everywhere a person signs in. Every chapter so far has asked "is this the right person?"; this one asks "what is the least we need to know to be sure, and who else learns it?" The two questions pull against each other — fraud prevention wants more signals, privacy wants fewer — and the engineering task is to satisfy both by design rather than by policy statement.

This chapter covers data minimisation and attribute disclosure, selective disclosure, zero-knowledge proofs and anonymous credentials, unlinkability and identity correlation, privacy-preserving authentication, privacy-enhancing technologies, GDPR and India's Digital Personal Data Protection Act as design constraints, the tension between privacy and fraud prevention, and age assurance. It has no new laboratory: Lab 32 already shows selective disclosure and the linkability that batch issuance removes. The investigation analyses the 2025 Tea app breach, in which identity-verification selfies and photo IDs that users had submitted to prove who they were became the most damaging data exposed.

## Learning objectives

After studying this chapter you will be able to:

1. Apply data minimisation to authentication, proofing, authorization and logging.
2. Identify the correlation vectors in an identity architecture and remove the avoidable ones.
3. Explain what selective disclosure, predicates, zero-knowledge proofs and anonymous credentials each achieve.
4. Design privacy-preserving authentication with pairwise identifiers and minimal claims.
5. Translate GDPR and DPDP obligations into identity design decisions.
6. Balance fraud prevention with privacy, including in age assurance.

## 51.1 Why

### 51.1.1 Historical background

Identity systems were designed for the relying party's convenience. **Account registration** collected everything that might be useful later. **Federation** sent full profiles to every relying party and used one global identifier for the user, so that any two relying parties could join their data. **Identity proofing** copied passports and selfies into vendor and bank storage, often indefinitely. **Telemetry** logged every sign-in with IP address and device fingerprint "for security".

Each era added a privacy fix that addressed part of the problem. Consent screens made disclosure visible but not smaller. OpenID Connect introduced **pairwise subject identifiers** so that relying parties cannot correlate users by `sub` (Chapter 16). Data protection law turned minimisation into an obligation: GDPR requires data protection by design and by default — measures such as pseudonymisation that implement principles such as data minimisation, and by default only the personal data necessary for each specific purpose (Article 25). Cryptography offered more than law could: selective disclosure (Chapter 50), predicates, and zero-knowledge proofs that convince a verifier of a statement — "over 18", "holds a valid credential from this issuer" — without revealing the underlying data. These techniques are now standards or close to it, but they work only if the rest of the architecture does not leak what the cryptography hides.

### 51.1.2 Problems being solved

- **Over-collection**: data gathered because it might be useful, then breached.
- **Correlation**: identifiers, signatures and metadata that let parties join a person's activity.
- **Phone-home verification**: issuers or IdPs learning every use of an identity.
- **Retention**: proofing artefacts and logs kept long after their purpose ended.
- **Privacy versus fraud**: security signals that are themselves personal data.

## 51.2 Foundations

### 51.2.1 Where this sits

<!-- html-figure: ch51-where -->
<!-- static-only -->
![Figure 51.0 — Where privacy-preserving identity sits in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Person; Customer IdP (C-03); Credential store (C-04); Risk engine (C-05); Proofing, recovery; Relying parties; SIEM / ITDR (C-29).
<!-- /static-only -->

*Figure 51.0 — Where privacy-preserving identity sits in the authentication architecture (CD-3).*

In canonical diagram CD-3 privacy is decided at five places. **Proofing and recovery** collect the most sensitive evidence (Chapter 11); a wallet presentation through C-36 (AF-18, Chapter 50) can replace stored document images with issuer-signed, minimal claims. The **customer IdP C-03** decides what identifier and which claims each relying party receives (AF-04; Chapter 16): pairwise subjects and claim sets per purpose. The **credential store C-04** holds profile and authenticator data whose minimisation and retention are design choices. The **risk engine C-05** processes device and behaviour signals that are personal data in their own right; it needs them, and must bound them. **Relying parties** receive only what they need; and the logging pipeline C-38 and **SIEM/ITDR C-29** keep security telemetry (AP-08) with pseudonymised identifiers and retention limits. All within the customer plane TB-2C.

### 51.2.2 Before you read

- **Chapter 50** — SD-JWT, batch issuance, status lists.
- **Chapter 16** — OIDC claims and pairwise subject identifiers.
- **Chapter 11** — proofing evidence and retention.

### 51.2.3 Key terms

| Term | Meaning |
|---|---|
| Data minimisation | Processing only personal data adequate, relevant and limited to the purpose. |
| Selective disclosure | Revealing chosen attributes of a credential while keeping the others hidden. |
| Predicate proof | A proof of a statement about an attribute (age ≥ 18) rather than the attribute itself. |
| Zero-knowledge proof (ZKP) | A proof that a statement is true that reveals nothing beyond its truth. |
| Anonymous credential | A credential whose presentations cannot be linked to each other or to issuance. |
| Unlinkability | The property that two uses of an identity cannot be recognised as the same subject. |
| Pairwise identifier | A subject identifier different for each relying party (OIDC `subject_type` pairwise). |
| Pseudonymisation | Processing so data can no longer be attributed to a person without separately kept information. |
| Correlation handle | Any value repeated across contexts that lets observers link them. |

*Table 51.1 — Privacy terms.*

## 51.3 Mental models

### 51.3.1 Data you do not collect cannot be breached

Every attribute stored is a liability with a retention period. The cheapest privacy control — and the most effective security control — is not to collect.

**Rule:** for every attribute, write down the purpose, the decision it supports and its deletion date; collect nothing without all three.

### 51.3.2 Privacy fails at the weakest correlation handle

Selective disclosure hides a birth date, then the same credential signature, the same device fingerprint, the same IP address or a stable identifier links the presentation anyway. Privacy is a property of the whole path.

**Rule:** enumerate correlation handles per flow — identifiers, signatures, keys, metadata, timing — and remove or rotate each.

### 51.3.3 Prove the predicate, not the attribute

Most decisions need a fact about an attribute: over 18, resident in the EU, account in good standing. Disclosing the attribute discloses far more than the decision needs.

**Rule:** request predicates where the issuer or the proof system supports them; request attributes only when the attribute itself is the purpose.

### 51.3.4 Fraud controls are processing too

Device fingerprints, behavioural biometrics and IP histories protect customers and are personal data. They need a purpose, a lawful basis, minimisation and retention like anything else.

**Rule:** design fraud signals to be purpose-bound, pseudonymised and short-lived; keep raw signals shorter than derived risk scores.

## 51.4 Mechanics

### 51.4.1 Data minimisation and attribute disclosure

Minimisation applies at each identity stage. **Collection**: onboarding collects what anti-money-laundering rules require (Chapter 11), not what marketing might like. **Storage**: proofing artefacts are kept only as long as the law requires, separate from the profile, encrypted with keys that can be destroyed. **Disclosure to relying parties**: the customer IdP releases claim sets per relying party and purpose (`scope` and `claims` in OIDC; DCQL in OpenID4VP). **Use**: authorization decisions read attributes from the PDP's sources rather than copying them into tokens (a JWT is readable by its holder and everyone it is forwarded to; Chapter 12A). **Logs**: identifiers are pseudonymised; tokens and claim values are never logged.

### 51.4.2 Selective disclosure

SD-JWT, mdoc and the W3C ECDSA-SD and BBS cryptosuites let a holder disclose a subset of signed claims (Chapter 50). Selective disclosure limits *what* is revealed, not *that* the same credential is used: in SD-JWT the issuer-signed JWT, its digests and the holder key in `cnf` are identical in every presentation, so two verifiers can link them — Lab 32 asserts exactly this, and that batch-issued single-use copies remove the link (`test_same_credential_is_linkable_batch_is_not`). Decoy digests (RFC 9901) hide the number of claims, not the credential.

### 51.4.3 Zero-knowledge proofs and anonymous credentials

A zero-knowledge proof convinces a verifier that a statement is true without revealing why. In identity, two families matter. **Signature schemes with efficient proofs**, notably BBS: the issuer signs a list of messages; the holder derives a fresh proof for each presentation that reveals chosen messages and proves knowledge of a valid signature over the rest, and different proofs from the same signature are unlinkable. BBS is specified in the IRTF CFRG as draft-irtf-cfrg-bbs-signatures, revision -12 of September 2026, work in progress, and is used by a W3C Data Integrity cryptosuite. **General-purpose ZK systems** (zk-SNARKs and related) prove arbitrary statements — "this mdoc's issuer signature verifies, and the birth date in it is before 2008-11-23" — over credentials signed with ordinary ECDSA, at higher computational cost. Anonymous credentials (from Camenisch–Lysyanskaya and U-Prove to BBS) combine these properties: issuance-presentation unlinkability, presentation-presentation unlinkability and predicates.

The obstacles are practical: issuer adoption (high-assurance ecosystems such as HAIP profile ECDSA-signed SD-JWT VC and mdoc, Chapter 50), hardware support for holder keys inside the proof, revocation that does not reintroduce linkability, and post-quantum security (BBS's pairing-based security is not quantum-resistant).

### 51.4.4 Unlinkability and identity correlation

Table 51.2 lists the correlation handles in identity flows and their fixes.

| Handle | Where it appears | Fix |
|---|---|---|
| Global user identifier | `sub`, e-mail, phone number, customer number sent to many RPs | Pairwise `sub`; no e-mail unless needed; aliases |
| Credential signature and holder key | Every presentation of one SD-JWT VC or mdoc | Batch issuance with single use; ZKP-based credentials |
| Status index | Status-list index per credential | Unpredictable indices, large lists, no per-credential queries |
| Issuer phone-home | Online verification APIs, OCSP-style checks | Offline verification; status lists |
| Device and network metadata | IP, device fingerprint, user agent | Minimise at RPs; keep in risk engine only, short-lived |
| Disclosed quasi-identifiers | Birth date + postcode + gender | Predicates; coarser attributes |
| Timing | Presentation immediately after issuance | Batching and delays where risk allows |

*Table 51.2 — Correlation handles and their fixes.*

### 51.4.5 Privacy-preserving authentication

At Enterprise One, privacy in authentication means: passkeys, which give each relying party a distinct credential and public key by design (Chapter 8); **pairwise subject identifiers** from C-03 for third-party relying parties (partner merchants, fintechs), so two partners cannot join customers by `sub`; per-purpose claim sets reviewed by the privacy team; ID tokens without unnecessary claims (claims fetched from userinfo or the PDP when needed); and session and refresh logs pseudonymised after 90 days (illustrative). First-party Enterprise One applications use the public `sub` internally, because correlation within one controller and purpose is not the risk.

### 51.4.6 Privacy-enhancing technologies

Beyond credentials: **pseudonymisation** with keyed hashing for analytics and detection (GDPR treats pseudonymised data as personal data, but it reduces risk); **tokenisation** of identifiers such as account numbers; **secure enclaves** for processing sensitive attributes; **differential privacy** for aggregate reporting; **private set intersection** for comparing fraud lists between institutions without sharing them; and **privacy-preserving age estimation** that keeps images on the device. Each has a cost and a failure mode; none fixes an over-collecting design.

### 51.4.7 GDPR and DPDP considerations

For EU data subjects, GDPR requires data protection by design and by default (Article 25) and a data protection impact assessment for high-risk processing (Article 35), and treats biometric data processed to uniquely identify a person as a special category (Article 9(1)). The data-minimisation principle of Article 5(1)(c) — personal data "adequate, relevant and limited to what is necessary in relation to the purposes for which they are processed" — and the definition of pseudonymisation in Article 4(5) frame the rest of this section. Identity design consequences: a lawful basis per purpose (legal obligation for AML proofing; legitimate interest or contract for fraud signals, with balancing); storage limitation for proofing artefacts; access and erasure rights that must reach every copy of identity data, including logs and the risk engine; and DPIAs for face matching and behavioural biometrics. India's Digital Personal Data Protection Act, 2023 became operational with the DPDP Rules notified on 13 November 2025, with obligations phased in over 12 to 18 months; Enterprise One's Indian operations apply consent and purpose limitation in the same design. Chapter 61 covers the regulatory frameworks; here they are design inputs.

### 51.4.8 Privacy versus fraud prevention

Fraud teams want persistent device identifiers, cross-institution signals and long histories; privacy wants rotation, minimisation and short retention. Enterprise One resolves the tension with four patterns. **Purpose binding**: risk signals collected for fraud are used for fraud only, in C-05, not exported to marketing. **Derivation and decay**: raw signals (full IP, device attributes) are kept for 30 days; derived features (risk score, device reputation) for 13 months (illustrative). **Pseudonymous sharing**: indicators shared through Shared Signals (Chapter 40A) and fraud consortia use pseudonymous or hashed identifiers. **Proportionality**: step-up and additional signals only when risk is elevated, not for every customer. The honest statement is that some fraud controls require personal data; the design obligation is to make that processing necessary, bounded and visible.

### 51.4.9 Age assurance

Age assurance asks one predicate — "is this person at least N?" — and is often implemented by collecting a full identity document. Options, from most to least privacy-preserving: an **age predicate from a wallet credential** (`age_over_18` claims in PID and mDL credentials, disclosed alone; Chapter 50), ideally with batch issuance or ZKP so the presentation cannot be linked; **age estimation** from a face image processed on the device and discarded, which gives a probability, not a fact; an **attestation from an account holder** (a bank confirming a customer is over 18); and **document verification**, which reveals everything. Enterprise One offers the predicate to partners as a relying party of its own customers: a merchant receives "over 18: true" and a pairwise identifier, never a birth date.

## 51.5 End-to-end flows

### 51.5.1 Correlation in one figure

Figure 51.1 is interactive in the HTML edition: three designs against six correlation and exposure risks.

<!-- html-figure: ch51-correlation -->
<!-- static-only -->
*Figure 51.1 — Three identity designs against six privacy risks. Interactive in the HTML edition.*

| Risk | Global identifier + full profile | Pairwise + minimal claims + batch credentials | + predicates / ZKP credentials |
|---|---|---|---|
| Two partners join customer records | Exposed | Prevented | Prevented |
| Verifiers link presentations by credential signature | Not applicable | Prevented (single-use copies) | Prevented |
| Partner learns birth date for an age check | Exposed | Limited (attribute disclosed if no predicate) | Prevented |
| Issuer learns where credentials are used | Exposed (online checks) | Prevented (status lists) | Prevented |
| Breach of stored proofing images | Exposed | Limited (retention) | Limited |
| Fraud signals reused for marketing | Exposed | Prevented (purpose binding) | Prevented |
<!-- /static-only -->

### 51.5.2 A customer pays later at a partner merchant: a complete walkthrough

Leila buys a 600 EUR laptop at an online partner merchant using Enterprise One's pay-later service. The merchant must know that she is an adult Enterprise One customer approved for the amount; it must not learn her identity details, and two merchants must not be able to join her purchases (flows AF-04, AF-18 pattern; decision AZ-02).

1. **Redirect (merchant → C-03).** The merchant, an OIDC relying party registered with `subject_type` pairwise and the scope `paylater age_over_18`, redirects Leila to C-03 with PAR and PKCE (Chapters 13–14).
2. **Authentication (C-03, C-08).** Leila signs in with her passkey; the passkey's credential is specific to Enterprise One's relying-party ID, so the merchant learns nothing about it.
3. **Risk (C-05).** C-05 evaluates device and behaviour signals collected under the fraud purpose: new device, but known network and normal behaviour; low risk. The raw signals stay in C-05.
4. **Consent and minimal claims (C-03).** C-03 shows: "Merchant X will receive: you are over 18; pay-later approval for this purchase." No name, e-mail or birth date is released; age comes from the verified birth date in C-04, evaluated as a predicate.
5. **Tokens (C-03 → merchant).** The ID token carries a pairwise `sub` computed for the merchant's sector identifier and `age_over_18: true` (an Enterprise One-defined claim released for the custom `age_over_18` scope; OIDC Core defines no age-predicate claim); the access token for the pay-later API carries the purchase in `authorization_details` (Chapter 15). Another merchant would receive a different `sub` for Leila.
6. **Approval (pay-later service → C-15).** The service checks the customer's credit decision (internal data, never shared) and the purchase; permit. The merchant receives an approval reference.
7. **Records.** C-03 logs the consent with the merchant and claim set; the pay-later service logs the decision with an internal customer identifier; the merchant's pairwise identifier exists only in C-03's mapping table, and the logging pipeline C-38 receives keyed-hash pseudonyms. Logs are re-pseudonymised after 90 days (illustrative).
8. **Final state.** The merchant knows: an adult Enterprise One customer, pairwise identifier, approved purchase. Enterprise One knows the purchase. No party holds more than its purpose needs.

**Failure branch — the merchant asks for more.** A new merchant integration requests `profile email birthdate` "for fraud checks". The privacy review in the registration process (Section 51.8.1) refuses: the merchant's fraud needs are met by Enterprise One's approval, which already includes Enterprise One's own fraud checks; the merchant may receive `email` only if Leila chooses to share it for delivery, as a separate optional claim. Had the request passed, the birth date would be stored at every merchant — the over-collection pattern of Section 51.1.1.

**Attack branch — colluding merchants.** Two merchants owned by one data broker pool their customer records to build profiles. With pairwise identifiers they cannot join on `sub`; with no e-mail or phone number released, they have no other stable key from Enterprise One's side. They may still join on delivery addresses or payment cards they collect themselves — which is outside identity, and a reminder that privacy is a property of the whole system.

## 51.6 Failure modes

### 51.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Pairwise mapping lost | Sector identifier changed or mapping table restored wrongly | Customers appear as new users at partners | Stable sector identifiers; backed-up mapping; migration plan |
| Erasure incomplete | Copies in logs, caches, risk engine, backups | Regulatory breach | Data inventory per identity attribute; erasure workflow per store |
| Retention not enforced | Jobs fail silently | Proofing images kept for years | Retention monitoring with alerts; crypto-shredding keys |
| Predicate not supported | Issuer or RP cannot express age predicates | Full attribute disclosed | Fallback with explicit review; push issuers to support predicates |
| Pseudonymisation key compromise | Keyed-hash secret leaked | Logs re-identifiable | Key in KMS; rotation; separation from log access |

*Table 51.3 — Operational failure modes of privacy controls.*

### 51.6.2 Common mistakes

- Logging ID tokens, access tokens or full claim sets.
- One global `sub` for all third-party relying parties.
- Keeping proofing selfies and document images "in case".
- Treating hashed e-mail addresses as anonymous.
- Selective disclosure with one long-lived credential reused everywhere.
- Fraud data lakes with no purpose limitation or retention.

## 51.7 Trade-offs

### 51.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| RP identifier | Public · pairwise | Pairwise for third parties; public within Enterprise One | Mapping management |
| Claims in tokens | Full profile · minimal · fetched on demand | Minimal; userinfo or PDP for more | More calls |
| Credential unlinkability | Single credential · batch · ZKP | Batch now; ZKP when ecosystems support it | Issuance volume; maturity |
| Age assurance | Document · estimation · attestation · wallet predicate | Wallet predicate or account attestation | Ecosystem availability |
| Fraud signal retention | Long · short raw + longer derived | Short raw, longer derived | Model retraining limits |
| Proofing artefacts | Keep · keep minimal record · none | Minimal record (issuer, credential type, result) when evidence is signed | Audit questions answered differently |

*Table 51.4 — Privacy-preserving identity decisions.*

### 51.7.2 Comparison with alternatives

Policy-only privacy (consent text, contractual limits on relying parties) is necessary and insufficient: it does nothing when data is breached. Encryption at rest protects against stolen disks, not against over-collection or authorized misuse. Anonymisation of identity data is rarely achievable — identity data is identifying by definition — so pseudonymisation with strict key separation is the realistic tool.

### 51.7.3 When not to use it

- **Zero-knowledge credentials where the ecosystem requires ECDSA-signed SD-JWT VC or mdoc.** Use batch issuance and minimal disclosure within HAIP; a ZKP layer that no issuer or verifier supports adds risk without privacy.
- **Pairwise identifiers between first-party applications of one controller.** Use the public `sub`; pairwise identifiers there complicate support and fraud detection without protecting against a different controller.
- **Anonymous access to regulated financial services.** AML and sanctions rules require identification; use pseudonymous presentation to *third parties* and full identification at Enterprise One.
- **Removing fraud signals to "improve privacy".** Account takeover is a privacy breach too; minimise and bound the signals rather than abandon them.
- **Age estimation where the law requires verification.** Estimation gives a probability; where a legal threshold must be proven, use a predicate from a verified credential.

## 51.8 Production reality

### 51.8.1 Architecture at Enterprise One

- **C-03:** pairwise subjects for all third-party relying parties; claim sets per purpose approved in a privacy review at client registration; age and residency predicates from verified attributes.
- **C-36 issuer:** batch issuance (ten single-use copies), unpredictable status indices, no presentation telemetry (Chapter 50).
- **Proofing:** wallet first; document images deleted after the regulatory retention period, encrypted with per-batch keys in KMS for crypto-shredding; minimal evidence record kept.
- **C-05:** raw signals 30 days, derived features 13 months (illustrative); purpose-limited access.
- **Logs (C-38):** keyed-hash pseudonyms for subjects; no tokens or claim values; 90-day re-pseudonymisation (illustrative).

### 51.8.2 Operations and monitoring

Metrics: claims released per relying party against the approved set; relying parties with public `sub` (target zero for third parties); proofing artefacts past retention (target zero); erasure requests completed across all stores within the deadline; tokens or claim values detected in logs (scanner, target zero); DPIAs current for biometric processing.

## 51.9 Security

| Category | Content |
|---|---|
| Assets | Identity attributes; proofing artefacts; pairwise mappings; pseudonymisation keys; risk signals |
| Threat actors | External attackers seeking identity data; colluding relying parties; data brokers; insiders |
| Entry points | Proofing storage; IdP claim release; logs and analytics; risk-engine exports; backups |
| Trust boundaries | TB-2C; between Enterprise One and relying parties; between operational and analytics stores |
| Attack scenarios | Breach of retained verification images (Information disclosure — Section 51.10.3); cross-RP correlation (Information disclosure); re-identification of pseudonymised logs (Information disclosure); purpose creep of fraud data (Elevation of privilege over data) |
| Preventive controls | Minimisation; pairwise identifiers; predicates; retention with crypto-shredding; keyed pseudonymisation; purpose-bound access |
| Detective controls | Claim-release audits; retention monitors; token-in-log scanners; anomalous exports (Chapter 53) |
| Recovery | Breach notification; key rotation for pseudonyms; purge; customer communication (Chapter 56) |

*Table 51.5 — Privacy threat model.*

## 51.10 Practice

### 51.10.1 Practical implementation

There is no dedicated laboratory for this chapter. Lab 32 demonstrates selective disclosure (only requested claims leave the wallet) and the linkability of a single credential against batch issuance; the exercises extend it.

### 51.10.2 Exercises

1. Extend Lab 32's issuer with an `age_over_18` predicate claim and a verifier request that asks only for it; show that no birth date appears in any message.
2. Implement pairwise subject identifiers in Lab 06's OP (sector identifier, keyed hash) and show two relying parties receive different `sub` values for one user.
3. Build the attribute inventory for Enterprise One's customer onboarding: purpose, lawful basis, store, retention, deletion method.
4. Write a log scanner that detects JWTs and e-mail addresses in log lines.
5. Design a fraud-signal retention policy and argue its proportionality.

### 51.10.3 Investigation

In July 2025 the Tea app — a dating-safety app for women — confirmed that about 72,000 images had been leaked online: about 13,000 selfies or photo identification that users had submitted during account verification, and about 59,000 images viewable in the app from posts, comments and direct messages; the company said only users who signed up before February 2024 were affected (Fortune reporting the company's statement). Analyse: why the verification images were the most harmful data in the breach; which design choices in Section 51.4.1 and 51.4.9 would have meant those images did not exist to leak (verification by predicate or attestation rather than image upload, on-device processing, deletion after verification, crypto-shredding); what a data inventory (Exercise 3) would have shown about images kept from an older verification process; and how "we verify every user" — a safety promise — became a privacy failure without a retention design.

### 51.10.4 Architecture challenge

A regulator requires Enterprise One to confirm, for an online gambling partner, that customers are over 18 and not on a national self-exclusion list, without the partner learning their identity and without Enterprise One learning which customers gamble. Design the flow: identifiers, predicates, the self-exclusion check (consider private set intersection or a trusted intermediary), what each party learns, logging, and what happens when a customer disputes a result.

### 51.10.5 Review questions

1. Why is data minimisation also a security control?
2. Which correlation handles remain after selective disclosure, and how are they removed?
3. What does a BBS-style anonymous credential achieve that SD-JWT does not?
4. When should Enterprise One use pairwise identifiers, and when not?
5. How do GDPR Articles 25 and 35 shape identity design?
6. How can fraud prevention be designed to respect privacy?

## Key takeaways

- Do not collect what no decision needs; data not held cannot be breached.
- Privacy fails at the weakest correlation handle: identifiers, signatures, indices, metadata.
- Prove predicates, not attributes; use pairwise identifiers for third parties.
- Selective disclosure hides values; batch issuance or zero-knowledge credentials hide the credential.
- Fraud signals are personal data: purpose-bound, pseudonymised, short-lived.
- Treat GDPR and DPDP as design constraints, and design erasure and retention into every identity store.

## Further reading

- Regulation (EU) 2016/679 (GDPR), Articles 5, 9, 25 and 35.
- IRTF CFRG, *The BBS Signature Scheme*, draft-irtf-cfrg-bbs-signatures-12 (work in progress).
- OpenID Connect Core 1.0, §8 subject identifier types (pairwise).
- Fortune, *Tea app hack: images online*, 26 July 2025.

## Official references

- Regulation (EU) 2016/679 (General Data Protection Regulation) [GDPR].
- India, *Digital Personal Data Protection Act, 2023* and *Digital Personal Data Protection Rules, 2025* [IN-DPDP-2023].
- IRTF, *The BBS Signature Scheme*, draft-irtf-cfrg-bbs-signatures-12, September 2026, work in progress [I-D.irtf-cfrg-bbs].
- RFC 9901, *Selective Disclosure for JSON Web Tokens*, November 2025 [RFC9901].
- Fortune, *Tea app hacked; images leaked online*, 26 July 2025 [FORTUNE-TEA-2025].
