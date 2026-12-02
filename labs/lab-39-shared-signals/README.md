# Lab 39 — Shared Signals: transmitter, receiver, CAEP session revocation

**Chapter:** 40A · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, real TLS 1.3 (`ssl`), PyJWT 2.15 (ES256), cryptography 50; 13 tests pass.

**Deviation from the lab plan (recorded):** the plan named "an SSF implementation" connected to Lab 06's relying party. No SSF product runs here, so both sides are Python teaching code implementing the parts of SSF 1.0, CAEP 1.0, RFC 8935 and RFC 8936 that the chapter explains — over real HTTPS with real ES256 signatures. Not implemented: PUT (replace) of a stream, multiple streams per receiver policy, encrypted SETs, OAuth for the management API (static bearer tokens stand in), and retries with back-off. TLS keys are generated at test time into `.generated/`. Identifiers are illustrative.

## 1. Objective

- **Transmitter:** metadata at `/.well-known/ssf-configuration` (issuer, `jwks_uri`, `delivery_methods_supported`, endpoints, `default_subjects: NONE`); JWKS; stream create (201, `events_delivered` = supported ∩ requested, plus verification and stream-updated), read, update (PATCH), delete (204); status `enabled`/`paused`/`disabled` (paused holds events, disabled drops them); add (200) and remove (204) subject; verification (204, `state` echoed in the event, 429 inside `min_verification_interval`); stream-updated before a unilateral pause; poll endpoint supplied by the transmitter.
- **SETs:** ES256, `typ` `secevent+jwt`, claims `iss`, `iat`, `jti`, `aud`, `txn`, `sub_id`, `events` — no `exp`, no `sub`.
- **Push (RFC 8935):** `POST` with `Content-Type: application/secevent+jwt`, the stream's `authorization_header`; `202` on success; `400` with `{"err", "description"}` and the RFC's error codes.
- **Poll (RFC 8936):** `maxEvents`, `returnImmediately`, `ack`, `setErrs`; response `sets` keyed by `jti`, `moreAvailable`.
- **Receiver:** discovery with issuer check; validation before acknowledgement (type, algorithm, key, signature, issuer, audience, SSF claim rules); duplicate `jti` acknowledged but not reprocessed; CAEP `session-revoked` and `credential-change` end the subject's sessions.

## 2. Structure and commands

```text
lab-39-shared-signals/
├── Makefile
├── README.md
├── src/pki.py         test-time CA and server certificate (copy of Lab 26's)
├── src/ssf.py         Transmitter, Receiver, SetError, serve()
└── tests/test_ssf.py  13 tests
```

```sh
cd labs/lab-39-shared-signals
make test     # Ran 13 tests ... OK  (about 11 s: two HTTPS servers per test)
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Management requires authentication; receivers see only their own streams | Anyone can subscribe to another organisation's security events |
| Events only for added subjects; complex subject matching | Information harvesting about users the receiver has no relationship with |
| Forged signature, wrong audience, wrong issuer rejected | A forged `session-revoked` signs users out (denial of service), or a forged "compliant" re-admits a device |
| RFC 8935 error codes; failed SETs kept | Misconfigurations are silent; events are lost |
| Push authorization header checked | Anyone who finds the push URL can inject events |
| Verification echoes state; rate limited | A dead stream goes unnoticed; verification is abused for load |
| Paused holds, disabled drops; stream-updated first | Receivers believe they are protected while events are discarded |
| Duplicate SET not reprocessed | Redelivery causes repeated side effects |

## 4. Limits

One transmitter, one receiver per test; no persistence across restarts; delivery is synchronous inside `emit` (production transmitters queue and retry). Chapter 40 (Labs 28–29) shows what the receiver does with the signal.
