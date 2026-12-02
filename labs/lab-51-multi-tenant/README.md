# Lab 51 — Multi-tenant identity and tenant-scoped authorization (Chapter 48)

**Objective.** Build the identity side of Enterprise One's partner portal (AZ-10): tenants onboarded with verified domains and one configured IdP each; sign-in that derives the tenant from the verified issuer, never from a typed e-mail address or an unverified claim; tenant lifecycle states; data isolation that refuses queries without tenant context; and tenant-scoped authorization — delegated administration, holding-company hierarchy, suspension and time-boxed Enterprise One support access — in the real OpenFGA engine.

**Structure.**

| Path | Content |
|---|---|
| `model/tenants.fga` | OpenFGA model: tenant (parent, admin, member, suspended, support with a time-window condition), settlement_report, api_client |
| `model/tenants.fga.yaml` | 5 OpenFGA model tests (18 checks, 1 list-objects) |
| `src/tenancy.py` | Tenant registry (onboarding with DNS proof, lifecycle), home-realm discovery, sign-in validation per tenant issuer, `(iss, sub)` account keys, tenant-scoped store; a stand-in partner IdP |
| `tests/test_tenancy.py` | 12 Python tests (one runs the OpenFGA model tests and checks for zero failures) |

**Commands.** `make tools` (fga CLI 0.9.0 into `~/.cache/identity-engineering/bin`), `make test`, `make clean`.

**Security checks.**

| Check | Test |
|---|---|
| Members see only their tenant's objects; delegated admin stays in the tenant; holding-company admins inherit; suspension removes access; support access time-boxed, view-only | OpenFGA model tests via `test_model_tests_pass_in_real_openfga` |
| Domains need proof and cannot be claimed twice | `test_domain_claims_need_proof_and_are_unique` |
| Discovery only for verified domains of active tenants | `test_discovery_is_a_hint_for_verified_domains_only` |
| Unknown issuers refused (the any-tenant mistake) | `test_unknown_issuer_refused` |
| A token signed with another tenant's key refused | `test_token_signed_by_another_tenant_for_this_issuer_refused` |
| Tenant claim must match the issuer's tenant | `test_tenant_claim_must_match_issuer` |
| E-mail never links accounts; key is `(iss, sub)` | `test_email_never_links_accounts` |
| Partner IdP must assert MFA; audience checked | `test_mfa_assertion_required`, `test_wrong_audience_refused` |
| Suspended and terminated tenants refused; terminated is final | `test_suspended_and_terminated_tenants_refused` |
| Queries without tenant context and cross-tenant filters refused | `test_data_isolation_requires_tenant_context` |

**Limits.** No OpenFGA server: the model is exercised with `fga model test`; the portal's run-time check calls are not wired to a store. The partner IdP is a stand-in for tokens that the federation broker C-06 would issue; JWKS discovery, key rotation and SAML partners are not modelled. DNS proof is a dictionary standing for a TXT lookup.

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "Keycloak organizations/realms, OpenFGA". Keycloak cannot run in the authoring environment, so tenant resolution and per-tenant issuer validation are a Python teaching model of what the broker and portal do; Keycloak's Organizations feature (fully supported since Keycloak 26) is described in Chapter 48, Section 48.4.3. OpenFGA is the real engine.
