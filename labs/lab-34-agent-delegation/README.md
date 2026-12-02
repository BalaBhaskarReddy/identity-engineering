# Lab 34 — Delegated agent authorization: token exchange with actor claims (Chapter 52)

**Objective.** Let an AI agent act for a customer under bounded, revocable delegation: an actor token only for an active, registered agent presenting a valid JWT-SVID; token exchange (RFC 8693) only with live consent and within it; a tool gateway (the MCP gateway C-34's AZ-09 decision) that requires a human subject, a registered actor chain, a tool within the agent's capabilities, parameters equal to the user's `authorization_details`, and a fresh human approval bound to the exact parameters for high-risk tools.

**Structure.**

| Path | Content |
|---|---|
| `src/delegation.py` | Consent store; agent token service (JWT-SVID → actor token; consent-checked exchange via Lab 50's AS); tool gateway with decision log |
| `tests/test_delegation.py` | 10 tests (unittest) asserting reasons |

Reuses `labs/lab-50-token-exchange/src/exchange_lab.py` (RFC 8693 with `act`/`may_act`, RFC 9396) and `labs/lab-33-agent-identity/src/agent_registry.py` by import.

**Commands.** `make test`; `make clean`.

**Security checks.**

| Check | Test |
|---|---|
| Delegated call permitted with fresh approval; log records subject and actor | `test_delegated_payment_with_fresh_approval` |
| Injected parameters refused even with an approval | `test_injected_parameters_refused` |
| High-risk tool needs approval of the exact parameters | `test_high_risk_needs_approval_for_exact_parameters` |
| Agent's own token is not authority (service-account pattern) | `test_agent_own_token_is_not_authority` |
| Consent withdrawn → no exchange; scope beyond consent refused | `test_withdrawn_consent_stops_exchange`, `test_scope_beyond_consent_refused` |
| Suspended agent refused at the gateway | `test_suspended_agent_refused_at_gateway` |
| Token for another audience refused | `test_wrong_audience_token_refused` |
| Tool outside capabilities refused | `test_tool_outside_capabilities_refused` |
| `may_act` names the agent; another agent cannot use the token | `test_may_act_names_the_agent` |

**Limits.** In process; no LLM; the approval is a function call standing for an approval in the customer's app with a passkey (Chapter 28, FS-10). Lab 50's AS signs all tokens with one key.

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "Token exchange service, PDP". The PDP logic lives in the tool gateway for brevity; Lab 15 shows the AuthZEN-shaped PDP separation.
