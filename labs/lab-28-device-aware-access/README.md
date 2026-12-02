# Lab 28 — Device-aware access policy

**Chapter:** 40 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, OPA v1.22.4 (Rego v1); 8 Rego unit tests and 8 Python tests pass.

**Deviation from the lab plan (recorded):** the plan fed posture from Lab 26 and Lab 36 into a PDP. Here device management (C-31) is an illustrative inventory whose `attested` flag stands for the outcome of Lab 36's TPM attestation; the PDP is the real OPA binary evaluating a Rego policy. Thresholds are illustrative.

## 1. Objective

- Four effects instead of two — `allow`, `limited` (browser-only for standard applications), `step_up` (with RFC 9470 `acr_values`) and `deny` — each with reasons.
- Posture from the system of record, not from the client: managed, compliant, disk encryption, endpoint protection, patch age per tier, hardware attestation for privileged access; posture older than four hours counts as unknown.
- User risk (from the risk engine C-05): medium → step-up for sensitive and privileged tiers; high → deny everywhere.
- Fail closed: an undefined decision (found while drafting: an unknown tier made the whole decision undefined) or an engine error is a deny.

## 2. Structure and commands

```text
lab-28-device-aware-access/
├── Makefile
├── README.md
├── policy/device.rego        package e1.device — effect, reasons, acr_values, decision
├── policy/device_test.rego   8 OPA unit tests
├── src/posture.py            Uem (inventory), decide() -> opa eval data.e1.device.decision
└── tests/test_posture.py     8 tests
```

```sh
cd labs/lab-28-device-aware-access
make tools && make opa-test && make test
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| EDR unhealthy: deny for sensitive, limited for standard | Posture is binary, so teams switch it off for low-risk apps |
| Patch threshold per tier | One threshold everywhere is either too lax or too strict |
| Stale posture and unknown device | Last month's compliance report admits today's compromised laptop |
| Client posture claims ignored | The client decides its own compliance |
| Privileged step-up with `acr_values=aal3` | The PEP cannot tell the user what would succeed |
| Engine failure | Errors fail open |

## 4. Limits

No real UEM, no attestation verification (Lab 36 does it), no network context. Lab 29 re-evaluates sessions with this policy when signals arrive.
