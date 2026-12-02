---
chapter: "7"
title: "Multi-Factor and Adaptive Authentication"
part: "II"
status: COMPLETE
version: 0.3.3
standards_checked: 2026-11-13
depth: Focused
omitted_template_sections:
  - "Passkeys as a second factor: Chapter 8; device identity and posture sources: Chapters 31A and 40"
  - "Production deployment and scalability: Chapters 57 and 60"
enterprise_one_elements: [C-01, C-03, C-05, C-08, C-31, AP-03, AZ-13, TB-2W, TB-2C, C-38, C-29, AF-04, AF-05, AF-01, TB-3]
labs: ["03"]
code: [labs/lab-03-mfa-stepup/src/mfa.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.3.0 retrofits the editorial rules of 2026-11-23 (Section 7.2.1 Where this sits with Figure 7.0 (CD-3); new Section 7.5.2 walkthrough of an adaptive sign-in and payment step-up with an MFA-fatigue failure branch; Section 7.7.2 When not to use it; Foundations subsections renumbered; 0.2.1 archived in archive/ch07-v0.2.1-rules/)"
---

# Chapter 7 — Multi-Factor and Adaptive Authentication

## Chapter overview

Multi-factor authentication (MFA) raises the cost of account takeover more than any other single control, but its methods differ widely. One-time passwords and push approvals stop password reuse and spraying, yet a real-time phishing proxy can relay them, and push prompts can be abused by bombarding a user until they approve. This chapter covers the MFA methods in use, their failure modes, and the adaptive layer that decides *when* to ask for more: risk signals, device posture and step-up. That layer includes the OAuth 2.0 Step Up Authentication Challenge Protocol (RFC 9470), which lets an API demand stronger or fresher authentication. Lab 03 implements OTP, number matching and RFC 9470 challenges.

## Learning objectives

After studying this chapter you will be able to:

1. Explain how HOTP and TOTP work and how to verify them safely.
2. State the limitations of SMS and voice codes and of push approvals, and the controls that reduce them.
3. Design adaptive authentication from risk signals and device posture without making it a single point of failure.
4. Implement step-up with RFC 9470 between a resource server, a client and an authorization server.

## 7.1 Why

### 7.1.1 Historical background

Hardware OTP tokens appeared in the 1980s. HMAC-based OTP (HOTP, RFC 4226, 2005) and time-based OTP (TOTP, RFC 6238, 2011) let phones generate codes from a shared secret, and authenticator apps made MFA cheap. SMS codes spread at the same time because they needed no app. Attackers adapted: SIM swapping redirected text messages, adversary-in-the-middle phishing kits relayed codes in real time, and "MFA fatigue" campaigns sent push prompts until a user approved — one route in the 2022 Uber breach (Chapter 1). Vendors answered with **number matching**; Microsoft enforced it for all Microsoft Authenticator push notifications from 8 May 2023. Standards bodies answered with phishing resistance: NIST SP 800-63B-4 requires a phishing-resistant option at AAL2 (Chapter 5).

### 7.1.2 Problems being solved

- **Passwords alone fall to reuse, stuffing and spraying** (Chapter 6).
- **Not all second factors are equal**: some are relayable, some interceptable, some abusable by repetition.
- **Uniform friction is wasteful**: prompting on every request trains users to approve without reading; never prompting leaves risky actions unprotected.
- **APIs need a way to demand more** than the session already proved.

## 7.2 Foundations

### 7.2.1 Where this sits

<!-- html-figure: ch07-where -->
<!-- static-only -->
![Figure 7.0 — Where multi-factor and adaptive authentication sit in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Person; Authenticator; Device platform; Browser or app; Workforce IdP (C-01); Customer IdP (C-03); MFA, passkeys (C-08); Risk engine (C-05); Session service; APIs.
<!-- /static-only -->

*Figure 7.0 — Where multi-factor and adaptive authentication sit in the authentication architecture (CD-3).*

Figure 7.0 highlights the second factor and the decision about *when* to ask for it. The claimant's second authenticator — a TOTP app, a push-approval app, a passkey — runs on a device platform and is verified by MFA and passkey services C-08 on behalf of the workforce IdP C-01 or the customer IdP C-03 (Chapters 6, 8). The risk engine C-05 is a policy information point for authentication: it receives device posture from device management C-31 (Chapter 31A), network and behavioural signals, and returns a score that can raise, never lower, what the verifier requires. The result travels as `acr`, `amr` and `auth_time` in the ID token and access token across TB-3 (Chapter 16); an API that finds them too weak or too old answers with an RFC 9470 challenge, which sends the user back to the IdP (Section 7.5.1). The transaction details that make a step-up meaningful for payments come from the authorization side: RAR for the payment's `authorization_details` (Chapter 15) and CIBA for decoupled approval (Chapter 20); session revocation after a risk event is Chapter 40A's Shared Signals.

### 7.2.2 Before you read

- **Chapter 5** — factors, authenticator types and AAL.
- **Chapter 6** — passwords and throttling; MFA is usually added on top of a password.
- **Chapter 4A** — HMAC, which HOTP and TOTP are built on.
- **The [Protocol primer](primer.html)** in the front matter — OAuth 2.0 and OpenID Connect basics, `acr`, `max_age`, PAR, DPoP, RAR, CIBA and RFC 9470 step-up, all used here before Part III teaches them.

### 7.2.3 Key terms

| Term | Meaning |
|---|---|
| OTP | One-time password: HOTP (counter-based, RFC 4226) or TOTP (time-based, RFC 6238) |
| Out-of-band | A second channel (SMS, voice, push) used to deliver or confirm a secret |
| Number matching | Push approval in which the user types a number shown on the sign-in screen |
| Step-up | Asking for stronger or fresher authentication for one sensitive action |
| `acr` / `max_age` | Requested authentication context class and maximum authentication age |

*Table 7.1 — Key terms — Multi-Factor and Adaptive Authentication.*

## 7.3 Mental models

### 7.3.1 A second factor that can be relayed is a speed bump

OTP codes and push approvals stop password reuse and spraying, but a real-time phishing proxy forwards them as fast as the user enters them.

**Rule:** treat OTP and push as protection against credential stuffing, not against phishing; plan the move to passkeys.

### 7.3.2 The user is part of the protocol — design for tired users

Push fatigue works because approving is easier than thinking. Number matching, context (location, app) and caps on prompts move the decision back to the user's attention.

**Rule:** never let a single tap approve a sign-in the user did not start.

### 7.3.3 Adaptive authentication decides *when*, not *whether*

Risk signals choose when to ask for more; they do not replace authentication. A model that can only lower friction becomes an attacker's target.

**Rule:** risk scores may add friction freely and remove it only within limits set by policy.

### 7.3.4 Assurance belongs to the action, not the session

A session established at AAL2 an hour ago is not enough for a 50,000 EUR payment now. Step-up lets the API, which knows the action, demand what it needs.

**Rule:** APIs state the `acr` and `max_age` they require; clients obtain it; sessions do not imply it.

## 7.4 Mechanics

### 7.4.1 One-time passwords

HOTP computes an HMAC over a counter shared by authenticator and verifier, truncates it dynamically and reduces it to typically six digits. TOTP replaces the counter with the current time divided by a step, normally 30 seconds. Verification rules:

- accept a small window of adjacent steps for clock skew, and **accept each code only once**;
- **limit attempts**: a six-digit code has a million values, so unlimited guessing succeeds;
- protect the shared seed as a recoverable secret, not a hash: the verifier must read it to compute codes, so store it encrypted under a custody key (Chapter 35), log every access, and never export it;
- enrol with a fresh seed delivered over an authenticated session (usually a QR code), and re-enrol on device change.

OTPs are not phishing-resistant: the user types the code into whatever page asks for it.

### 7.4.2 SMS and voice codes

Codes over the telephone network add the weaknesses of that network: SIM swap and number porting fraud, interception, and delivery failures abroad. They remain better than a password alone and are sometimes the only option for some users. Treat them as a fallback: allow them only for lower-risk operations, add carrier-port signals where available, and move users to app or passkey methods.

### 7.4.3 Push approval and number matching

Push sends an approval request to a registered app over an out-of-band channel. Two controls are now baseline:

- **Number matching**: the sign-in page shows a number that the user must type into the app, so approving a prompt the user did not start is not possible by tapping "Approve".
- **Fatigue limits**: one outstanding prompt at a time, a cap per hour, and an alert when the user rejects a prompt.

Show context in the prompt — application, location estimate, time — so users can spot a request they did not make. Number matching does not stop a phishing proxy that relays the number to the victim in real time; only phishing-resistant authenticators do (Chapter 8).

### 7.4.4 Adaptive authentication

Adaptive (risk-based) authentication decides how much to require from **signals**:

| Signal | Examples | Caveats |
|---|---|---|
| Device | Known device, managed and compliant (from UEM, C-31), device-bound key | Posture can be spoofed without hardware attestation (Chapter 31A) |
| Network | New country, anonymising service, impossible travel | IP geolocation is approximate; VPNs are common |
| Behaviour | Typing cadence, navigation, time of day | Privacy and bias; use as a weight, not a verdict |
| Threat intelligence | Credentials seen in a breach, address seen in spraying | Freshness |
| Transaction | Amount, new payee, privilege requested | Belongs to the authorization decision (Chapter 27) |

*Table 7.2 — Adaptive authentication.*

Design rules: risk can **raise** requirements, never lower them below a policy floor; the risk engine (C-05) is a PIP feeding the decision, and its outage must fail to the floor, not to "allow"; and decisions are logged with their signals for tuning and audit (Chapter 53).

## 7.5 End-to-end flows

### 7.5.1 Step-up and RFC 9470

Step-up raises the assurance of a session for a specific action. With OAuth, the API decides. RFC 9470 defines how: when an access token's authentication is too weak or too old, the resource server returns HTTP 401 with a `WWW-Authenticate: Bearer` challenge carrying `error="insufficient_user_authentication"` and the required `acr_values` and/or `max_age`. The client sends the user back to the authorization server with those parameters, the user authenticates as required, and a new token carries the `acr` and `auth_time` the API checks.

```mermaid
sequenceDiagram
    autonumber
    participant U as Customer
    participant C as Mobile app (client)
    participant AS as Customer IdP C-03 (authorization server)
    participant RS as Payments API (resource server)
    C->>RS: POST /payments (token: acr = urn:e1:acr:aal2, auth_time 40 min ago)
    RS-->>C: 401 WWW-Authenticate: Bearer error="insufficient_user_authentication", acr_values="urn:e1:acr:aal2", max_age="300"
    C->>AS: Authorization request with acr_values and max_age
    AS->>U: Authenticate with passkey
    AS-->>C: New access token (acr = urn:e1:acr:aal2, auth_time now)
    C->>RS: POST /payments (new token)
    RS-->>C: 201 Created
```
<!-- html-figure: ch07-mmd-1 -->

*Figure 7.1 — Step-up for a customer payment at Enterprise One (C-03, TB-2C) using RFC 9470. The `acr` values are illustrative Enterprise One identifiers.*

Listing 7.1 shows the resource-server side from Lab 03.

*Listing 7.1 — RFC 9470 challenge (excerpt of `labs/lab-03-mfa-stepup/src/mfa.py`; Python 3.13; teaching code)*

```python
def check_step_up(token_claims: dict, req: Requirement, now: float) -> tuple[int, dict]:
    """Return (HTTP status, headers). 401 with an RFC 9470 challenge if the token's authentication
    is too weak or too old; 200 otherwise. The client then sends the user back to the authorization
    server with acr_values and max_age taken from the challenge."""
    weak = ACR_RANK.get(token_claims.get("acr"), 0) < ACR_RANK[req.acr]
    stale = req.max_age is not None and now - token_claims.get("auth_time", 0) > req.max_age
    if weak or stale:
        params = [f'error="insufficient_user_authentication"',
                  f'error_description="{"A stronger" if weak else "A more recent"} authentication is required"',
                  f'acr_values="{req.acr}"']
        if req.max_age is not None:
            params.append(f'max_age="{req.max_age}"')
        return 401, {"WWW-Authenticate": "Bearer " + ", ".join(params)}
    return 200, {}
```

### 7.5.2 Adaptive sign-in and payment step-up: a complete walkthrough

A customer signs in to the mobile app from a new phone and then adds a payee (flows AF-04 and AF-05). Each step names the component that acts and what is recorded.

1. **Sign-in starts.** The app sends an authorization request to the customer IdP C-03 (Chapter 14). She enters her username; C-03 finds her account in C-04 with two enrolled methods: password plus TOTP, and a passkey synced within her old phone's ecosystem, which her new phone, from another vendor, does not have.
2. **Risk scoring.** C-03 asks the risk engine C-05 for a score. Signals: a device never seen for this account, a mobile network in her home country, normal time of day, no breach hit on her credentials. Score: medium, because of the new device.
3. **Requirement.** Policy sets the floor for sign-in at AAL1 for browsing; a medium score raises it to two factors. C-03 asks for password and TOTP; she supplies both, and C-08 verifies the code within its window and records it as used (Section 7.4.1). The decision and its signals are logged for tuning (Section 7.4.4).
4. **Tokens.** C-03 issues tokens with `acr` set to Enterprise One's AAL2 value, `amr` listing password and OTP, and `auth_time` (Chapter 16). The app offers to register a passkey on the new phone; she accepts, which requires the fresh AAL2 authentication she has just completed (Chapter 11).
5. **The sensitive action.** Forty minutes later she adds a payee and sends 900 EUR. The payments API (resource server) requires AAL2 no older than five minutes for payee changes and payments (Section 7.8.1). Her token's `auth_time` is forty minutes old.
6. **Challenge.** The API returns 401 with `WWW-Authenticate: Bearer error="insufficient_user_authentication", acr_values=..., max_age="300"` (Listing 7.1). Nothing is executed; the attempt is logged.
7. **Step-up.** The app sends her back to C-03 with those parameters. C-05 rescores: the device is now known and has a registered passkey, the transaction is a new payee. C-03 asks for the passkey; she verifies with her fingerprint; C-08 verifies the signature against the new public key.
8. **Retry and decision.** The app retries with the new token. The API's check passes; its authorization decision (Chapter 27) then evaluates the payment itself — amount, payee, account ownership, the step-up result (AZ-11). The payment executes, and a payee-added notification goes to her registered channels.
9. **Records.** C-03 logs both authentications with their signals and `amr`; the API logs the challenge, the retry and the decision with the token identifiers; all reach SIEM/ITDR C-29 through the logging pipeline C-38, where a payee change minutes after a sign-in from a new device is itself a fraud-detection feature (Chapter 53).

**Failure branch — MFA fatigue.** A workforce user still on push approval (a temporary method, Section 7.8.1) has had her password phished. The attacker signs in to the workforce IdP C-01 repeatedly, hoping she will tap *Approve* to stop the prompts. Three controls act in turn: number matching means tapping is not enough — she would have to type the number shown on the attacker's screen, which she cannot see; fatigue limits allow one outstanding prompt and a small number per hour, so the barrage stops; and when she rejects a prompt, C-01 raises an alert, so the help desk resets her password and C-29 looks for the same source elsewhere. The control that would have ended the attack at the first attempt is the one Section 7.3.1 argues for: a device-bound passkey, which cannot be approved for an attacker's origin at all. If the attacker instead relays the number in real time from a phishing page she is looking at, number matching does not help — the reason push remains a temporary method at Enterprise One.

## 7.6 Failure modes

### 7.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Push service outage | Vendor or mobile platform notification failure | Users cannot complete MFA | TOTP or passkey as second method |
| SMS delivery failure or delay | Carrier filtering, roaming, international routes | Codes expire before arrival; support spikes | Longer-lived alternative; move users off SMS |
| Clock drift on TOTP devices | Unsynchronised phones or hardware tokens | Valid codes rejected | ±1 step window; resynchronisation flow |
| Risk engine false positives | New device, travel, VPN egress | Legitimate users challenged or blocked | Tune with feedback; allow strong-auth override |
| Risk engine outage | Signal sources unavailable | Either everyone challenged or nobody | Defined fail-safe: default to step-up for sensitive actions only |
| Step-up loops | Client cannot satisfy the requested `acr`; IdP and API disagree on values | User stuck in redirects | Shared `acr` vocabulary; clear error after one attempt |

*Table 7.3 — Operational failure modes — Multi-Factor and Adaptive Authentication.*

### 7.6.2 Common mistakes

- Calling any second factor "strong" and stopping there.
- Unlimited OTP attempts, or accepting a code twice.
- Push without number matching or rate limits.
- Letting a risk score *lower* requirements below policy.
- Step-up enforced only in the user interface, not by the API.

## 7.7 Trade-offs

### 7.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Second factor | Passkey · TOTP app · push with number matching · SMS | Passkeys first; TOTP or push as fallback; SMS only where nothing else is possible | Device requirements; SMS phishing and SIM-swap risk |
| Adaptive engine | Vendor risk engine · rules · none | Vendor or rules for large consumer populations | Opacity, false positives, privacy review |
| Step-up mechanism | RFC 9470 challenges · re-run authorization with `max_age` and `acr_values` · app-specific confirmations | RFC 9470 for APIs; re-authorization in browser apps | Client support for challenges |
| Remembered devices | Allowed with expiry · never | Allowed for low-risk actions with device binding | Stolen device or cookie risk (Chapter 10) |
| Transaction signing | Generic MFA · dynamic linking to amount and payee | Dynamic linking for payments (EU SCA) | Device integration (Chapter 9) |

*Table 7.4 — Design decisions — Multi-Factor and Adaptive Authentication.*

### 7.7.2 When not to use it

Multi-factor and adaptive authentication are the right answer to password reuse. They are the wrong answer — or an incomplete one — in these places:

- **One-time codes or push as the defence against phishing.** A real-time relay delivers the code or the matched number to the genuine site (Section 7.3.1). Where phishing is the threat — staff, administrators, payments — use phishing-resistant authenticators (Chapter 8), and treat OTP and push as fallbacks with their limits stated.
- **SMS codes for anything that matters.** SIM swap and number porting move the factor to the attacker without touching the user's phone. Keep SMS for low-risk actions and notifications (Section 7.8.1); for recovery, prefer recovery codes or a second bound authenticator (Chapter 11).
- **A risk engine allowed to lower the bar.** "Low risk, skip MFA" turns every false negative into a bypass and makes the engine's outage a security event. Risk may raise requirements above a policy floor; the floor is set by the action's AAL, not by the score (Section 7.4.4).
- **Prompting on every request.** Uniform friction trains approval without reading — the precondition for MFA fatigue. Use assurance per action (Section 7.3.4): authenticate once at the session's level and step up for the action that needs more.
- **Step-up enforced only in the user interface.** If the API does not check `acr` and `auth_time`, a client that skips the step-up screen skips the control. Enforce at the resource server with RFC 9470, or not at all (Section 7.6.2).
- **MFA as a substitute for session and token protection.** Factors protect the moment of sign-in. A session cookie stolen by malware afterwards carries every factor with it; that is Chapter 10's problem (device-bound sessions, short lifetimes, revocation), not one more factor.

## 7.8 Production reality

### 7.8.1 Architecture at Enterprise One

| Population | MFA default | Step-up | Fallback |
|---|---|---|---|
| Workforce (C-01) | Device-bound passkey (MFA in one authenticator); push with number matching only as a temporary method | Hardware key with PIN for privileged access and payment approvals (AZ-13, AAL3) | Help-desk recovery with proofing (Chapter 11) |
| Customers (C-03) | Synced passkey or password plus app TOTP | Payments and payee changes: fresh authentication within 5 minutes via RFC 9470 | SMS codes only for low-risk actions and recovery notifications |

*Table 7.5 — Architecture at Enterprise One.*

### 7.8.2 Operations and monitoring

Monitor MFA method mix, push rejections (a fatigue indicator), OTP failure bursts, SMS volume by country (toll fraud), step-up rates per API, and risk-engine latency and error rates. In Keycloak and most IdPs, step-up is configured by mapping `acr` values to authentication flows; keep that mapping in configuration as code (Chapter 57).

## 7.9 Security

| Threat (STRIDE) | Control |
|---|---|
| Real-time phishing relay of OTP or push (Spoofing) | Phishing-resistant authenticators for sensitive users and actions |
| MFA fatigue (Spoofing) | Number matching, prompt caps, rejection alerts |
| SIM swap (Spoofing) | Avoid SMS for high-risk actions; port-out signals |
| OTP guessing (Spoofing) | Attempt limits, one-time use |
| Seed theft from the verifier (Information disclosure) | Encrypt seeds under key custody; re-enrol after compromise |
| Risk engine outage or manipulation (Denial of service, Elevation of privilege) | Fail to the policy floor; signals as PIP inputs, not as decisions |
| Downgrade to the weakest enrolled factor (Elevation of privilege) | Per-action minimum factor; remove SMS where a stronger factor is enrolled |

*Table 7.6 — Threats and controls — Multi-Factor and Adaptive Authentication.*

## 7.10 Practice

### 7.10.1 Practical implementation: Lab 03

Lab 03 (`labs/lab-03-mfa-stepup/`) implements HOTP and TOTP and checks them against the test vectors published in RFC 4226 and RFC 6238; TOTP verification with skew window, one-time use and attempt limits; push with number matching and fatigue caps; and RFC 9470 challenges. Its 8 tests pass on Python 3.13. The plan used Keycloak's flows; this version is standalone Python, recorded as a deviation.

### 7.10.2 Exercises

1. **Lab 03.** Extend `TotpVerifier` to store the seed encrypted with AES-GCM under a key from a KMS stub, and show that a database dump alone does not reveal it.
2. **Policy.** For Enterprise One's customer plane, write the rules that decide when to step up, using at least three signals, and the floor when the risk engine is unavailable.
3. **RFC 9470.** Add `max_age` handling to a client: on a 401 challenge, start a new authorization request with the received parameters.

### 7.10.3 Investigation

Reconstruct the September 2022 Uber intrusion from public reporting: repeated push prompts plus a message impersonating IT support. Map each step to a control in this chapter (number matching, prompt caps, phishing-resistant MFA) and decide which single control would have stopped it earliest.

### 7.10.4 Architecture challenge

Design step-up across Enterprise One's corporate-banking API: which endpoints require which `acr` and `max_age`, how the API gateway (C-18) emits RFC 9470 challenges, how the web BFF and mobile app satisfy them, and how you prevent a client from caching an old high-assurance token for later payments.

### 7.10.5 Review questions

1. Why must a TOTP verifier accept each code only once?
2. What does number matching stop, and what does it not stop?
3. Why should a risk engine's failure not lower requirements?
4. Which HTTP status, header and error code does RFC 9470 use, and which parameters can it carry?

## Key takeaways

- OTP and push stop reuse and spraying, not real-time phishing.
- Number matching and prompt caps are baseline for push; SMS is a fallback.
- Adaptive authentication raises requirements; it never removes the floor.
- RFC 9470 lets the API, which knows the risk of the operation, demand stronger or fresher authentication.

## Further reading

- RFC 9470, *OAuth 2.0 Step Up Authentication Challenge Protocol* — short and directly implementable; Section 6 covers how resource servers learn `acr` and `auth_time`.
- RFC 4226 and RFC 6238 — HOTP and TOTP, with the test vectors Lab 03 uses.
- NIST SP 800-63B-4, out-of-band and OTP authenticator requirements, including the restrictions on the telephone network.

## Official references

Status checked on 2026-11-13.

| Key | Reference | Status |
|---|---|---|
| [RFC4226] | HOTP: An HMAC-Based One-Time Password Algorithm, December 2005 | Informational |
| [RFC6238] | TOTP: Time-Based One-Time Password Algorithm, May 2011 | Informational |
| [RFC9470] | OAuth 2.0 Step Up Authentication Challenge Protocol, September 2023 | Proposed Standard |
| [NIST-SP-800-63-4] | NIST SP 800-63B-4, July 2025 | NIST Final |

*Table 7.7 — Official references — Multi-Factor and Adaptive Authentication.*
