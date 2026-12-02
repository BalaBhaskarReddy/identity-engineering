# Lab 33 — Secure AI agent identity (Chapter 52)

**Objective.** Make an AI agent a principal in its own right: registered with an accountable human owner, a purpose, a capability ceiling and a pinned runtime image; approved by someone other than the owner; issued short-lived SPIFFE SVIDs only while active and only to a workload whose attestation matches the registered image; suspended when its owner leaves; and unable to obtain credentials once retired.

**Structure.**

| Path | Content |
|---|---|
| `src/agent_registry.py` | Agent registry (C-35 model): registration, approval, lifecycle states, owner-leaver handling, inventory; SVID issuance through Lab 21's SPIRE teaching model (imported) |
| `tests/test_agent_identity.py` | 8 tests (unittest) asserting reasons |

**Commands.** `make test`; `make clean`.

**Security checks.**

| Check | Test |
|---|---|
| Owner must be an active workforce identity (not another agent) | `test_owner_must_be_a_workforce_identity` |
| Capabilities must be declared | `test_capabilities_required` |
| No SVID before approval; owner cannot self-approve | `test_unapproved_agent_gets_no_svid_and_owner_cannot_self_approve` |
| X.509-SVID with exactly the agent's SPIFFE ID, ≤ 1 h | `test_svid_for_attested_agent` |
| Image-digest attestation mismatch refused | `test_image_mismatch_refused` |
| JWT-SVID audience-bound, 5 minutes | `test_jwt_svid_is_audience_bound_and_short` |
| Retired agent: no credentials, no resurrection | `test_retired_agent_cannot_obtain_credentials` |
| Owner leaves → agents suspended until reassigned | `test_owner_leaving_suspends_agents` |

**Limits.** Attestation selectors are passed in by the test (Lab 21 shows real kernel attestation over a Unix socket); no Kubernetes; the registry is in memory.

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "Agent with SVID". The agent is modelled by its registry entry and credentials rather than a running LLM agent; SVIDs come from Lab 21's SPIRE teaching model because SPIRE binaries cannot be obtained in the authoring environment.
