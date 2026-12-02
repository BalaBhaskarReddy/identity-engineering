---
chapter: "40"
title: "Continuous Authentication and Authorization"
part: "VI"
status: COMPLETE
version: 0.1.3
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "SSF transport, stream management and SET delivery: Chapter 40A"
  - "Session and token lifetimes, BFF and back-channel logout: Chapters 10 and 13"
  - "Step-up authentication mechanics and risk engines at sign-in: Chapter 7"
  - "Detection engineering behind risk signals: Chapters 53 and 55"
enterprise_one_elements: [C-01, C-03, C-05, C-15, C-18, C-19, C-29, C-30, C-31, C-38, AP-07, AP-08, TB-0, TB-3, AF-01, AF-04, AZ-12, R-01, R-03]
labs: ["28", "29"]
code: [labs/lab-28-device-aware-access/policy/device.rego, labs/lab-28-device-aware-access/src/posture.py, labs/lab-29-session-reevaluation/src/cae.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 40 — Continuous Authentication and Authorization

## Chapter overview

Most access decisions are made once — at sign-in — and then cached for hours in a session cookie, an access token or a refresh token. Everything that happens afterwards — the laptop's endpoint protection stops, the account is disabled, the session cookie is stolen and replayed from another continent, the user's risk rises — is invisible to the decision until the cache expires. Continuous authentication and authorization close that gap: decisions are re-evaluated when their inputs change, and the outcome may be to continue, to limit, to ask for stronger authentication, or to end the session.

This chapter explains continuous access evaluation as two mechanisms working together — bounded lifetimes and change signals — and the inputs that drive it: contextual identity, risk, device posture, location and behaviour. It covers how re-evaluation is triggered, how outcomes are expressed in protocols (RFC 9470 step-up challenges, `invalid_token`, claims challenges), how Microsoft's Continuous Access Evaluation and the OpenID CAEP events apply the idea, and what can go wrong: signals that are late, wrong, forged or ignored. Lab 28 builds a device-aware policy with four outcomes in OPA; Lab 29 re-evaluates live sessions on CAEP-shaped events. The investigation analyses the October 2023 compromise of Okta's support system, in which stolen session tokens were replayed against customers.

## Learning objectives

After studying this chapter you will be able to:

1. Explain why a token or session is a cached decision and how its lifetime bounds staleness.
2. Describe the triggers, inputs and outcomes of session re-evaluation.
3. Use device posture, risk, location and behavioural context as policy inputs with freshness limits.
4. Express re-evaluation outcomes in protocols: RFC 9470 challenges, token invalidation, re-authentication.
5. Map CAEP event types to the decisions they should trigger.
6. Design continuous evaluation that fails safely when signals are late, missing or forged.

## 40.1 Why

### 40.1.1 Historical background

The first answer to stale sessions was time: idle and absolute timeouts (Chapter 10) and short access-token lifetimes with refresh tokens (Chapter 13). Time bounds staleness but trades it against user friction and load: a 5-minute token means the IdP is asked every 5 minutes, and a 12-hour session means a disabled account works for up to 12 hours.

The second answer was **risk-based authentication** at sign-in (Chapter 7): the IdP considers device, location and behaviour before issuing a session, and asks for more when something looks wrong. Its limit is that it evaluates once.

The third answer, now standardised in pieces, is **change-driven re-evaluation**. Microsoft's Continuous Access Evaluation (CAE) in Entra ID has resource providers such as Exchange Online, SharePoint Online and Teams react to *critical events* — the account deleted or disabled, the password changed or reset, MFA enabled, all refresh tokens revoked by an administrator, high user risk detected — and enforce IP-location policy themselves; in exchange, tokens for CAE-capable sessions can live up to 28 hours, and Microsoft documents that event propagation can take up to 15 minutes while IP-location enforcement is instant. The OpenID Foundation standardised the cross-vendor version: the **Continuous Access Evaluation Profile (CAEP) 1.0**, an OpenID Final Specification of 29 August 2025, defines events such as session revoked, credential change and device compliance change, carried over the **Shared Signals Framework** (Chapter 40A). On the protocol side, **RFC 9470** (September 2023) gave resource servers a standard way to say "this token's authentication is not strong or fresh enough".

### 40.1.2 Problems being solved

- **The revocation gap**: disabled accounts, revoked credentials and ended employment that keep working until tokens expire.
- **Stolen session replay**: a valid session used from another device or network (R-01, R-03).
- **Posture drift**: a device compliant at sign-in and compromised an hour later.
- **Binary outcomes**: every change treated as a sign-out (users learn to ignore it) or as nothing.
- **Lifetime versus friction**: short lifetimes alone cost user experience and IdP capacity.

## 40.2 Foundations

### 40.2.1 Where this sits

<!-- html-figure: ch40-where -->
<!-- static-only -->
![Figure 40.0 — Where continuous authentication and authorization sit in the Zero Trust reference architecture (CD-7)](../../diagrams/canonical/CD-7.svg)

Highlighted in the interactive edition: Policy engine (C-15); Policy administrator; Policy enforcement (C-19); Device posture (C-31); Threat intelligence / SIEM (C-29); Activity logs (C-38); Identity management (C-01); Subject on device.
<!-- /static-only -->

*Figure 40.0 — Where continuous authentication and authorization sit in the Zero Trust reference architecture (CD-7).*

Continuous evaluation is the loop in canonical diagram CD-7 that runs *after* the first decision. Its inputs change: device posture from device management C-31 (Chapter 31A), user and session risk from the risk engine C-05 and detections in SIEM/ITDR C-29 (Chapter 55), account state and authentication strength from the workforce IdP C-01 and the customer IdP C-03 (Part II). When one changes, the policy administrator asks the policy engine C-15 again (Chapter 38), and the enforcement points — the access proxy C-19 for workforce applications, the API gateway C-18 for APIs (Chapter 45), CAE-capable SaaS applications — continue, limit, challenge or end the session. Changes travel between organisations and products as CAEP events over the Shared Signals hub C-30 (Chapter 40A); the outcome is decision AZ-12 (continuous session re-evaluation). Sessions and tokens themselves are Chapter 10's and Chapter 13's; the reference walkthrough of a compromised refresh token is flagship FS-09 (Section 10.5.3), and the leaver's revocation is FS-08 (Section 19.5.4). Decisions and their reasons go to C-38 and C-29.

### 40.2.2 Before you read

- **Chapter 7** — risk-based and step-up authentication; RFC 9470.
- **Chapter 10** — sessions, logout, FS-09.
- **Chapter 13** — access and refresh token lifetimes.
- **Chapter 38** — PE, PA, PEP; the trust algorithm.
- **Chapter 31A** — device identity and posture.

### 40.2.3 Key terms

| Term | Meaning |
|---|---|
| Continuous access evaluation | Re-evaluating an access decision during a session when its inputs change, not only at sign-in. |
| Critical event | A change that should end or re-evaluate sessions promptly (disablement, credential change, high risk). |
| Contextual identity | The subject's identity together with the device, network, location, time and behaviour of the request. |
| Risk level | A categorical assessment (low, medium, high) of user, session or device risk from a risk engine. |
| Device posture | The security state of a device as reported by device management: managed, compliant, encrypted, patched, protected, attested. |
| Re-evaluation trigger | An event or observation that causes a PEP or PA to ask for a new decision. |
| Step-up | A request for stronger or fresher authentication without ending the session (RFC 9470). |
| Claims challenge | A resource's response telling the client to obtain a new token satisfying additional requirements (Microsoft CAE term). |
| Revocation | Ending a session or invalidating tokens before their expiry. |

*Table 40.1 — Continuous evaluation terms.*

## 40.3 Mental models

### 40.3.1 A token is a cached decision

An access token, a session cookie and a SAML assertion each record a decision and carry it forward. Their lifetime is the decision's staleness budget: the longest period during which the world can change without the decision noticing.

**Rule:** set every lifetime as an explicit staleness budget for the resource's risk, and shorten it wherever no signal path exists.

### 40.3.2 Re-evaluate on change, not on a timer

Re-evaluating every minute is expensive and still a minute late; re-evaluating when an input changes is cheap and immediate. Timers remain the backstop for changes nobody signals.

**Rule:** drive re-evaluation by events, and keep lifetimes as the backstop for missed events.

### 40.3.3 Not every change is a sign-out

A higher risk level may call for proof of presence, an unhealthy device for browser-only access, a disabled account for termination. Four outcomes — continue, limit, step up, end — let policy be proportionate.

**Rule:** give policy at least four outcomes, and reserve session termination for changes that no re-authentication can fix.

### 40.3.4 A signal is an input, not a verdict

A risk engine's "high" and a transmitter's "not compliant" are claims from another system, with their own error rates and delays. The receiver's policy decides what they mean for its resources.

**Rule:** treat every signal as a policy input with a source, a timestamp and a trust level, never as a command to obey blindly.

### 40.3.5 The newest fact wins

Events arrive late, out of order and twice. A delayed "compliant" must not undo a newer "not compliant".

**Rule:** order signals by the time the event occurred, per subject and type, and make processing idempotent.

## 40.4 Mechanics

### 40.4.1 Continuous access evaluation

Continuous evaluation combines two mechanisms:

1. **Bounded lifetimes**: sessions and tokens expire and must be renewed, and renewal is a new decision. This needs no cooperation from anyone and catches everything, late.
2. **Change signals**: when an input changes, the system that notices it tells the systems that hold cached decisions, and those re-evaluate. This is fast but only as complete as the signal paths.

Signals can be **pushed** to the enforcement point (CAEP events, Chapter 40A), or **observed** by it — the resource notices that the request comes from a new IP address, or that the token's `auth_time` is older than a credential change it knows about. Microsoft CAE uses both: critical events are pushed from Entra ID to the resource provider, while IP-location policy is evaluated by the resource provider on each request. When a resource rejects a not-yet-expired token, a CAE-aware client receives a claims challenge, goes back to Entra ID with its refresh token, and Entra ID re-evaluates all conditions before issuing a new token. The same pattern — reject with a machine-readable reason, client returns to the authorization server, new decision — is what RFC 9470 standardises for authentication strength (Section 40.4.8).

### 40.4.2 Contextual identity

Identity alone answers "who". Context answers "who, on what, from where, how, when": the device and its posture; the network and its reputation; the location; the time; the authentication method and its age (`acr`, `amr`, `auth_time`); and the pattern of recent behaviour. Each context attribute needs a **source** (device management, the proxy's view of the connection, the IdP, the risk engine) and a **freshness limit**. Context the client reports about itself — "I am compliant", "I am in the office" — is not a source; Lab 28's PEP ignores client posture claims and its test proves it.

### 40.4.3 Risk-based access

A risk engine (C-05) combines signals — impossible travel, anonymising networks, credential-stuffing patterns, leaked-credential matches, unusual access patterns — into a risk assessment of a user, a session or a device. Enterprise One consumes it as a **level** (low, medium, high), which is also how CAEP's `risk-level-change` event carries it, with `principal` values such as `USER`, `DEVICE` and `SESSION` and a recommended `risk_reason`. Levels map to outcomes in policy: in Lab 28, medium risk asks for step-up on sensitive and privileged resources and high risk denies everywhere. Using the level as one criterion rather than as the decision keeps outcomes explainable (Chapter 38, Section 38.4.4).

### 40.4.4 Device posture

Device posture is the most frequently changing input. Lab 28's policy requires, for sensitive resources, a managed and compliant device with an encrypted disk, healthy endpoint protection and operating-system patches no older than a per-tier limit, plus hardware attestation for privileged access; posture older than four hours counts as unknown (illustrative). The policy produces four effects, chosen in order:

*Listing 40.1 — Device-aware policy: effect chosen in order deny → step-up → limited → allow (excerpt of `labs/lab-28-device-aware-access/policy/device.rego`; Rego v1, OPA 1.22.4; teaching policy).*

```rego
effect := "deny" if count(deny_reasons) > 0

else := "step_up" if count(step_up_reasons) > 0

else := "limited" if {
	input.resource.tier == "standard"
	count(posture_reasons) > 0
}

else := "allow"

reasons := deny_reasons if effect == "deny"

else := step_up_reasons if effect == "step_up"

else := posture_reasons if effect == "limited"

else := set()
```

Writing this policy exposed a typical bug: a lookup of the required assurance level for an unknown resource tier made the *whole decision* undefined, which a careless PEP could read as "no objection". The fix keeps the decision defined, and the PEP treats an undefined decision as deny in any case (Lab 28 README).

### 40.4.5 Location and behavioural context

**Location** usually means the IP address seen by the enforcement point, mapped to named network ranges or geography. It is a weak signal for granting (addresses are easily borrowed through proxies) but a useful one for *lowering* trust: a session that moves between distant locations faster than travel allows, or appears on an anonymising network, is suspicious. Microsoft documents that only IP-based named locations are enforced in real time by CAE resources — not country locations or MFA trusted IPs — and that a strict location enforcement mode — in public preview when checked — removes a tolerance for mismatched IP views between Entra ID and the resource. **Behavioural context** — typing rhythm, navigation patterns, transaction patterns — can detect takeover within a session, but it is probabilistic, expensive and privacy-sensitive; Enterprise One uses transaction patterns for customer payments (fraud operations) and does not monitor workforce behaviour biometrically (Section 40.7.3).

### 40.4.6 Session re-evaluation

A re-evaluation needs a **trigger**, the **current inputs** and the **cached decision's identity** (which session, which tokens). Triggers at Enterprise One are: a CAEP event about the subject, device or session; a change observed by the PEP (new IP address, new device); a request for a more sensitive resource or action; and expiry. Where re-evaluation happens matters:

- **At the IdP or authorization server**, at refresh time: cheap, centralised, but late by up to the access-token lifetime.
- **At the PEP or resource**, on each request: immediate, but every PEP must receive signals and hold policy.

Enterprise One does both: C-01 and C-03 refuse refresh after critical events; C-19, C-18 and CAE-capable SaaS act on events immediately. Two implementation rules come from Lab 29. **Credential change invalidates sessions authenticated before it**, not those after — a not-before time per subject. **Events are ordered by `event_timestamp`** per subject and type, so a delayed older event is ignored rather than applied over a newer one. Listing 40.2 shows how Lab 29 maps policy effects to protocol responses.

*Listing 40.2 — Re-evaluation outcomes as protocol responses (excerpt of `labs/lab-29-session-reevaluation/src/cae.py`; Python 3.13; teaching code).*

```python
def _reevaluate(self, sid: str, s: dict, now: float, why: str) -> tuple[int, dict]:
    d = self._evaluate(s, now)
    self.log.append({"t": now, "sid": sid, "what": f"re-evaluate: {why}", "effect": d["effect"], "reasons": d["reasons"]})
    if d["effect"] == "deny":
        s["state"] = "ended"
        return 401, {"WWW-Authenticate": 'Bearer error="invalid_token", error_description="access re-evaluated: denied"',
                     "reasons": d["reasons"]}
    if d["effect"] == "step_up":
        s["state"] = "step_up"
        return 401, {"WWW-Authenticate": f'Bearer error="insufficient_user_authentication", acr_values="{d["acr_values"]}"',
                     "reasons": d["reasons"]}
    s["effect"] = d["effect"]
    return 200, {"effect": d["effect"]}
```

### 40.4.7 Dynamic authorization

Re-evaluating sessions is one form of dynamic authorization; the other is **per-request** evaluation, where the PEP asks the PDP on every request (or caches decisions for seconds). Per-request evaluation makes every input change effective at the next request without any signal, at the cost of PDP latency and capacity (Chapter 27). A middle path, used by Enterprise One's API gateway, caches decisions keyed on subject, resource and action for a short time and flushes the cache for a subject when a signal about that subject arrives. Claims inside tokens are the slowest-changing form: CAEP's `token-claims-change` event lets an issuer tell receivers that a claim — a group membership, a role — has a new value before the token expires.

### 40.4.8 Identity risk signals

CAEP 1.0 defines eight event types; Table 40.2 lists them with the decision Enterprise One's receivers take. The common optional claims are `event_timestamp`, `initiating_entity` (`admin`, `user`, `policy`, `system`), `reason_admin` and `reason_user`.

| CAEP event | Event-specific claims | Enterprise One receiver decision |
|---|---|---|
| `session-revoked` | none | End matching sessions; reject tokens issued for them |
| `token-claims-change` | `claims` (new values) | Re-evaluate with the new claims; refresh cached decisions |
| `credential-change` | `credential_type`, `change_type` (`create`, `revoke`, `update`, `delete`) | On revoke/update/delete: end sessions authenticated before the change |
| `assurance-level-change` | `namespace`, `current_level`, optional `previous_level`, `change_direction` | Re-evaluate; on decrease, step up where the resource requires the higher level |
| `device-compliance-change` | `previous_status`, `current_status` (`compliant`, `not-compliant`) | Re-evaluate device-dependent sessions; deny or limit |
| `session-established` | optional `fp_ua`, `acr`, `amr`, `ext_id` | Record; correlate for impossible travel |
| `session-presented` | optional `fp_ua`, `ext_id` | Record; detect use of a session from a new user agent |
| `risk-level-change` | `principal`, `current_level` (`LOW`, `MEDIUM`, `HIGH`), optional `previous_level`, recommended `risk_reason` | Re-evaluate; medium → step-up for sensitive resources; high → end |

*Table 40.2 — CAEP 1.0 event types and Enterprise One receiver decisions.*

RISC 1.0, published the same day, covers account-level events — account disabled or purged, credential compromise, identifier changed or recycled, recovery activated — and deprecates its own `sessions-revoked` in favour of CAEP's `session-revoked` (Chapter 40A).

### 40.4.9 Continuous trust assessment

Treating trust as continuous means accepting that it decays: an authentication becomes older, posture reports age, risk assessments go stale. Enterprise One's policies express decay as limits — `auth_time` within eight hours for workforce applications, posture within four hours, AAL3 authentication within 15 minutes for payment approvals (illustrative) — so that a session's trust falls below the resource's requirement at a predictable time, and the PEP asks for exactly what is missing. A trust *score* that rises and falls continuously is attractive on slides and hard to operate: users cannot tell what lowered it, and auditors cannot tell why an action was allowed.

### 40.4.10 Policy enforcement, revocation and re-authentication

PEPs express the outcomes in protocol terms:

| Effect | Workforce web (C-19) | API (C-18, resource servers) | Effect on the IdP side |
|---|---|---|---|
| Continue | Serve the request | Serve the request | — |
| Limit | Browser-only mode, no downloads | Read-only scopes honoured, writes refused (403) | — |
| Step up | Redirect to the IdP with `acr_values` or `max_age` (OIDC) | 401 with `WWW-Authenticate: Bearer error="insufficient_user_authentication"` and `acr_values` and/or `max_age` (RFC 9470) | IdP authenticates at the requested level; new token with new `acr` and `auth_time` |
| End | Delete the session; next request starts sign-in | 401 with `error="invalid_token"` | Refresh tokens revoked; CAEP `session-revoked` sent to other receivers |

*Table 40.3 — Re-evaluation outcomes in protocol terms.*

The RFC 9470 challenge carries what the client needs to succeed: the client does not guess, it asks the authorization server for a token at the stated `acr_values` or with authentication no older than `max_age` seconds.

## 40.5 End-to-end flows

### 40.5.1 The step-up round trip

Figure 40.1 shows the RFC 9470 round trip after a re-evaluation decides that fresher authentication is needed.

```mermaid
sequenceDiagram
    participant U as Browser / client
    participant RS as Resource server (PEP)
    participant P as Policy C-15
    participant AS as IdP / AS C-01
    participant R as Risk engine C-05
    R->>RS: CAEP risk-level-change (USER, MEDIUM) via hub C-30
    RS->>P: re-evaluate session (risk medium, sensitive)
    P-->>RS: step_up, acr_values aal2, max_age 0
    U->>RS: GET /approvals (access token)
    RS-->>U: 401 insufficient_user_authentication, acr_values, max_age
    U->>AS: authorization request with acr_values and max_age
    AS->>U: passkey ceremony (user present)
    AS-->>U: new access token (acr, fresh auth_time)
    U->>RS: GET /approvals (new token)
    RS->>P: evaluate (fresh auth_time)
    P-->>RS: allow
    RS-->>U: 200 OK
```
<!-- html-figure: ch40-mmd-1 -->

*Figure 40.1 — Step-up after re-evaluation: the risk engine's medium-risk signal makes the resource ask the policy again; the RFC 9470 challenge tells the client exactly what the authorization server must provide.*

### 40.5.2 Two changes in a live session

Figure 40.2 is interactive in the HTML edition: a device falls out of compliance, and separately the user's risk rises.

<!-- html-figure: ch40-reevaluation -->
<!-- static-only -->
*Figure 40.2 — Continuous evaluation in a live session: a device falls out of compliance, then risk rises. Interactive in the HTML edition.*

| Step | Device falls out of compliance | Risk rises |
|---|---|---|
| 1 | Request with access token (AAL2, managed laptop) | Request with access token |
| 2 | UEM: device-compliance-change, not-compliant | Risk engine: risk-level-change USER MEDIUM |
| 3 | Application re-evaluates with current posture | Application re-evaluates: risk medium, sensitive app |
| 4 | Policy: deny, endpoint protection is not healthy | Policy: step-up, fresh authentication |
| 5 | 401 invalid_token — session ended | 401 insufficient_user_authentication with acr_values |
| 6 | After remediation, a new sign-in and evaluation succeed | User re-authenticates with a passkey; request resumes |
<!-- /static-only -->

### 40.5.3 A hijacked workforce session is detected mid-session: a complete walkthrough

An infostealer on a treasury analyst's home computer — a personal machine she once used to read email in a browser — copies her workforce session cookie for the access proxy. The scenario shows each component's part in continuous evaluation (AZ-12).

1. **Normal session (C-01, C-19).** At 08:50 she signs in on her managed laptop with a passkey (AF-01). C-01 emits a CAEP `session-established` event with `acr` and `amr` to the hub C-30; C-19 creates a proxy session bound to her laptop's device certificate.
2. **Replay attempt (C-19).** At 09:20 the attacker replays the stolen cookie from a hosting provider's network abroad. C-19 never sees the cookie: the attacker's machine has no client certificate from the device CA, so the TLS handshake fails before any HTTP request is sent, because C-19 requires device certificates (Chapter 39). *This replay ends here.*
3. **The cookie that worked.** The same infostealer also captured a token for a SaaS collaboration application that does not require device certificates. The attacker uses it at 09:22. The SaaS tenant records a session use from a new user agent and network and, as a CAEP transmitter, emits `session-presented` with the user-agent fingerprint to C-30.
4. **Risk assessment (C-05, C-29).** The risk engine C-05 correlates the `session-established` at 08:50 from her home city with the `session-presented` at 09:22 from another continent: impossible travel for one subject, from a hosting network. It raises her risk to HIGH and emits `risk-level-change` (`principal` `USER`, `risk_reason` impossible travel) to C-30; SIEM/ITDR C-29 opens an incident.
5. **Re-evaluation at the IdP (C-01 → C-15).** C-01 receives the event, asks the policy engine C-15, which denies at high risk; C-01 revokes her refresh tokens and sessions and transmits CAEP `session-revoked` for her to every receiver (Chapter 40A).
6. **Re-evaluation at the receivers.** The SaaS tenant ends the attacker's session at the next request. C-19 ends her own proxy session too; the API gateway C-18 flushes cached decisions for her and rejects tokens issued before the event. Enterprise One's objective for receivers is one minute from event to enforcement (illustrative, FS-08).
7. **Recovery for the legitimate user.** On her laptop, the next request goes to sign-in. Because her risk is high, C-01 requires a fresh passkey authentication and a help-desk-verified confirmation before lowering it (Chapter 11's recovery rules); the incident responder confirms the home computer as the source.
8. **Records (C-38 → C-29).** The events (`session-established`, `session-presented`, `risk-level-change`, `session-revoked`), each receiver's action and its latency, and C-15's decisions with reasons are joined in C-29 by subject and `txn`. The latency of each receiver is a reported metric.

**Failure branch — the receiver that does not listen, and the false alarm.** Suppose the SaaS application in step 3 neither transmitted nor received CAEP events. Then step 4 would lack the `session-presented` evidence, and step 6 could not end the attacker's session there: the stolen token would work until it expired or the application's own session limit ended it (Microsoft Entra ID's default access-token lifetime for clients without CAE is one hour). Enterprise One's controls for such applications are bounded lifetimes (a contract requirement for session limits), conditional access at C-01 so that refresh requires a managed device, and preferring applications that are CAEP receivers in procurement. The opposite failure is the **false positive**: her company VPN exits abroad one morning, and impossible travel fires. At *medium* risk the policy asks for step-up, not termination, and she passes with her passkey; only *high* risk ends sessions. Calibrating the risk engine so that medium is common and high is rare is what keeps users from learning to ignore re-authentication.

## 40.6 Failure modes

### 40.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Signal delay | Queues, polling intervals, transmitter outage | Revocation slower than the objective | Measure event-to-enforcement latency; lifetimes as backstop; stream verification (Chapter 40A) |
| Out-of-order events | Retries, parallel paths | Older state overwrites newer | Order by `event_timestamp` per subject and type (Lab 29) |
| Signal storm | Risk engine misfire, mass event | Mass sign-outs | Rate limits per transmitter; medium → step-up rather than end; kill switch per event type |
| Undefined decisions | Policy bug, missing input | PEP treats "no answer" as allow | Undefined = deny; tests for unknown inputs (Lab 28) |
| Prompt fatigue | Every change triggers re-authentication | Users approve without thinking, or complain until policy is relaxed | Four outcomes; step-up only where the resource needs it |
| Clock skew | Receiver and transmitter clocks differ | Credential-change cut-offs misapplied | NTP; tolerance on not-before comparisons |

*Table 40.4 — Operational failure modes of continuous evaluation.*

### 40.6.2 Common mistakes

- Long-lived tokens justified by "we have CAE" while most receivers do not support it.
- Trusting device posture reported by the client.
- Ending sessions on every risk change, or never.
- Re-evaluating only at refresh time, so access tokens outlive revocation.
- Not re-checking `auth_time` and `acr` after a credential change.
- No monitoring of the signal paths themselves.

## 40.7 Trade-offs

### 40.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Staleness control | Short lifetimes only · lifetimes + signals | Signals where receivers support them; short lifetimes where they do not | Signal infrastructure versus IdP load and friction |
| Re-evaluation point | At refresh (IdP) · at each request (PEP) · both | Both for sensitive resources; refresh-only for low-risk SaaS | PEP signal handling |
| Outcomes | Allow/deny · four outcomes | Four outcomes for interactive users | Policy and UX design |
| Risk input | Score · level · none | Level as one criterion | Risk engine calibration |
| Location | Grant on location · lower trust on location · ignore | Lower trust only (impossible travel, anonymisers) | False positives from VPN egress |
| Event ordering | Arrival order · event time | Event time with per-type watermarks | State per subject and type |

*Table 40.5 — Continuous evaluation decisions.*

### 40.7.2 Comparison with alternatives

Short lifetimes alone are simple and universal but trade staleness against friction. Per-request PDP calls make every change effective at the next request without signals, at PDP cost. Proof-of-possession (DPoP, mTLS-bound tokens, DBSC; Chapters 10 and 14) makes stolen tokens useless off the device — it addresses replay, not revocation, and complements continuous evaluation rather than replacing it. Vendor CAE implementations work well inside one ecosystem; CAEP over SSF extends the same idea across vendors.

### 40.7.3 When not to use it

Continuous evaluation is the right default for interactive access to sensitive resources. It is the wrong choice, or needs a different form, in these situations:

- **Continuous behavioural monitoring of the workforce where law or works agreements limit it.** Keystroke dynamics and activity surveillance raise privacy and labour-law questions in many jurisdictions. Use event-driven re-evaluation on security signals (device, credential, risk from authentication events) instead, and document the decision.
- **Low-risk applications with frequent prompts.** Re-authentication prompts on every network change for a wiki teach users to approve prompts reflexively. Use longer staleness budgets and reserve step-up for sensitive resources and actions.
- **Offline and intermittently connected clients.** Field devices, aircraft systems and branch kiosks cannot receive signals or reach the IdP reliably. Use bounded offline lifetimes, device-bound credentials and local policy, and revoke on reconnection.
- **Service-to-service calls.** Workloads have no behavioural baseline worth scoring, and their "sessions" are seconds. Use short-lived, attested credentials (Chapters 32–33) and per-call authorization; revoke by rotating trust, not by risk events.
- **Receivers that cannot act on events.** Sending events to applications that ignore them creates false assurance. Shorten their token and session lifetimes, and put them behind a PEP that can act (C-19), until they can.
- **Risk scores as the sole basis for regulated decisions.** Payment approvals and access to customer data need explainable criteria. Use the risk level as one input with step-up, not as an automatic allow or deny.

## 40.8 Production reality

### 40.8.1 Architecture at Enterprise One

- **Lifetimes:** workforce access tokens 10 minutes, proxy sessions 30–60 minutes by sensitivity, `auth_time` limit 8 hours; customer tokens per Chapter 13 (illustrative values).
- **Signals:** C-01, C-03, C-31, C-05 and C-11 transmit through C-30; C-19, C-18, the customer BFFs and CAE-capable SaaS receive (Chapter 40A).
- **Policy:** device-aware and risk-aware rules in C-15 (Lab 28 pattern); four outcomes; medium risk → step-up, high → end.
- **IdP side:** refresh refused after critical events; refresh tokens revoked on high risk; Microsoft Entra ID's CAE enabled for Microsoft 365 workloads, with strict location enforcement evaluated for the operations tenant.
- **Ordering and idempotence:** receivers keep per-subject, per-type watermarks (Lab 29 pattern).

### 40.8.2 Operations and monitoring

Monitor event-to-enforcement latency per receiver (objective one minute, illustrative); events received but not acted on; step-up prompts per user per week; the proportion of medium versus high risk; sessions surviving a `session-revoked` (should be zero at receivers); and decisions taken with stale posture. Exercise the loop weekly with a synthetic user whose device is marked non-compliant.

## 40.9 Security

| Category | Content |
|---|---|
| Assets | Sessions and tokens; signal channels; the risk engine; device posture data; policy |
| Threat actors | Session thieves (infostealers, AiTM); attackers who forge or suppress signals; insiders who tune risk rules |
| Entry points | Stolen cookies and tokens; signal endpoints; risk engine inputs; device management |
| Trust boundaries | TB-0 (client ↔ PEP); TB-3 (identity plane ↔ runtime); transmitter ↔ receiver |
| Attack scenarios | Session replay from another device (Spoofing); forged `session-revoked` to sign out users (Denial of service); forged "compliant" to readmit a device (Spoofing); suppressed signals keep a stolen session alive (Repudiation/Elevation); poisoning risk inputs (Tampering) |
| Preventive controls | Device-bound sessions; signed and validated signals (Chapter 40A); posture from systems of record; four outcomes; event-time ordering |
| Detective controls | Impossible travel; `session-presented` from new agents; event latency and loss monitoring |
| Recovery | Revoke sessions and refresh tokens; reset risk after verified recovery (Chapter 56) |

*Table 40.6 — Continuous evaluation threat model.*

## 40.10 Practice

### 40.10.1 Practical implementation: Labs 28 and 29

**Lab 28** (`labs/lab-28-device-aware-access/`) is a device-aware policy in Rego with four effects, reasons and RFC 9470 `acr_values`, evaluated by the real OPA binary from a device-management inventory; 8 Rego and 8 Python tests, including stale posture, client claims ignored and engine failure. **Lab 29** (`labs/lab-29-session-reevaluation/`) is a resource server that re-evaluates live sessions with Lab 28's policy on CAEP-shaped events and IP changes, returns `invalid_token` or RFC 9470 challenges, resumes after step-up, applies credential-change cut-offs and ignores delayed older events; 8 tests. The inventory is illustrative and events are in-process (signed SETs over HTTPS are Lab 39). Run `make tools` and `make test` in each.

### 40.10.2 Exercises

1. Add a `limited` mode to Lab 29's resource server that refuses writes but serves reads, and a test.
2. Extend Lab 28 with network context: anonymising network → step-up for sensitive tiers. Where does the "anonymising" attribute come from, and how fresh must it be?
3. Implement `token-claims-change` in Lab 29: a group removed from the user must take effect at the next request.
4. Measure: generate 10,000 events in Lab 29 with random delays and verify that the final state equals the state from in-order processing.
5. Write Enterprise One's policy for when medium risk becomes high: which signals, which combinations, which false positives you accept.

### 40.10.3 Investigation

Okta's root-cause analysis of 3 November 2023 states that a threat actor had unauthorized access to its customer support case management system between 28 September and 17 October 2023, viewing files associated with 134 customers — less than 1% of its customers — some of which were HTTP archive (HAR) files containing session tokens; the actor used those tokens to hijack legitimate Okta sessions of five customers. The actor used a service account stored in the support system whose credentials had been saved to an employee's personal Google profile in Chrome on an Okta-managed laptop. 1Password reported suspicious activity on 29 September and BeyondTrust on 2 October, later providing an IP address that helped Okta identify the compromised account. Okta's remediation included disabling the service account, blocking personal Google profiles in Chrome on managed laptops, new detection rules, and session token binding based on network location for Okta administrators, who must re-authenticate when a network change is detected. Analyse: which of this chapter's mechanisms — device-bound sessions, location-based re-evaluation, `session-presented` signals, impossible-travel risk, step-up for administrative actions — would have stopped or shortened each hijack; why the fix was applied to *administrator* sessions first; what "network change" binding trades off (Section 40.4.5); why two customers detected the activity before the provider; and how CAEP events between Okta and its customers (Chapter 40A) could carry the signals both sides saw. Connect the case to Chapter 38's investigation: the credentials Cloudflare failed to rotate came from this incident.

### 40.10.4 Architecture challenge

Enterprise One's customer mobile app holds DPoP-bound tokens (Chapter 14) and its web channel uses a BFF (Chapter 10). Design continuous evaluation for customers: which signals exist (fraud scores, device integrity attestations, credential changes, account recovery), where re-evaluation happens (C-03 at refresh, the gateway C-18, the payments service), which outcomes apply to which actions (view balance, add payee, pay), how step-up is presented in the app, how false positives are kept low enough not to harm conversion, and what the fraud team sees.

### 40.10.5 Review questions

1. Why is a token a cached decision, and what does its lifetime bound?
2. Name the two mechanisms of continuous evaluation and what each catches.
3. Which critical events does Microsoft CAE evaluate, and what does it trade for them?
4. Name the eight CAEP 1.0 event types.
5. What does an RFC 9470 challenge carry, and why does that matter?
6. Why must events be ordered by event time rather than arrival?

## Key takeaways

- Sessions and tokens are cached decisions; lifetimes are staleness budgets and the backstop for missed signals.
- Re-evaluate on change: device posture, risk, credentials, location — each from a system of record, with freshness limits.
- Four outcomes — continue, limit, step up, end — keep policy proportionate; RFC 9470 tells clients exactly what to fix.
- CAEP 1.0 standardises the change events; receivers decide what they mean, in event-time order, idempotently.
- Continuous evaluation is only as complete as its receivers: where they cannot act, shorten lifetimes or put a PEP in front.

## Further reading

- OpenID Foundation, *OpenID Continuous Access Evaluation Profile 1.0*, Final, 29 August 2025.
- RFC 9470, *OAuth 2.0 Step Up Authentication Challenge Protocol*, September 2023.
- Microsoft Learn, *Continuous access evaluation* (Microsoft Entra), accessed 2026-11-23.
- Okta, "Unauthorized Access to Okta's Support Case Management System: Root Cause and Remediation", 3 November 2023.

## Official references

- OpenID Foundation, *OpenID Continuous Access Evaluation Profile 1.0*, OpenID Final, 29 August 2025 [OIDF-CAEP].
- OpenID Foundation, *OpenID RISC Profile Specification 1.0*, OpenID Final, 29 August 2025 [OIDF-RISC].
- IETF RFC 9470, *OAuth 2.0 Step Up Authentication Challenge Protocol*, Proposed Standard, September 2023 [RFC9470].
- Microsoft, *Continuous access evaluation*, Microsoft Learn, accessed 2026-11-23 [MS-CAE].
- Okta, *Unauthorized Access to Okta's Support Case Management System: Root Cause and Remediation*, 3 November 2023 [OKTA-2023].
