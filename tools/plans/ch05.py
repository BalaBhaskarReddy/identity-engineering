PLAN = {
 "file": "chapters/part-02-authentication/ch05-authentication-fundamentals.md",
 "ch": "5", "version": "0.2.0", "status": "TECHNICAL REVIEW",
 "front": ["5.1", "5.2"], "back": ["5.13", "5.14"],
 "parts": [
  ["5.3", "5.4"],
  ["NEW:found", "5.5"],
  ["NEW:models"],
  ["5.6:intro", "5.6.1", "5.6.2", "5.6.3", "5.6.4"],
  ["5.6.5", "NEW:flow"],
  ["5.6.6", "NEW:fail", "5.10"],
  ["NEW:trade", "5.6.7"],
  ["5.7", "5.9"],
  ["5.8="],
  ["5.11", "NEW:practice", "5.12"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 2** — the difference between identification, authentication and authorization, and the three assurance dimensions (IAL, AAL, FAL).
- **Chapter 4A** — hashes, MACs and signatures, which every authenticator in this part relies on.
""",
"models": """
### Authentication is evidence, not identity

Authentication produces evidence that the claimant controls an authenticator bound to an account. It does not establish who the person is (that was proofing, Chapter 11) or what they may do (authorization, Part IV).

**Rule:** every authentication decision should be traceable to *which authenticator* produced *which evidence* at *what assurance*.

### Factors are about independence

Two factors count only when compromising one does not compromise the other. A password and an SMS code typed into the same phishing page fall together.

**Rule:** count factors by how an attacker would have to steal them, not by how many prompts the user sees.

### Phishing resistance is a property of the protocol

A method is phishing-resistant when the verifier, not the user, binds the response to the genuine site — through origin binding (WebAuthn) or channel binding (client certificates).

**Rule:** if the user can be tricked into handing over the response, the method is not phishing-resistant, whatever its number of factors.

### Assurance is a ceiling, not a guarantee

An AAL says the strongest assurance an authenticator combination *can* support. A sloppy session, recovery or fallback path drags the effective level down.

**Rule:** the effective assurance of an account equals its weakest path to an authenticated session.
""",
"flow": """
### A sign-in, end to end

A customer opens Enterprise One's app and signs in: the relying party redirects to the customer IdP (C-03); the IdP looks up the account, offers the strongest enrolled authenticator first (a passkey), falls back to password plus OTP only if needed, records the method and resulting AAL, and issues an assertion carrying `acr` and `amr` (Chapter 16). The relying party creates its session (Chapter 10) and later demands step-up when a payment exceeds the AAL it holds (Chapter 7). Each later chapter of Part II zooms into one box of this flow.
""",
"fail": """
### Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Lockout storms | Fixed lockout after N failures, attacked at scale | Legitimate users locked out (denial of service) | Throttling with backoff instead of hard lockout (Chapter 6) |
| Authenticator outage | SMS gateway, push service or IdP unavailable | Nobody can complete MFA | Second authenticator type; documented break-glass for staff |
| Clock skew | Devices or servers drift | OTP and assertion validation fails | NTP everywhere; small validation windows |
| Silent downgrade | Fallback offered whenever the strong method fails | Users routinely sign in at a lower AAL | Record the method used; alert on downgrade rates; step-up for sensitive actions |
| Inaccessible methods | Users without smartphones, with disabilities | Exclusion, help-desk load, unsafe workarounds | Offer at least two accessible methods per assurance level |
""",
"trade": """
### Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Primary method | Passkeys · password + MFA · federated sign-in | Passkeys for new deployments; federation when another IdP owns the user | Migration effort; dependency on the federating IdP |
| Target AAL per application | AAL1 · AAL2 · AAL3 | From the risk assessment (Chapter 2): AAL2 for most fintech user access, AAL3 for administration and high-value approval | Friction and hardware cost rise with level |
| Phishing resistance | Required · preferred | Required for staff and administrators now; for customers as passkey coverage allows | Users without capable devices need a path |
| Fallback methods | Few, strong · many, convenient | Few, and step-up-protected | Support load |
| Build vs buy the authentication service | IdP product · in-house | Product, with configuration as code (Chapter 4) | Vendor lock-in |
""",
"practice": """
### Investigation

Pick one public account-takeover incident in which MFA was in place (for example the 2022 Uber breach after MFA push fatigue). Identify the authenticator types involved, which factor fell first, and the earliest point at which a phishing-resistant method or a different fallback policy would have stopped the attack.

### Architecture challenge

Enterprise One must offer sign-in to three populations — retail customers (many on older Android phones), corporate treasury users approving payments, and contractors without company devices. Define for each the authenticator combinations offered, the AAL reached, the fallback and its protection, and the evidence you would show an auditor that the effective assurance matches the target.
""",
 },
}
