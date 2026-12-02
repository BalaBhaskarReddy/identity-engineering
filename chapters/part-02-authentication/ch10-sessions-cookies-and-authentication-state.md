---
chapter: "10"
title: "Sessions, Cookies and Authentication State After Login"
part: "II"
status: COMPLETE
version: 0.3.3
standards_checked: 2026-11-13
depth: Focused
title_note: "Retitled from 'Sessions, Cookies and Authentication State' (author-approved 2026-11-13) to stress the post-login focus."
omitted_template_sections:
  - "Token formats and validation (JWT, JWS, logout-token and SET signature checks): Chapter 12A"
  - "OAuth flows, DPoP and mTLS in depth: Chapters 13-15; FedCM and federation: Chapters 16-17"
  - "Mobile-app session storage beyond a summary: Chapter 46"
  - "Production deployment and scalability (session stores, clustering): Chapters 57 and 60"
enterprise_one_elements: [C-01, C-03, C-05, C-06, C-11, C-12, C-18, C-29, AP-03, AF-04, AF-05, TB-0, TB-2W, TB-2C, TB-8, C-30, C-38, AZ-12, TB-3]
labs: ["09"]
code: [labs/lab-09-sessions-bff/src/bff.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.3.0 retrofits the editorial rules of 2026-11-23 (Section 10.2.1 Where this sits with Figure 10.0 (CD-3); new Section 10.5.3 flagship walkthrough FS-09 (compromised refresh token detected and revoked) with a dormant-victim failure branch; Section 10.7.2 When not to use it; Foundations subsections renumbered; 0.2.1 archived in archive/ch10-v0.2.1-rules/)"
---

# Chapter 10 — Sessions, Cookies and Authentication State After Login

## Chapter overview

Chapters 5 to 9 made the *moment* of sign-in strong: phishing-resistant passkeys, hardware-held keys, step-up. But authentication happens once, and the user works for hours. What carries the result of that sign-in from request to request is **authentication state**: a session at the identity provider, a session at each application, and the access and refresh tokens behind them. In a browser that state is, almost always, a cookie.

This is where attackers have moved. Infostealer malware copies session cookies and tokens from the browser and replays them from another machine; an adversary-in-the-middle proxy waits for a successful MFA sign-in and takes the session that follows. In both cases the second factor worked; the attacker took what it produced. Vendor reporting for 2025 counted 8.6 billion stolen session cookies and other session artefacts recaptured from criminal sources (SpyCloud) and 1.17 million infostealer logs holding both enterprise credentials and live session cookies (Flare).

The standards have moved too. In 2026 the IETF published **RFC 10017**, *OAuth 2.0 for Browser-Based Applications* (BCP 212), which describes the **backend-for-frontend (BFF)** pattern that keeps tokens on a server and gives the browser only a cookie. Chrome made **Device Bound Session Credentials (DBSC)** generally available, binding session cookies to a key in the device's TPM. The OpenID Foundation finalised the **Shared Signals Framework, CAEP and RISC** for revoking sessions across systems. This chapter covers all three, with Lab 09 implementing the session layer of a BFF.

## Learning objectives

After studying this chapter you will be able to:

1. Distinguish the IdP session, the application session and OAuth tokens, and say which one an attacker wants.
2. Configure session cookies correctly (`__Host-` prefix, `Secure`, `HttpOnly`, `SameSite`) and explain what each attribute stops.
3. Choose between browser-held tokens and a BFF using RFC 10017, and explain why the BFF is preferred for sensitive applications.
4. Set idle and absolute limits per assurance level and rotate refresh tokens with reuse detection.
5. Explain how DBSC and DPoP bind state to a device, and what they cannot stop.
6. Design logout and revocation that work across single sign-on without third-party cookies.

## 10.1 Why

### 10.1.1 Historical background

Server-side sessions with an opaque cookie were the default for web applications from the late 1990s. Single-page applications in the 2010s moved state into the browser: an access token, often a JWT, kept in JavaScript-readable storage and sent in an `Authorization` header, with the promise of "stateless" servers. Two problems followed: any script running in the page could read the tokens, and the implicit grant that delivered them was later deprecated by the OAuth Security BCP (RFC 9700). The IETF's browser-apps guidance, in drafting from 2018 and published as RFC 10017 in August 2026, settled the debate in favour of keeping tokens on a backend where possible.

Meanwhile browsers tightened cookies. Safari and Firefox block third-party cookies by default, which broke iframe-based session checks and front-channel logout. Chrome planned to follow, then reversed: in April 2025 Google confirmed it would keep third-party cookies, and on 17 October 2025 it retired most Privacy Sandbox APIs while keeping **CHIPS** (partitioned cookies) and **FedCM** (federated sign-in). Google announced DBSC in 2024 and made it generally available on Windows in Chrome 146 in April 2026, with macOS support following.

### 10.1.2 Problems being solved

- **Carrying authentication between requests** without re-prompting the user, within limits set by assurance level and regulation.
- **Keeping secrets out of reach of page scripts**, so a cross-site scripting bug does not hand over tokens.
- **Making stolen state useless elsewhere**, so cookies and tokens copied by malware cannot be replayed from another machine.
- **Ending access everywhere, quickly**, when a user signs out, is disabled or is compromised, across every application that shares the single sign-on session.

## 10.2 Foundations

### 10.2.1 Where this sits

<!-- html-figure: ch10-where -->
<!-- static-only -->
![Figure 10.0 — Where sessions, cookies and authentication state sit in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Browser or app; Workforce IdP (C-01); Customer IdP (C-03); Session service; Relying parties; APIs; Shared Signals (C-30); SIEM / ITDR (C-29); Risk engine (C-05).
<!-- /static-only -->

*Figure 10.0 — Where sessions, cookies and authentication state sit in the authentication architecture (CD-3).*

Figure 10.0 highlights everything that happens after the verifier says yes. The workforce IdP C-01 and the customer IdP C-03 each keep their own single-sign-on session; each relying party — a BFF for web banking, the mobile app, internal applications — keeps another, as a server-side session behind a `__Host-` cookie or as a refresh-token family held by the app (Sections 10.4.1–10.4.3). APIs behind the API gateway C-18 see neither: they receive access tokens across TB-3 (Chapters 13, 14). Three things can end this state early, and each arrives from a neighbour: back-channel logout tokens from the IdP (Chapter 16), CAEP `session-revoked` and `credential-change` events from the Shared Signals hub C-30, triggered by the HR leaver process through C-12 and C-11 or by fraud decisions (Chapters 19, 40A), and refresh-token reuse detection at the authorization server (Chapter 13). The risk engine C-05 scores anomalous session use, and SIEM/ITDR C-29 correlates it (Chapter 53). Upstream, the strength of the sign-in that created the session is Chapters 5–8; the session never becomes stronger than that moment, only older.

### 10.2.2 Before you read

- **Chapter 5** — assurance levels; session limits are set per AAL.
- **Chapter 8** — passkeys, which make the *login* phishing-resistant; this chapter protects what comes after it.
- **Chapter 9** — device keys in TPMs and secure enclaves, which device-bound sessions rely on.
- **The [Protocol primer](primer.html)** in the front matter — OAuth 2.0, OpenID Connect, refresh tokens, BFF, DPoP and CAEP in a few pages; Chapters 13–16, 40A and 46 cover them fully.

### 10.2.3 Key terms

| Term | Meaning |
|---|---|
| Session | Server-side record that a user authenticated, referenced by a cookie |
| BFF | Backend for frontend: a server-side OAuth client that holds tokens for a browser app |
| Refresh-token rotation | Each refresh returns a new refresh token; reuse of an old one revokes the family |
| DBSC | Device Bound Session Credentials: short-lived cookies renewable only with a device key |
| Back-channel logout | IdP-to-RP server call that ends sessions without the browser |
| SSF / CAEP | OpenID Shared Signals Framework and its session-event profile |

*Table 10.1 — Key terms — Sessions, Cookies and Authentication State After Login.*

## 10.3 Mental models

### 10.3.1 Authentication is a moment; the session is the asset

The sign-in lasts seconds; the session lasts hours. Attackers increasingly skip the login and steal its result.

**Rule:** protect the session with as much care as the login — lifetimes, binding and revocation.

### 10.3.2 Bearer state works for whoever holds it

A cookie or bearer token proves nothing about who presents it. Binding to a device key turns "whoever holds it" into "whoever holds it *and* the key".

**Rule:** if state can be copied, assume it will be; shorten it, bind it, or keep it on the server.

### 10.3.3 Secrets the page can read belong to every script on the page

Anything JavaScript can read, an XSS bug or a compromised library can send away.

**Rule:** keep tokens out of the browser for sensitive apps (BFF); give the browser only an HttpOnly cookie.

### 10.3.4 Three layers, three lifetimes

IdP session, application session and tokens expire independently and must be revoked independently.

**Rule:** for every "user is disabled" event, name the mechanism that ends each layer — and its delay.

## 10.4 Mechanics

### 10.4.1 Three layers of state

After an OpenID Connect sign-in there are usually three separate pieces of state:

| Layer | Held by | Typical form | Lifetime set by |
|---|---|---|---|
| IdP session | Identity provider (Entra ID, Keycloak) | Cookie on the IdP's domain | IdP policy; enables silent SSO to other apps |
| Application session | The relying party or its BFF | Cookie on the application's domain | Application policy (idle and absolute limits) |
| OAuth tokens | Client (browser, BFF, mobile app) | Access token (minutes), refresh token (hours to days) | Authorization server policy |

*Table 10.2 — Three layers of state.*

Each layer can outlive the others. Signing out of one application does not end the IdP session; disabling a user at the IdP does not end application sessions or revoke already-issued access tokens. Section 10.5.1 deals with keeping them consistent. Figure 10.1 shows how a BFF creates the application session.

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser
    participant F as BFF (app.enterprise-one.example)
    participant I as IdP / authorization server
    participant A as API
    B->>F: GET /login
    F-->>B: 302 to IdP (authorization code flow, PKCE, state)
    B->>I: authenticate (passkey), consent
    I-->>B: 302 back to BFF with code
    B->>F: GET /callback?code and state
    F->>I: token request (code, PKCE verifier, client authentication)
    I-->>F: ID token, access token, refresh token
    F->>F: new random session id, store tokens server-side
    F-->>B: Set-Cookie __Host-e1sid (Secure, HttpOnly, SameSite=Lax)
    B->>F: GET /api/accounts (cookie sent automatically)
    F->>A: GET /accounts with access token
    A-->>F: data
    F-->>B: data (tokens never reach the browser)
```
<!-- html-figure: ch10-mmd-1 -->

*Figure 10.1 — Sign-in through a backend-for-frontend. The BFF is a confidential OAuth client; the browser holds only a session cookie. Host names are illustrative.*

### 10.4.2 Cookies done properly

A session cookie should be set like this (illustrative value):

```http
Set-Cookie: __Host-e1sid=Zq7…; Path=/; Secure; HttpOnly; SameSite=Lax
```

| Attribute | What it stops |
|---|---|
| `__Host-` prefix | The browser accepts the cookie only if it is `Secure`, has `Path=/` and no `Domain`, so a compromised or careless sibling subdomain cannot set or overwrite it (cookie tossing, fixation) |
| `Secure` | Sending the cookie over plain HTTP |
| `HttpOnly` | Reading it from page scripts (`document.cookie`) |
| `SameSite=Lax` (or `Strict`) | Sending it on most cross-site subrequests and POSTs, the basis of CSRF; `Lax` still sends it on top-level navigations, which the OIDC redirect back to the application needs |
| No `Max-Age`/`Expires` | A session cookie that disappears when the browser closes; the server still enforces its own limits |
| `Partitioned` (CHIPS) | For embedded third-party contexts only: a separate cookie jar per top-level site |

*Table 10.3 — Cookies done properly.*

The value must be a random identifier with no meaning: SP 800-63B-4 requires session secrets from an approved random bit generator and at least 64 bits long; Lab 09 uses 256 bits and stores only a hash. A new identifier must be issued at every sign-in and privilege change, which defeats session fixation. `SameSite` is not a complete CSRF defence for state-changing requests; check the `Origin` header as well (Lab 09).

### 10.4.3 Where to keep tokens: RFC 10017

RFC 10017 analyses three architectures:

- **Backend for frontend (BFF).** A server-side component is the OAuth client, holds all tokens and proxies API calls; the browser has a session cookie. Recommended for business applications and anything handling sensitive data.
- **Token-mediating backend.** The backend obtains tokens and hands access tokens to the browser, keeping the refresh token. Fewer moving parts, but access tokens are again exposed to scripts.
- **Browser-based OAuth client.** The JavaScript application is a public client and holds all tokens. Acceptable only for low-risk applications, with short lifetimes, refresh-token rotation and, ideally, DPoP.

The reason is the threat model. Malicious script in a page — from an XSS bug or a compromised third-party library — can read anything JavaScript can read. With a BFF it still runs with the user's session and can send requests through the page while it is open (RFC 10017 calls this client hijacking), but it cannot carry tokens away to use elsewhere. Figure 10.2 compares the architectures against the four attacks that matter most.

<!-- html-figure: ch10-attacks -->
<!-- static-only -->
*Figure 10.2 — What each architecture concedes to four attacks. Interactive in the HTML edition.*

| Attack | SPA, tokens in browser storage | BFF + HttpOnly cookie | BFF + device-bound session (DBSC) |
|---|---|---|---|
| Malicious script in the page (XSS) | Attacker wins: tokens exfiltrated | Limited: can act through the page while open | Limited: as for the BFF |
| Infostealer copies browser data | Attacker wins: tokens replayed elsewhere | Attacker wins: cookie replayed until it expires | Blocked off-device: copied cookie expires within minutes and cannot be renewed without the TPM key |
| Adversary-in-the-middle phishing at login | Attacker wins unless login is phishing-resistant | Attacker wins unless login is phishing-resistant | Attacker wins unless login is phishing-resistant (binding is to the attacker's device) |
| Cross-site request forgery | Not applicable (header-borne tokens) | Blocked by SameSite and Origin checks | Blocked by SameSite and Origin checks |
<!-- /static-only -->

The table makes a design rule plain: no session mechanism fixes a phishable sign-in. Passkeys (Chapter 8) defend the login; BFF and binding defend what comes after it.

### 10.4.4 Lifetimes, idle limits and reauthentication

Sessions need two limits: an **idle** limit (no activity for a period) and an **absolute** limit (time since authentication, whatever the activity). Both must be enforced on the server; a browser countdown is only a user interface.

| Source | Requirement |
|---|---|
| NIST SP 800-63B-4, AAL2 | Reauthenticate at least every 24 hours and after 1 hour of inactivity |
| NIST SP 800-63B-4, AAL3 | At most 12 hours (SHALL), and 15 minutes of inactivity (SHOULD) |
| PCI DSS v4.0.1, Requirement 8.2.8 | Reauthenticate after more than 15 minutes of session idle time for in-scope access (PCI SSC FAQ) |

*Table 10.4 — Lifetimes, idle limits and reauthentication.*

Lab 09 keeps these values in one policy object. Step-up (Chapter 7) is the other half: a long session at AAL2 can still demand fresh AAL3 authentication for one payment approval, through RFC 9470 challenges or `max_age` on a new authorization request.

**Refresh tokens are sessions too.** A refresh token lives far longer than an access token and is the real prize. RFC 9700 requires refresh tokens for public clients to be sender-constrained or rotated; with **rotation**, each use returns a new refresh token and invalidates the old one, and if an old one is ever presented again the authorization server revokes the whole family, because two parties evidently hold it. Listing 10.1 is the Lab 09 implementation.

*Listing 10.1 — Refresh-token rotation with reuse detection (excerpt of `labs/lab-09-sessions-bff/src/bff.py`; Python 3.13; teaching code)*

```python
def refresh(self, rt: str) -> dict:
    fam_id = self.by_token.get(rt)
    if fam_id is None:
        raise SessionError("unknown refresh token")
    fam = self.families[fam_id]
    if fam.revoked:
        raise SessionError("refresh token family revoked")
    if rt != fam.current:                       # a rotated-out token came back: someone copied it
        fam.revoked = True
        raise SessionError("refresh token reuse detected; family revoked")
    fam.used.add(rt)
    fam.current = secrets.token_urlsafe(32)
    self.by_token[fam.current] = fam_id
    return {"access_token": secrets.token_urlsafe(32), "refresh_token": fam.current}
```

### 10.4.5 Binding sessions to the device

Cookies and bearer tokens work for whoever holds them. **Binding** makes them work only together with a private key that cannot leave the legitimate device:

- **DBSC** (browser sessions). At sign-in the server asks the browser to register a session key (a `Secure-Session-Registration` response header); Chrome generates a key pair, keeping the private key in the TPM where available, and the server's registration endpoint stores the public key and switches to short-lived cookies. When a cookie expires, Chrome calls the server's refresh endpoint and proves possession of the key before a new cookie is issued; most application endpoints need no change. Each session has its own key, so keys cannot be used to track users across sites (Google). Google is extending the protocol to cross-origin bindings so that a relying party session stays bound to the same device key as the IdP session (Google).
- **DPoP (RFC 9449)** and **mutual-TLS (RFC 8705)** bind OAuth access and refresh tokens to a client key, for SPAs, mobile apps and services (Chapters 14 and 34).

Binding has precise limits. It does not stop malware that is on the device and operating the browser at the time, and if malware is present when the session is registered it may be able to extract the private key, as Chrome's DBSC documentation states. It also does not help when the attacker's own browser completes the sign-in through a phishing proxy. And it applies only where the browser and site support it: in November 2026 DBSC is generally available in Chrome on Windows (Chrome 146), with macOS rolling out, and Lab 09 models only the core idea. Figure 10.3 shows the refresh exchange.

```mermaid
sequenceDiagram
    autonumber
    participant C as Chrome (key in TPM)
    participant S as Application server
    S-->>C: after sign-in: Secure-Session-Registration header
    C->>C: generate session key pair (private key non-exportable)
    C->>S: registration endpoint: public key, signed proof
    S->>S: bind session to public key
    S-->>C: short-lived session cookie
    Note over C,S: minutes later the cookie expires
    C->>S: refresh endpoint
    S-->>C: challenge
    C->>S: proof signed with the session key
    S->>S: verify with the bound public key
    S-->>C: new short-lived cookie
    Note over C,S: a stolen cookie replayed elsewhere expires and cannot be refreshed
```
<!-- html-figure: ch10-mmd-2 -->

*Figure 10.3 — Device Bound Session Credentials, simplified. The registration header follows Chrome's DBSC documentation; in Chrome the refresh challenge is a 403 carrying `Secure-Session-Challenge`, answered with `Secure-Session-Response`; proof format omitted.*

### 10.4.6 Mobile apps and APIs

Native apps have no cookies; their session is the refresh token, kept in the platform keystore (Chapter 9), ideally bound with DPoP to a hardware key and protected by user verification for sensitive use. The same rules apply: short access tokens, rotated or sender-constrained refresh tokens, server-side absolute limits and revocation (Chapter 46).

## 10.5 End-to-end flows

### 10.5.1 Logout and revocation across single sign-on

OpenID Connect defines four session and logout specifications (Table 16.3); three of them end sessions. **RP-Initiated Logout** sends the user to the IdP to end the IdP session. **Front-Channel Logout** has the IdP load each application's logout URL in hidden iframes, which depends on third-party cookies and is unreliable now that Safari and Firefox block them by default. **Back-Channel Logout** has the IdP POST a signed **logout token** directly to each application's server, naming the user (`sub`) or the IdP session (`sid`); it needs no browser and is the mechanism to rely on. A logout token carries the back-channel logout event and never a `nonce`, which keeps it from being confused with an ID token (Lab 09 checks both).

Logout covers only users who click "sign out". For disablement, compromise or device non-compliance, the **OpenID Shared Signals Framework 1.0** carries security events between systems, **CAEP 1.0** defines session-level events such as `session-revoked` and `credential-change`, and **RISC 1.0** defines account-level events; all three became OpenID Final Specifications in 2025. Each event is a Security Event Token (RFC 8417), identifies its subject with a subject identifier (RFC 9493), and is pushed or polled over an SSF stream. A receiving application ends matching sessions and revokes tokens. Microsoft's continuous access evaluation in Entra ID applies the same idea within its own ecosystem (Chapter 40).

### 10.5.2 A day in a session

09:00 the customer signs in with a passkey through the BFF (Figure 10.1); the session is created at AAL2 and DBSC-bound in Chrome on Windows. 09:40 a payment triggers step-up, because every payment needs an AAL2 authentication no older than five minutes (AF-05, Section 7.8.1). 10:45 the customer goes idle; at 11:45 the idle limit ends the session and the next request returns to sign-in. Meanwhile, an infostealer on a second, unmanaged laptop copied an older cookie; replayed from the attacker's machine it expires within minutes and cannot be refreshed (Figure 10.3). In the afternoon fraud operations disable the account; a CAEP `session-revoked` event ends every remaining session within the target window.

### 10.5.3 Flagship scenario FS-09 — a compromised refresh token is detected and revoked: a complete walkthrough

This is the book's reference walkthrough of refresh-token compromise (flagship scenario FS-09); Chapter 13 owns the token-family mechanics (Figure 13.3), and Chapters 53 and 56 extend the detection and response. The client is Enterprise One's customer mobile app, whose refresh tokens are rotated *and* DPoP-bound to a key in the Secure Enclave or StrongBox (Section 10.8.1). The scenario shows what each protection does and does not do (flows AF-04, AZ-12).

1. **Issuance.** After the passkey sign-in of Chapter 8 (FS-02), the customer IdP C-03 issues the app a short-lived access token (minutes) and refresh token RT-1, both bound to the app's key (`cnf.jkt`; Chapter 14). C-03 records a new token family F with the key's thumbprint, the subject, the client and the device.
2. **Normal rotation.** Minutes later the app sends RT-1 with a DPoP proof signed by its key. C-03 checks that RT-1 is current in family F and unused, that the proof is signed by the bound key and covers this request (method, URL, fresh time, unique identifier), and issues a new access token and RT-2; RT-1 is marked used. C-03 logs the rotation with family, token and key identifiers.
3. **Theft and an off-device attempt.** Malware on the customer's phone copies RT-2 from the app's storage and sends it to the attacker's server. The attacker presents RT-2 from its own infrastructure with a proof signed by *its own* key. C-03 compares the proof key's thumbprint with the one bound to the family, finds a mismatch, and refuses (`invalid_grant`); RT-2 is not consumed. The refusal is logged with the source address — the first signal for SIEM/ITDR C-29. Binding has turned a stolen token into a useless string *off the device*.
4. **The on-device workaround.** The malware changes tactic. It cannot extract the private key, but it can ask the keystore to *use* it while the phone is unlocked (Chapter 9, Section 9.3.3). It sends RT-2 to C-03 from the phone with a validly signed proof. Every check passes; C-03 issues the malware RT-3 and an access token, and marks RT-2 used. The malware can now call APIs — but only through the phone, because each call needs a fresh proof from the device key.
5. **Reuse detection.** The legitimate app wakes and presents RT-2, which it still believes is current. C-03 finds RT-2 already used: a token was presented twice. Under its rotation rule (Lab 09 and Lab 05 implement the same rule), C-03 revokes the whole family F — RT-3 is now dead too — and ends the IdP session associated with it.
6. **Propagation.** C-03 sends a CAEP `session-revoked` event for the subject through the Shared Signals hub C-30 to its receivers: the web BFFs and the API gateway C-18 (Section 10.8.1). The gateway rejects the subject's access tokens issued before the event, closing the gap that Figure 13.3 notes for already-issued tokens; the BFFs end the customer's web sessions. Enterprise One's target is one minute from event to enforcement (illustrative objective).
7. **Correlation and response.** C-29 joins the reuse event (step 5) with the off-device refusal (step 3) and the anomalous API calls (step 4) into one incident. The customer is notified, must sign in again with her passkey (creating a new family), and is advised to remove the malicious app; fraud operations review the payments made between steps 4 and 6.
8. **Final state.** Family F revoked; every session for the subject ended; the attacker's last access token rejected at the gateway or, where a receiver missed the event, expired within its few-minute lifetime. A new family exists on the cleaned device.

**Failure branch — the dormant victim.** Detection in step 5 depends on the legitimate client coming back. Had the customer not opened the app for a week, or had the malware deleted the app's copy of the token, nobody would present RT-2 a second time: the malware could keep rotating on the device until the family's absolute lifetime ended (Figure 13.3, *Expired*). Rotation is a tripwire, not a lock. What still bounds the damage: the device binding of step 3 (the attacker must stay on the phone), absolute lifetimes, the risk engine C-05 noticing unusual API patterns, and step-up for payments (Chapter 7), which the malware cannot complete without the customer's passkey gesture. A second, opposite failure is the **false positive**: two app threads refresh at the same moment, the second presents the just-rotated token, and the customer is signed out for nothing. Enterprise One allows a short grace window for the immediately previous token and serialises refresh in the client (Section 10.6.1) — a deliberate, bounded weakening of the tripwire, recorded as such.

## 10.6 Failure modes

### 10.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Session-store outage | Redis or database for sessions unavailable | Everyone signed out, or worse, checks skipped | Fail closed; replicated store; capacity for peak |
| Clock skew between servers | Idle and absolute limits computed on different clocks | Premature logouts or over-long sessions | NTP; compute limits on one authority |
| DBSC refresh failures | Unsupported hardware, TPM errors, network blips | Users bounced to sign-in | Graceful fallback to unbound sessions with tighter limits; monitor failure rate |
| Refresh-token race | Two tabs or retries refresh at once | Legitimate client trips reuse detection and is logged out | Short grace window for the immediately previous token; serialise refresh in the BFF |
| Logout event loss | Back-channel or SSF endpoint down | Sessions survive a disable | Retries with queues; poll-based SSF as backup; short session limits |
| Cookie scoping errors | `Domain` set to parent, missing `__Host-` | Cookies leak to or are overwritten by sibling subdomains | `__Host-` prefix; configuration tests in CI |

*Table 10.5 — Operational failure modes — Sessions, Cookies and Authentication State After Login.*

### 10.6.2 Common mistakes

- Keeping access or refresh tokens in `localStorage` for a banking application.
- Session cookies without `HttpOnly`, `Secure` or a `__Host-` prefix, or scoped to the parent domain.
- Relying on JWT expiry alone, with no server-side way to end a session.
- Idle limits enforced only in the browser.
- Not rotating the session id at sign-in or privilege change.
- Long-lived refresh tokens with no rotation or binding.
- Depending on front-channel logout or iframe session checks.
- Treating MFA as the end of the problem; the session after it is the target.

## 10.7 Trade-offs

### 10.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Token placement | BFF · token-mediating backend · browser-only client | BFF for banking and sensitive data (RFC 10017); browser-only for low-risk apps | Server component to run and scale |
| Session store | Server-side store · self-contained encrypted cookie | Server-side when instant revocation matters | Stateful infrastructure |
| Idle / absolute limits | Per AAL and regulation | AAL2: 1 h / 24 h; AAL3 and PCI scope: 15 min idle | User friction |
| Device binding | DBSC · DPoP (tokens) · none | DBSC where supported; DPoP for SPAs and mobile tokens | Partial browser support; key-management edge cases |
| Revocation | Back-channel logout · SSF/CAEP · short lifetimes only | Back-channel + CAEP for SSO estates | Integration effort per application |
| SameSite | `Strict` · `Lax` | `Lax` for the main session cookie (OIDC redirects need it); `Strict` for a separate high-privilege cookie | `Strict` breaks inbound links |

*Table 10.6 — Design decisions — Sessions, Cookies and Authentication State After Login.*

### 10.7.2 When not to use it

Sessions are unavoidable; specific session designs are often the wrong choice:

- **A BFF for low-risk applications with no sensitive data.** A public rates calculator or a marketing portal gains little from a server-side token holder and pays for a stateful component. A browser-based client with short access tokens, refresh-token rotation and ideally DPoP is acceptable there (RFC 10017, Section 10.4.3). Use the BFF where the data or the actions matter — at Enterprise One, every banking channel.
- **Self-contained (stateless) session cookies or JWT sessions where instant revocation matters.** A signed cookie cannot be ended before it expires without a server-side check, which removes the statelessness that justified it. Use a server-side session store for banking, administration and PCI scope; keep self-contained cookies for low-value preferences.
- **Refresh-token rotation alone for high-value clients.** Rotation *detects* theft only when the legitimate client comes back and presents the old token; a dormant victim gives the attacker the token family's whole lifetime (Section 10.5.3, failure branch). Bind refresh tokens to a device key (DPoP, Chapter 14) so that a copied token is useless elsewhere, and keep absolute limits.
- **DBSC as the session defence everywhere.** It needs browser and hardware support, does not stop malware operating the browser at the time, may not protect a key registered while malware is already present, and does nothing against a phished sign-in (Section 10.4.5). Treat it as one layer for supported browsers, with tighter limits and anomaly detection elsewhere.
- **Front-channel logout and iframe session checks.** Third-party cookie blocking in Safari and Firefox makes them unreliable; an unreliable logout is worse than none because operators believe it worked. Use back-channel logout and SSF events (Section 10.5.1).
- **"Remember me" for months on regulated or privileged sessions.** SP 800-63B-4 sets overall reauthentication limits per AAL (24 hours at AAL2, 12 at AAL3) and PCI DSS requires reauthentication after 15 minutes idle in scope; a convenience setting does not override them (Section 10.4.4).

## 10.8 Production reality

### 10.8.1 Architecture at Enterprise One

- **Customer web banking (C-03, TB-2C, TB-0).** A BFF per channel at `app.enterprise-one.example` holds tokens from Keycloak; the browser gets a `__Host-` cookie with `SameSite=Lax`. AAL2 sessions end after 1 hour idle or 24 hours absolute; payment authorizations step up to a fresh passkey assertion (Chapter 7, AF-05). Where Chrome supports it, sessions are DBSC-bound; others fall back to standard cookies with tighter idle limits and anomaly detection (risk engine C-05).
- **Customer mobile app.** Refresh tokens are rotated and DPoP-bound to a Secure Enclave or StrongBox key (Chapter 9); the app never stores tokens in plain preferences.
- **Workforce (C-01, TB-2W).** Entra ID sessions governed by Conditional Access sign-in frequency; internal applications use the BFF pattern and back-channel logout from the workforce IdP C-01, to which they federate (Table 57.8).
- **Administration (TB-8).** AAL3: 15 minutes idle, 12 hours absolute, device-bound sessions only, security-key reauthentication for every privileged change.
- **Revocation.** The IdPs transmit CAEP `session-revoked` and `credential-change` events over SSF to the BFFs and the API gateway (C-18); the HR leaver process (C-12, through governance C-11) triggers them. Target: all sessions for a disabled user end within one minute (illustrative objective).
- **PCI scope.** Card-data administration sessions apply the 15-minute idle rule.

### 10.8.2 Operations and monitoring

Monitor: sessions used from a new IP range or device fingerprint shortly after creation, refresh-token reuse events (each one is a likely theft), DBSC registration and refresh failure rates, back-channel logout and CAEP delivery failures, and the time from a leaver event to the last active session. Session stores need capacity for peak concurrent users and must fail closed.

## 10.9 Security

| Threat | Control | Residual risk |
|---|---|---|
| Infostealer cookie or token theft | BFF; DBSC; DPoP; short idle limits; detect new IP/device for a session (C-05, C-29) | Unsupported browsers; malware active on the device |
| XSS reading tokens | BFF (no tokens in the browser); HttpOnly; CSP | Client hijacking while the page is open |
| AiTM phishing proxy | Phishing-resistant sign-in (Chapter 8) | Phishable fallbacks |
| CSRF | SameSite=Lax/Strict; Origin check; no state change on GET | Same-site subdomain compromise (use `__Host-`) |
| Session fixation | New id at sign-in; `__Host-` prefix | — |
| Refresh-token theft | Rotation with family revocation; sender constraint | Window until the legitimate client next refreshes |
| Stale sessions after disablement | Back-channel logout; CAEP/SSF; short access-token lifetimes | Applications that do not receive events |
| Session-store breach | Store hashes of ids; encrypt stored tokens | Tokens usable until revoked |

*Table 10.7 — Threats and controls — Sessions, Cookies and Authentication State After Login.*

## 10.10 Practice

### 10.10.1 Practical implementation: Lab 09

Lab 09 (`labs/lab-09-sessions-bff/`) implements the BFF's session layer with an explicit clock: hardened cookie, hashed random ids, rotation at login, AAL-based idle and absolute limits, an Origin check, refresh-token rotation with family revocation (Listing 10.1), a simplified DBSC-style device binding, logout, back-channel logout by `sid` and `sub`, and a CAEP `session-revoked` handler. Its 14 tests each assert the reason for an accepted or refused request. Run `make test`. The recorded deviation: the plan used a Spring Boot BFF with Keycloak; this version is Python, and logout-token and SET signatures are not verified (Chapter 12A covers that).

### 10.10.2 Exercises

1. Run Lab 09 and change `POLICY` to PCI's 15-minute idle limit for an "admin" session class. Which test must change, and why?
2. Extend Lab 09 so that the BFF rotates the session id when the user steps up to AAL3.
3. Add detection: flag a session whose requests arrive from two IP addresses in different countries within ten minutes. What false positives do you expect for mobile users?
4. Write the CAEP `session-revoked` event (claims only) that the Enterprise One workforce IdP would send when HR disables an employee, using an `email` subject identifier.
5. For a third-party fintech partner embedded in an iframe on the customer site, decide whether it needs a `Partitioned` cookie, FedCM, or a redirect-based flow, and justify the choice.

### 10.10.3 Investigation

Take a public report of session-cookie theft (for example a vendor analysis of an infostealer campaign against Microsoft 365 or a SaaS provider). List the stolen artefacts (cookies, refresh tokens), how long they stayed valid, and which controls from this chapter — BFF, DBSC, short idle limits, CAEP revocation, anomaly detection — would have shortened the attacker's window, and by how much.

### 10.10.4 Architecture challenge

Enterprise One runs 40 internal web applications behind Entra ID and the Keycloak broker, half of them legacy server-rendered apps. Design a programme that brings all of them to: `__Host-` session cookies, AAL-based limits, back-channel logout and CAEP-driven revocation within one minute of a leaver event. Sequence the work, define the shared library or gateway component that does most of it, and state what you would measure to prove completion.

### 10.10.5 Review questions

1. Name the three layers of authentication state after an OIDC sign-in and which one an infostealer prefers.
2. What does the `__Host-` prefix guarantee, and which attack does it prevent?
3. Why does RFC 10017 prefer a BFF, and what can malicious script still do against one?
4. What does refresh-token reuse detection infer when an old token is presented?
5. What does DBSC protect against, and name two things it cannot stop.
6. Why is back-channel logout more reliable than front-channel logout in 2026?

## Key takeaways

- Sign-in is a moment; the session is what attackers steal. Defend both.
- In browsers, keep tokens on a BFF and give the browser only a `__Host-`, `Secure`, `HttpOnly`, `SameSite` cookie.
- Enforce idle and absolute limits on the server, per assurance level, and step up for sensitive actions.
- Rotate refresh tokens and treat reuse as theft; bind sessions and tokens to device keys where supported.
- Revoke with back-channel logout and Shared Signals/CAEP, not front-channel tricks.

## Further reading

- RFC 10017, *OAuth 2.0 for Browser-Based Applications* — Section 5 (threats, including client hijacking) and Section 6 (the three architectures) are the basis of Section 10.4.3.
- Chrome, *Device Bound Session Credentials* developer documentation, and the W3C DBSC draft — registration, refresh and the stated limits.
- OpenID Connect Back-Channel Logout 1.0 and CAEP 1.0 — the two mechanisms Enterprise One relies on for ending sessions.

## Official references

- RFC 10017, *OAuth 2.0 for Browser-Based Applications* (BCP 212), August 2026 [RFC10017].
- RFC 9700, *Best Current Practice for OAuth 2.0 Security* [RFC9700]; RFC 9449, *OAuth 2.0 Demonstrating Proof of Possession (DPoP)* [RFC9449]; RFC 8705, *OAuth 2.0 Mutual-TLS* [RFC8705].
- RFC 6265, *HTTP State Management Mechanism* (Proposed Standard), and its revision draft-ietf-httpbis-rfc6265bis-22 (Internet-Draft (WG), IESG-approved and in the RFC Editor queue; no RFC number yet) [RFC6265].
- Google, *Protecting Cookies with Device Bound Session Credentials*, 9 April 2026 [GOOGLE-DBSC-2026].
- OpenID Foundation, *OpenID Connect Back-Channel Logout 1.0*, *Front-Channel Logout 1.0*, *RP-Initiated Logout 1.0* [OIDC-LOGOUT].
- OpenID Foundation, *Shared Signals Framework 1.0*, *CAEP 1.0*, *RISC 1.0*, Final Specifications, 2025 [OIDF-SSF] [OIDF-CAEP] [OIDF-RISC].
- RFC 8417, *Security Event Token (SET)*; RFC 9493, *Subject Identifiers for Security Event Tokens* [RFC8417] [RFC9493].
- NIST SP 800-63B-4, Section on session management [NIST-SP-800-63B-4]; PCI DSS v4.0.1 [PCI-DSS-4.0.1].
