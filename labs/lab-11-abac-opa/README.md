# Lab 11 — ABAC with Open Policy Agent

**Chapter:** 23 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, OPA v1.22.4 (static Linux binary, Rego v1), 13 Rego unit tests and 9 Python tests pass; Rego line coverage 95%.

**Engine:** the real OPA binary, fetched by `make tools` (`labs/_engines/fetch.sh`) into `~/.cache/identity-engineering/bin/` — outside the repository. Set `OPA=/path/to/opa` to use another copy. The Python PEP starts `opa eval` once per decision for clarity; production enforcement points call a long-running OPA or the decision service of Lab 15. Attribute values, thresholds and identifiers are illustrative.

## 1. Objective

- Write an ABAC policy in Rego v1 for two Enterprise One decisions: **AZ-05** (read a classified dataset: clearance, managed and compliant device, purpose and network for restricted data) and **AZ-13** (approve a payment: approver role, initiator is not approver, AAL3 at or above 25,000 EUR).
- Return a structured decision: `allow`, `reasons` and `obligations` (`step_up:aal3` when only authentication strength is missing).
- Show a classic ABAC pitfall and its fix: a negated condition (`not high_value`) is true when the attribute is missing and fails open; the policy states the safe condition positively.
- Build the input in a PEP from a **policy information point** over systems of record (HR, device management, data catalogue, payments) with per-source freshness limits; ignore caller-supplied resource attributes; deny on missing or stale attributes and on engine errors.

## 2. Structure and commands

```text
lab-11-abac-opa/
├── Makefile
├── README.md
├── policy/abac.rego        package e1.abac — allow, reasons, obligations, decision
├── policy/abac_test.rego   13 OPA unit tests
├── src/abac_pep.py         Pip (freshness), decide() -> opa eval data.e1.abac.decision
└── tests/test_abac.py      9 tests (runs opa test, opa check --strict, opa fmt -l, and decisions through the PEP)
```

```sh
cd labs/lab-11-abac-opa
make tools      # once: fetch pinned OPA (and the other Part IV engines)
make opa-test   # opa check --strict + opa test -v  -> PASS: 13/13
make test       # Ran 9 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Unmanaged device, clearance below classification, wrong purpose for restricted data | Attributes collected but not enforced |
| Unknown classification, missing attributes, leaver | Unknown inputs permitted (default allow) |
| Missing amount does not fail open | Negation over absent attributes grants access |
| Initiator cannot approve; AAL2 above threshold denied with `step_up:aal3` | Separation of duties or authentication-strength rule bypassed; PEP cannot recover by step-up |
| Forged amount in request ignored | Caller chooses the resource attributes the policy trusts |
| Stale HR attributes and unknown subject or device deny | Leavers and movers keep access through caches |
| Engine failure fails closed | A missing policy file means "allow everything" |

## 4. Limits

No HTTP PDP (Lab 15), no bundle signing (Lab 13), no decision log (Lab 15). Freshness limits are illustrative and should follow the risk of each decision (Chapter 23, Section 23.4.6).
