PLAN = {
 "file": "chapters/part-02-authentication/ch07-multi-factor-and-adaptive-authentication.md",
 "ch": "7", "version": "0.2.0", "status": "TECHNICAL REVIEW",
 "front": ["7.1", "7.2"], "back": ["7.13", "7.14"],
 "parts": [
  ["7.3", "7.4"],
  ["NEW:found"],
  ["NEW:models"],
  ["7.5:intro", "7.5.1", "7.5.2", "7.5.3", "7.5.4"],
  ["7.5.5"],
  ["NEW:fail", "7.10"],
  ["NEW:trade"],
  ["7.6", "7.9"],
  ["7.7="],
  ["7.8", "7.11", "NEW:practice", "7.12"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 5** — factors, authenticator types and AAL.
- **Chapter 6** — passwords and throttling; MFA is usually added on top of a password.
- **Chapter 4A** — HMAC, which HOTP and TOTP are built on.

### Key terms

| Term | Meaning |
|---|---|
| OTP | One-time password: HOTP (counter-based, RFC 4226) or TOTP (time-based, RFC 6238) |
| Out-of-band | A second channel (SMS, voice, push) used to deliver or confirm a secret |
| Number matching | Push approval in which the user types a number shown on the sign-in screen |
| Step-up | Asking for stronger or fresher authentication for one sensitive action |
| `acr` / `max_age` | Requested authentication context class and maximum authentication age |
""",
"models": """
### A second factor that can be relayed is a speed bump

OTP codes and push approvals stop password reuse and spraying, but a real-time phishing proxy forwards them as fast as the user enters them.

**Rule:** treat OTP and push as protection against credential stuffing, not against phishing; plan the move to passkeys.

### The user is part of the protocol — design for tired users

Push fatigue works because approving is easier than thinking. Number matching, context (location, app) and caps on prompts move the decision back to the user's attention.

**Rule:** never let a single tap approve a sign-in the user did not start.

### Adaptive authentication decides *when*, not *whether*

Risk signals choose when to ask for more; they do not replace authentication. A model that can only lower friction becomes an attacker's target.

**Rule:** risk scores may add friction freely and remove it only within limits set by policy.

### Assurance belongs to the action, not the session

A session established at AAL2 an hour ago is not enough for a 50,000 EUR payment now. Step-up lets the API, which knows the action, demand what it needs.

**Rule:** APIs state the `acr` and `max_age` they require; clients obtain it; sessions do not imply it.
""",
"fail": """
### Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Push service outage | Vendor or mobile platform notification failure | Users cannot complete MFA | TOTP or passkey as second method |
| SMS delivery failure or delay | Carrier filtering, roaming, international routes | Codes expire before arrival; support spikes | Longer-lived alternative; move users off SMS |
| Clock drift on TOTP devices | Unsynchronised phones or hardware tokens | Valid codes rejected | ±1 step window; resynchronisation flow |
| Risk engine false positives | New device, travel, VPN egress | Legitimate users challenged or blocked | Tune with feedback; allow strong-auth override |
| Risk engine outage | Signal sources unavailable | Either everyone challenged or nobody | Defined fail-safe: default to step-up for sensitive actions only |
| Step-up loops | Client cannot satisfy the requested `acr`; IdP and API disagree on values | User stuck in redirects | Shared `acr` vocabulary; clear error after one attempt |
""",
"trade": """
### Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Second factor | Passkey · TOTP app · push with number matching · SMS | Passkeys first; TOTP or push as fallback; SMS only where nothing else is possible | Device requirements; SMS phishing and SIM-swap risk |
| Adaptive engine | Vendor risk engine · rules · none | Vendor or rules for large consumer populations | Opacity, false positives, privacy review |
| Step-up mechanism | RFC 9470 challenges · re-run authorization with `max_age` and `acr_values` · app-specific confirmations | RFC 9470 for APIs; re-authorization in browser apps | Client support for challenges |
| Remembered devices | Allowed with expiry · never | Allowed for low-risk actions with device binding | Stolen device or cookie risk (Chapter 10) |
| Transaction signing | Generic MFA · dynamic linking to amount and payee | Dynamic linking for payments (EU SCA) | Device integration (Chapter 9) |
""",
"practice": """
### Investigation

Reconstruct the September 2022 Uber intrusion from public reporting: repeated push prompts plus a message impersonating IT support. Map each step to a control in this chapter (number matching, prompt caps, phishing-resistant MFA) and decide which single control would have stopped it earliest.

### Architecture challenge

Design step-up across Enterprise One's corporate-banking API: which endpoints require which `acr` and `max_age`, how the API gateway (AP-03) emits RFC 9470 challenges, how the web BFF and mobile app satisfy them, and how you prevent a client from caching an old high-assurance token for later payments.
""",
 },
}
