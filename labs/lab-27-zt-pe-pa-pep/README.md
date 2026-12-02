# Lab 27 — Zero Trust logical components: policy engine, policy administrator, enforcement point

**Chapter:** 38 · **Environment:** local (L; the plan said K) · **Status:** validated on 2026-11-23 — Python 3.13, OPA v1.22.4 (Rego v1), PyJWT 2.15, cryptography 50; 8 Rego unit tests and 10 Python tests pass.

**Deviation from the lab plan (recorded):** the plan called for a workload-authorization lab on Kubernetes with OPA and a mesh. This version maps the NIST SP 800-207 logical components onto Enterprise One's workforce access path in-process: the policy engine is a real OPA evaluation of a Rego trust algorithm; the policy administrator, the enforcement point and the data sources are Python teaching code (no network between them, no Kubernetes). The mesh form of the same mapping is Lab 24/Lab 30. Names, keys and thresholds are illustrative.

## 1. Objective

- **Policy engine (PE):** a criteria-based, contextual trust algorithm (SP 800-207 §3.3.1) — HR status, entitlement, device managed/compliant/fresh posture, device certificate for restricted resources, threat-intelligence reputation, recent denials — returning `allow`, `reasons`, `obligations` (`step_up:aal3`) and a session lifetime.
- **Policy administrator (PA):** issues a per-session credential (EdDSA JWT, key only in memory) bound to subject, device, resource and enforcement point, with the PE's lifetime; on a signal, re-asks the PE for every live session of the subject and tells the PEP to tear down those now denied.
- **Policy enforcement point (PEP):** admits only a valid, unexpired, unrevoked credential bound to the same subject, device and resource.
- **Data sources:** ID management, device management (CDM), threat intelligence, activity log (which the PE also writes as its decision log).

## 2. Structure and commands

```text
lab-27-zt-pe-pa-pep/
├── Makefile
├── README.md
├── policy/zt.rego          package e1.zt — reasons, allow, obligations, decision
├── policy/zt_test.rego     8 OPA unit tests
├── src/zt.py               DataSources, PolicyEngine, PolicyAdministrator, PolicyEnforcementPoint
└── tests/test_zt.py        10 tests (runs opa test, then the components)
```

```sh
cd labs/lab-27-zt-pe-pa-pep
make tools      # once: pinned OPA (labs/_engines/fetch.sh)
make opa-test   # PASS: 8/8
make test       # Ran 10 tests ... OK
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Unmanaged device denied with reason; internal resource tolerates it | Device posture collected but not used, or applied where the policy says it is not needed |
| Restricted resource returns `step_up:aal3` | PEP cannot distinguish "never" from "not yet" |
| Credential bound to device and resource | A session obtained on a managed laptop is replayed from another device |
| Expiry returns to the PA | Sessions live forever after one decision ("authenticate once, trust forever") |
| Signal re-evaluation tears down the session | Continuous verification exists only on paper |
| Threat intelligence and contextual history | The trust algorithm ignores the inputs SP 800-207 lists |
| Forged credential, engine failure | Enforcement trusts unsigned state; a broken engine means allow |

## 4. Limits

No network between components (the PA→PEP control channel is a method call), no PEP high availability, no real CDM or threat feed, no Kubernetes. Chapter 40 (Labs 28, 29) adds device posture and session re-evaluation; Chapter 40A (Lab 39) carries the signal between organisations.
