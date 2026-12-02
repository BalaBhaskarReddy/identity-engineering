---
chapter: "8"
title: "FIDO2, WebAuthn, CTAP and Passkeys"
part: "II"
status: COMPLETE
version: 0.3.2
standards_checked: 2026-11-13
depth: Focused
omitted_template_sections:
  - "Platform-authenticator internals (secure enclaves, TPMs, biometric matching): Chapter 9"
  - "Account recovery when every passkey is lost: Chapter 11"
  - "CTAP wire-level commands and transports in depth: summarised only; the CTAP specification is the reference"
  - "Production deployment and scalability: Chapters 57 and 60"
enterprise_one_elements: [C-01, C-03, C-05, C-08, AZ-13, TB-2W, TB-2C, TB-8, C-04, C-38, C-29, AF-01, AF-04, AF-05]
labs: ["04"]
code: [labs/lab-04-webauthn-rp/src/webauthn_rp.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.3.0 retrofits the editorial rules of 2026-11-23 (Section 8.2.1 Where this sits with Figure 8.0 (CD-3); new Section 8.5.3 flagship walkthrough FS-02 (passkey sign-in) with phishing and recovery-takeover failure branches; Section 8.7.3 When not to use it with the passkeys-are-not-magic correction; Foundations subsections renumbered; 0.2.1 archived in archive/ch08-v0.2.1-rules/)"
---

# Chapter 8 — FIDO2, WebAuthn, CTAP and Passkeys

## Chapter overview

Chapters 6 and 7 ended on the same problem: passwords, one-time codes and push approvals can all be relayed by a real-time phishing proxy, because the user, not the protocol, decides where the secret goes. FIDO2 removes that decision. The authenticator signs a challenge with a key pair created for one relying party, and the browser, not the user, tells the authenticator which site is asking. A look-alike domain cannot obtain a usable signature.

FIDO2 is two specifications: the W3C **Web Authentication (WebAuthn)** API between a web page and the browser, and the FIDO Alliance **Client to Authenticator Protocol (CTAP)** between the browser or operating system and an authenticator. **Passkeys** are FIDO credentials used as a primary sign-in method, either synced across a user's devices by a credential provider or bound to one device. This chapter explains the architecture, both ceremonies, the checks a relying party must make, attestation, the passkey lifecycle and the changes in WebAuthn Level 3. Lab 04 implements the relying-party checks against a software authenticator.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the roles of relying party, client (browser or platform) and authenticator, and which specification governs each interface.
2. Walk through the registration and authentication ceremonies and list every check the relying party performs.
3. Explain why origin binding and the RP ID make WebAuthn phishing-resistant, and what related origin requests change.
4. Decide when to request attestation and how the FIDO Metadata Service is used.
5. Distinguish synced from device-bound passkeys using the backup flags, and set policy for each at AAL2 and AAL3.
6. Plan the passkey lifecycle: enrolment, multiple credentials, credential exchange between providers, revocation and recovery.

## 8.1 Why

### 8.1.1 Historical background

The FIDO Alliance was formed in July 2012 and launched publicly in February 2013 to replace shared secrets with public-key authentication. Its first specifications were UAF, for passwordless sign-in on phones, and U2F, for USB and NFC security keys used as a second factor. U2F proved the core idea at scale: an origin-bound key pair defeats phishing. In 2019 the W3C published WebAuthn Level 1 as a Recommendation, and the FIDO Alliance published CTAP2; together they are FIDO2, and U2F survives as CTAP1 for older keys. Level 2 followed in 2021. From 2022 the major platform vendors began syncing FIDO credentials through their account systems and adopted the name *passkey*. **WebAuthn Level 3 became a W3C Recommendation on 25 August 2026**.

### 8.1.2 Problems being solved

- **Phishing and real-time relay.** The signature covers data that the browser fills in, including the origin, so a relay site gets a signature its relying party will reject (Section 8.4.3).
- **Server-side secret theft.** The relying party stores only public keys. A database breach yields nothing an attacker can replay.
- **Credential reuse.** Each relying party gets a fresh key pair; there is nothing to stuff.
- **Usability.** A passkey sign-in is one gesture (a fingerprint, face or device PIN), and synced passkeys follow the user to a new device.

What FIDO2 does *not* solve: account recovery, malware on an unlocked device that drives the browser, session theft after sign-in (Chapter 10) and identity proofing (Chapter 11).

## 8.2 Foundations

### 8.2.1 Where this sits

<!-- html-figure: ch08-where -->
<!-- static-only -->
![Figure 8.0 — Where FIDO2, WebAuthn and passkeys sit in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Person; Authenticator; Device platform; Browser or app; MFA, passkeys (C-08); Workforce IdP (C-01); Customer IdP (C-03); Credential store (C-04).
<!-- /static-only -->

*Figure 8.0 — Where FIDO2, WebAuthn and passkeys sit in the authentication architecture (CD-3).*

Figure 8.0 highlights the four places a passkey touches. The **authenticator** — a platform authenticator in the phone or laptop, or a roaming security key — holds the private key and performs user verification on the **device platform**, whose credential provider may sync the key through the user's platform account (Section 8.4.6; Chapter 9 for the hardware). The **browser or app** is the WebAuthn client: it enforces the RP ID against the page origin and writes the origin into `clientDataJSON` (Section 8.4.3). The **verifier** is MFA and passkey services C-08 acting for the workforce IdP C-01 (device-bound passkeys and security keys, TB-2W and TB-8) or the customer IdP C-03 (synced passkeys, TB-2C), with public keys and credential metadata kept in the customer identity store C-04 for customers. What crosses each boundary is precise: options with a single-use challenge from C-08 to the browser, an assertion (authenticator data, client data, signature) back, and — once verified — `acr` and `amr` in the ID token that C-01 or C-03 issues to relying parties (Chapter 16). Upstream, the passkey was bound at enrolment and is replaced through recovery (Chapter 11); downstream, the session that the sign-in creates is Chapter 10's concern, and the risk engine C-05 (Chapter 7) still scores every ceremony.

### 8.2.2 Before you read

- **Chapter 4A** — public-key signatures, ECDSA and why a private key that never leaves a device is the foundation of phishing resistance.
- **Chapter 5** — authenticator types, factors and assurance levels (AAL); passkeys are evaluated against them.
- **Chapter 7** — why OTP and push approvals can be relayed by a phishing proxy; this chapter is the answer.

### 8.2.3 Key terms

| Term | Meaning |
|---|---|
| Relying party (RP) | The website or application that registers and verifies credentials |
| RP ID | The domain a credential is scoped to; the browser enforces it |
| Authenticator | Hardware or software that creates keys and signs; platform (built in) or roaming (separate) |
| Ceremony | WebAuthn's name for registration (`create`) and authentication (`get`) |
| Passkey | A FIDO credential used as a primary sign-in method; synced or device-bound |
| Attestation | A signed statement about the authenticator's make and model |

*Table 8.1 — Key terms — FIDO2, WebAuthn, CTAP and Passkeys.*

## 8.3 Mental models

### 8.3.1 The browser is the notary

The user cannot be trusted to recognise a fake site; the browser can. It writes the real origin into `clientDataJSON` and refuses RP IDs that do not belong to the page, and the authenticator signs over a hash of that data. A phishing page cannot obtain a signature that names the genuine origin.

**Rule:** phishing resistance exists only if the relying party checks the origin and RP ID hash on every response.

### 8.3.2 One key pair per site, public half only on the server

Each registration creates a fresh key pair for one RP ID. The server stores a public key that is useless to a thief; there is no shared secret to breach, reuse or stuff into another site.

**Rule:** a database of WebAuthn public keys is not a credential store worth stealing — protect the accounts' *recovery* paths instead.

### 8.3.3 The gesture unlocks; the key authenticates

The fingerprint, face or PIN is checked locally by the authenticator and only sets the UV flag. What the server verifies is the signature (Chapter 9 develops this).

**Rule:** require `userVerification` and check the UV flag where two factors are needed; never ask for biometric data.

### 8.3.4 Where the key lives decides recovery and assurance

Synced passkeys survive device loss but depend on the provider's account security; device-bound keys cannot be copied but are lost with the device. The backup flags tell the server which it has.

**Rule:** synced for everyday AAL2 sign-in, device-bound hardware for AAL3 and administrators.

## 8.4 Mechanics

### 8.4.1 Architecture

Three parties take part. The **relying party** (RP) is the web application and its server. The **client** is the browser or operating system that implements the WebAuthn API. The **authenticator** creates and holds the keys. It is a **platform authenticator** if built into the device (for example a phone's secure hardware) or a **roaming authenticator** if separate (a USB, NFC or BLE security key, or a phone reached over the *hybrid* transport, which uses a QR code and a Bluetooth proximity check).

The page calls `navigator.credentials.create()` to register and `navigator.credentials.get()` to authenticate. The client checks that the RP ID is valid for the page's origin, builds `clientDataJSON`, hashes it, and passes the hash and the RP ID to the authenticator over CTAP or an internal platform API. The authenticator asks the user for a gesture, signs, and returns.

### 8.4.2 Public-key credentials and authenticator data

A WebAuthn credential is a key pair plus a **credential ID**, scoped to one RP ID. Every response carries **authenticator data**, a byte string that the authenticator signs:

| Bytes | Field | Meaning |
|---|---|---|
| 32 | `rpIdHash` | SHA-256 of the RP ID the authenticator used |
| 1 | `flags` | bit 0 UP (user present), bit 2 UV (user verified), bit 3 BE (backup eligible), bit 4 BS (backed up), bit 6 AT (attested credential data), bit 7 ED (extensions) |
| 4 | `signCount` | Signature counter, big-endian; may be 0 |
| var | attested credential data | Registration only: AAGUID (16), credential ID length (2), credential ID, public key as a COSE key |

*Table 8.2 — Public-key credentials and authenticator data.*

The public key is encoded in CBOR as a COSE key; for ES256 it has `kty` 2 (EC2), `alg` −7 and `crv` 1 (P-256). Lab 04 contains a minimal CBOR encoder and decoder that handles these structures.

### 8.4.3 Origin binding and the RP ID

The RP ID is a domain, by default the page's effective domain, and may be any registrable suffix of it: a page on `login.bank.example` may use RP ID `bank.example` but not `example`. The browser enforces this before the authenticator is involved, and the authenticator only offers credentials created for that RP ID. The browser also writes the page's actual origin into `clientDataJSON`, which is covered by the signature through its hash.

A phishing page on `bank-example.test` therefore fails twice: the browser will not let it use RP ID `bank.example`, so no credential is offered; and even an attacker who relays genuine options cannot change the origin the victim's browser reports. The relying party's check of `origin` against its own list is what turns this into phishing resistance; a relying party that skips it loses the property. Lab 04 tests both refusals.

**Related origin requests**, added in Level 3, let one RP ID be used from origins that are not under it, for example country domains of one brand. The relying party publishes a JSON document at `https://<rp-id>/.well-known/webauthn` whose `origins` member lists the allowed origins, served over HTTPS as `application/json`; a supporting browser fetches it before allowing the call. The relying party must then add those origins to its own allowed list.

### 8.4.4 Relying-party verification

For authentication the relying party must, in order: look up the credential and confirm it belongs to the user being authenticated; parse `clientDataJSON` and check `type` is `webauthn.get`, the challenge matches one it issued and has not been used, and the origin is one it expects; check `rpIdHash` equals SHA-256 of its RP ID; check UP is set, and UV if its policy requires it; verify the signature over `authenticatorData ‖ SHA-256(clientDataJSON)` with the stored public key; and update the signature counter. Listing 8.1 is the Lab 04 implementation; the shared checks are in `_client_data` and `_auth_data`.

*Listing 8.1 — Assertion verification (excerpt of `labs/lab-04-webauthn-rp/src/webauthn_rp.py`; Python 3.13; teaching code, ES256 only)*

```python
def finish_authentication(self, resp: dict) -> str:
    cd, user = self._client_data(resp["clientDataJSON"], "webauthn.get")
    cred = self.creds.get(resp["id"])
    if cred is None or cred.user != user:
        raise CeremonyError("unknown credential for this user")
    flags, count = self._auth_data(resp["authenticatorData"])
    try:
        cred.public_key.verify(resp["signature"], resp["authenticatorData"] + hashlib.sha256(resp["clientDataJSON"]).digest(),
                               ec.ECDSA(hashes.SHA256()))
    except InvalidSignature as exc:
        raise CeremonyError("signature invalid") from exc
    if count or cred.sign_count:                                     # counters in use
        if count <= cred.sign_count:
            self.warnings.append(f"signature counter did not increase for {b64u(resp['id'])}: possible cloned authenticator")
        cred.sign_count = max(count, cred.sign_count)
    cred.backed_up = bool(flags & BS)
    return user
```

**Signature counters.** A device-bound authenticator that keeps a counter increments it on each use; a value that does not increase suggests a cloned authenticator. Synced passkeys commonly report 0, because several devices share the key; a relying party must not treat a zero counter as a clone signal. Lab 04 records a warning rather than refusing, leaving the decision to policy.

### 8.4.5 Attestation and the FIDO Metadata Service

At registration the authenticator may prove its make and model with an **attestation statement**, signed by a key certified by the manufacturer. The relying party chooses with the `attestation` option: `none` (the default), `indirect`, `direct` or `enterprise`. Level 3 defines the formats `packed`, `tpm`, `android-key`, `android-safetynet`, `fido-u2f`, `apple` (Apple Anonymous), `none` and `compound`. The authenticator's model is identified by its **AAGUID**.

The **FIDO Metadata Service** (MDS) publishes a signed list of authenticator models with their certification level, attestation root certificates and status reports, including compromise notices. A relying party that must restrict authenticators (for example to certified hardware keys for administrators) requests attestation, validates the chain against MDS roots, and checks the model's status.

For consumer sign-in, attestation is usually counter-productive: synced passkeys typically return no attestation, and requiring it excludes users without improving phishing resistance. Request attestation only where a policy depends on the authenticator model.

### 8.4.6 Synced and device-bound passkeys

The backup flags in authenticator data tell the relying party what kind of credential it holds:

| BE | BS | Meaning |
|---|---|---|
| 0 | 0 | Device-bound: the key cannot leave the authenticator |
| 1 | 0 | Backup-eligible but not yet backed up |
| 1 | 1 | Synced: the key is backed up by a credential provider |
| 0 | 1 | Invalid; the relying party must reject it |

*Table 8.3 — Synced and device-bound passkeys.*

BE is fixed when the credential is created; BS can change, so the relying party should update it on each sign-in. Lab 04 stores both and checks the invalid combination.

**Policy.** Under NIST SP 800-63B-4 syncable authenticators can satisfy AAL2, while AAL3 requires a non-exportable key and syncable authenticators SHALL NOT be used there. In practice: synced passkeys are acceptable for customer and general workforce sign-in (Enterprise One nonetheless issues device-bound passkeys on managed devices to its workforce, Section 8.8.1); device-bound hardware security keys for privileged administration and transactions that require AAL3.

### 8.4.7 WebAuthn Level 3 changes

Beyond related origins, backup flags and the Signal API, Level 3 adds: **hints** (`security-key`, `client-device`, `hybrid`) that let the relying party suggest a user interface; JSON helpers (`parseCreationOptionsFromJSON`, `parseRequestOptionsFromJSON`, `toJSON`) that remove hand-written base64url conversion; `getClientCapabilities()` to discover what the client supports; and conditional mediation for registration, which lets a browser create a passkey automatically after a password sign-in.

## 8.5 End-to-end flows

### 8.5.1 The ceremonies

Figure 8.1 shows both ceremonies with a single-use challenge in each.

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    participant B as Browser (client)
    participant A as Authenticator
    participant RP as Relying party server
    Note over U,RP: Registration
    RP->>B: options: challenge, rp.id, user.id, pubKeyCredParams, authenticatorSelection
    B->>B: check rp.id is valid for the page origin
    B->>A: create(clientDataHash, rpId, user, algorithms)
    A->>U: gesture (PIN or biometric if UV)
    A->>A: generate key pair scoped to rpId
    A-->>B: attestationObject (authData + attStmt)
    B-->>RP: clientDataJSON (type create, challenge, origin) + attestationObject
    RP->>RP: verify type, challenge, origin, rpIdHash, flags, algorithm, attestation, then store public key
    Note over U,RP: Authentication
    RP->>B: options: challenge, rpId, allowCredentials (optional), userVerification
    B->>A: get(clientDataHash, rpId)
    A->>U: gesture
    A-->>B: authenticatorData + signature over authData ‖ clientDataHash
    B-->>RP: clientDataJSON (type get) + authenticatorData + signature + credential id
    RP->>RP: verify type, challenge, origin, rpIdHash, UP/UV, signature, counter, then sign in
```
<!-- html-figure: ch08-mmd-1 -->

*Figure 8.1 — WebAuthn registration and authentication ceremonies. Each challenge is generated by the relying party, stored server-side and accepted once.*

During **registration** the relying party sends `PublicKeyCredentialCreationOptions`: a random challenge, its RP ID and name, a stable opaque `user.id` (not an e-mail address), the acceptable algorithms, `excludeCredentials` to prevent registering the same authenticator twice, and `authenticatorSelection`, which can require a discoverable credential (`residentKey`) and user verification (`userVerification`). During **authentication** it sends a challenge and optionally `allowCredentials`; leaving that list empty asks for a **discoverable credential**, so the user need not type a username first.

### 8.5.2 The passkey lifecycle

- **Enrolment.** Offer passkey creation after a successful sign-in, and again when the user signs in on a new device. Let users register several credentials and name them.
- **Discovery.** Conditional mediation (`mediation: "conditional"` with an input marked `autocomplete="username webauthn"`) shows available passkeys in the browser's autofill, so passkeys and passwords can coexist during migration.
- **Revocation.** A user must be able to list and delete credentials. The **Signal API** in Level 3 lets the relying party tell the credential provider that a credential is unknown or that a user's details changed, so stale passkeys disappear from the user's device; its methods are `signalUnknownCredential`, `signalAllAcceptedCredentials` and `signalCurrentUserDetails`.
- **Credential exchange.** Moving passkeys between providers is standardised by the FIDO Alliance: the **Credential Exchange Format (CXF)** v1.0 is a Proposed Standard (errata published 9 March 2026), while the **Credential Exchange Protocol (CXP)**, which encrypts the transfer, is still a Working Draft. Current transfers are therefore local, on-device exports between providers that implement CXF.
- **Recovery.** Synced passkeys survive device loss if the provider account is recovered; device-bound keys do not. Require at least two credentials for administrators, and design the recovery path as carefully as sign-in (Chapter 11), because a weak recovery path becomes the easiest attack.

### 8.5.3 Flagship scenario FS-02 — passkey sign-in: a complete walkthrough

This is the book's reference walkthrough of a passkey sign-in (flagship scenario FS-02); Chapter 16 extends it into the full OpenID Connect sign-in. A customer signs in to Enterprise One's web banking with a synced passkey (flow AF-04). Each step names the component that acts, the data that crosses, the check made and what is recorded.

1. **The relying party starts.** The banking site has no session for her. It redirects the browser to the customer IdP C-03 with an OpenID Connect authorization request (PKCE challenge, `state`, `nonce`; Chapters 13, 16). Nothing about passkeys happens at the site itself: the site will rely on C-03's assertion.
2. **Options with a challenge.** C-03's sign-in page at `login.enterprise-one.example` loads. Keycloak's WebAuthn Passwordless Authenticator (C-08, Section 8.8.1) generates a random challenge, stores it server-side for single use with an expiry of a few minutes, and returns options: the challenge, RP ID `enterprise-one.example`, `userVerification: "required"` and an empty `allowCredentials`, asking for a discoverable credential. The page calls `navigator.credentials.get()` with `mediation: "conditional"` on a username field marked `autocomplete="username webauthn"` (Section 8.5.2).
3. **The browser enforces the RP ID.** The browser checks that `enterprise-one.example` is a registrable suffix of the page's origin — it is — and offers the passkeys it holds for that RP ID in the field's autofill list. No credential for any other RP ID is offered (Section 8.4.3).
4. **User verification and signing.** She picks her passkey. The platform authenticator on her phone asks for her fingerprint (user verification; the biometric never leaves the device, Chapter 9) and signs `authenticatorData ‖ SHA-256(clientDataJSON)` with the private key. `clientDataJSON`, written by the browser, contains `type: "webauthn.get"`, the challenge and the origin `https://login.enterprise-one.example`; `authenticatorData` contains the RP ID hash, the flags (UP, UV, BE and BS set) and a signature counter of 0, as synced passkeys commonly report (Section 8.4.2).
5. **The assertion crosses.** The browser posts the credential ID, `clientDataJSON`, `authenticatorData`, the signature and the user handle (the opaque `user.id` set at registration) to C-03.
6. **Verification at C-08**, in the order of Section 8.4.4: the credential ID is found in the customer identity store C-04 and belongs to the user the handle names; `type` is `webauthn.get`; the challenge is the one issued in step 2 and unused — it is now marked used; the origin is on C-03's allowed list; the RP ID hash matches; UP and UV are set, as policy requires; the signature verifies with the stored public key; the counter is 0 and was 0, so no clone warning is raised; BS is updated in C-04.
7. **Assurance and risk.** The risk engine C-05 scores the context (known device, usual network). C-03 classifies the result as AAL2 — a syncable multi-factor cryptographic authenticator (Figure 5.1) — and records the event: subject, credential ID, BE/BS, user verification, risk score, time.
8. **Session and assertion.** C-03 creates its single-sign-on session and redirects back to the site with an authorization code. The site redeems the code with its PKCE verifier and receives an ID token whose `acr` is Enterprise One's AAL2 value, `amr` lists the methods, and `auth_time` records the moment of step 4 (Chapter 16). It validates the token and creates its own session (Chapter 10).
9. **Audit.** C-03's authentication event, the site's session creation and the token issuance reach SIEM/ITDR C-29 through the logging pipeline C-38 with a shared correlation identifier.

*Workforce variant.* An employee's sign-in to the workforce IdP C-01 follows the same ceremony with a **device-bound** passkey in the managed laptop's platform authenticator (BE not set; AAL2 by Enterprise One policy). For a payment approval at or above the AZ-13 threshold, C-01 runs a second ceremony with a FIPS-validated security key whose attestation was checked against the AAGUID allow-list at registration — AAL3.

**Failure branch 1 — the phishing page.** A text message sends her to `enterprise-one-login.test`, which relays C-03's real options. At step 3 her browser refuses to use RP ID `enterprise-one.example` from that origin, so no passkey is offered. If the attacker instead asks for a credential under its own RP ID, she has none to offer; and if an attacker relays a genuine assertion from some other path, the origin inside `clientDataJSON` is the attacker's, and step 6 rejects it. The rejection is logged with the origin, which tells C-29 where the phishing site is. This is the property that one-time codes lack (Chapter 7).

**Failure branch 2 — takeover through the platform account.** An attacker takes over her platform account through *its* recovery process (for example after a SIM swap that delivers an SMS recovery code). Her synced passkey now appears on the attacker's phone. Steps 2–6 succeed: the signature is valid, the flags are the same, the counter is 0 — cryptographically, it is her passkey, because it is. Nothing in WebAuthn can tell the difference. What remains is outside the ceremony: C-05 sees a new device and network at step 7 and can require an additional check; adding a payee triggers a notification to her registered channels (Chapter 7); and a passkey registration or sign-in from a new device shortly after unusual account activity is a detection rule at C-29. The same outcome follows if the attacker defeats *Enterprise One's* recovery and registers a passkey of their own — which is why registrations immediately after a recovery raise an alert (Section 8.8.1). Section 8.7.3 draws the conclusion: passkeys move the weakest point to recovery and to the custody of the sync account; they do not remove it.

## 8.6 Failure modes

### 8.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| RP ID changed or set too narrowly | Domain migration, regional host chosen as RP ID | Every existing credential stops working | Choose the registrable parent domain; use related origins for other domains |
| Origin list incomplete | New front-end host, mobile app wrapper, port in development | Valid users rejected with origin errors | Origins in configuration under change control; alert on origin-failure spikes |
| Challenge store loss or clock-based expiry too short | Stateless servers, cache eviction, slow users | Ceremonies fail intermittently | Server-side challenge store with a generous expiry (minutes) and single use |
| Provider outage or account lock (synced passkeys) | Credential provider unavailable, user locked out of provider account | User cannot sign in on new devices | Second credential of another kind; recovery path (Chapter 11) |
| Lost device-bound key | Only one hardware key registered | Account recovery event | Require two credentials for administrators |
| Attestation root or MDS change | Vendor rotates roots; model marked compromised | Registrations rejected or unsafe models accepted | Scheduled MDS refresh; alert on status changes |
| Counter false alarms | Synced passkeys report 0; buggy authenticators | Users blocked as "cloned" | Warn, don't block, when counters are zero or regress on synced credentials |

*Table 8.4 — Operational failure modes — FIDO2, WebAuthn, CTAP and Passkeys.*

### 8.6.2 Common mistakes

- Not checking `origin`, or accepting any origin containing the brand name.
- Reusing challenges, or generating them on the client.
- Using an e-mail address or username as `user.id`.
- Choosing an RP ID that later has to change (for example a regional host name).
- Requiring attestation for consumers, which blocks synced passkeys.
- Treating a zero signature counter as cloning.
- Leaving a password-plus-SMS fallback that phishers simply select.
- Allowing only one credential per account.

## 8.7 Trade-offs

### 8.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Credential type | Synced passkey · device-bound platform key · roaming security key | Synced for consumers and general staff; device-bound or security key for AAL3, admins, payment approval | Synced depends on provider security; hardware keys cost money and logistics |
| User verification | `required` · `preferred` · `discouraged` | `required` when the passkey replaces password + MFA | Users without a screen lock cannot register |
| Attestation | `none` · `direct`/`enterprise` with MDS | `none` for consumers; attestation only where policy depends on the model (managed keys) | Attestation excludes synced passkeys and adds root maintenance |
| Discoverable credentials | Required · not required | Required for usernameless sign-in and conditional mediation | Uses authenticator storage (limited on some security keys) |
| Passwords during migration | Keep with passkeys preferred · remove | Keep until passkey coverage is high; step-up-protect the fallback | The fallback remains phishable |
| Library vs own code | Maintained RP library · hand-written | Always a maintained library in production (Lab 04 is teaching code) | Dependency to keep current |

*Table 8.5 — Design decisions — FIDO2, WebAuthn, CTAP and Passkeys.*

### 8.7.2 Comparison with alternatives

Against **OTP and push** (Chapter 7), passkeys remove relay phishing and shared secrets. Against **smart cards/PIV**, they need no middleware and work on phones, but give less issuer control. Against **mutual TLS client certificates**, they are scoped per site and unlock per use, while certificates remain better for machines (Chapter 31).

### 8.7.3 When not to use it

Passkeys are the best general-purpose authenticator available for people, and Enterprise One's default. They are also oversold. The common misconception first, then the situations where they are the wrong tool.

**Passkeys are not magic.** Four limits remain, and each has been the route of real account takeovers of other authenticators:

1. **Recovery is the real authenticator.** A user who loses every device goes to recovery. If recovery is an email link, an SMS code or a help-desk call, the attacker attacks that, adds a passkey of their own, and the phishing resistance of the original passkey is irrelevant (Chapter 11). Enterprise One alerts on passkey registration immediately after a recovery (Section 8.8.1) for this reason.
2. **Synced-credential custody moves to the platform account.** A synced passkey is as safe as the Apple, Google, Microsoft or password-manager account that syncs it, and that account's own recovery process. Taking over the platform account delivers the passkey — with BE and BS set and a zero counter, indistinguishable at the verifier from the user's own device (Section 8.5.3, failure branch 2). This is why synced passkeys are limited to AAL2 and why Enterprise One requires device-bound keys for AAL3.
3. **Device and ecosystem limits.** Shared and kiosk devices, old phones, users without a screen lock, users who move between ecosystems, and accessibility needs all produce cases where a passkey is unavailable at the moment it is needed. Each such case needs a designed fallback, and every fallback is phishable unless it is another passkey or a security key.
4. **The session is not protected.** A passkey ends at sign-in. Malware on an unlocked device can drive the browser, and a stolen session cookie needs no passkey at all (Chapter 10, device-bound sessions).

**When not to use them:**

- **AAL3, privileged administration and high-value approval with synced passkeys.** Syncable authenticators are not permitted at AAL3; use device-bound security keys with attestation checked against an AAGUID allow-list (Section 8.8.1), and register two.
- **Attestation for consumer passkeys.** Requiring it blocks synced passkeys and adds root maintenance without improving phishing resistance; use `attestation: none` for consumers and keep attestation for managed keys (Section 8.4.5).
- **Machines, services and agents.** WebAuthn needs a user gesture and a browser or platform client; a workload "passkey" becomes a key in a file. Use mutual TLS, workload identity or Private Key JWT (Chapters 30–34).
- **Removing the password before recovery and coverage are ready.** Turning off the fallback while recovery still ends in an email link only moves the attack (Section 8.7.1, migration row). Measure passkey coverage and recovery quality per population first.
- **Hand-written relying-party code in production.** The verification order of Section 8.4.4 has many easy-to-miss steps; Lab 04 is teaching code. Use a maintained library.

## 8.8 Production reality

### 8.8.1 Architecture at Enterprise One

- **Workforce (C-01, TB-2W).** Device-bound passkeys in the platform authenticator of managed devices for all staff (Appendix A, §5), replacing push approval as the default. Payment approval at or above 25,000 EUR (AZ-13, illustrative threshold) and privileged administration (TB-8) require **device-bound FIPS-validated security keys** with `enterprise` or `direct` attestation checked against an allow-list of AAGUIDs. Every administrator holds two keys.
- **Customers (C-03, TB-2C).** Keycloak's *WebAuthn Passwordless Authenticator*, configured by the realm's *WebAuthn Passwordless Policy*, with RP ID `enterprise-one.example`, `attestation: none`, UV required, synced passkeys accepted at AAL2. Passwords remain for customers without passkeys during migration, with conditional mediation offering passkeys first. The step-up of Chapter 7 (RFC 9470) asks for a passkey assertion with UV.
- **Origins.** Customer sign-in is served only from origins under the RP ID; the country brand sites use related origin requests rather than separate RP IDs, so one passkey works across them.
- **Monitoring (C-05, C-08).** Log credential registration, deletion, BE/BS changes and counter warnings; alert on registrations immediately after a recovery.

### 8.8.2 Operations and monitoring

Track passkey adoption by population, the share of sign-ins still using fallbacks, registration and deletion rates, counter warnings, and MDS status changes for allowed AAGUIDs. Keep RP ID and origin lists in configuration under change control: changing the RP ID orphans every existing credential.

## 8.9 Security

| Threat | Control | Residual risk |
|---|---|---|
| Phishing / adversary-in-the-middle relay | Origin and RP ID checks (Lab 04) | None for the ceremony itself; the downgrade path (password, SMS) remains |
| Downgrade to a weaker method | Remove or step-up-protect fallbacks; tell users passkey accounts never ask for codes | Recovery channels |
| Replay of an assertion | Single-use, short-lived server-side challenges | None if challenges are enforced |
| Cloned device-bound key | Counter check; attestation for high-assurance keys | Synced passkeys give no counter signal |
| Provider account takeover (synced passkeys) | Provider's own MFA; AAL3 uses device-bound keys | Depends on the provider |
| Malware on an unlocked device | Device posture (Chapters 31A and 40), short sessions, step-up for high-value actions | Real |
| Session theft after sign-in | Chapter 10 controls | Real |
| Weak recovery replacing passkeys | Recovery as strong as enrolment (Chapter 11) | Design-dependent |

*Table 8.6 — Threats and controls — FIDO2, WebAuthn, CTAP and Passkeys.*

## 8.10 Practice

### 8.10.1 Practical implementation: Lab 04

Lab 04 (`labs/lab-04-webauthn-rp/`) contains a `RelyingParty` with the checks of Section 8.4.4 and a `SoftAuthenticator` that plays browser and authenticator, producing real ES256 signatures and CBOR structures. Its 14 tests cover a successful ceremony, a look-alike origin, cross-RP scoping, an RP ID hash mismatch, challenge reuse, ceremony-type confusion, missing UV, a flag changed after signing, a counter regression, synced versus device-bound flags and an assertion for another user. Run `make test`. The recorded deviation: the plan used a Java library with a browser; this version is Python so each check is visible.

### 8.10.2 Exercises

1. Extend Lab 04 to reject registrations whose AAGUID is not on an allow-list, and explain why `none` attestation zeroes it.
2. Add an `excludeCredentials` check so the same authenticator cannot register twice for one user.
3. Write the `/.well-known/webauthn` document for two Enterprise One country domains (illustrative names) and the RP-side origin list that matches it.
4. Port Listing 8.1 to Java with java-webauthn-server or webauthn4j, and compare which checks the library performs for you.
5. Draft the customer recovery policy for a user who has lost all passkeys (prepares Chapter 11).

### 8.10.3 Investigation

Take a recent adversary-in-the-middle phishing kit write-up (for example a vendor analysis of an Evilginx-style campaign against Microsoft 365). Trace each step of the attack and mark the exact WebAuthn check from Section 8.4.4 that would stop it if the victim used a passkey — and the step at which the attacker would instead try to downgrade the victim to a password or OTP fallback.

### 8.10.4 Architecture challenge

Enterprise One acquires a bank with its own customer domain (`bank-two.example`, illustrative) and 400,000 customers who already use passkeys registered there. Design how customers of both banks sign in to one platform within a year without re-registering: RP IDs, related origin requests, account linking, the fallback for customers whose browsers do not support related origins, and the communication plan. State what you would measure to decide when the old domain can be retired.

### 8.10.5 Review questions

1. Which party decides the origin written into `clientDataJSON`, and why does that matter?
2. Why can a page on `login.bank.example` use RP ID `bank.example` but not `example`?
3. What do BE=1, BS=1 tell a relying party, and how should AAL3 policy react?
4. When is requesting attestation worthwhile, and when is it harmful?
5. Why does a synced passkey usually report a signature counter of 0?
6. What is the status of CXF and CXP, and what does it imply for moving passkeys between providers today?

## Key takeaways

- WebAuthn is phishing-resistant because the browser binds the signature to the origin and the RP ID, and the relying party checks both.
- The relying party stores only public keys; there is no shared secret to steal.
- Backup flags distinguish synced from device-bound credentials: synced for AAL2 convenience, device-bound hardware for AAL3.
- Attestation is a policy tool for managed authenticators, not a default.
- Passkeys are only as strong as the weakest remaining fallback and recovery path.

## Further reading

- W3C, *Web Authentication Level 3* — Sections 7.1–7.2 (the relying party's verification procedures) are the checklist Lab 04 implements.
- FIDO Alliance, *Passkeys* resources and the Credential Exchange Format — the provider-side view of synced credentials.
- NIST SP 800-63B-4, Appendix B — the requirements a sync fabric must meet for syncable authenticators at AAL2.

## Official references

- W3C, *Web Authentication: An API for accessing Public Key Credentials — Level 3*, Recommendation, 25 August 2026 [W3C-WEBAUTHN-3].
- FIDO Alliance, *Client to Authenticator Protocol (CTAP)* [FIDO-CTAP].
- FIDO Alliance, *FIDO Metadata Service* [FIDO-MDS].
- FIDO Alliance, *Credential Exchange Format* v1.0, Proposed Standard, and *Credential Exchange Protocol*, Working Draft [FIDO-CXF] [FIDO-CXP].
- RFC 9052, *CBOR Object Signing and Encryption (COSE): Structures and Process*; RFC 8949, *Concise Binary Object Representation (CBOR)* [RFC9052] [RFC8949].
- NIST SP 800-63B-4, *Digital Identity Guidelines: Authentication and Authenticator Management* [NIST-SP-800-63B-4].
