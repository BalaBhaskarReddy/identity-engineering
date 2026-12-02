# Lab 16 — Fine-grained API authorization (Chapter 45)

**Objective.** Build the two enforcement layers of Enterprise One's accounts API: the API gateway C-18 (coarse admission, AZ-01: token validation, audience, scope, rate limits, RFC 9728 metadata and challenges) and the service-level decision C-15 (AZ-02: object-, function- and property-level authorization and step-up), and show each OWASP API Security Top 10 2023 authorization failure being refused for the right reason.

**Structure.**

| Path | Content |
|---|---|
| `policy/api.rego` | Rego v1 policy: routes and scopes, BOLA, BFLA, BOPLA, step-up for payments above 1,000 EUR (illustrative) |
| `policy/api_test.rego` | 9 Rego tests |
| `src/gateway.py` | Stand-in AS (JWT and opaque tokens, RFC 7662 introspection), token bucket, gateway PEP calling the real OPA binary |
| `tests/test_gateway.py` | 17 Python tests (unittest; incl. RFC 9068 §4 `application/at+jwt` acceptance) asserting statuses, challenges and reasons |

**Commands.** `make tools` (OPA 1.22.4 into `~/.cache/identity-engineering/bin`), `make test` (Rego tests, then Python tests), `make clean`.

**Security checks.**

| Check | Test |
|---|---|
| RFC 9728 metadata; 401 carries `resource_metadata` | `test_protected_resource_metadata`, `test_no_token_points_to_metadata` |
| Audience, algorithm allow-list, `typ` `at+jwt`, expiry | `test_wrong_audience_refused`, `test_forged_and_untyped_tokens_refused`, `test_expired_token_refused` |
| No tokens in URLs | `test_token_in_query_refused` |
| `insufficient_scope` challenge with the needed scope | `test_insufficient_scope_challenge` |
| BOLA (404, logged), BFLA, BOPLA, excessive data exposure | `test_bola_is_404_and_logged`, `test_bfla_refused`, `test_bopla_refused`, `test_owner_reads_filtered_view` |
| RFC 9470 step-up challenge for large payments | `test_large_payment_gets_rfc9470_challenge` |
| Opaque tokens: introspection, bounded cache, revocation | `test_opaque_token_introspection_and_revocation` |
| API keys never authorize customer data | `test_api_key_never_authorizes_customer_data` |
| Rate limit per client and route | `test_rate_limit_per_client_and_route` |
| PDP unavailable → fail closed | `test_pdp_unavailable_fails_closed` |

**Limits.** In-process: no HTTP server, no Envoy. The AS is a stand-in, not Lab 05. Policy input is assembled by the gateway for brevity; in Enterprise One the service builds it (it owns the object data) and calls C-15 over AuthZEN (Lab 15). Keys are generated in memory per run.

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "Envoy gateway, ext_authz, RS". Envoy binaries cannot be downloaded in the authoring environment (GitHub releases blocked, no container runtime), so the gateway is a Python PEP with the same responsibilities; the decision engine is the real OPA. The ext_authz wiring is described in Chapter 45 (Section 45.8.1) rather than executed.
