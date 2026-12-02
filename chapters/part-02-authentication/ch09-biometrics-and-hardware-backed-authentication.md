---
chapter: "9"
title: "Biometrics and Hardware-Backed Authentication"
part: "II"
status: COMPLETE
version: 0.3.2
standards_checked: 2026-11-13
depth: Focused
omitted_template_sections:
  - "Lab: none planned for this chapter (exercises only); the mechanisms are shown in three interactive figures and one sequence diagram"
  - "Biometric identity proofing (1:1 selfie-to-document matching, remote liveness): Chapter 11"
  - "HSM operations, key ceremonies and FIPS 140-3 details: Chapter 4A; production HSM and KMS architecture: Chapter 42"
  - "Production deployment and scalability: Chapters 57 and 60"
enterprise_one_elements: [C-01, C-03, C-26, AZ-13, TB-2W, TB-2C, TB-8, TB-9, C-08, C-05, C-38, C-29, AF-05, AZ-11, TB-3]
labs: []
code: []
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.3.0 retrofits the editorial rules of 2026-11-23 (Section 9.2.1 Where this sits with Figure 9.0 (CD-3); new Section 9.5.2 walkthrough of an app-key payment approval with malware and weak-hardware failure branches; Section 9.7.2 When not to use it; Foundations subsections renumbered; 0.2.2 archived in archive/ch09-v0.2.2-rules/)"
---

# Chapter 9 — Biometrics and Hardware-Backed Authentication

## Chapter overview

Passkeys made the private key the thing that authenticates. This chapter is about the two things that protect that key on the user's device: **biometrics**, which decide whether the person holding the device may use the key, and **hardware**, which decides whether the key can be copied at all. The two are often confused. A fingerprint is not a secret and is never sent to a server; in a well-designed system it is a local gate in front of a key that never leaves a secure chip. Most of the security comes from the hardware boundary; the biometric adds convenience and a second factor.

The chapter covers fingerprint, face and iris recognition, how templates are stored and protected, liveness and presentation attack detection, the error rates that describe a biometric system, and the hardware that holds keys: TPMs, the Secure Enclave and other trusted execution environments, secure elements, hardware security keys and HSMs. Three interactive figures show the mechanisms; there is no lab.

## Learning objectives

After studying this chapter you will be able to:

1. Explain why biometrics are used for local verification, not as remotely verified secrets.
2. Interpret FMR, FNMR, FAR, FRR and presentation-attack metrics, and the trade-off a threshold sets.
3. Describe match-on-device processing and how templates are protected.
4. Compare software keys, TEE-backed keys, secure elements, TPMs, security keys and HSMs by what an attacker on the device can do.
5. Use key attestation to prove where a key lives, and set policy for workforce, customer and privileged users.

## 9.1 Why

### 9.1.1 Historical background

Automated fingerprint identification began in law enforcement in the 1970s and 1980s, where the task is *identification* (one-to-many search). Consumer authentication is a different task, *verification* (one-to-one comparison against one enrolled template), and only became mainstream when sensors moved into phones: Apple's Touch ID in 2013 and Face ID in 2017, with Android measuring spoof acceptance of device biometrics from Android 9 and grading implementations into what are now Classes 1–3. In parallel, hardware key storage spread from smart cards and HSMs into every device: the Trusted Platform Module (TPM 2.0, now maintained as the TCG TPM 2.0 Library specification, latest Version 185 of March 2026) in PCs, and secure enclaves and secure elements in phones. FIDO2 joined the two: a platform authenticator uses a biometric to unlock a hardware-protected passkey.

### 9.1.2 Problems being solved

- **Usability of strong authentication.** A biometric replaces typing a PIN for each use, which makes hardware-bound keys practical for everyday sign-in and transaction approval.
- **Key theft.** A private key in a file can be copied by malware and used anywhere. A key generated inside hardware cannot be exported, so theft requires the device.
- **Proof of possession of a specific device.** Attestation lets a relying party verify that a key is hardware-protected, which software alone cannot prove.

What they do not solve: biometrics cannot be revoked or kept secret (faces are public, fingerprints are left on surfaces), and hardware does not stop malware that already controls an unlocked device from *using* a key (Figure 9.3).

## 9.2 Foundations

### 9.2.1 Where this sits

