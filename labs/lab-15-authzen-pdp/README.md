# Lab 15 — A centralized policy decision service with an AuthZEN interface

**Chapter:** 27 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, cedarpy 4.12.2 (primary engine, Lab 14 policies), OPA v1.22.4 with Lab 13's signed bundle (shadow engine), openssl; 15 tests pass.

**Deviation from the lab plan (recorded):** the plan named a PDP service without fixing a language. This is a Python teaching service on the loopback interface, without TLS, with static illustrative bearer credentials for PEPs (production: mTLS or workload identity, Chapter 30). It implements the request and response *shape* of the OpenID AuthZEN Authorization API 1.0 (Final, January 2026) for the endpoints listed below; it is not a conformance-tested implementation. Search APIs and signed metadata are not implemented.

## 1. Objective

- Expose `GET /.well-known/authzen-configuration`, `POST /access/v1/evaluation` and `POST /access/v1/evaluations` (with top-level defaults and `options.evaluations_semantic` = `execute_all`, `deny_on_first_deny`, `permit_on_first_permit`), echoing `X-Request-ID`.
- Authenticate PEPs (401 otherwise); reject malformed requests (400); return `decision: false` with an error in `context` for unknown resources.
- **Context enrichment:** take owners, delegates, branch and limits from the account record and employee data from the directory; ignore caller-supplied `properties`.
- Decide with **Cedar** (primary) and evaluate **OPA** in **shadow**; log disagreements — the decision diff of Chapter 25 on live traffic.
- Write a **decision log** (JSON lines): decision and request identifiers, PEP, subject and resource identifiers (no personal properties), decision, determining policies, Cedar policy hash, OPA bundle revision, shadow result.
- A **PEP client** with explicit fail modes (fail-closed by default; fail-open only for listed low-risk actions), a short-TTL decision cache, and a check that the PDP echoed its request identifier.

## 2. Structure and commands

```text
lab-15-authzen-pdp/
├── Makefile
├── README.md
├── src/pdp_service.py   DecisionService (validate, enrich, evaluate, evaluate_batch, decision log) + HTTP handler
├── src/pep.py           Pep.authorize() with fail modes and cache
└── tests/test_pdp.py    15 tests (starts OPA with a freshly signed Lab 13 bundle)
```

```sh
cd labs/lab-15-authzen-pdp
make tools      # once
make test       # Ran 15 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Unauthenticated PEP → 401 | Anyone can query the PDP and map the policy |
| Malformed request → 400; unknown resource → deny with error context | Partial requests evaluated as if complete |
| Forged `properties` ignored | Callers choose the facts the policy trusts (BOLA through the PDP) |
| `deny_on_first_deny` stops at the first deny | Batch semantics misread by PEPs |
| Request identifier echoed and checked by the PEP | Responses matched to the wrong request |
| Decision log: policy version, determining policy, shadow result, no personal data | No evidence, or evidence that leaks personal data |
| Shadow mismatch flagged for a candidate policy without the forbid | Policy regressions reach enforcement unnoticed |
| PEP fails closed; fails open only for listed reads | Outage becomes open access (AP-07) |
| Cache hits only within TTL | Revoked access served from cache indefinitely |

## 4. Limits

One process, no persistence beyond the log file, no hash chaining of decision logs (Chapter 2's audit chain shows how), no rate limiting, OPA called synchronously for shadow evaluation (production samples or evaluates asynchronously).
