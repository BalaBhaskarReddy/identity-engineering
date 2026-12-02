PLAN = {
 "file": "chapters/part-02-authentication/ch10-sessions-cookies-and-authentication-state.md",
 "ch": "10", "version": "0.2.0", "status": "TECHNICAL REVIEW",
 "front": ["10.1", "10.2"], "back": ["10.13", "10.14"],
 "parts": [
  ["10.3", "10.4"],
  ["NEW:found"],
  ["NEW:models"],
  ["10.5:intro", "10.5.1", "10.5.2", "10.5.3", "10.5.4", "10.5.5", "10.5.6"],
  ["10.5.7", "NEW:flow"],
  ["NEW:fail", "10.10"],
  ["NEW:trade"],
  ["10.6", "10.9"],
  ["10.7="],
  ["10.8", "10.11", "NEW:practice", "10.12"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 5** — assurance levels; session limits are set per AAL.
- **Chapter 8** — passkeys, which make the *login* phishing-resistant; this chapter protects what comes after it.
- **Chapter 9** — device keys in TPMs and secure enclaves, which device-bound sessions rely on.
- OAuth and OpenID Connect basics are introduced here only as far as needed; Chapters 13–16 cover them fully.

### Key terms

| Term | Meaning |
|---|---|
| Session | Server-side record that a user authenticated, referenced by a cookie |
| BFF | Backend for frontend: a server-side OAuth client that holds tokens for a browser app |
| Refresh-token rotation | Each refresh returns a new refresh token; reuse of an old one revokes the family |
| DBSC | Device Bound Session Credentials: short-lived cookies renewable only with a device key |
| Back-channel logout | IdP-to-RP server call that ends sessions without the browser |
| SSF / CAEP | OpenID Shared Signals Framework and its session-event profile |
""",
"models": """
### Authentication is a moment; the session is the asset

The sign-in lasts seconds; the session lasts hours. Attackers increasingly skip the login and steal its result.

**Rule:** protect the session with as much care as the login — lifetimes, binding and revocation.

### Bearer state works for whoever holds it

A cookie or bearer token proves nothing about who presents it. Binding to a device key turns "whoever holds it" into "whoever holds it *and* the key".

**Rule:** if state can be copied, assume it will be; shorten it, bind it, or keep it on the server.

### Secrets the page can read belong to every script on the page

Anything JavaScript can read, an XSS bug or a compromised library can send away.

**Rule:** keep tokens out of the browser for sensitive apps (BFF); give the browser only an HttpOnly cookie.

### Three layers, three lifetimes

IdP session, application session and tokens expire independently and must be revoked independently.

**Rule:** for every "user is disabled" event, name the mechanism that ends each layer — and its delay.
""",
"flow": """
### A day in a session

09:00 the customer signs in with a passkey through the BFF (Figure 10.1); the session is created at AAL2 and DBSC-bound in Chrome on Windows. 09:40 a payment above the AZ-13 threshold triggers step-up (Chapter 7). 10:45 the customer goes idle; at 11:45 the idle limit ends the session and the next request returns to sign-in. Meanwhile, an infostealer on a second, unmanaged laptop copied an older cookie; replayed from the attacker's machine it expires within minutes and cannot be refreshed (Figure 10.3). In the afternoon fraud operations disable the account; a CAEP `session-revoked` event ends every remaining session within the target window.
""",
"fail": """
### Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Session-store outage | Redis or database for sessions unavailable | Everyone signed out, or worse, checks skipped | Fail closed; replicated store; capacity for peak |
| Clock skew between servers | Idle and absolute limits computed on different clocks | Premature logouts or over-long sessions | NTP; compute limits on one authority |
| DBSC refresh failures | Unsupported hardware, TPM errors, network blips | Users bounced to sign-in | Graceful fallback to unbound sessions with tighter limits; monitor failure rate |
| Refresh-token race | Two tabs or retries refresh at once | Legitimate client trips reuse detection and is logged out | Short grace window for the immediately previous token; serialise refresh in the BFF |
| Logout event loss | Back-channel or SSF endpoint down | Sessions survive a disable | Retries with queues; poll-based SSF as backup; short session limits |
| Cookie scoping errors | `Domain` set to parent, missing `__Host-` | Cookies leak to or are overwritten by sibling subdomains | `__Host-` prefix; configuration tests in CI |
""",
"trade": """
### Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Token placement | BFF · token-mediating backend · browser-only client | BFF for banking and sensitive data (RFC 10017); browser-only for low-risk apps | Server component to run and scale |
| Session store | Server-side store · self-contained encrypted cookie | Server-side when instant revocation matters | Stateful infrastructure |
| Idle / absolute limits | Per AAL and regulation | AAL2: 1 h / 24 h; AAL3 and PCI scope: 15 min idle | User friction |
| Device binding | DBSC · DPoP (tokens) · none | DBSC where supported; DPoP for SPAs and mobile tokens | Partial browser support; key-management edge cases |
| Revocation | Back-channel logout · SSF/CAEP · short lifetimes only | Back-channel + CAEP for SSO estates | Integration effort per application |
| SameSite | `Strict` · `Lax` | `Lax` for the main session cookie (OIDC redirects need it); `Strict` for a separate high-privilege cookie | `Strict` breaks inbound links |
""",
"practice": """
### Investigation

Take a public report of session-cookie theft (for example a vendor analysis of an infostealer campaign against Microsoft 365 or a SaaS provider). List the stolen artefacts (cookies, refresh tokens), how long they stayed valid, and which controls from this chapter — BFF, DBSC, short idle limits, CAEP revocation, anomaly detection — would have shortened the attacker's window, and by how much.

### Architecture challenge

Enterprise One runs 40 internal web applications behind Entra ID and the Keycloak broker, half of them legacy server-rendered apps. Design a programme that brings all of them to: `__Host-` session cookies, AAL-based limits, back-channel logout and CAEP-driven revocation within one minute of a leaver event. Sequence the work, define the shared library or gateway component that does most of it, and state what you would measure to prove completion.
""",
 },
}
