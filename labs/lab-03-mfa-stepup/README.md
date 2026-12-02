# Lab 03 — MFA, number matching and step-up

**Chapter:** 7 · **Environment:** local (L) · **Status:** validated on 2026-11-13 — Python 3.13.18, standard library only, 8 tests pass.

**Deviation from the lab plan (recorded):** the plan used Keycloak's OTP and step-up flows. This version implements the mechanisms directly in Python, so each rule is visible and testable without a server; Keycloak configuration is discussed in Chapter 7, Section 7.8.2. All keys are RFC test seeds or generated per run.

## 1. Objective

- HOTP (RFC 4226) and TOTP (RFC 6238), verified against the RFCs' own test vectors (SHA-1, SHA-256, SHA-512).
- TOTP verification with a one-step clock-skew window, one-time use of each code and an attempt limit.
- Push approval with **number matching** and fatigue caps (one outstanding prompt, three per hour).
- A resource server that answers a too-weak or too-old authentication with an **RFC 9470** challenge: `401`, `WWW-Authenticate: Bearer error="insufficient_user_authentication", acr_values=..., max_age=...`.

## 2. Structure and commands

```text
lab-03-mfa-stepup/
├── Makefile
├── README.md
├── src/mfa.py          HOTP/TOTP, TotpVerifier, PushService, check_step_up
└── tests/test_mfa.py   8 tests
```

```sh
cd labs/lab-03-mfa-stepup
make test     # Ran 8 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| RFC 4226 and RFC 6238 vectors | Incompatible or wrong OTP implementation |
| A code is accepted once, then refused | Replay of an observed code |
| Fifth failure blocks further OTP attempts | Online guessing of 6-digit codes |
| A blind approval (wrong number) fails | MFA fatigue still works |
| Second prompt refused while one is outstanding; at most three per hour | Prompt bombing |
| `401` with `acr_values` and `max_age` for weak or stale authentication | Sensitive operations accept any session |

The `acr` values `urn:e1:acr:aal1` to `aal3` are illustrative Enterprise One identifiers, not registered values.
