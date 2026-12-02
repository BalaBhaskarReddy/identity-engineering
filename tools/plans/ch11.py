PLAN = {
 "file": "chapters/part-02-authentication/ch11-identity-proofing-enrollment-and-recovery.md",
 "ch": "11", "version": "0.2.0", "status": "TECHNICAL REVIEW",
 "front": ["11.1", "11.2"], "back": ["11.13", "11.14"],
 "parts": [
  ["11.3", "11.4"],
  ["NEW:found"],
  ["NEW:models"],
  ["11.5:intro", "11.5.1", "11.5.2", "11.5.3", "11.5.4"],
  ["11.5.6", "11.5.7", "11.5.8"],
  ["NEW:fail", "11.10"],
  ["NEW:trade"],
  ["11.5.5", "11.6", "11.9"],
  ["11.7="],
  ["11.8", "11.11", "NEW:practice", "11.12"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 2** — identity assurance (IAL, AAL, FAL) and the identity lifecycle.
- **Chapter 8** — passkeys; recovery must not undo their phishing resistance.
- **Chapter 9** — biometric metrics (FMR, FNMR, PAD), applied here to face matching against document portraits.

### Key terms

| Term | Meaning |
|---|---|
| Resolution, validation, verification | Unique identity found; evidence genuine; applicant is its owner |
| IAL | Identity assurance level (1–3) |
| Evidence strength | FAIR, STRONG, SUPERIOR under SP 800-63A-4 |
| Injection attack | Synthetic media fed into the capture pipeline, bypassing the camera |
| Trusted referee | Trained agent who handles applicants the standard process cannot |
| Recovery | Rebinding authenticators to an account after loss |
""",
"models": """
### Proofing is the root of every later authentication

Every sign-in proves "same person as enrolled"; only proofing proves "the person they claimed to be".

**Rule:** record how each account was proofed (IAL, pathway, evidence) and let high-value actions depend on it.

### Verify signatures, not pictures

Judging a photographed card and a selfie video is an arms race with generative AI; verifying an issuer's signature on wallet data is mathematics.

**Rule:** make signed digital evidence the first route and document flows the logged fallback.

### Recovery is authentication by another name

Whatever lets a user regain an account lets an attacker take it. The strength of an account is the strength of its weakest recovery path.

**Rule:** for passkey accounts, recover high-value users by repeated proofing, never by knowledge or a single phishable code.

### The help desk is a protocol with a human in it

A help-desk reset is a recovery method, and social engineering is its exploit.

**Rule:** no reset on caller knowledge alone — verified ID or call-back through a registered channel.
""",
"fail": """
### Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Vendor detector ageing | New deepfake and injection tools outpace a vendor's models | Fraud passes undetected | Contract for continuous testing (CEN/TS 18099, FIDO); multi-vendor option; monitor fraud outcomes |
| High false rejection | Poor lighting, worn documents, demographic gaps | Applicants abandon or flood referees | Retry guidance; trusted-referee capacity; demographic monitoring |
| Proofing-service outage | Vendor or wallet ecosystem unavailable | No onboarding | Fallback provider or deferred onboarding with limits |
| Recovery-channel failure | Old phone number, closed email account | Users cannot recover | Two recovery addresses, saved codes, re-proofing route |
| Notification fatigue | Many security notices | Users ignore the one that matters | Few, specific notifications with clear "not me" action |
| Retention breaches | Raw images kept longer than needed | Large privacy liability | Keep evidence references and outcomes; delete media per policy |
""",
"trade": """
### Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Evidence route | Wallet/mDL · document + selfie · in person | Wallet first (AMLR expects eID "wherever possible", draft RTS); documents as fallback | Wallet availability varies by country |
| Remote unattended vs attended | Automated · video agent | Automated with injection detection; attended for referrals and regulated V-CIP | Agent cost; scheduling |
| Vendor strategy | Single vendor · orchestration of several | Orchestration for large or multi-country onboarding | Integration and contract complexity |
| Recovery for high-value accounts | Codes · repeated proofing | Repeated proofing | Friction for genuine users |
| Cooling-off after recovery | None · hours · days | Days before payee changes and limit increases for high-value accounts | Customer complaints |
| Help-desk reset authority | Agent discretion · verified ID only | Verified ID or call-back only | Support time |
""",
"practice": """
### Investigation

Read the CISA/FBI Scattered Spider advisory (AA23-320A, updated July 2025). For each initial-access technique involving the help desk or MFA enrolment, identify the recovery or enrolment control from this chapter that would have stopped it, and the evidence an auditor would need to see that the control works.

### Architecture challenge

Enterprise One will accept EUDI Wallet PID for EU onboarding from 2027 while keeping document-and-selfie onboarding for customers without wallets. Design the onboarding service: evidence routing, vendor and wallet integrations, how the IAL, pathway and fallback reason are recorded for AMLA, how injection-attack signals feed fraud decisions, and how the same evidence supports later recovery by repeated proofing.
""",
 },
}
