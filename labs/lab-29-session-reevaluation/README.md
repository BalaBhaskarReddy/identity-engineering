# Lab 29 — Dynamic authorization: risk-driven session re-evaluation

**Chapter:** 40 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, OPA v1.22.4 via Lab 28's policy; 8 tests pass.

**Deviation from the lab plan (recorded):** the plan combined Lab 15's PDP with risk signals. This version re-uses Lab 28's device-aware policy (real OPA) at an in-process resource server; events are CAEP-shaped dictionaries rather than signed SETs (Lab 39 carries them as SETs over HTTPS); RFC 9470 challenges are returned as header strings, not over HTTP. Identifiers are illustrative.

## 1. Objective

- Admit a session with the device-aware policy, then re-evaluate it when a CAEP-shaped event arrives (`session-revoked`, `credential-change`, `device-compliance-change`, `risk-level-change`, `assurance-level-change`) or the request comes from a new IP address.
- Map outcomes to protocol responses: `invalid_token` when the session ends; `insufficient_user_authentication` with `acr_values` (RFC 9470) when a stronger sign-in would succeed; resume after step-up.
- Credential change ends sessions authenticated before the change, not later ones.
- Order events by `event_timestamp` per subject and type: a delayed older event cannot undo a newer one.

## 2. Structure and commands

```text
lab-29-session-reevaluation/
├── Makefile
├── README.md
├── src/cae.py            ResourceServer: open_session, request, receive, complete_step_up
└── tests/test_cae.py     8 tests
```

```sh
cd labs/lab-29-session-reevaluation
make tools && make test
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| session-revoked ends the session | Revocation waits for token expiry |
| Device non-compliance denies with reason | Posture checked only at sign-in |
| Medium risk → RFC 9470 challenge → step-up restores | Every risk change is a hard sign-out (users learn to ignore it) or no change at all |
| New IP triggers re-evaluation | Stolen sessions replayed from elsewhere keep working |
| Credential change ends only older sessions | Either nothing changes, or the user is locked out after resetting |
| Delayed older event ignored | Out-of-order delivery re-enables a non-compliant device |
| High risk denies | The risk engine's verdict is advisory only |

## 4. Limits

One resource server, in memory; no token issuance (the claims-challenge round trip to the IdP is modelled by `complete_step_up`).
