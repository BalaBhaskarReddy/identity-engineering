---
chapter: "40A"
title: "Shared Signals: SSF, CAEP and RISC"
part: "VI"
status: COMPLETE
version: 0.1.3
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "What receivers decide on each event (policy, outcomes, ordering): Chapter 40"
  - "Back-channel logout and session mechanics: Chapter 10"
  - "SCIM provisioning events (RFC 9967): Chapter 19"
  - "Detection pipelines that produce risk signals: Chapters 53 and 55"
enterprise_one_elements: [C-01, C-03, C-05, C-11, C-12, C-18, C-19, C-29, C-30, C-31, C-37, C-38, AP-08, TB-2W, TB-7, AF-01, AZ-12, LF-03, R-11]
labs: ["39"]
code: [labs/lab-39-shared-signals/src/ssf.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 40A — Shared Signals: SSF, CAEP and RISC

## Chapter overview

Continuous evaluation (Chapter 40) needs news to travel: the IdP that disables an account must tell every application holding a session for it; the device manager that sees endpoint protection stop must tell every enforcement point that admitted the device; the SaaS provider that sees a session used from a new continent must tell the customer's risk engine. Inside one product, that is an internal message. Across products and organisations it needs a standard — signed messages with agreed meanings, a way to subscribe, and a way to deliver.

The OpenID **Shared Signals Framework** (SSF) 1.0 is that standard, with two event profiles: the **Continuous Access Evaluation Profile** (CAEP) 1.0 for session-level events and the **Risk Incident Sharing and Coordination** (RISC) profile 1.0 for account-level events. All three became OpenID Final Specifications on 29 August 2025. They build on IETF work: **Security Event Tokens** (RFC 8417), **push** and **poll** delivery over HTTP (RFC 8935, RFC 8936) and **subject identifiers** (RFC 9493). This chapter explains each layer — the token, the subject, the stream and its management, delivery, verification — and the security properties a transmitter and a receiver must enforce. Lab 39 implements a transmitter and receiver over HTTPS with real signatures. The walkthrough extends flagship scenario FS-08 across organisations, and the investigation analyses the CircleCI incident disclosed in January 2023.

## Learning objectives

After studying this chapter you will be able to:

1. Describe a Security Event Token and the SSF rules for its claims.
2. Identify subjects with RFC 9493 identifier formats and SSF complex subjects.
3. Configure an SSF stream: metadata discovery, creation, events, subjects, status.
4. Implement push and poll delivery and validate SETs before acknowledging them.
5. Choose CAEP or RISC events for a scenario.
6. Defend a transmitter and a receiver against forged, replayed and harvesting requests.

## 40A.1 Why

### 40A.1.1 Historical background

Before shared signals, revocation across systems used three imperfect tools, each with a known limit. **Token and session lifetimes** bounded the damage but did not stop it (Chapter 40). **Logout protocols** — OpenID Connect back-channel logout and SAML single logout — ended sessions when a user signed out, but carried only "logged out", not "disabled", "credential compromised" or "device non-compliant" (Chapter 10). **Proprietary webhooks** between a vendor and its customers carried richer events, each with its own format, authentication and semantics, so every integration was bespoke.

The standards came in layers. The IETF's Security Events working group published the **Security Event Token** in July 2018 (RFC 8417): a JWT that states that a security event happened to a subject. It followed with **push-based** and **poll-based** delivery of SETs over HTTP in November 2020 (RFC 8935, RFC 8936) and **subject identifiers** for SETs in December 2023 (RFC 9493). In the OpenID Foundation, the Shared Signals working group defined the **Shared Signals Framework** for streams between transmitters and receivers, and two profiles of events: **RISC**, for account-level security events, and **CAEP**, for continuous access evaluation. All three were published as OpenID Final Specifications on 29 August 2025, and the Foundation announced their approval on 2 September 2025. For provisioning state rather than security events, SCIM has its own SET profile, RFC 9967 (May 2026; Chapter 19).

### 40A.1.2 Problems being solved

- **Cross-organisation revocation**: an IdP's disablement takes effect in SaaS tenants and partner applications within seconds, not at token expiry (R-11).
- **Shared risk**: a relying party's observation (session replay, new device) reaches the IdP's risk engine, and the reverse.
- **One format and contract** instead of a webhook per vendor.
- **Verifiable delivery**: receivers can check that a stream is alive.
- **Privacy-aware subjects**: events identify subjects in agreed formats, with controls on who learns what.

## 40A.2 Foundations

### 40A.2.1 Where this sits

<!-- html-figure: ch40a-where -->
<!-- static-only -->
![Figure 40A.0 — Where the Shared Signals Framework sits in the human identity lifecycle (CD-2)](../../diagrams/canonical/CD-2.svg)

Highlighted in the interactive edition: Shared Signals (C-30); SIEM / ITDR (C-29); IGA (C-11); Workforce IdP (C-01); Apps and SaaS; Logging (C-38); 8 Access evaluation; 11 Revocation.
<!-- /static-only -->

*Figure 40A.0 — Where the Shared Signals Framework sits in the human identity lifecycle (CD-2).*

Shared signals connect the lifecycle steps of canonical diagram CD-2 that happen *after* access is granted — access evaluation (step 8) and revocation (step 11) — to the systems that hold sessions. Enterprise One's **Shared Signals hub** C-30 is both a receiver and a transmitter: it receives SETs from the workforce IdP C-01, the customer IdP C-03, the IGA platform C-11 (whose leaver workflow is driven by the HR system C-12, Chapter 41), device management C-31 and the risk engine C-05 and SIEM/ITDR C-29, and transmits them over SSF streams to subscribed receivers — the access proxy C-19, the API gateway C-18, the customer BFFs, SaaS tenants and partner applications across TB-7. Each receiver applies the decisions of Chapter 40 (AZ-12). C-30 logs every SET it receives and sends to C-38 (AP-08). Provisioning changes travel separately, over SCIM from C-37 (Chapter 19); logout over OIDC back-channel logout (Chapter 10). This chapter extends flagship scenario FS-08 — the leaver — across organisations (Section 40A.5.3).

### 40A.2.2 Before you read

- **Chapter 40** — what receivers decide when an event arrives; CAEP event types (Table 40.2).
- **Chapter 12A** — JWT validation and typed JWTs.
- **Chapter 10** — sessions and back-channel logout.
- **Chapter 19** — SCIM and FS-08.

### 40A.2.3 Key terms

| Term | Meaning |
|---|---|
| Security Event Token (SET) | A JWT stating that a security event occurred to a subject (RFC 8417). |
| Transmitter | The party that sends SETs and offers the stream management API. |
| Receiver | The party that consumes SETs and configures streams at the transmitter. |
| Event stream | A transmitter–receiver subscription with configured events, subjects and delivery method. |
| Subject identifier | A JSON object identifying a subject in a stated format (RFC 9493): `email`, `iss_sub`, `opaque`, … |
| `sub_id` | The JWT claim carrying the subject identifier of an SSF SET (RFC 9493 §4.1). |
| Complex subject | SSF subject with members such as `user`, `device`, `session`, `tenant`. |
| Push delivery | Transmitter POSTs each SET to the receiver (RFC 8935, `urn:ietf:rfc:8935`). |
| Poll delivery | Receiver POSTs to the transmitter to fetch and acknowledge SETs (RFC 8936, `urn:ietf:rfc:8936`). |
| Verification event | An SSF event the receiver requests to check that a stream delivers. |

*Table 40A.1 — Shared Signals terms.*

## 40A.3 Mental models

### 40A.3.1 A SET is a signed statement of fact, not a command

RFC 8417 is explicit that security events are statements of fact and cannot be assumed to be commands or requests; the recipient decides what, if anything, to do. A `session-revoked` event says "the transmitter revoked this subject's session"; the receiver's policy says "therefore we end ours".

**Rule:** map each event type to a receiver policy decision; never execute an event.

### 40A.3.2 A stream is a contract

A stream fixes who sends what to whom, about whom, and how: issuer, audience, events, subjects, delivery method and endpoint, authorization. Both sides must hold to it — a SET outside the contract (wrong audience, unrequested event, unknown subject) is an error, not a bonus.

**Rule:** configure streams explicitly, review them like trust relationships, and reject what falls outside them.

### 40A.3.3 Validate, persist, then acknowledge

RFC 8935 requires the recipient to validate a SET — parse, authenticate, check audience and issuer, check it is accepted from this transmitter — and persist it before returning success; other processing can follow asynchronously. An acknowledged SET may be discarded by the transmitter.

**Rule:** acknowledge only what you have validated and stored; everything else gets an error code.

### 40A.3.4 Subjects are a privacy decision

Every subject identifier tells the receiver something, and every add-subject request tells the transmitter that the receiver is interested in someone. SSF warns about both: identifiers that let receivers correlate information they did not already have, and add-subject requests used to harvest information.

**Rule:** share events only about subjects both parties already know, in an identifier format both already use.

### 40A.3.5 Silence is not safety

No events may mean nothing happened — or a broken stream, a paused stream, a misconfigured audience. Verification events turn silence into a testable state.

**Rule:** verify every stream on a schedule and alert when verification fails, as you would for a heartbeat.

## 40A.4 Mechanics

### 40A.4.1 The Security Event Token

A SET is a JWT whose `events` claim is an object with at least one member, keyed by event-type URI, each with a JSON object payload. RFC 8417 requires `iss`, `iat` and `jti` (unique within an event feed), recommends `aud`, and makes `sub`, `txn` (transaction identifier correlating related events) and `toe` (time of event) optional; it recommends `typ` `secevent+jwt` and makes `exp` NOT RECOMMENDED, because a SET records something that already happened. SSF tightens this: the `typ` header must be `secevent+jwt`; the subject goes in the top-level `sub_id` claim and the JWT `sub` claim must not appear; `exp` must not be used; `txn` should be set, unique to the underlying event and shared by SETs with the same cause; and `iss` must match the stream's issuer and the issuer the receiver used to fetch the transmitter's configuration. A SET for Enterprise One's leaver looks like this (illustrative values):

```json
{
  "iss": "https://signals.enterprise-one.example",
  "iat": 1795400000,
  "jti": "6b1f0c2e9a7d4f3b8e21c5d0a4f7b913",
  "aud": "https://iap.enterprise-one.example",
  "txn": "8c2e1f6a0b4d4e7c9a3f2b5d6e8c1a0f",
  "sub_id": { "format": "iss_sub", "iss": "https://login.enterprise-one.example/workforce", "sub": "u-2001" },
  "events": {
    "https://schemas.openid.net/secevent/caep/event-type/session-revoked": {
      "event_timestamp": 1795400000,
      "initiating_entity": "policy",
      "reason_admin": { "en": "Leaver workflow: employment ended" }
    }
  }
}
```

The prohibition on `exp` and `sub` is not pedantry: RFC 8417 notes that ID-token validation does not check `typ`, so a SET that could pass as an ID token is dangerous.

### 40A.4.2 Subject identifiers

RFC 9493 defines identifier formats and their required members: `account` (`uri`), `email` (`email`), `iss_sub` (`iss`, `sub`), `opaque` (`id`), `phone_number` (`phone_number`), `did` (`url`), `uri` (`uri`) and `aliases` (`identifiers`); it also defines the `sub_id` JWT claim. SSF adds **complex subjects** with optional members `user`, `device`, `session`, `application`, `tenant`, `org_unit` and `group`, so that an event can say "this session of this user on this device". Enterprise One uses `iss_sub` for workforce users between its own systems (the IdP's issuer and subject are stable and not personal data in themselves), `email` with SaaS vendors whose accounts are keyed by email, and complex subjects with a `device` member for device-compliance events.

### 40A.4.3 Transmitter configuration metadata

A receiver discovers a transmitter from its issuer: SSF places the metadata at `/.well-known/ssf-configuration` inserted between the host and any issuer path. The metadata names the `issuer`, the `jwks_uri` (required if the transmitter signs), `delivery_methods_supported`, the management endpoints (`configuration_endpoint`, `status_endpoint`, `add_subject_endpoint`, `remove_subject_endpoint`, `verification_endpoint`), `authorization_schemes`, and `default_subjects` — `ALL` or `NONE` — which says whether a new stream covers every subject or only those added. Enterprise One's hub publishes `default_subjects: NONE`: receivers must add the subjects they serve.

### 40A.4.4 Stream management

The **configuration endpoint** manages streams: `POST` creates one (201), `GET` reads, `PATCH` updates, `PUT` replaces (200), `DELETE` removes (204). The stream's fields divide by who sets them: the transmitter supplies `stream_id`, `iss`, `aud`, `events_supported`, `events_delivered` and optionally `min_verification_interval` and `inactivity_timeout`; the receiver supplies `events_requested` and `description`; both concern `delivery`. For push, the receiver sets the delivery `endpoint_url` and may supply an `authorization_header` that the transmitter must then send with every request; for poll, the transmitter supplies the `endpoint_url`. The **status endpoint** reads (`GET`) and changes (`POST`) the stream's status: `enabled` (transmit), `paused` (do not transmit, and *should* hold events for later — though the transmitter *may* drop some of them), and `disabled` (do not transmit and do not hold). The **add-subject** endpoint (`POST`, 200) and **remove-subject** endpoint (`POST`, 204) manage the stream's subjects.

Management endpoints must use standard HTTP authentication and authorization tying the receiver to its streams and audiences; SSF does not mandate a scheme, and its examples use bearer tokens. Enterprise One uses OAuth client credentials with Private Key JWT (Chapter 34) for receivers calling its hub, and the vendor's documented scheme where Enterprise One is the receiver.

### 40A.4.5 Verification and stream-updated events

A receiver checks a stream by `POST`ing to the verification endpoint with an optional opaque `state`; the transmitter returns 204 and sends a **verification** event (`https://schemas.openid.net/secevent/ssf/event-type/verification`) over the stream, echoing the `state`. A 204 means only that the event was or will be sent; the receiver must not depend on its timing. Requests more frequent than `min_verification_interval` may get 429. When the transmitter changes a stream's status on its own, it must send a **stream-updated** event (`https://schemas.openid.net/secevent/ssf/event-type/stream-updated`, claims `status` and optional `reason`, `sub_id` of format `opaque` with the stream's identifier) — before pausing or disabling, and when re-enabling. Lab 39 implements both and tests that the stream-updated event arrives before a unilateral pause takes effect.

### 40A.4.6 Push delivery (RFC 8935)

The transmitter `POST`s each SET to the receiver's endpoint with `Content-Type: application/secevent+jwt` and `Accept: application/json` over TLS (at least 1.2, TLS 1.3 recommended), verifying the receiver's certificate. The receiver returns **202 Accepted** with an empty body, or **400** with a JSON body of `err` and `description`, using registered error codes: `invalid_request`, `invalid_key`, `invalid_issuer`, `invalid_audience`, `authentication_failed`, `access_denied`. Push suits receivers that can expose an HTTPS endpoint and need low latency.

### 40A.4.7 Poll delivery (RFC 8936)

The receiver `POST`s JSON to the transmitter's poll endpoint with optional members `maxEvents` (0 means acknowledge only), `returnImmediately` (default false: long poll), `ack` (array of `jti`s successfully received) and `setErrs` (object keyed by `jti` with `err` and `description`); the response contains `sets`, an object of SETs keyed by `jti`, and `moreAvailable`. The transmitter may redeliver unacknowledged SETs and may discard undelivered ones after deployment-specific limits; after acknowledgement, retention is the receiver's problem. Poll suits receivers that cannot accept inbound connections — partner applications behind strict firewalls, batch systems — at the cost of polling latency.

### 40A.4.8 Receiver validation

Listing 40A.1 is Lab 39's receiver-side validation: everything is checked before the receiver acts or acknowledges, and each failure maps to an RFC 8935 error code.

*Listing 40A.1 — Validating a SET before acknowledging it (excerpt of `labs/lab-39-shared-signals/src/ssf.py`; Python 3.13, PyJWT 2.15; teaching code).*

```python
def validate(self, token: str) -> dict:
    try:
        header = jwt.get_unverified_header(token)
    except jwt.InvalidTokenError:
        raise SetError("invalid_request", "not a JWT")
    if header.get("typ") != "secevent+jwt":
        raise SetError("invalid_request", "typ is not secevent+jwt")
    if header.get("alg") != "ES256":
        raise SetError("invalid_key", "unexpected algorithm")
    key = self.keys.get(header.get("kid"))
    if key is None:
        raise SetError("invalid_key", "unknown kid")
    try:
        c = jwt.decode(token, key, algorithms=["ES256"], options={"verify_aud": False, "verify_iss": False,
                                                                  "require": ["iss", "iat", "jti", "events"]})
    except jwt.InvalidSignatureError:
        raise SetError("invalid_key", "signature does not verify")
    except jwt.InvalidTokenError as e:
        raise SetError("invalid_request", f"malformed SET: {type(e).__name__}")
    if not isinstance(c["iat"], (int, float)) or c["iat"] > time.time() + self.LEEWAY:
        raise SetError("invalid_request", "iat is not a NumericDate or is in the future")
    if c["iss"] != self.expected_issuer:
        raise SetError("invalid_issuer", "issuer not accepted")
    if self.aud not in (c["aud"] if isinstance(c.get("aud"), list) else [c.get("aud")]):
        raise SetError("invalid_audience", "SET not addressed to this receiver")
    if "exp" in c or "sub" in c or "sub_id" not in c:
        raise SetError("invalid_request", "SSF SETs carry sub_id and no exp or sub")
    return c
```

Two receiver duties sit outside this function. **De-duplication by `jti`**: redelivery is normal in poll mode, so the receiver acknowledges a duplicate but does not process it twice (Lab 39's test). **Ordering by event time**: the receiver applies events in `event_timestamp` order per subject and type (Chapter 40, Lab 29).

### 40A.4.9 CAEP and RISC events

CAEP's eight session-level events and the receiver decisions Enterprise One takes on each are in Table 40.2 (Chapter 40). RISC 1.0 defines account-level events:

| RISC event | Meaning | Enterprise One use |
|---|---|---|
| `account-credential-change-required` | The account was required to change a credential | Customer accounts after a breach notification |
| `account-purged` | The account was permanently deleted | Leaver retention ends (Chapter 41) |
| `account-disabled` | The account was disabled (optional reason `hijacking` or `bulk-account`) | Fraud lock of a customer account; workforce disablement to SaaS |
| `account-enabled` | The account was enabled | After verified recovery |
| `identifier-changed` / `identifier-recycled` | An email or phone identifier changed / was reassigned to a new user | Prevent account takeover via recycled phone numbers (Chapter 11) |
| `credential-compromise` | The identifier was found to be compromised | Leaked-credential feeds to the customer IdP |
| `opt-in`, `opt-out-initiated`, `opt-out-cancelled`, `opt-out-effective` | Account's participation in RISC event exchange | Customer consent where required |
| `recovery-activated`, `recovery-information-changed` | Account recovery started / recovery information changed | Recovery fraud detection (Chapter 11) |
| `sessions-revoked` | All sessions revoked — **deprecated**; use CAEP `session-revoked` | Not used |

*Table 40A.2 — RISC 1.0 event types.*

The split is a useful rule of thumb: **CAEP** for "something changed about access that is in progress", **RISC** for "something happened to the account".

### 40A.4.10 Neighbours: back-channel logout and SCIM events

Back-channel logout (Chapter 10) remains the right mechanism for "the user signed out of the IdP": it is widely supported by OpenID providers and relying parties (though optional, so not universal), and it is scoped to sessions the IdP created. SCIM's SET profile (RFC 9967, Chapter 19) carries provisioning changes — a resource created, modified, deactivated — between SCIM clients and service providers. SSF carries security events. A leaver produces all three: SCIM deactivates the account, CAEP revokes its sessions, and RISC tells account-oriented partners that the account is disabled.

## 40A.5 End-to-end flows

### 40A.5.1 Setting up a stream

Figure 40A.1 shows a receiver setting up a push stream with Enterprise One's hub and verifying it.

```mermaid
sequenceDiagram
    participant RX as Receiver (access proxy C-19)
    participant TX as Transmitter (hub C-30)
    RX->>TX: GET /.well-known/ssf-configuration
    TX-->>RX: metadata (issuer, jwks_uri, endpoints, delivery methods)
    RX->>TX: GET jwks_uri
    TX-->>RX: JWKS (ES256 keys)
    RX->>TX: POST configuration_endpoint (delivery push, endpoint_url, authorization_header, events_requested)
    TX-->>RX: 201 stream (stream_id, iss, aud, events_delivered)
    RX->>TX: POST add_subject_endpoint (stream_id, subject)
    TX-->>RX: 200
    RX->>TX: POST verification_endpoint (stream_id, state)
    TX-->>RX: 204
    TX->>RX: POST SET verification event with state (application/secevent+jwt)
    RX-->>TX: 202 Accepted
```
<!-- html-figure: ch40a-mmd-1 -->

*Figure 40A.1 — Stream setup: discovery, keys, creation, subjects and a verification round trip. The receiver checks that the metadata's issuer is the one it asked for, and that the verification event echoes its state.*

### 40A.5.2 Delivering events, and attacks on delivery

Figure 40A.2 is interactive in the HTML edition: a session-revoked event delivered by push and by poll, and five attacks.

<!-- html-figure: ch40a-ssf-delivery -->
<!-- static-only -->
*Figure 40A.2 — Delivering a CAEP event over SSF: push, poll, and five attacks. Interactive in the HTML edition.*

| Step | Push (RFC 8935) | Poll (RFC 8936) | Attacks |
|---|---|---|---|
| 1 | Leaver: C-01 disables the account and reports it | Transmitter queues the SET for the poll stream | Forged SET → 400 invalid_key |
| 2 | Transmitter builds a signed session-revoked SET per stream | Receiver polls with maxEvents and returnImmediately | SET for another audience → 400 invalid_audience |
| 3 | POST application/secevent+jwt with the agreed authorization header | Transmitter returns sets keyed by jti and moreAvailable | Push without the authorization header → 400 authentication_failed |
| 4 | Receiver validates type, algorithm, key, signature, issuer, audience, sub_id | Receiver validates each SET | Same jti twice → acknowledged, not reprocessed |
| 5 | 202 Accepted | Receiver acknowledges in the next poll (ack, setErrs) | add-subject for arbitrary users → treated as interest, not obligation |
| 6 | Receiver ends the subject's sessions | Receiver applies events in timestamp order | — |
<!-- /static-only -->

### 40A.5.3 FS-08 across organisations — the leaver's signals: a complete walkthrough

Section 19.5.4 owns the leaver walkthrough (FS-08); it named Shared Signals at step 3. This walkthrough follows those signals through every transmitter and receiver. A relationship manager's employment ends at 17:00.

1. **Cause (C-12 → C-11 → C-01).** At 17:00 the HR system C-12 marks her terminated; the IGA platform C-11 runs the leaver workflow and disables her account in the workforce IdP C-01 (Chapter 41).
2. **Event at the source (C-01 → C-30).** C-01 revokes her refresh tokens and sessions and, as a transmitter, sends two SETs to the hub C-30 on its stream: CAEP `session-revoked` and RISC `account-disabled`, with the same `txn` because they share a cause, `sub_id` in `iss_sub` format, `initiating_entity` `policy`.
3. **Validation at the hub (C-30 as receiver).** C-30 validates each SET against C-01's JWKS, issuer and its own audience, persists them, logs them to C-38 and returns 202.
4. **Fan-out (C-30 as transmitter).** For each stream whose `events_delivered` includes the event and whose subjects include her, C-30 creates a new SET signed with its own key, with the receiver's `aud` and the subject in the format agreed with that receiver: `iss_sub` for internal receivers, `email` for the SaaS collaboration tenant. The partner research portal (TB-7) receives only `session-revoked`; it did not request RISC events. SSF itself defines only transmitter–receiver pairs; the hub is Enterprise One's design, in which C-30 is a receiver of each source and a transmitter in its own name — so receivers trust C-30's issuer and keys, never the sources' directly, and the hub's signing key is as sensitive as any source's.
5. **Push to internal receivers (C-19, C-18).** C-30 POSTs to the access proxy and the API gateway with each stream's authorization header. Each validates (Listing 40A.1), persists, returns 202, then ends her sessions (C-19) or flushes cached decisions and rejects tokens issued before the event (C-18), as Chapter 40 describes.
6. **Push to the SaaS tenant.** The vendor's receiver validates and returns 202; its own session store ends her sessions. The 202 says only that the SET was accepted; the vendor's action is visible to Enterprise One only through the vendor's audit log, which C-29 ingests.
7. **Poll by the partner portal.** The partner's portal polls C-30 every 30 seconds (illustrative), receives the SET, validates it and acknowledges it in its next poll with `ack`. It ends her federated session.
8. **Evidence (C-38 → C-29).** For each receiver C-29 records the time from the C-01 event to the 202 (or acknowledgement) and, where available, to the receiver's own session-end log. Enterprise One's objective is one minute at receivers (illustrative, Section 10.8.1); the timestamps are the evidence for the leaver SLA that auditors test (Section 19.5.4, step 7).
9. **Final state.** No session at any receiver of the stream; account disabled at the source; RISC `account-disabled` recorded at the SaaS tenant, which suspends the account until SCIM deactivation arrives (Chapter 19).

**Failure branch — the stream nobody was watching.** Three weeks earlier, the SaaS vendor reconfigured its receiver and changed its expected audience value. Since then every push from C-30 has been answered with `400 invalid_audience`. C-30 kept the failed SETs and incremented a counter; nobody looked. In step 6 her session at the vendor survives — until the vendor's own session limit or SCIM deactivation ends it. Enterprise One's defences are built for this: C-30 requests a verification event on every stream every 15 minutes (illustrative, above `min_verification_interval`) and alerts the stream owner when verification fails or failed-SET counters rise; the leaver report of step 8 shows a receiver without a timestamp; and SaaS session lifetimes are bounded by contract as the backstop. The same defences catch the quieter variant — a vendor that *paused* the stream for maintenance: a stream-updated event should have arrived first, and its absence or the absence of verification responses is the alert. Silence was the symptom; verification made it visible.

## 40A.6 Failure modes

### 40A.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Receiver rejects every SET | Audience, key or issuer misconfiguration | Events lost silently | Failed-SET counters; scheduled verification; alerts to stream owners |
| Stream paused or disabled | Maintenance, unilateral change | Events held, dropped or never sent | Act on stream-updated events; verification; status polling |
| Key rotation mismatch | Transmitter rotates signing key; receiver caches JWKS | `invalid_key` rejections | Publish new keys before use; receivers refresh JWKS on unknown `kid` (Chapter 12A) |
| Poll backlog | Receiver down; `maxEvents` too small | Latency grows; transmitter may discard | Monitor `moreAvailable`; alert on backlog age |
| Duplicate processing | Redelivery after lost acknowledgement | Repeated side effects | De-duplicate by `jti` |
| Subject mismatch | Different identifier formats on each side | Events never match a session | Agree formats per stream; complex subjects with aliases where needed |

*Table 40A.3 — Operational failure modes of Shared Signals.*

### 40A.6.2 Common mistakes

- Acknowledging before validating, or validating without checking audience and issuer.
- Treating events as commands, or acting on event types the stream did not request.
- `default_subjects: ALL` on a stream to an external party.
- Not monitoring streams: no verification, no failed-SET alerts.
- Putting `exp` or `sub` in SETs, or accepting SETs that carry them.
- Using SSF for provisioning state that belongs in SCIM.

## 40A.7 Trade-offs

### 40A.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Delivery | Push · poll | Push for low latency where the receiver can expose an endpoint; poll behind strict firewalls | Push: inbound endpoint; poll: latency, transmitter retention |
| Topology | Point-to-point · hub | Hub (C-30) inside the enterprise to fan out and translate subjects; point-to-point for a single vendor | Hub is a critical component and a key holder |
| Default subjects | `ALL` · `NONE` | `NONE` for external receivers; `ALL` only for internal receivers that serve every user | Add-subject management |
| Subject format | `iss_sub` · `email` · `opaque` · complex | `iss_sub` internally; the vendor's account key externally; complex for device and session events | Mapping tables |
| Authentication of management API | Bearer tokens · OAuth with Private Key JWT · mTLS | OAuth with asymmetric client authentication (Chapter 34) | Client registration |
| Event profile | CAEP · RISC · both | CAEP for session effects; RISC for account effects; both for leavers | Receivers must handle both |

*Table 40A.4 — Shared Signals decisions.*

### 40A.7.2 Comparison with alternatives

Proprietary webhooks deliver the same kind of message with per-vendor formats and security. Back-channel logout covers only sign-out. SCIM events cover provisioning. Vendor continuous access evaluation (Microsoft CAE, Chapter 40) works inside one ecosystem. SSF is the cross-vendor transport for security events; its value grows with the number of transmitters and receivers that implement it.

### 40A.7.3 When not to use it

- **Inside one application or service.** Components of the same system should call each other or share a queue; SETs, streams and verification add overhead without adding trust.
- **Provisioning and attribute synchronisation.** Account creation, attribute changes and deactivation belong in SCIM (Chapter 19), with RFC 9967 events where push notification of provisioning changes is needed. SSF events say what happened to security state, not what the record now contains.
- **High-volume telemetry.** Sign-in logs and audit trails belong in the logging pipeline and SIEM (C-38, C-29). SETs are for events a receiver should act on.
- **As guaranteed delivery.** SSF lets a transmitter drop held events from a paused stream, and RFC 8936 lets it discard undelivered SETs under deployment conditions. Keep bounded session and token lifetimes as the backstop; never rely on SSF alone for revocation.
- **Receivers that cannot act.** Subscribing an application that has no way to end a session produces false assurance. Shorten its lifetimes or put a PEP in front instead (Chapter 40).
- **Sharing without a basis.** Events about people are personal data. Where there is no contractual or legal basis to tell a party about a subject, do not add the subject — SSF's own privacy considerations require that a transmitter confirm it may share before sending.

## 40A.8 Production reality

### 40A.8.1 Architecture at Enterprise One

- **Hub (C-30):** HA service in two regions; receives from C-01, C-03, C-11, C-31, C-05 and C-29; transmits to C-19, C-18, the customer BFFs, eight SaaS tenants and two partner applications (illustrative). Signing keys in KMS (C-26), rotated with overlap; JWKS published.
- **Streams:** one per receiver; `default_subjects: NONE` for external receivers; subjects added by C-11 when an identity is provisioned to the receiver, removed at deprovisioning.
- **Events:** CAEP `session-revoked`, `credential-change`, `device-compliance-change`, `risk-level-change`, `assurance-level-change`; RISC `account-disabled`, `account-enabled`, `account-purged`, `credential-compromise` (customers).
- **Monitoring:** verification every 15 minutes per stream; failed-SET and backlog alerts to stream owners; per-receiver latency dashboards.

### 40A.8.2 Operations and monitoring

Metrics: SETs sent and acknowledged per stream; error codes received; verification success; latency from source event to acknowledgement; poll backlog age; receivers with no successful delivery in 24 hours. Onboarding a receiver includes a test subject whose session is revoked during acceptance testing.

## 40A.9 Security

| Category | Content |
|---|---|
| Assets | Transmitter signing keys; stream configurations; subject lists; receiver session stores |
| Threat actors | Attackers forging events; malicious or compromised receivers harvesting subject information; insiders reconfiguring streams |
| Entry points | Push endpoints; poll and management endpoints; JWKS; subject management |
| Trust boundaries | Transmitter ↔ receiver (often TB-7); hub ↔ internal systems |
| Attack scenarios | Forged `session-revoked` mass sign-out (Denial of service); forged "compliant" or `account-enabled` (Spoofing); subject probing through error responses and harvesting through add-subject (Information disclosure); malicious subject removal to suppress events (Repudiation); replayed SETs (Tampering) |
| Preventive controls | Signed SETs validated against pinned JWKS; audience and issuer checks; authenticated management API bound to stream IDs; `default_subjects: NONE`; transmitters treat add-subject as interest and may answer without revealing existence |
| Detective controls | Rejected-SET logs; unusual add-subject volume; verification failures; stream configuration change audit |
| Recovery | Rotate signing keys; disable compromised streams; replay events from the hub's log to receivers after an outage |

*Table 40A.5 — Shared Signals threat model.*

SSF's own security considerations add three points Enterprise One implements: transmitters may answer remove-subject and add-subject without revealing whether the subject exists; transmitters may keep sending events after a malicious removal and receivers must tolerate them; and identifier choices should avoid giving receivers correlation they did not have.

## 40A.10 Practice

### 40A.10.1 Practical implementation: Lab 39

Lab 39 (`labs/lab-39-shared-signals/`) implements a transmitter and a receiver over real TLS 1.3 with ES256-signed SETs: metadata discovery with issuer check, JWKS, stream create/read/update/delete, status with held and dropped events, add/remove subject, verification with `state` and 429, stream-updated before a unilateral pause, push with RFC 8935 error codes and authorization headers, poll with `ack`, `maxEvents` and `moreAvailable`, and receiver validation, de-duplication and session revocation. 13 tests. The lab is a Python teaching implementation of SSF 1.0, CAEP 1.0, RFC 8935 and RFC 8936 (no PUT, no OAuth for the management API, synchronous delivery). Run `make test`.

### 40A.10.2 Exercises

1. Add PUT (replace) to Lab 39's configuration endpoint and a test that the receiver cannot change `iss`, `aud` or `stream_id`.
2. Implement JWKS refresh on an unknown `kid` in the receiver and a key-rotation test with overlap.
3. Add a RISC `account-disabled` handler that suspends the account in the receiver until an `account-enabled` arrives.
4. Make the transmitter retry failed pushes with exponential back-off and give up after a limit; show what the receiver sees.
5. Write the stream contract (events, subjects, format, delivery, authentication, verification interval, latency objective) for Enterprise One and one SaaS vendor.

### 40A.10.3 Investigation

CircleCI's incident report on its 4 January 2023 security incident states that on 16 December 2022 malware not detected by antivirus compromised an engineer's laptop and stole a valid, 2FA-backed SSO session cookie; the attacker impersonated the engineer remotely, escalated access to a subset of production systems — the engineer could generate production access tokens — and on 22 December exfiltrated customer environment variables, tokens and keys, together with encryption keys extracted from a running process. CircleCI learned of the activity on 29 December from suspicious GitHub OAuth activity reported by a customer, and alerted customers on 4 January 2023; its remediation included revoking API tokens, rotating OAuth tokens for customers, MDM- and antivirus-based malware detection and step-up authentication for production access, with plans for "reducing session trust". Analyse: which signals existed at each stage and in which system — endpoint, IdP, production access, GitHub — and which CAEP or RISC event types could have carried them (`session-presented`, `device-compliance-change`, `risk-level-change`, `credential-compromise`); who would have been transmitter and receiver for each; how long the window between theft and revocation could have been with shared signals and with Chapter 40's re-evaluation; why customers rotating secrets after notification is a RISC-shaped problem at scale; and which parts of the attack no signal would have prevented.

### 40A.10.4 Architecture challenge

Enterprise One wants SSF with its forty most-used SaaS vendors, half of which support SSF as receivers and a quarter as transmitters. Design the programme: the hub's role and key management, stream contracts by vendor class, subject formats and their privacy review, onboarding and acceptance tests, monitoring and the escalation path when a vendor's receiver fails, what replaces SSF for vendors that support neither role, and how inbound signals from vendors (session-presented, risk) feed the risk engine without letting one vendor sign out the whole workforce.

### 40A.10.5 Review questions

1. Which SET claims does RFC 8417 require, and which additional rules does SSF impose?
2. Name four RFC 9493 identifier formats and the SSF complex-subject members.
3. What do the stream statuses `enabled`, `paused` and `disabled` mean for events?
4. What must a push receiver do before returning 202?
5. How does poll delivery acknowledge SETs and report errors?
6. When do you use CAEP, RISC, SCIM events and back-channel logout?

## Key takeaways

- A SET is a signed statement of fact: SSF requires `typ` `secevent+jwt`, `sub_id`, and no `exp` or `sub`.
- Streams are contracts — events, subjects, delivery, authentication — discovered from `/.well-known/ssf-configuration` and managed through authenticated endpoints.
- Validate and persist before acknowledging; de-duplicate by `jti`; order by event time.
- CAEP carries session-level changes, RISC account-level ones; SCIM and back-channel logout keep their own roles.
- Verify streams on a schedule: silence is not safety, and lifetimes remain the backstop.

## Further reading

- OpenID Foundation, *OpenID Shared Signals Framework Specification 1.0*, Final, 29 August 2025 — Sections on stream management and security considerations.
- RFC 8417, *Security Event Token (SET)*, July 2018.
- RFC 8935 and RFC 8936, push and poll delivery of SETs, November 2020.
- RFC 9493, *Subject Identifiers for Security Event Tokens*, December 2023.
- CircleCI, "CircleCI incident report for January 4, 2023 security incident", January 2023.

## Official references

- OpenID Foundation, *OpenID Shared Signals Framework Specification 1.0*, OpenID Final, 29 August 2025 [OIDF-SSF].
- OpenID Foundation, *OpenID Continuous Access Evaluation Profile 1.0*, OpenID Final, 29 August 2025 [OIDF-CAEP].
- OpenID Foundation, *OpenID RISC Profile Specification 1.0*, OpenID Final, 29 August 2025 [OIDF-RISC].
- IETF RFC 8417, *Security Event Token (SET)*, Proposed Standard, July 2018 [RFC8417].
- IETF RFC 8935, *Push-Based Security Event Token (SET) Delivery Using HTTP*, Proposed Standard, November 2020 [RFC8935].
- IETF RFC 8936, *Poll-Based Security Event Token (SET) Delivery Using HTTP*, Proposed Standard, November 2020 [RFC8936].
- IETF RFC 9493, *Subject Identifiers for Security Event Tokens*, Proposed Standard, December 2023 [RFC9493].
- CircleCI, *CircleCI incident report for January 4, 2023 security incident*, January 2023 [CIRCLECI-2023].
