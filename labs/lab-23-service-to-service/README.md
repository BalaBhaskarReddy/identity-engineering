# Lab 23 — Service-to-service authentication: SVID mTLS and transaction-token propagation

**Chapter:** 30 · **Environment:** local (L; planned K) · **Status:** validated on 2026-11-23 — Python 3.13 `ssl` (OpenSSL 3.0.13), PyJWT 2.15.0, Lab 21's SPIRE teaching model; 11 tests pass. Re-validated 2026-11-24 on Python 3.12.3 and 3.13: 12 tests (regression test added for a peer that closes or sends garbage; see below).

**Deviation from the lab plan (recorded):** SVIDs come from Lab 21's teaching model rather than SPIRE on Kubernetes; services exchange JSON lines over TLS rather than HTTP (the Txn-Token travels in a field named after the `Txn-Token` header); the Transaction Token Service authenticates requesters by an argument rather than its own mTLS endpoint (exercise 2 in Chapter 30). The TLS 1.3 handshakes and SVID chain validation are real.

## 1. Objective

- `payments-api` and `ledger` require client X.509-SVIDs; clients check the server's **SPIFFE ID** (not DNS) before sending.
- Each service authorizes the **peer workload** (allowlist of SPIFFE IDs) and then the **transaction** (Txn-Token: `typ` `txntoken+jwt`, `aud` = trust domain, required claims, scope, `tctx` limits).
- A TTS issues 60-second Txn-Tokens via RFC 8693 token exchange with `requested_token_type` `urn:ietf:params:oauth:token-type:txn_token`, to edge workloads only; replacement tokens cannot expand scope or change `txn`, `sub`, `aud`, and expired tokens are not replaced (draft-ietf-oauth-transaction-tokens-11).

## 2. Structure and commands

```text
lab-23-service-to-service/
├── Makefile
├── README.md
├── src/s2s.py          TransactionTokenService, Service (peer + Txn-Token decisions), call, tls_context
└── tests/test_s2s.py   12 tests (imports ../lab-21-spire/src/spire_model.py)
```

```sh
cd labs/lab-23-service-to-service
make tools && make test       # Ran 12 tests ... OK
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| End-to-end chain keeps `sub` and one `txn` | Audit cannot join a transaction across services |
| Valid SVID, peer not allowed → denied | mTLS authentication treated as authorization |
| Forwarded access token rejected (`typ`) | User tokens replayed inside the domain |
| Tampered `tctx` rejected (signature) | Downstream services trust editable context |
| Ledger limit on `tctx.amount` | Inner services rely only on outer checks |
| Txn-Token for another trust domain rejected (`aud`) | Non-production tokens accepted in production |
| Expired Txn-Token rejected and not replaceable | Chains extended indefinitely |
| Replacement cannot expand scope; `txn`, `sub`, `aud` unchanged | Escalation through replacement |
| Only edge workloads may request Txn-Tokens | Any compromised service can mint transactions |
| Scope cannot exceed the subject token | TTS widens authority |
| Client authenticates server by SPIFFE ID | A valid workload impersonates another service |

## 4. Limits

No HTTP, no mesh, no L7 proxy hop (exercise 1); TTS key is in-process; no decision log (exercise 5).

## Change log

- **2026-11-24.** `Service._serve` no longer stops when a peer completes the mTLS handshake and closes without a request, or sends a line that is not JSON. On Python 3.12 the first case made `readline()` return an empty string and the JSON error ended the accept loop, so later calls to that service timed out (found by the author's clean-machine run, LV-00). New test `test_service_survives_peer_that_sends_nothing_or_garbage`; it fails against the previous code (archived in `archive/labs-venv-2026-11-24/lab-23-s2s.py`). Listing 30.1 (`decide`) is unchanged.
