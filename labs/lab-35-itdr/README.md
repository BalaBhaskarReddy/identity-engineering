# Lab 35 — Identity threat detection (Chapter 53)

**Objective.** Write and test identity detections over normalised telemetry: password spraying grouped by target, MFA fatigue, authenticator registration after a risky sign-in, Kerberoasting, a partner assertion with no issuance at the partner IdP (Golden SAML-style), refresh-token replay and agent high-risk tool denials; correlate them into one incident; emit Shared Signals payloads; and measure noise on a benign day.

**Prerequisites.** Lab 44 (its pipeline and fixtures are imported). Chapters 53 and 54.

**Architecture.** `detect.py` loads `../lab-44-identity-telemetry/fixtures/{halyard,benign}` through Lab 44's `pipeline.load()`; rules return `Alert` objects with an ATT&CK technique; `correlate()` unions alerts on shared entities (partner tenant linking optional); `respond()` produces CAEP `session-revoked` and RISC `account-credential-change-required` payloads (event-type URIs per the OpenID final specifications; signing and delivery are Lab 39's job).

**Structure.**

| Path | Content |
|---|---|
| `src/detect.py` | rules ITDR-01…08, correlation, response |
| `tests/test_detect.py` | 11 tests |

**Rules.**

| ID | Technique | Logic (illustrative thresholds) |
|---|---|---|
| ITDR-01 / 01b | T1110.003 | ≥ 40 accounts failing against one relying party in 30 min, ≤ 3 tries each; then any sprayed account succeeding from the spray's address space |
| ITDR-02 | T1621 | ≥ 3 push denials then an approval within 10 min |
| ITDR-03 | T1556.006 | MFA factor registered ≤ 60 min after a risky authentication |
| ITDR-04 | T1558.003 | RC4 (0x17) service tickets for ≥ 4 SPNs from one account in 10 min, with a documented exception list |
| ITDR-05 | T1606.002 | broker accepted a partner assertion; partner IdP logged no 1202/1200 for that user within ±5 min |
| ITDR-06 | T1550.001 | rotated refresh token reused; family revoked (FS-09) |
| ITDR-07 | AZ-09 | high-risk agent tool denied (no or mismatched human approval) |
| ITDR-08 | T1078 | session from a new ASN (low fidelity; off by default) |

**Commands.** `make tools`, `make test`, `make clean`. **Expected output.** `Ran 11 tests … OK`.

**Security checks.** Each rule fires on the attack day (`test_kill_chain_detected_in_order`); the high-fidelity set raises nothing on the benign day (`test_benign_day_is_silent_for_high_fidelity_rules`); the low-fidelity rule's noise is measured (`test_low_fidelity_rule_creates_noise`); partner-tenant context turns three tickets into one incident (`test_correlation_builds_one_incident`, `test_without_partner_context_the_incident_splits`); response payloads use `sub_id`, never `sub` (SSF).

**Troubleshooting.** Failures after editing Lab 44's generator usually mean thresholds and fixtures disagree; rerun `make fixtures` in Lab 44.

**Cleanup.** `make clean`.

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "detection rules over identity telemetry". Rules are Python functions over OCSF-shaped events rather than a SIEM query language, and the fixtures are synthetic replays rather than live Entra, Okta, Keycloak or AD feeds. Closure: port the rules to the SIEM's language on the Lab 44 OpenSearch path and replay the same fixtures.
