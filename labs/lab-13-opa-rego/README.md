# Lab 13 — Open Policy Agent and Rego: tests, coverage and signed bundles

**Chapter:** 26 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, OPA v1.22.4 (static binary, Rego v1), openssl; 12 Rego unit tests (100% coverage) and 9 Python tests pass.

**Deviation from the lab plan (recorded):** the plan included the Regal linter. Regal is not used here; `opa check --strict` and `opa fmt` provide the static checks. Everything else uses the real OPA engine: `opa test`, `opa build` with signing, and `opa run --server` with a verification key. Keys are generated per run; identifiers and limits are illustrative.

## 1. Objective

- Write Enterprise One's **AZ-02** customer API policy in Rego v1 with explicit forbid-wins and default deny: owners and delegates read; owners transfer within a limit at AAL2 or above; advisers read for customer service in their branch; frozen accounts forbid transfers, and a *missing* frozen flag counts as frozen.
- Test it: 12 unit tests at 100% line coverage, `opa check --strict`, `opa fmt`, and a 14-case decision table shared with Lab 14 (Cedar).
- See two Rego v1 facts: v0 syntax (rules without `if`) is rejected by OPA 1.x; `not is_boolean(x)` does not fire when `x` is undefined (observed on v1.22.4), so the forbid uses `object.get` with a safe default.
- Distribute it safely: build a bundle without test files, sign it (RS256), stamp a revision, serve it from `opa run --server --verification-key`, and watch OPA refuse a tampered bundle (digest mismatch) and a bundle signed with another key.

## 2. Structure and commands

```text
lab-13-opa-rego/
├── Makefile
├── README.md
├── policy/customer_api.rego        package e1.customer_api
├── policy/customer_api_test.rego   12 unit tests
├── src/opa_tools.py                evaluate, keypair, build_signed_bundle, tamper, OpaServer
└── tests/
    ├── decision_table.json         14 AZ-02 cases shared with Lab 14
    └── test_opa.py                 9 tests
```

```sh
cd labs/lab-13-opa-rego
make tools      # once
make opa-test   # PASS: 12/12
make test       # Ran 9 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Decision table: stranger, delegate transfer, over-limit, AAL1, wrong purpose, other branch, missing amount | Object-level and function-level authorization gaps (BOLA, BFLA) |
| Frozen account: forbid wins; missing flag treated as frozen | Fraud holds bypassed by a permit or by absent data |
| Coverage ≥ 95% (actual 100%) | Untested rules reach production |
| v0 syntax rejected | Policies written for OPA 0.x silently change meaning or fail to load |
| Tampered bundle refused (digest mismatch) | Anyone who can write to the bundle server can change policy |
| Bundle signed by another key refused | Signature checked but signer not pinned |
| Tests not shipped in the bundle; revision in manifest | Test fixtures in production; decisions not traceable to a policy version |

## 4. Limits

One process per decision for `evaluate()` (clarity over speed); the OPA server runs without TLS or API authentication on the loopback interface — Lab 15 places an authenticated decision service in front. No decision logging here (Lab 15).
