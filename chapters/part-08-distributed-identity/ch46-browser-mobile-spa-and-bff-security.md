---
chapter: "46"
title: "Browser, Mobile, SPA and BFF Security"
part: "VIII"
status: COMPLETE
version: 1.0.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Cookies, session lifetimes, device-bound sessions and the three RFC 10017 architectures in outline: Chapter 10 (this chapter applies and extends them)"
  - "PKCE, PAR, DPoP and the FS-04 mobile token flow: Chapters 13 and 14"
  - "Platform keystores and biometric unlock: Chapter 9"
  - "Logout protocols (front- and back-channel): Chapter 16"
enterprise_one_elements: [C-03, C-05, C-08, C-18, C-29, C-30, C-38, TB-0, TB-1, TB-3, AF-04, AF-05, AZ-01, AZ-12]
labs: ["48"]
code: [labs/lab-48-spa-bff/src/spa_bff.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 46 — Browser, Mobile, SPA and BFF Security

## Chapter overview

Every identity design eventually meets a client: a server-rendered web page, a JavaScript single-page application (SPA), a mobile app, a desktop program. The client is where users type, where tokens are used, and where attackers have the most room — malicious script in the page, a malicious app on the phone, an infostealer on the laptop. The protocols are the same for all of them (Chapters 13–16); what differs is where secrets can be kept, how the authorization response gets back to the right program, and what an attacker on the same device can reach.

This chapter is the client-side owner of two Best Current Practices: OAuth 2.0 for Native Apps (RFC 8252) and OAuth 2.0 for Browser-Based Applications (RFC 10017), both in BCP 212. It explains each client type as a public or confidential client, the Backend-for-Frontend (BFF) pattern in depth, secure token storage, redirect URI and deep-link security, app attestation with Apple App Attest and Google Play Integrity, and logout that ends the grant rather than the screen. Lab 48 builds a BFF on the book's authorization server and shows, in code, what injected script steals from a token-holding SPA and what it cannot steal from a BFF. The investigation analyses CVE-2023-28131, a redirect proxy in a mobile framework that turned OAuth sign-in into account takeover.

## Learning objectives

After studying this chapter you will be able to:

1. Classify web, SPA, native and desktop clients as public or confidential, and explain the consequences.
2. Design a BFF for a sensitive SPA, including CSRF and login-CSRF defences and logout.
3. Choose token storage per platform and state what each choice concedes.
4. Validate native redirect URIs per RFC 8252 and secure deep links with verified app links.
5. Use app attestation correctly — as a fraud signal, not as authentication.
6. Design application logout that ends sessions, refresh tokens and federated sessions.

## 46.1 Why

### 46.1.1 Historical background

The first web applications were **server-rendered**: the server was the OAuth client, kept tokens and gave the browser a session cookie. That pattern was secure by construction and is still the baseline.

**Single-page applications** moved the application into JavaScript. The OAuth implicit grant (RFC 6749 §4.2) was designed for them: tokens returned in the URL fragment, no client secret, no refresh token. It leaked tokens through browser history, referrers and open redirects, and RFC 9700 §2.1.2 now says clients SHOULD NOT use it unless access-token injection is prevented and those leakage vectors are mitigated. SPAs moved to the authorization code flow with PKCE as public clients — better, but the tokens still lived where any script on the page could read them. RFC 10017 (August 2026, BCP 212) completed the journey: for business applications, sensitive applications and applications handling personal data it strongly recommends a **Backend-for-Frontend** that keeps tokens server-side.

**Native apps** began by embedding a web view and asking for the user's password inside it — the app saw the credentials and the user could not tell a real login page from a fake one. RFC 8252 (2017) required the system browser instead: native apps MUST NOT use embedded user-agents for authorization requests (§8.12), must use PKCE as public clients (§6), and receive the response through a private-use URI scheme, a claimed `https` URI, or a loopback interface (§7.1–7.3). Platform features then strengthened each piece: hardware-backed keystores (Chapter 9), verified app links that bind a web domain to an app, and attestation services that let a server ask whether a request comes from a genuine app on a genuine device.

### 46.1.2 Problems being solved

- **Token theft from the client**: script injection, malicious libraries, infostealers and backups that copy tokens for use elsewhere.
- **Response interception**: another app or page receiving the authorization response by claiming the same redirect URI.
- **Credential capture in embedded views**: apps that see or can script the login page.
- **Fake clients**: repackaged apps and scripts that call the API with real users' tokens.
- **Logout that does nothing**: the screen changes while the refresh token stays valid for weeks.

## 46.2 Foundations

### 46.2.1 Where this sits

<!-- html-figure: ch46-where -->
<!-- static-only -->
![Figure 46.0 — Where browser and mobile client security sits in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Person; Authenticator; Device platform; Browser or app; Customer IdP (C-03); Risk engine (C-05); Session service; APIs; Shared Signals (C-30).
<!-- /static-only -->

*Figure 46.0 — Where browser and mobile client security sits in the authentication architecture (CD-3).*

In canonical diagram CD-3 the client — "browser or app" — sits between the person and everything else. Customers authenticate at the customer IdP C-03 (AF-04) with passkeys or a password and OTP (C-08; Chapters 6–8) through the **system browser**; the risk engine C-05 scores the sign-in using device signals, including app attestation results (Section 46.4.8). C-03 returns an authorization code to the client's redirect URI across TB-1, where PKCE, PAR and exact redirect matching protect it (Chapters 13–14). For the web banking SPA the OAuth client is a **BFF** on Enterprise One's own origin; the browser holds only a session cookie issued by the session service (Chapter 10). For the mobile app the client is the app itself, holding a DPoP key in the device platform's keystore and tokens bound to it (FS-04, Chapter 14). Both then call APIs through the API gateway C-18 (AZ-01; Chapter 45) with tokens minted across TB-3. Step-up for payments uses RFC 9470 challenges and AF-05 (Chapter 7). Session revocation arrives as CAEP events through the Shared Signals hub C-30 (Chapter 40A), and logout ends refresh tokens at C-03 (Section 46.4.10).

### 46.2.2 Before you read

- **Chapter 10** — sessions, cookies, the three RFC 10017 architectures, device-bound sessions.
- **Chapters 13–14** — authorization code with PKCE, PAR, DPoP, RFC 9207; FS-04.
- **Chapter 9** — platform keystores and hardware-backed keys.

### 46.2.3 Key terms

| Term | Meaning |
|---|---|
| Public client | A client that cannot keep a secret: SPAs, native and desktop apps (RFC 6749). |
| Confidential client | A client running on a server that can authenticate to the AS: server-rendered apps, BFFs. |
| Backend-for-Frontend (BFF) | A server-side component on the app's origin that is the OAuth client and proxies API calls; the browser holds a session cookie (RFC 10017). |
| Token-mediating backend | A backend that obtains tokens and passes access tokens to the browser (RFC 10017). |
| Client hijacking | Malicious script using the legitimate client while the page is open (RFC 10017). |
| Private-use URI scheme | An app-specific scheme such as `com.example.app:/cb` (RFC 8252 §7.1). |
| Claimed `https` redirect | An `https` URL the operating system routes to a verified app (RFC 8252 §7.2). |
| App attestation | A platform service attesting that requests come from a genuine app instance (App Attest, Play Integrity). |
| Embedded user-agent | A web view inside an app; forbidden for authorization requests by RFC 8252. |

*Table 46.1 — Client security terms.*

## 46.3 Mental models

### 46.3.1 Anything script can read, script can steal

A token in `localStorage`, `sessionStorage`, a JavaScript variable or a non-HttpOnly cookie is readable by every script on the page — the application's, its dependencies', and an attacker's. Short lifetimes shrink the value of the theft; they do not prevent it.

**Rule:** keep tokens out of the reach of page script for anything sensitive; use a BFF.

### 46.3.2 A BFF moves the attack, it does not abolish it

With a BFF, injected script cannot carry tokens away, but it can still drive the application while the page is open — RFC 10017's client hijacking. The attack is confined in time and place; it is not gone.

**Rule:** a BFF stops exfiltration; content security policy, dependency hygiene and step-up for sensitive actions stop hijacking.

### 46.3.3 The redirect URI is where the code goes

The authorization code is only as safe as the route it takes back. If another app can claim the redirect URI, or a shared proxy forwards it wherever its initiator says, PKCE binds the code to the wrong party: whoever started the flow.

**Rule:** redirect URIs are exact, owned and verified; never route them through shared proxies.

### 46.3.4 Attestation says "genuine app", not "legitimate user"

App Attest and Play Integrity tell a server that a request comes from a recognised build on a device that passes integrity checks. They say nothing about who holds the phone or whether malware on a genuine device is driving the app.

**Rule:** use attestation as a risk signal and a client-integrity gate; never as a substitute for user authentication.

### 46.3.5 Logout ends grants, not screens

A logout that clears the page but leaves a refresh token valid is cosmetic. Logout must end the application session, revoke the refresh token and, where SSO is shared, tell the IdP.

**Rule:** every logout revokes something at the authorization server.

## 46.4 Mechanics

### 46.4.1 Client types and their trust properties

| Client | OAuth client type | Where tokens live | Typical binding | Main threats |
|---|---|---|---|---|
| Server-rendered web app | Confidential | Server | Session cookie; optionally mTLS to AS | XSS-driven actions, CSRF, session theft |
| SPA, tokens in browser | Public | JavaScript storage | DPoP with non-extractable WebCrypto key (limits replay elsewhere) | Script exfiltration, hijacking |
| SPA + BFF | Confidential (the BFF) | Server | `__Host-` HttpOnly cookie; DBSC where available | Hijacking while open, CSRF, cookie theft |
| Native mobile app | Public | Platform keystore / encrypted storage | DPoP key in hardware keystore | Redirect interception, malware, repackaging |
| Desktop app | Public | OS credential store | DPoP; loopback redirect | Local malware, port squatting |
| Embedded web view | — | — | — | Credential capture: not permitted for authorization (RFC 8252 §8.12) |

*Table 46.2 — Client types at a glance.*

### 46.4.2 Traditional web applications

A server-rendered application is a confidential client: it authenticates to the AS (Private Key JWT or mTLS, Chapter 14), receives tokens on its back channel and keeps them in its session store. The browser carries only a session cookie with `__Host-`, `Secure`, `HttpOnly` and `SameSite` (Chapter 10). Its weaknesses are the browser's: XSS can act within the session, and CSRF is prevented by `SameSite`, Origin checks and anti-CSRF tokens. Everything below that a BFF does, a server-rendered application already does.

### 46.4.3 Single-page applications and RFC 10017

RFC 10017 describes three architectures (Chapter 10 introduced them): the BFF; the token-mediating backend, which keeps the refresh token but hands access tokens to the browser; and the browser-based OAuth client, a public client holding all tokens. For the browser-based client, the BCP requires the AS to rotate or sender-constrain refresh tokens issued to browsers (§6.3.2.3) and recommends short lifetimes and DPoP. DPoP with a non-extractable WebCrypto key prevents a stolen token from being used from another machine, but not from the page itself; it is a replay defence, not an XSS defence (Chapter 14).

### 46.4.4 The Backend-for-Frontend in detail

The BFF is the OAuth client. It runs on the application's origin (`https://web.enterprise-one.example/bff/...`), so its cookie is first-party. Its responsibilities, each implemented in Lab 48:

1. **Login.** Start the authorization code flow with PKCE, `state` and PAR; bind `state` to the browser's pre-login cookie so that a callback not started by this browser is refused (login CSRF); verify `iss` on the response (RFC 9207); redeem the code with client authentication.
2. **Session.** Store tokens server-side, keyed by a random session identifier; send it as `__Host-` `Secure` `HttpOnly` `SameSite=Lax` (Chapter 10).
3. **API proxy.** Attach the access token to API calls, refresh it server-side, and never return it to the browser.
4. **CSRF.** For state-changing requests require the expected `Origin` and an anti-CSRF token (or a custom header that forces a CORS pre-flight); `SameSite` alone is not sufficient for same-site attackers.
5. **Logout.** Destroy the session, revoke the refresh token at the AS, and initiate RP-initiated logout at the IdP where single sign-on is shared (Chapter 16).

*Listing 46.1 — The BFF's API proxy: the token is attached server-side, refreshed server-side and never returned (excerpt of `labs/lab-48-spa-bff/src/spa_bff.py`; Python 3.13; teaching code reusing Labs 05 and 09).*

```python
def api_call(self, cookie_sid: str | None, method: str, origin: str | None, csrf: str | None, scope: str,
             now: float) -> dict:
    s = self.sessions.get(cookie_sid or "")
    if s is None:
        raise BffError("no session")
    if method != "GET":
        if origin != self.origin:
            raise BffError("cross-origin state-changing request refused")
        if not csrf or not hmac.compare_digest(csrf, s["csrf"]):
            raise BffError("missing or wrong anti-CSRF token")
    try:
        return self.api.request(method, "Bearer " + s["tokens"]["access_token"], now, scope)
    except OAuthError as exc:
        if not (exc.error == "invalid_token" and exc.expired):  # refresh only an expired token, by code and flag
            raise
    s["tokens"] = self.AS.token({"grant_type": "refresh_token", "refresh_token": s["tokens"]["refresh_token"]},
                                self.client_auth(now), now)
    return self.api.request(method, "Bearer " + s["tokens"]["access_token"], now, scope)
```

The cost is real: a stateful server component in the request path, session storage that must be highly available, and an extra hop for every API call. Enterprise One accepts it for web banking and keeps the BFF thin — a proxy with authentication, not a second application server.

### 46.4.5 Native mobile applications

Native apps follow RFC 8252 and, at Enterprise One, the FS-04 profile of Chapter 14: system browser (`ASWebAuthenticationSession` on iOS, Custom Tabs on Android), PKCE, PAR, a claimed `https` redirect, DPoP with a key generated in the hardware keystore, and refresh tokens bound to that key. RFC 8252's three redirect options differ in strength:

- **Claimed `https` (§7.2)** is the strongest when the platform verifies the association. Android App Links are verified with a Digital Asset Links file at `https://<domain>/.well-known/assetlinks.json` and `autoVerify` in the app's intent filter; Apple Universal Links use an `apple-app-site-association` file served at `https://<domain>/.well-known/apple-app-site-association` over `https` with a valid certificate and no redirects, matched by `applinks:<domain>` entries in the app's Associated Domains entitlement; since iOS 14 and macOS 11 devices fetch the file through an Apple-managed CDN rather than from the site directly. Only the verified app receives the URL.
- **Private-use URI schemes (§7.1)** must be reverse domain names the developer controls (`com.example.app:/cb`), but nothing stops another app registering the same scheme; PKCE is the defence against interception.
- **Loopback (§7.3)** is for desktop apps: the AS must allow any port at request time, and §8.3 says `localhost` is NOT RECOMMENDED in favour of the IP literal.

### 46.4.6 Desktop applications

Desktop apps are public clients that use the system browser and a loopback redirect (`http://127.0.0.1:{port}/cb`) or a claimed scheme. Their tokens belong in the OS credential store (Keychain, Credential Manager, Secret Service), not in configuration files. Local malware running as the user can read the same store, so refresh tokens should be sender-constrained and short-lived, and high-risk operations should step up. The device authorization grant (RFC 8628, Chapter 13) is for input-constrained devices, not desktops with a browser — it is phishable by design.

### 46.4.7 Secure token storage

| Platform | Store | Protects against | Does not protect against |
|---|---|---|---|
| Browser (SPA) | Memory, `sessionStorage`, `localStorage`, IndexedDB with non-extractable keys | Other origins | Script on the same origin |
| Browser (BFF) | Server; HttpOnly cookie in the browser | Script exfiltration | Session riding while open; cookie theft by infostealers (DBSC narrows it, Chapter 10) |
| iOS | Keychain; Secure Enclave keys | Other apps; extraction of keys | Malware on a jailbroken device; the app's own compromise |
| Android | Keystore (TEE or StrongBox) with encrypted storage | Other apps; key extraction | Rooted devices; the app's own compromise |
| Desktop | OS credential stores | Other users | Malware running as the user |

*Table 46.3 — Token storage by platform.*

The pattern is constant: store the *key* in hardware and bind tokens to it with DPoP, so that copying the token without the key is useless; then the remaining threat is code running inside the app, which only attestation, integrity checks and step-up can address.

### 46.4.8 Mobile device security and app attestation

**Apple App Attest** generates a key pair in the Secure Enclave per user per device, asks Apple to attest the key with a hash of a one-time server challenge, and lets the server verify the attestation; later requests carry assertions signed with the attested key. Apple's documentation states that a compromised app can falsify its own checks, that not all devices support the service, and that keys do not survive reinstallation, device migration or restoration from backup. **Google Play Integrity** returns a verdict with `requestDetails`, `appIntegrity` (`PLAY_RECOGNIZED`, `UNRECOGNIZED_VERSION`, `UNEVALUATED`), `deviceIntegrity` (`MEETS_DEVICE_INTEGRITY` by default; `MEETS_BASIC_INTEGRITY` and `MEETS_STRONG_INTEGRITY` opt-in), `accountDetails` and `environmentDetails`; the server must first check the package name, the request hash or nonce, and the timestamp.

Enterprise One uses attestation at three points: at first registration of the app's DPoP key (the key is accepted only with a valid attestation), as an input to C-05's sign-in risk score, and before high-value actions (an assertion over the payment request). An app without attestation support is not blocked: it gets lower limits and more step-up. Attestation never replaces the passkey.

### 46.4.9 Deep linking and redirect URI security

Deep links carry more than authorization responses — password-reset links, payment confirmations, magic links. Each is a capability delivered to whichever app the operating system chooses. Rules: use verified `https` links for anything carrying a code or token; never put long-lived secrets in links; make link tokens single-use and short-lived; validate in the app that the link's parameters belong to a transaction this app started. On the AS side: exact redirect URI matching (RFC 9700), no wildcards, no open redirectors on registered redirect hosts, and no shared "redirect proxies" — Lab 48's `RedirectProxy` shows that an attacker who starts the flow and controls the final destination receives a code that PKCE happily validates, because PKCE proves the code returns to the initiator, and the initiator is the attacker.

### 46.4.10 Application logout

Logout at Enterprise One is four steps: (1) the client clears local state (BFF session, app token store); (2) the client revokes the refresh token at C-03 (RFC 7009; Chapter 15), which also ends the access tokens derived from it where the AS supports that; (3) for web SSO, RP-initiated logout ends the IdP session (Chapter 16); (4) back-channel logout and CAEP `session-revoked` events tell other clients and APIs (Chapters 16, 40A). Mobile "log out of all devices" revokes every refresh-token family for the user. A lost phone is handled from the web: the customer lists sessions per device and revokes one, which revokes its token family and deregisters its DPoP key.

## 46.5 End-to-end flows

### 46.5.1 The BFF login and API call

Figure 46.1 shows the BFF's login and one API call.

```mermaid
sequenceDiagram
    participant Browser
    participant BFF as BFF (web.enterprise-one.example)
    participant AS as C-03 Customer AS
    participant GW as C-18 API gateway
    Browser->>BFF: GET /bff/login (pre-login cookie)
    Note over BFF: state, PKCE verifier, PAR
    BFF->>AS: POST /par (client auth, code_challenge, resource)
    AS-->>BFF: request_uri
    BFF-->>Browser: 302 to /authorize?request_uri=...
    Browser->>AS: passkey sign-in (C-08), consent
    AS-->>Browser: 302 /bff/callback?code&state&iss
    Browser->>BFF: GET /bff/callback?code&state&iss
    Note over BFF: state bound to this browser? iss = C-03?
    BFF->>AS: POST /token (code, code_verifier, client auth)
    AS-->>BFF: access token (5 min), refresh token (rotating)
    BFF-->>Browser: Set-Cookie __Host-e1sid (HttpOnly, Secure, SameSite=Lax)
    Browser->>BFF: GET /bff/api/accounts (cookie)
    BFF->>GW: GET /accounts (Bearer access token)
    GW-->>BFF: 200 (filtered)
    BFF-->>Browser: 200 (no tokens)
    Browser->>BFF: POST /bff/api/payments (cookie, Origin, X-CSRF)
    alt Origin or CSRF token wrong
        BFF-->>Browser: 403
    end
```
<!-- html-figure: ch46-mmd-1 -->

*Figure 46.1 — BFF login with PAR, PKCE and RFC 9207, and API calls through the BFF (C-03, C-18, TB-1, TB-3).*

### 46.5.2 Client designs against six attacks

Figure 46.2 compares three client designs.

<!-- html-figure: ch46-clients -->
<!-- static-only -->
*Figure 46.2 — Three client designs against six client-side attacks. Interactive in the HTML edition.*

| Attack | SPA, tokens in browser | SPA + BFF | Native app (system browser, keystore, DPoP, attestation) |
|---|---|---|---|
| Injected script | Tokens exfiltrated | Hijacking while open only | Not applicable to the app; WebView-free login |
| Infostealer copies storage | Tokens replayed | Cookie replayed until expiry (DBSC narrows) | Tokens useless without the hardware key |
| Malicious app claims redirect | Not applicable | Not applicable | Blocked with verified App Links / Universal Links |
| Embedded web view phishing | Not applicable | Not applicable | Blocked: system browser only |
| Repackaged client calls API | Indistinguishable | Not applicable (BFF is the client) | Flagged: attestation fails |
| Lost device | Session until expiry | Revoke session from another device | Revoke token family and DPoP key |
<!-- /static-only -->

### 46.5.3 A customer uses web banking through the BFF: a complete walkthrough

Ana, a customer, signs in to Enterprise One's web banking SPA on her laptop, views her accounts, makes a payment and logs out (flows AF-04, AF-05; decision AZ-01; revocation AZ-12). Each step names the component that acts.

1. **Pre-login (BFF).** The SPA's static code loads from `web.enterprise-one.example`. It has no OAuth logic. Ana clicks "Sign in"; the browser calls `/bff/login`, which sets a short pre-login cookie and generates `state`, a PKCE verifier and a nonce, all stored server-side against that cookie.
2. **Pushed request (BFF → C-03).** The BFF, a confidential client authenticating with Private Key JWT, pushes the authorization request (PAR) with the code challenge and `resource=https://api.enterprise-one.example/accounts`, and redirects the browser to C-03 with the returned `request_uri`.
3. **Authentication (C-03, C-08, C-05).** Ana signs in with her synced passkey (FS-02, Chapter 8). C-05 scores the sign-in (known device, usual country) as low risk. C-03 redirects to `/bff/callback` with `code`, `state` and `iss`.
4. **Callback checks (BFF).** The BFF checks that `state` belongs to the pre-login cookie of *this* browser, that `iss` is C-03 (RFC 9207), and redeems the code with the verifier and its client assertion. It receives a five-minute access token for the accounts API and a rotating refresh token, stores both server-side, deletes the pre-login state and sets `__Host-e1sid`.
5. **API call (BFF → C-18 → service).** The SPA requests `/bff/api/accounts`. The BFF attaches the access token; C-18 validates it (Chapter 45, AZ-01); the service decides object access (AZ-02). The SPA receives account data and an anti-CSRF token — never an OAuth token.
6. **Payment with step-up (AF-05).** Ana submits a 2,000 EUR payment. The browser sends the cookie, `Origin` and the anti-CSRF header; the BFF checks both and forwards. The payments service answers with an RFC 9470 challenge; the BFF starts a new authorization request with the payment's `authorization_details`; Ana approves with her passkey; the payment executes (Chapter 45, Section 45.5.3).
7. **Refresh (BFF → C-03).** Twenty minutes later, the access token has expired; the BFF refreshes server-side. The old refresh token is now single-use spent (rotation; Chapter 13).
8. **Logout (BFF → C-03 → C-30).** Ana clicks "Log out". The BFF destroys the session, revokes the refresh token at C-03, clears the cookie (`Max-Age=0`) and redirects to C-03's end-session endpoint to end the IdP session. C-03 emits back-channel logout to other relying parties and a CAEP `session-revoked` event through C-30 (Chapter 40A).
9. **Records.** C-03 logs sign-in, consent, step-up, refresh and revocation; the BFF logs session creation and end (session identifier hash, never tokens); C-38 correlates them with the API decisions.
10. **Final state.** No valid token, refresh token or session exists for this login; the laptop holds nothing reusable.

**Attack branch — a compromised third-party script.** A week later, a marketing analytics script loaded by the SPA is compromised at its CDN and starts reading storage and posting it to an attacker's server. There is nothing to read: no tokens are in storage, and the session cookie is `HttpOnly`. The script switches to hijacking: while Ana's page is open, it calls `/bff/api/payments`. It can read the anti-CSRF token from the page and send it from the same origin, so the BFF's checks pass — this is RFC 10017's client hijacking, which a BFF does not prevent. The payment is stopped at step 6's equivalent: the payments service demands step-up, as it does for every payment, and Ana's passkey prompt names a payee she did not choose; she cancels. Had she approved without reading the prompt, C-05's velocity rules and the payee-change limit (Chapter 45, API6) would cap the damage. The fixes that close the root cause are outside OAuth: a strict content security policy that does not allow the analytics origin to run in the banking app, subresource integrity for third-party scripts, and removing third-party script from authenticated pages.

**Failure branch — the IdP end-session redirect fails.** If C-03's end-session endpoint is unreachable at step 8, the BFF session and refresh token are already gone (the first two actions of step 8 happen server-side, before the redirect), so the application is logged out; only the IdP session survives, and the next visit will be a silent SSO. The BFF records the failure and retries the revocation event asynchronously.

### 46.5.4 The mobile app: extending FS-04

Flagship scenario FS-04 (Chapter 14, Section 14.5.3) walks the mobile app's sign-in and API call. This chapter adds three steps around it. **Before** the first sign-in, the app generates its DPoP key in the keystore and obtains an App Attest attestation or Play Integrity verdict over a C-03 challenge; C-03 registers the key with the attestation result. **During** sign-in, the response returns through a verified Universal Link or App Link, so a malicious app registering the same path receives nothing. **After**, each high-value request carries a fresh assertion; a repackaged app fails it, and C-05 raises the risk score so that the payment needs step-up or is refused. The failure branch is the device without attestation support: it is allowed, with lower limits, because attestation is a signal, not a gate for basic access.

## 46.6 Failure modes

### 46.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| BFF session store outage | Store down or partitioned | All users logged out | Replicated store; graceful re-login with SSO |
| Third-party cookie or storage changes | Browser privacy changes | Silent renew in iframes fails | BFF (first-party cookie); no iframe-based renewal |
| App link verification fails | `assetlinks.json` or AASA unreachable or wrong; Apple's CDN still serving a stale AASA (it refreshes within about a day; devices re-check about weekly) | Redirect opens the browser instead of the app | Monitor association files; change them well ahead of app releases; fallback page that hands off with the code still protected by PKCE |
| Attestation service unavailable | Apple or Google outage | Registrations and risk signals fail | Treat as "unevaluated"; do not block basic access |
| Refresh token rotation races | Parallel tabs or retries | Reuse detection revokes the family | BFF serialises refresh per session; grace window (Chapter 13) |
| Logout revocation fails | AS unreachable | Token remains valid | Revoke asynchronously with retry; short refresh-token idle limits |

*Table 46.4 — Operational failure modes of client security.*

### 46.6.2 Common mistakes

- Storing refresh tokens in `localStorage` "because the access token is short".
- A BFF that returns the access token to the SPA "for convenience" (a token-mediating backend in disguise).
- Relying on `SameSite` alone for CSRF protection.
- Wildcard or prefix redirect URI matching; redirect proxies.
- Login in a WebView; custom URL schemes for apps that could use verified links.
- Treating a passing attestation verdict as proof of the user.
- Logout that only deletes local state.

## 46.7 Trade-offs

### 46.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| SPA architecture | Browser client · token-mediating backend · BFF | BFF for business, sensitive or personal-data apps (RFC 10017); browser client only for low-risk apps | BFF: stateful server, extra hop |
| Mobile redirect | Claimed `https` · private-use scheme | Claimed `https` with verified association | Association file operations |
| Token binding | Bearer · DPoP | DPoP with hardware key for mobile; DPoP for browser clients only as replay defence | Key lifecycle; proof overhead |
| Attestation use | None · signal · gate | Signal for sign-in risk; gate for key registration and high-value actions | Platform dependency; unsupported devices |
| Logout scope | App · app + IdP · global | App + revocation always; IdP logout for shared SSO; "all devices" on demand | Users signed out of other apps |

*Table 46.5 — Client security decisions.*

### 46.7.2 Comparison with alternatives

Plain server-rendered applications remain the simplest secure web architecture and need no BFF; many "SPAs" could be server-rendered with progressive enhancement. Device-bound session credentials (DBSC, Chapter 10) bind the BFF's cookie to a TPM key and narrow infostealer replay. For native apps, platform passkeys plus a backend session issued after WebAuthn (no OAuth client in the app) is an alternative for first-party apps that do not need delegated API access; Enterprise One keeps OAuth because the app calls many APIs and needs step-up with RAR.

### 46.7.3 When not to use it

- **A BFF for a low-risk public SPA with no personal data.** A browser-based public client with code + PKCE, short-lived access tokens and rotated refresh tokens (RFC 10017's third architecture) is adequate; a BFF adds state and latency for little gain.
- **A BFF in front of a server-rendered application.** The server is already a confidential client; adding a BFF duplicates it.
- **App attestation as authentication.** Use passkeys or other authenticators for the user; attestation only says the app build and device look genuine, and on supported platforms some genuine devices fail it.
- **Private-use URI schemes where verified `https` links are available.** Use App Links or Universal Links; any app can register a scheme.
- **The device authorization grant for desktop or mobile apps with a browser.** Use the system browser with a loopback or claimed redirect; device flow invites remote phishing (Chapter 13).
- **DPoP in a browser as an XSS defence.** It prevents replay from elsewhere, not misuse from the page; use a BFF if XSS is the concern (Chapter 14).

## 46.8 Production reality

### 46.8.1 Architecture at Enterprise One

- **Web banking:** SPA plus BFF in each Region on the application's origin; Private Key JWT to C-03; PAR; session store replicated across zones; `__Host-` cookies with DBSC where browsers support it; strict CSP with no third-party script on authenticated pages; logout with revocation and RP-initiated logout.
- **Mobile app:** system browser; Universal Links / App Links for the redirect; DPoP key in Secure Enclave / StrongBox where available; App Attest and Play Integrity at key registration and for payments; refresh tokens bound to the DPoP key, 30-day idle limit (illustrative).
- **Partner web portals:** BFF pattern via the federation broker (Chapter 48).
- **Desktop tools for staff:** loopback redirect, OS credential store, workforce IdP C-01.

### 46.8.2 Operations and monitoring

Metrics: share of sessions with DPoP-bound tokens (mobile target 100%); attestation outcomes by app version and platform (spikes in `UNRECOGNIZED_VERSION` indicate repackaged apps); refresh reuse detections (Chapter 10); BFF CSRF refusals by origin; CSP violation reports; app-association file availability; logout revocation failures and retry backlog.

## 46.9 Security

| Category | Content |
|---|---|
| Assets | Refresh and access tokens; session cookies; DPoP keys; redirect URIs and app associations |
| Threat actors | Script injectors and compromised dependencies; malicious apps on the same device; infostealers; fraudsters with repackaged apps |
| Entry points | Page script; redirect URIs and deep links; local storage and backups; the API with stolen tokens |
| Trust boundaries | TB-1 (authorization responses); TB-0 (API calls); the device itself |
| Attack scenarios | Token exfiltration by XSS (Information disclosure); client hijacking (Elevation of privilege); redirect interception (Spoofing); WebView credential capture (Spoofing); repackaged app (Tampering); login CSRF (Spoofing); cosmetic logout (Elevation) |
| Preventive controls | BFF; HttpOnly `__Host-` cookies; CSP and SRI; exact redirect matching; verified app links; system browser; PKCE, PAR, RFC 9207; DPoP with hardware keys; attestation for key registration; revocation on logout |
| Detective controls | Refresh reuse; attestation failures; CSP reports; new-device sign-ins; CSRF refusals (Chapter 53) |
| Recovery | Revoke token families and sessions; deregister DPoP keys; force app update; rotate compromised scripts (Chapter 56) |

*Table 46.6 — Client security threat model.*

## 46.10 Practice

### 46.10.1 Practical implementation: Lab 48

Lab 48 (`labs/lab-48-spa-bff/`) builds a BFF on Lab 05's authorization server (code, PKCE, RFC 9207, rotation) and Lab 09's cookie helper: login with login-CSRF protection, the API proxy with Origin and anti-CSRF checks, server-side refresh and logout that revokes the grant. It models a token-holding SPA and injected script, RFC 8252 redirect checks (loopback any port, `localhost` refused, reverse-domain schemes, claimed `https` with association) and a deliberately vulnerable redirect proxy. 13 tests. The browser is modelled. Run `make test`.

### 46.10.2 Exercises

1. Make Lab 48's BFF check `Sec-Fetch-Site` and explain when it adds to the Origin check.
2. Implement "log out of all devices" in Lab 48: revoke every refresh-token family for the user.
3. Write the `assetlinks.json` and `apple-app-site-association` entries for Enterprise One's redirect path, and list who can change them.
4. Design a server-side verifier for App Attest assertions (counter, challenge, key) and decide what to do on a counter regression.
5. Classify three applications you know by Table 46.2 and choose an RFC 10017 architecture for each.

### 46.10.3 Investigation

Salt Labs disclosed on 24 May 2023 a flaw in Expo's `expo-auth-session` proxy (`auth.expo.io`), CVE-2023-28131. The proxy accepted a `returnUrl` query parameter, stored it in a cookie and, after the identity provider (for example Facebook) redirected back with the user's credentials, forwarded them to the stored return URL. An attacker crafted a link with the return URL set to the attacker's domain (bypassing a filter with mixed-case "hTTps"), set the cookie before the victim saw the proxy's confirmation prompt, and then sent the victim through the provider's login, so that the provider's response was relayed to the attacker — account takeover on services using the proxy with Facebook, Google, Twitter or Apple sign-in. After Salt Labs' private report, Expo shipped a hotfix on 18 February 2023 and later deprecated the proxy service. Analyse: why exact redirect URI matching at the provider did not help (the registered URI was the proxy's); why PKCE would not have helped in a code flow that the attacker initiated (Lab 48, `test_pkce_does_not_save_an_open_redirect_proxy`); which RFC 8252 mechanism removes the need for such a proxy (claimed `https` links per app); and what an authorization server operator should refuse to register.

### 46.10.4 Architecture challenge

Enterprise One will launch a desktop trading tool for business customers, a web portal for their accountants and a mobile approval app for their directors. Design the client architecture for each: client type, redirect mechanism, token storage and binding, attestation where applicable, step-up for approvals, session lifetimes, and a logout that works across all three when a director leaves the business customer.

### 46.10.5 Review questions

1. What can injected script do against a BFF, and what can it no longer do?
2. Why does RFC 8252 forbid embedded user-agents for authorization?
3. Which redirect option is strongest on mobile, and what makes it so?
4. What does App Attest prove, and what does Apple say it cannot prove?
5. Why did PKCE not save the Expo proxy?
6. List the four steps of a complete logout.

## Key takeaways

- Public clients cannot keep secrets; for sensitive SPAs, make the BFF the client (RFC 10017).
- A BFF stops token exfiltration but not hijacking while the page is open; CSP and step-up handle the rest.
- Native apps use the system browser, PKCE and verified `https` redirects (RFC 8252); keys in hardware, tokens bound with DPoP.
- App attestation is a risk signal and a key-registration gate, not user authentication.
- Redirect URIs are exact and owned; shared redirect proxies defeat PKCE.
- Logout revokes at the authorization server, not just in the client.

## Further reading

- RFC 10017, *OAuth 2.0 for Browser-Based Applications* — §6.1 BFF, §5.2.3 client hijacking.
- RFC 8252, *OAuth 2.0 for Native Apps* — §7 redirect options, §8.12 embedded user-agents.
- Apple, *Establishing your app's integrity* (App Attest); Google, *Integrity verdicts* (Play Integrity API).
- Salt Labs, *A new OAuth vulnerability that may impact hundreds of online services*, May 2023.

## Official references

- RFC 10017, *OAuth 2.0 for Browser-Based Applications*, BCP 212, August 2026 [RFC10017].
- RFC 8252, *OAuth 2.0 for Native Apps*, BCP 212, October 2017 [RFC8252].
- Apple, *Establishing your app's integrity*, developer.apple.com DeviceCheck documentation, accessed 2026-11-23 [APPLE-APPATTEST].
- Google, *Integrity verdicts*, developer.android.com Play Integrity documentation, accessed 2026-11-23 [GOOGLE-PLAY-INTEGRITY].
- Google, *Verify App Links*, developer.android.com, accessed 2026-11-23 [ANDROID-APPLINKS].
- Salt Security, *A New OAuth Vulnerability That May Impact Hundreds of Online Services*, 24 May 2023 [SALT-EXPO-2023].
