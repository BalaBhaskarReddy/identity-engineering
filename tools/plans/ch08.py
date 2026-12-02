PLAN = {
 "file": "chapters/part-02-authentication/ch08-fido2-webauthn-ctap-and-passkeys.md",
 "ch": "8", "version": "0.2.0", "status": "TECHNICAL REVIEW",
 "front": ["8.1", "8.2"], "back": ["8.13", "8.14"],
 "parts": [
  ["8.3", "8.4"],
  ["NEW:found"],
  ["NEW:models"],
  ["8.5:intro", "8.5.1", "8.5.2", "8.5.4", "8.5.5", "8.5.6", "8.5.7", "8.5.9"],
  ["8.5.3", "8.5.8"],
  ["NEW:fail", "8.10"],
  ["NEW:trade"],
  ["8.6", "8.9"],
  ["8.7="],
  ["8.8", "8.11", "NEW:practice", "8.12"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 4A** — public-key signatures, ECDSA and why a private key that never leaves a device is the foundation of phishing resistance.
- **Chapter 5** — authenticator types, factors and assurance levels (AAL); passkeys are evaluated against them.
- **Chapter 7** — why OTP and push approvals can be relayed by a phishing proxy; this chapter is the answer.

### Key terms

| Term | Meaning |
|---|---|
| Relying party (RP) | The website or application that registers and verifies credentials |
| RP ID | The domain a credential is scoped to; the browser enforces it |
| Authenticator | Hardware or software that creates keys and signs; platform (built in) or roaming (separate) |
| Ceremony | WebAuthn's name for registration (`create`) and authentication (`get`) |
| Passkey | A FIDO credential used as a primary sign-in method; synced or device-bound |
| Attestation | A signed statement about the authenticator's make and model |
""",
"models": """
### The browser is the notary

The user cannot be trusted to recognise a fake site; the browser can. It writes the real origin into `clientDataJSON` and refuses RP IDs that do not belong to the page, and the authenticator signs over a hash of that data. A phishing page cannot obtain a signature that names the genuine origin.

**Rule:** phishing resistance exists only if the relying party checks the origin and RP ID hash on every response.

### One key pair per site, public half only on the server

Each registration creates a fresh key pair for one RP ID. The server stores a public key that is useless to a thief; there is no shared secret to breach, reuse or stuff into another site.

**Rule:** a database of WebAuthn public keys is not a credential store worth stealing — protect the accounts' *recovery* paths instead.

### The gesture unlocks; the key authenticates

The fingerprint, face or PIN is checked locally by the authenticator and only sets the UV flag. What the server verifies is the signature (Chapter 9 develops this).

**Rule:** require `userVerification` and check the UV flag where two factors are needed; never ask for biometric data.

### Where the key lives decides recovery and assurance

Synced passkeys survive device loss but depend on the provider's account security; device-bound keys cannot be copied but are lost with the device. The backup flags tell the server which it has.

**Rule:** synced for everyday AAL2 sign-in, device-bound hardware for AAL3 and administrators.
""",
"fail": """
### Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| RP ID changed or set too narrowly | Domain migration, regional host chosen as RP ID | Every existing credential stops working | Choose the registrable parent domain; use related origins for other domains |
| Origin list incomplete | New front-end host, mobile app wrapper, port in development | Valid users rejected with origin errors | Origins in configuration under change control; alert on origin-failure spikes |
| Challenge store loss or clock-based expiry too short | Stateless servers, cache eviction, slow users | Ceremonies fail intermittently | Server-side challenge store with a generous expiry (minutes) and single use |
| Provider outage or account lock (synced passkeys) | Credential provider unavailable, user locked out of provider account | User cannot sign in on new devices | Second credential of another kind; recovery path (Chapter 11) |
| Lost device-bound key | Only one hardware key registered | Account recovery event | Require two credentials for administrators |
| Attestation root or MDS change | Vendor rotates roots; model marked compromised | Registrations rejected or unsafe models accepted | Scheduled MDS refresh; alert on status changes |
| Counter false alarms | Synced passkeys report 0; buggy authenticators | Users blocked as "cloned" | Warn, don't block, when counters are zero or regress on synced credentials |
""",
"trade": """
### Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Credential type | Synced passkey · device-bound platform key · roaming security key | Synced for consumers and general staff; device-bound or security key for AAL3, admins, payment approval | Synced depends on provider security; hardware keys cost money and logistics |
| User verification | `required` · `preferred` · `discouraged` | `required` when the passkey replaces password + MFA | Users without a screen lock cannot register |
| Attestation | `none` · `direct`/`enterprise` with MDS | `none` for consumers; attestation only where policy depends on the model (managed keys) | Attestation excludes synced passkeys and adds root maintenance |
| Discoverable credentials | Required · not required | Required for usernameless sign-in and conditional mediation | Uses authenticator storage (limited on some security keys) |
| Passwords during migration | Keep with passkeys preferred · remove | Keep until passkey coverage is high; step-up-protect the fallback | The fallback remains phishable |
| Library vs own code | Maintained RP library · hand-written | Always a maintained library in production (Lab 04 is teaching code) | Dependency to keep current |

### Comparison with alternatives

Against **OTP and push** (Chapter 7), passkeys remove relay phishing and shared secrets. Against **smart cards/PIV**, they need no middleware and work on phones, but give less issuer control. Against **mutual TLS client certificates**, they are scoped per site and unlock per use, while certificates remain better for machines (Chapter 31).
""",
"practice": """
### Investigation

Take a recent adversary-in-the-middle phishing kit write-up (for example a vendor analysis of an Evilginx-style campaign against Microsoft 365). Trace each step of the attack and mark the exact WebAuthn check from Section {{8.4.4}} that would stop it if the victim used a passkey — and the step at which the attacker would instead try to downgrade the victim to a password or OTP fallback.

### Architecture challenge

Enterprise One acquires a bank with its own customer domain (`bank-two.example`, illustrative) and 400,000 customers who already use passkeys registered there. Design how customers of both banks sign in to one platform within a year without re-registering: RP IDs, related origin requests, account linking, the fallback for customers whose browsers do not support related origins, and the communication plan. State what you would measure to decide when the old domain can be retired.
""",
 },
}