<!-- html-figure: ch09-where -->
<!-- static-only -->
![Figure 9.0 — Where biometrics and hardware-backed keys sit in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Person; Authenticator; Device platform; Browser or app; Workforce IdP (C-01); Customer IdP (C-03); MFA, passkeys (C-08); APIs.
<!-- /static-only -->

*Figure 9.0 — Where biometrics and hardware-backed keys sit in the authentication architecture (CD-3).*

Figure 9.0 highlights the left-hand side of the authentication architecture, inside the user's device. The **authenticator** in this chapter is a key pair generated inside secure hardware on the **device platform** — a TPM on Windows laptops, the Secure Enclave on Apple devices, StrongBox or the TEE on Android — unlocked by a biometric or PIN that is matched on the device and never leaves it (Sections 9.4.2, 9.4.6). What crosses to the rest of Enterprise One is never the biometric: it is a signature, and at enrolment an attestation statement chaining to the manufacturer or to the FIDO Metadata Service (Section 9.5.1). For the workforce, the verifier is the workforce IdP C-01 with Windows Hello for Business or platform passkeys through MFA and passkey services C-08 (Chapter 8); for customers, the customer IdP C-03 verifies passkeys, and the payments API verifies the mobile app's transaction-signing key across TB-3 (Section 9.5.2; AF-05, AZ-11; Chapters 15, 20). Server-side keys live in HSM/KMS C-26 behind TB-9 (Chapters 4A, 35); biometric identity proofing at enrolment is Chapter 11's separate processing activity.

### 9.2.2 Before you read

- **Chapter 4A** — key pairs, signatures and certificates; attestation is a certificate chain.
- **Chapter 5** — what counts as a factor; a biometric is "something you are" but only as part of multi-factor.
- **Chapter 8** — passkeys; this chapter explains what protects the passkey's private key on the device.

### 9.2.3 Key terms

| Term | Meaning |
|---|---|
| Template | Features extracted from enrolment samples; compared with a probe at each use |
| FMR / FNMR | False match and false non-match rates of the comparator |
| PAD | Presentation attack detection (liveness) |
| TEE / secure element | Isolated execution mode of the main processor / separate tamper-resistant chip |
| Key attestation | Hardware-signed statement that a key is hardware-resident and non-exportable |

*Table 9.1 — Key terms — Biometrics and Hardware-Backed Authentication.*

## 9.3 Mental models

### 9.3.1 A biometric is a local gate, not a secret

Faces are public and fingerprints are left on glasses. What makes biometrics safe is where they are checked: on the device, inside a secure environment, unlocking a key that never leaves it.

**Rule:** never send biometric samples or templates to a server for routine authentication.

### 9.3.2 One threshold, two errors — and attacks are a third axis

Raising the threshold trades false matches for false non-matches. Spoofs are neither; they are defeated by liveness and a secure sensor path.

**Rule:** judge a biometric system by FMR *and* spoof acceptance, never by FMR alone.

### 9.3.3 Hardware changes theft into misuse

A copied key works anywhere for ever; a hardware key can only be misused on the device while the attacker controls it.

**Rule:** make keys non-exportable and bind every use to user verification.

### 9.3.4 Trust what you can attest

Non-exportability is only useful to a server if it can be proven. Attestation records where a key lives; authorisation can then depend on it.

**Rule:** store each key's attested security level and let high-value actions require the stronger levels.

## 9.4 Mechanics

### 9.4.1 Modalities

| Modality | How it is captured | Strengths | Weaknesses |
|---|---|---|---|
| Fingerprint | Capacitive, optical or ultrasonic sensor | Mature, small sensors, works offline | Latent prints can be lifted to make spoofs; wet, worn or injured fingers fail |
| Face | RGB camera, or infrared camera with depth (structured light or time-of-flight) | No contact, fast | 2D RGB-only systems are easily spoofed by photos; twins and siblings; lighting |
| Iris | Near-infrared camera | High distinctiveness, stable over life | Specialised camera, user co-operation, contact lenses and printed-iris attacks |

*Table 9.2 — Modalities.*

Vendor figures show the scale of differences. Apple publishes the probability that a random person could unlock a device as 1 in 50,000 for Touch ID and 1 in 1,000,000 for Face ID with a single enrolment, with a passcode required after five unsuccessful match attempts (current *Apple Platform Security* guide, "less than 1 in 50, 000" and "less than 1 in 1 million", the latter also for Optic ID). These are zero-effort impostor rates; they say nothing about deliberate spoofs.

### 9.4.2 Templates and match-on-device

Enrolment captures several samples and stores a **template**: features extracted from the samples, not the image. Templates are still personal data, because they can be linked across systems and, for some algorithms, partly inverted. Three rules follow:

1. **Store templates on the device, inside the secure environment, encrypted under a key the main operating system cannot read.** This is what Apple, Android Class 3 and Windows Hello do.
2. **Compare on the device** and release only a decision. The relying party receives a signature and the UV flag, never biometric data (Chapter 8).
3. **Avoid central biometric databases for authentication.** A central store of templates is a high-value breach target, and a biometric cannot be reissued after a breach. Template protection schemes (ISO/IEC 24745:2022) make stored templates renewable and unlinkable where central storage is unavoidable, such as identity proofing (Chapter 11).

Figure 9.1 follows one passkey sign-in through a match-on-device pipeline.

<!-- html-figure: ch09-pipeline -->
<!-- static-only -->
*Figure 9.1 — Match-on-device biometric verification unlocking a passkey. Interactive in the HTML edition.*

| Step | Where | What happens |
|---|---|---|
| 1 Present | User, sensor | The authenticator prompts for user verification; the user touches the sensor or looks at the camera |
| 2 Capture and liveness | Sensor → secure environment | Sample captured; presentation attack detection rejects artefacts; the sensor path bypasses the main OS |
| 3 Feature extraction | Secure environment | The sample becomes a probe feature vector; the raw image is discarded |
| 4 Compare | Secure environment | Probe compared with the encrypted enrolled template; similarity score against a threshold |
| 5 Decide and count | Secure environment | A match authorises one key use; repeated failures lock biometrics and require the PIN |
| 6 Sign | Secure environment → OS | The non-exportable key signs the WebAuthn data with UV=1 |
| 7 Verify | Relying party | Signature verified with the stored public key; no biometric data is received |
<!-- /static-only -->

### 9.4.3 Errors and the threshold

A comparison yields a score; the system accepts if the score is at or above a threshold. ISO/IEC 19795-1 defines the core metrics (cited by FIDO):

- **FMR (false match rate):** the proportion of zero-effort impostor comparisons wrongly declared a match. **FNMR (false non-match rate):** the proportion of genuine comparisons wrongly rejected.
- **FAR and FRR** are the same ideas measured over whole transactions, including retries and capture failures; **FTE** is the failure-to-enrol rate.
- **EER (equal error rate)** is the point where FMR equals FNMR; useful for comparing algorithms, not for setting policy.

Raising the threshold lowers FMR and raises FNMR. No threshold removes both errors, and FMR does not measure attacks at all: a spoof is not a zero-effort impostor. Figure 9.2 makes the trade-off visible with an illustrative model.

<!-- html-figure: ch09-threshold -->
<!-- static-only -->
*Figure 9.2 — Threshold trade-off with an illustrative model (impostor scores N(30, 8), genuine N(75, 8), presentation attacks N(58, 10)). Interactive in the HTML edition.*

| Threshold | False match rate | False non-match rate | Spoofs accepted |
|---|---|---|---|
| 50 | 1 in 160 | 0.09% | 79% |
| 60 | 1 in 11,300 | 3.0% | 42% |
| 65 | 1 in 165,000 | 10.6% | 24% |
| 70 | 1 in 3,500,000 | 26.6% | 12% |
<!-- /static-only -->

The spoof rate is the point of the figure: a threshold strict enough for a false match rate better than 1 in a million still accepts many good spoofs in this model. Spoof resistance comes from presentation attack detection, not from the matcher.

### 9.4.4 Liveness and presentation attack detection

A **presentation attack** puts an artefact in front of the sensor: a printed photo, a screen replay, a silicone mask, a moulded fingerprint. **Presentation attack detection (PAD)**, also called liveness detection, looks for signs of a live person: depth and infrared response for faces, attention (eyes open and looking), skin texture and blood flow, sub-surface sensing for fingerprints. ISO/IEC 30107-3 defines how PAD is tested, with **APCER** (attack presentations wrongly classified as bona fide) and **BPCER** (bona fide presentations wrongly classified as attacks) for the PAD subsystem, and **IAPAR** (impostor attack presentation accept rate) for the whole system (ISO/IEC 30107-3:2023).

An **injection attack** bypasses the sensor and feeds synthetic data, such as a deepfake video stream, into the pipeline through a virtual camera or a compromised driver. It matters most for remote identity verification on general-purpose devices (Chapter 11). For device unlock, the defence is architectural: a secure sensor path into the secure environment. FIDO's biometric requirements added deepfake video to presentation attack testing in 2023 and injection attack testing for remote face verification in the Version 5.0 review draft of September 2026.

### 9.4.5 Certification and policy thresholds

| Scheme | What it sets | Values (as published) |
|---|---|---|
| NIST SP 800-63B-4 (July 2025), §3.2.3 | Biometrics only as part of MFA with a physical authenticator; matcher accuracy; PAD; attempt limits | FMR 1 in 10,000 or better for all demographic groups (SHALL); PAD SHALL for face and SHOULD for fingerprint and iris, with IAPAR below 0.07 (SHOULD); no more than 5 consecutive failed attempts, or 10 with conforming PAD, and an overall limit of 50, or 100 with PAD (SHALL); performance tested to ISO/IEC 19795-1, with sex and skin tone among the demographic categories |
| Android CDD biometric classes | Strength classes for device biometrics | Class 3: spoof acceptance (SAR) ≤ 7% across Level A species, FAR 1 in 50,000, FRR 10%, may release Keystore auth-bound keys, fallback to PIN within 72 h. Class 2: SAR up to 20%, cannot release Keystore keys. Class 1: no app API |
| FIDO Biometric Component Certification | Lab-tested FAR, FRR and IAPAR at four BioLevels | Requirements v4.1 (final, Jan 2025), upper bound of an 80% confidence interval: FAR below 1 in 100 at BioLevels 1 and 1+, below 1 in 10,000 at 2 and 2+; FRR below 7% at 1 and 2, below 5% at 1+ and 2+; IAPAR at most 15% at 1 and 1+, at most 7% at 2 and 2+. The results feed FIDO authenticator certification. v5.0 (review draft, Sep 2026) aligns with SP 800-63-4 |

*Table 9.3 — Certification and policy thresholds.*

For architects the practical rule is: on Android, require **Class 3 (BIOMETRIC_STRONG)** before a biometric may unlock a key; on any platform, bind the key's use to user verification in hardware, not to an app-level "biometric succeeded" callback, which malware can fake.

### 9.4.6 Hardware that holds keys

| Hardware | What it is | Typical use |
|---|---|---|
| **TEE** (trusted execution environment) | An isolated execution mode of the main processor (for example Arm TrustZone) running a small trusted OS | Android Keystore default, biometric matching, DRM |
| **Secure element** | A separate tamper-resistant chip with its own processor and storage | Android StrongBox, payment cards, eSIM, security keys |
| **Secure Enclave** | Apple's isolated security subsystem with its own boot and memory protection | Face ID and Touch ID templates, passkey and keychain keys |
| **TPM** | A standardised security chip or firmware function (TCG TPM 2.0) with key hierarchies, platform measurement (PCRs) and attestation | Windows Hello for Business keys, BitLocker, device health and identity |
| **Hardware security key / smart card** | A separate, portable authenticator (FIDO2, PIV) | Phishing-resistant AAL3 sign-in, administrators |
| **HSM** | A server-side, network-attached or cloud hardware module, typically FIPS 140-3 validated | CA keys, token-signing keys, payment keys (Chapter 4A) |

*Table 9.4 — Hardware that holds keys.*

What they share is **non-exportability**: the private key is generated inside the boundary and the API offers *use* (sign, decrypt, unwrap) but not *read*. What differs is the strength of the boundary (a TEE shares the main processor; a secure element resists physical attack better) and who the attacker is (device malware, a thief with the device, an insider with server access). Figure 9.3 compares them from the point of view of malware on the device.

<!-- html-figure: ch09-keys -->
<!-- static-only -->
*Figure 9.3 — Key storage locations and what device malware can do. Interactive in the HTML edition.*

| Location | Can malware copy the key? | Can malware use the key? | Proof of location |
|---|---|---|---|
| Software file | Yes, once, for ever | Yes | None |
| OS keystore (TEE) | No | Yes, while it controls the device, unless use is bound to user verification | Platform key attestation |
| Secure element / TPM / Secure Enclave | No; also resists many physical attacks | Yes, within policy (PIN, biometric, usage limits) | TPM attestation, Android key attestation |
| Roaming security key | No | Only with a touch (and PIN) per operation | FIDO attestation (AAGUID, MDS) |
<!-- /static-only -->

The central lesson of Figure 9.3: hardware turns a **remote, permanent** compromise (a stolen key) into a **local, temporary** one (misuse while the attacker controls the device). Binding each key use to user verification, and to a physical touch for security keys, narrows the window further.

## 9.5 End-to-end flows

### 9.5.1 Key attestation

Non-exportability is only useful to a relying party if it can be proven. **Key attestation** does this: the hardware signs a statement about a newly generated key (its public key, that it is hardware-resident and non-exportable, and its usage policy) with an attestation key whose certificate chains to the manufacturer. Figure 9.4 shows the generic flow; Android key attestation, TPM attestation for Windows Hello for Business and FIDO attestation all follow this shape; each platform's formats and roots differ.

```mermaid
sequenceDiagram
    autonumber
    participant App as App or OS
    participant HW as Secure hardware (TPM / StrongBox / SE)
    participant S as Enterprise One server
    participant M as Manufacturer roots (or FIDO MDS)
    S->>App: enrolment challenge (nonce)
    App->>HW: generate key pair, non-exportable, use requires user verification
    HW->>HW: create key inside the boundary
    HW-->>App: public key + attestation signed by attestation key (includes nonce, key properties)
    App-->>S: public key + attestation + certificate chain
    S->>M: validate chain to a trusted root, check revocation and status
    S->>S: check nonce, non-exportable, user-verification policy, security level
    S->>S: bind public key to the user and device, record security level
```
<!-- html-figure: ch09-mmd-1 -->

*Figure 9.4 — Hardware key enrolment with attestation. The server stores the public key only after it has checked the attested properties.*

Attestation has limits. It proves properties of the key at creation, not the current health of the device; certificate chains and roots must be maintained; and leaked or vulnerable attestation keys happen, which is why status lists (FIDO MDS, vendor revocation lists) must be checked. It also has a privacy cost: attestation can identify the device model, so consumer services usually do not require it (Chapter 8).

### 9.5.2 Approving a payment with a hardware-bound app key: a complete walkthrough

The customer mobile app's transaction-signing key (Section 9.8.1) from enrolment to a payment approval, with the component that acts at each step (flows AF-04, AF-05; decision AZ-11).

1. **Enrolment challenge.** After an AAL2 sign-in with her passkey (Chapter 8, Section 8.5.3), the app asks Enterprise One's enrolment endpoint behind the customer IdP C-03 for an enrolment challenge (a nonce).
2. **Key generation in hardware.** The app asks the Android Keystore to generate a P-256 key pair in StrongBox, with key use bound to user verification and Class 3 biometrics, and with the nonce as the attestation challenge (Figure 9.4). The private key is created inside the secure element and cannot be read out.
3. **Attestation.** The Keystore returns the public key and an attestation certificate chain whose leaf states the key's properties — hardware-backed at StrongBox level, user-authentication required, the challenge — signed by an attestation key chaining to Google's root.
4. **Server verification.** Enterprise One's server validates the chain to the root, checks the revocation status list, confirms the nonce, the security level and the user-verification requirement, then binds the public key to her account and this device and records the security level (Section 9.8.2). A device offering only a TEE would be accepted with the lower level recorded; software-only keys are refused.
5. **The payment.** Weeks later she pays 2,400 EUR to a new payee. The app shows payee and amount and asks for her fingerprint. The sensor's match-on-device pipeline compares the sample with her enrolled template inside the secure environment (Section 9.4.2); a match unlocks one use of the key.
6. **Signing over the transaction.** The secure element signs a structure containing the payee, the amount and a server-issued transaction challenge. This binding of the approval to the transaction is the dynamic linking required for EU strong customer authentication (Section 9.8.1).
7. **Verification and decision.** The payments API receives the payment request with her access token and the signature. It verifies the signature with the enrolled public key, and checks that payee, amount and challenge in the signed structure match the payment it is about to execute. Its authorization decision (AZ-11, Chapter 27) uses the result as evidence of transaction-bound customer authentication; because every payment needs an AAL2 authentication no older than five minutes (Section 7.8.1), it also requires a fresh passkey assertion through RFC 9470 step-up at C-03 (Chapter 7).
8. **Records.** The API logs the payment with the key identifier, its recorded security level and the step-up result; the logging pipeline C-38 delivers it to SIEM/ITDR C-29. No biometric data appears anywhere outside the phone.

**Failure branch 1 — malware on an unlocked phone.** A banking trojan with accessibility permissions runs on her phone. It cannot extract the key (step 2 made that impossible), but it can do what she can do while the phone is unlocked: it overlays the payment screen, shows her the payee she intended, and submits a different payee for signing at step 6. Her fingerprint unlocks a signature over the attacker's payee. The server's check at step 7 passes, because the signed data matches the submitted payment. Hardware turned theft into misuse but did not prevent misuse (Section 9.3.3). The remaining defences are outside the device: the step-up passkey assertion (which the trojan can also request, but which C-05 can score), payee-risk scoring at the API, a notification to her other channels, and, for the highest values, approval on a second device the malware does not control (CIBA, Chapter 20).

**Failure branch 2 — weak hardware or a weak gate.** On a low-end device with only Class 2 biometrics, step 2 fails: the app requires Class 3 for keys that release payment approvals (Section 9.7.1), so it does not create the key, and the customer is directed to the approval route Enterprise One offers for devices without it — the exclusion cost that Section 9.7.1 records. If a vendor later reports a flaw in that device's TEE, Enterprise One finds the affected keys from the stored attestation data and requires re-enrolment (Section 9.8.2).

## 9.6 Failure modes

### 9.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Biometric lockout | Wet fingers, masks, injuries, ageing | Users fall back to PIN; frustration | Fallback PIN of adequate strength; re-enrolment |
| Demographic performance gaps | Training data imbalance | Some groups rejected more often | Require vendor demographic testing; monitor rejection rates |
| TPM or firmware vulnerability | Vendor flaw in key generation or isolation | Keys on affected models weak or extractable | Track advisories; identify models from stored attestation; force re-enrolment |
| Attestation root rotation or revocation | Vendor changes roots, revokes a batch | Enrolments fail or bad keys accepted | Scheduled root and status-list refresh |
| Device replacement | New phone, new laptop | Device-bound keys lost | Second credential; smooth re-enrolment path |
| StrongBox unavailable | Many devices only have a TEE | App fails if StrongBox is mandatory | Fallback to TEE with a recorded lower security level |

*Table 9.5 — Operational failure modes — Biometrics and Hardware-Backed Authentication.*

### 9.6.2 Common mistakes

- Treating "biometric succeeded" in app code as authentication, without binding a hardware key to it.
- Sending biometric samples or templates to a server for routine authentication.
- Accepting Android Class 2 or Class 1 biometrics for keys that authorise payments.
- Quoting FMR as if it measured spoof resistance.
- Storing app keys in files or shared preferences instead of the platform keystore.
- Requiring attestation but never checking revocation or status lists.
- Forgetting the fallback: if a PIN or passcode unlocks the same key, its strength bounds the system.

## 9.7 Trade-offs

### 9.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Local gesture | Biometric · PIN · both | Biometric for convenience with PIN fallback; PIN-only security keys for administrators | Biometric hardware cost; inclusion |
| Key storage | TEE · secure element/StrongBox · TPM · security key | SE/TPM for payment approval; security keys for AAL3 | Device coverage; hardware cost |
| Require attestation | Yes · no | Yes for workforce and customer app keys that authorise payments; no for consumer passkeys | Root maintenance; privacy (model identification) |
| Android biometric class | Class 3 only · Class 2 allowed | Class 3 for anything that releases keys | Excludes some low-end devices |
| Central biometric storage | Never · only for proofing with template protection | Never for authentication | Central templates are a permanent breach liability |

*Table 9.6 — Design decisions — Biometrics and Hardware-Backed Authentication.*

### 9.7.2 When not to use it

Biometrics and secure hardware make strong keys usable; they are the wrong choice, or not enough, in these situations:

- **A biometric as a secret, or matched on a server, for routine authentication.** Faces are public and fingerprints are left on every surface; a template database cannot be rotated after a breach. Use the biometric only as a local gate to a hardware key (match-on-device), and keep templates off Enterprise One's servers (Section 9.8.1). Server-side biometric matching belongs only to identity proofing, with template protection and its own legal basis (Chapter 11).
- **"Biometric succeeded" as an authentication result in app code.** A boolean from a local API can be hooked on a rooted device. Bind the biometric to a key whose use requires user verification and verify the key's signature server-side (Section 9.6.2).
- **Hardware keys as the defence against malware on an unlocked device.** Non-exportability turns theft into misuse; it does not stop malware that drives the app or the browser while the user is present (Figure 9.3). Where that threat matters — high-value payments — confirm on a second channel the malware does not control (CIBA on a separate device, Chapter 20) and limit what one approval can authorize.
- **Attestation for consumer passkeys, or as proof of device health.** It excludes synced passkeys and reveals device models; and it proves properties at key creation, not now. Require it only for keys that authorize payments or for managed workforce keys, and use device posture for current health (Chapter 31A).
- **A biometric gate where coercion is the threat.** A biometric can be applied without the holder's cooperation; for administrators' security keys Enterprise One uses PIN-only (Section 9.7.1).
- **Biometrics as the only path.** Injuries, disabilities, masks and demographic performance gaps exclude people; always offer a PIN of adequate strength — and remember that the PIN's strength then bounds the system (Section 9.6.2).

## 9.8 Production reality

### 9.8.1 Architecture at Enterprise One

- **Workforce (C-01, TB-2W).** Windows devices use Windows Hello for Business with keys in the TPM and face or fingerprint as the local gesture; macOS devices use platform passkeys in the Secure Enclave. Biometric matching stays on the device; Enterprise One never stores employee biometric templates.
- **Privileged and AZ-13 approvals (TB-8).** Device-bound FIDO2 security keys with PIN (Chapter 8). Biometric security keys are allowed only with a FIDO-certified biometric component; the PIN remains the fallback.
- **Customer mobile app (C-03, TB-2C).** At enrolment the app creates a device-bound key pair in the Secure Enclave (iOS) or Android Keystore, preferring StrongBox, with use bound to user verification; on Android it requires Class 3 biometrics. The key's attestation is verified server-side and its security level recorded. The key signs payment approvals over the payee and amount, so the approval is bound to the transaction (the "dynamic linking" required for EU payment strong customer authentication under Delegated Regulation (EU) 2018/389). Every payment and payee change (flow AF-05) requires the app-key signature over the transaction *and* a passkey assertion no older than five minutes (Section 7.8.1).
- **Server keys (C-26, TB-9).** Payment keys stay in HSMs, and token-signing keys sign in custody wherever the product allows it; the Keycloak issuers' key store is the recorded exception, with its compensating controls (Table 4A.6).
- **Privacy.** Biometric data is special-category personal data under GDPR Article 9; keeping it on the device keeps it out of Enterprise One's processing. Biometric identity proofing (Chapter 11) is a separate processing activity with its own legal basis.

### 9.8.2 Operations and monitoring

Track the security level of enrolled keys by population (software, TEE, StrongBox/SE, TPM, security key), attestation failures, Class 3 availability on customer Android devices, biometric lockouts that fall back to PIN, and vendor advisories for sensors, TEEs, TPM firmware and attestation keys. Plan the response to an attestation-key compromise: identify affected models through stored attestation data and require re-enrolment.

## 9.9 Security

| Threat | Control | Residual risk |
|---|---|---|
| Spoof (photo, mask, artificial finger) | PAD tested to ISO/IEC 30107-3 or FIDO; Android Class 3; attempt limits then PIN | Good spoofs against weaker sensors |
| Injection of synthetic samples | Secure sensor path into the TEE/SE; on-device matching | Higher on general-purpose cameras (Chapter 11) |
| Zero-effort impostor (family member) | FMR requirement; device PIN | Twins, siblings, children (vendors warn) |
| Coerced or unconscious user | Attention detection for face; lockdown modes; transaction limits | Real; biometrics are easier to compel than PINs in some jurisdictions |
| Template theft from a server | No central templates; template protection where unavoidable | Biometrics cannot be reissued |
| Malware copies the key | Non-exportable hardware keys, attested | None for copying |
| Malware uses the key on the device | UV-bound key use; per-transaction signing showing payee and amount; security keys need a touch | Session-level misuse remains (Chapter 10) |
| App-level biometric bypass (hooked callback) | Bind cryptographic key use to biometric success in hardware, not to an app flag | — |
| Vulnerable or leaked attestation keys | Check MDS and vendor status; revoke affected models | Window before disclosure |

*Table 9.7 — Threats and controls — Biometrics and Hardware-Backed Authentication.*

## 9.10 Practice

### 9.10.1 Practical implementation

There is no lab for this chapter. Implementation guidance for the patterns above:

- **Android:** generate keys with `setUserAuthenticationRequired(true)`, prefer `setIsStrongBoxBacked(true)` with a fallback to the TEE, request an attestation challenge, and use `BiometricPrompt` with `BIOMETRIC_STRONG` and a `CryptoObject` so that the biometric unlocks the specific key; `setAttestationChallenge` requests key attestation, and `setUserAuthenticationParameters` replaces the deprecated validity-duration setter from API level 30.
- **iOS:** create keys in the Secure Enclave with an access control requiring biometry or the device passcode, and use App Attest or DeviceCheck where app integrity matters (check current Apple documentation).
- **Windows:** enrol Windows Hello for Business with TPM-backed keys, and require hardware (TPM) protection of the keys through device-management policy (check current Microsoft documentation).
- **Server side:** store each key with its attested security level, and make authorisation decisions (Chapter 7 step-up, AZ-13) depend on that level.

### 9.10.2 Exercises

1. Using Figure 9.2, choose a threshold that meets an FMR of 1 in 10,000. What FNMR results, and how many genuine customers per million sign-ins are rejected at the first attempt?
2. For the Enterprise One customer app, write the server-side policy that maps attested key security level (software, TEE, StrongBox/Secure Enclave) to the payment amounts each may approve.
3. A vendor announces that an attestation key for one phone model has leaked. List the steps from detection to completed re-enrolment, using only data Enterprise One stores at enrolment (Figure 9.4).
4. Compare a FIDO2 security key with a fingerprint sensor and one with PIN only, against the threats in Section 9.9. Which would you issue to administrators, and why?
5. Draft the privacy notice paragraph explaining why Enterprise One never receives customers' biometric data during sign-in.

### 9.10.3 Investigation

Find a published attack on a consumer biometric system (for example a research demonstration of fingerprint spoofing from a photograph, or a 2D face-unlock bypass). Classify it as a presentation or injection attack, identify which certification metric (FMR, SAR/IAPAR) would have predicted it, and state which architectural control in Section 9.4.2 would have contained it.

### 9.10.4 Architecture challenge

Enterprise One's customer app must approve payments up to 100,000 EUR (illustrative) on phones ranging from flagships to five-year-old budget Android devices. Design the key-storage and biometric policy per device capability (StrongBox, TEE-only, no Class 3 biometrics), the attestation checks, the per-level payment limits, and the experience for customers whose devices qualify only for the lowest level.

### 9.10.5 Review questions

1. What is the difference between verification and identification, and which does device unlock use?
2. Why does a low FMR not imply resistance to presentation attacks?
3. What does a TEE protect against that a software key store does not, and what does a secure element add?
4. What does key attestation prove, and what does it not prove?
5. Why does hardware turn key theft from a remote, permanent compromise into a local, temporary one?
6. What do Android Class 3 biometrics allow that Class 2 biometrics do not?

## Key takeaways

- A biometric is a local gate in front of a key, not a secret; match on the device and never send it to a server.
- The threshold trades false matches against false non-matches; spoof resistance comes from PAD and a secure sensor path.
- Hardware non-exportability stops key copying; user verification and touch requirements limit key misuse.
- Attestation proves where a key lives; record the security level and use it in authorisation.
- The weakest fallback (PIN, passcode, recovery) sets the real strength of the system.

## Further reading

- NIST SP 800-63B-4, §3.2.3 *Use of Biometrics* — the normative accuracy, PAD and attempt-limit requirements summarized in Section 9.4.5.
- Android Open Source Project, *Measure biometric unlock security* — how spoof and impostor acceptance are measured and what each class may unlock.
- FIDO Alliance, *Biometrics Requirements* v4.1 — the test protocol behind certified biometric components.

## Official references

- NIST SP 800-63B-4, *Digital Identity Guidelines: Authentication and Authenticator Management*, July 2025 [NIST-SP-800-63B-4].
- ISO/IEC 19795-1:2021, *Biometric performance testing and reporting — Part 1: Principles and framework* [ISO-19795-1].
- ISO/IEC 30107-3:2023, *Biometric presentation attack detection — Part 3: Testing and reporting* [ISO-30107-3].
- ISO/IEC 24745:2022, *Biometric information protection* [ISO-24745].
- FIDO Alliance, *Biometrics Requirements* v4.1 (Jan 2025) and v5.0 review draft (Sep 2026) [FIDO-BIOREQ].
- Android Open Source Project, *Measure biometric unlock security* and the Android Compatibility Definition Document [AOSP-BIOMETRIC].
- Apple, *Apple Platform Security* (Face ID and Touch ID security) [APPLE-PLATSEC].
- Trusted Computing Group, *TPM 2.0 Library Specification*, Version 185, March 2026 [TCG-TPM2-LIB].
- Commission Delegated Regulation (EU) 2018/389 (RTS on strong customer authentication) [EU-2018-389].
- GDPR, Regulation (EU) 2016/679, Article 9 [GDPR].
