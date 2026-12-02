# Lab 14 — Cedar authorization with schema validation

**Chapter:** 26 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, cedarpy 4.12.2 (Python bindings to the Rust Cedar 4.x engine; exact engine patch version not recorded here); 9 tests pass.

**Deviation from the lab plan (recorded):** the plan named the Cedar CLI and SDK. This lab uses the `cedarpy` package, which wraps the Rust Cedar engine, so evaluation and validation are Cedar's own; the Cedar CLI is not used. Identifiers and limits are illustrative.

## 1. Objective

- Write Enterprise One's **AZ-02** customer API policy in Cedar: three `permit` policies and one `forbid`, with `@id` annotations, against a schema (`customer_api.cedarschema`) with entity types, attributes and per-action context types.
- Validate policies before deployment: the schema catches an attribute typo and an unguarded optional context attribute.
- Prove equivalence with the Rego policy of Lab 13: the same 14-case decision table (read from `../lab-13-opa-rego/tests/decision_table.json`) gives the same decisions.
- Observe Cedar's semantics: default deny; forbid overrides permit; the determining policies are reported; and **skip-on-error** — a policy whose condition errors is ignored, so an unguarded `forbid` silently fails to deny when the attribute is missing. Schema validation is the defence.

## 2. Structure and commands

```text
lab-14-cedar/
├── Makefile
├── README.md
├── policy/customer_api.cedar         4 policies
├── policy/customer_api.cedarschema   entity and action types
├── src/cedar_lab.py                  entities from the shared table, validate(), decide()
└── tests/test_cedar.py               9 tests
```

```sh
cd labs/lab-14-cedar
make tools      # once (installs cedarpy 4.12.2 if missing)
make test       # Ran 9 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Policies validate; typo and unguarded optional attribute rejected | Policies that can never match, or that error at run time, reach production |
| Decision table identical to Lab 13 | Two engines enforce different rules for the same API |
| Forbid overrides permit, reported as `frozen-no-transfer` | Fraud holds bypassed; no evidence of which rule decided |
| No applicable permit is deny | Default allow |
| Erroring forbid skipped (unvalidated) vs guarded forbid denies | Skip-on-error turns a broken forbid into a silent permit |

## 4. Limits

No policy templates, no partial evaluation, no Amazon Verified Permissions; entities are rebuilt per decision. Lab 15 puts this engine and Lab 13's OPA behind one AuthZEN-shaped decision service.
