# Chapter 26 — Independent technical review

**Chapter reviewed:** `ch26-modern-authorization-engines.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Interactive Figure 26.1 (`ch26-engines`) and static table (no Mermaid); Listing 26.1 (Cedar) and Labs 13 (real OPA v1.22.4: 12/12 Rego tests, 100% coverage, `opa fmt -l` clean; 9 Python tests incl. signed-bundle refusal) and 14 (cedarpy 4.12.2: 9 tests, shared 14-case decision table); ◐ items (register C26-01..05, C25-02).

## 1. Verdict

**APPROVE.** Engine semantics are stated correctly and, unusually, demonstrated with the real engines: Rego v1 rules and `default`, explicit forbid-wins in Rego, Cedar's permit/forbid and default deny, schema validation and the skip-on-error hazard, signed OPA bundles with digest and signature refusal. I re-ran the negation pitfall independently on OPA v1.22.4: `not is_boolean(input.resource.frozen)` is undefined when `frozen` is absent while `not input.resource.frozen` is true — the chapter's "observed" wording is right, and Lab 13's `object.get` default is the correct remedy. All ◐ items were confirmed. Listing 26.1 verbatim; Figure 26.1 and its static table agree. Counts: **Critical 0 · Major 0 · Minor 0 · Nit 3**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R26-01 | Nit | §26.4.4 (◐ C26-02) | JSON and REST profiles cited without status; both are OASIS Standards (v1.1, 2019). | State the status (Editorial Guidelines §6). |
| R26-02 | Nit | §26.4.1, §26.4.3, §26.4.5, §26.4.8 | ◐ on OPA management features, Cedar templates and Topaz; all verified. Partial evaluation is reachable through OPA's Compile API. | Mark ✔; name the Compile API; say linked template policies follow template changes (consistent with Chapter 25). |
| R26-03 | Nit | Cross-chapter (Chapter 23 §23.3.3, as revised by R23-01) | The revised Chapter 23 sentence "`not` over an undefined expression is true" needs the function-argument exception this chapter documents. | Amend Chapter 23 (recorded in its disposition). |

Probe points: Rego `default` and undefined semantics — correct; Cedar validator behaviour on optional attributes — reproduced by Lab 14; latency figures labelled illustrative and single-machine (C26-04). Structure: ten parts; four mental models with **Rule:**; decision Table 26.4; Tables 26.1–26.5 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| OPA management features: bundles, decision logs, status, discovery; partial evaluation via Compile API | ✔ | openpolicyagent.org/docs/management; /docs/rest-api |
| XACML JSON and REST profiles v1.1 OASIS Standards | ✔ | oasis-open.org/?p=4775; docs.oasis-open.org/xacml/xacml-json-http/v1.1 |
| Topaz combines OPA with a Zanzibar-inspired directory | ✔ | aserto.com blog; github.com/aserto-dev/topaz |
| Cedar templates | ✔ | docs.cedarpolicy.com/policies/templates.html |
| Cutler et al., OOPSLA 2024 | ✔ | doi 10.1145/3649835 |
| Negation over an undefined function argument (OPA v1.22.4) | ✔ re-run | local OPA evaluation |
| OPA 1.0 changes, Apple, Cedar history, CVE-2024-8260 | ✔ (unchanged, C23-04, C25-01, C26-05) | register |

## 4. Claims not verifiable

None load-bearing. The root cause of the function-argument negation behaviour (compiler rewriting) is not documented in the sources checked; the chapter correctly states it as observed behaviour.
