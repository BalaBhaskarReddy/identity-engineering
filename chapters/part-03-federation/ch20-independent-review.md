# Chapter 20 — Independent technical review

**Chapter reviewed:** `ch20-advanced-federation-and-financial-grade-identity.md` v0.1.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Interactive Figure 20.1 (generated) and static table; Mermaid Figure 20.2; Listing 20.1 and Lab 31 (11 tests); ◐ items (register C20-01..03).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** OpenID Federation is explained correctly — superior-vouched keys, top-down validation, policy merge and apply, trust-mark issuer authorisation, the 1.0/1.1 split — and Listing 20.1 implements the key-vouching rule that defeats a hijacked configuration. CIBA is accurate and its abuse risks are addressed. The FAPI 2.0 Security Profile summary, now checked against the Final text, omitted requirements that matter for Enterprise One's design (confidential clients only; refresh-token rotation stance). Lab 31: 11 tests pass; Listing 20.1 verbatim; Figure 20.1 regenerates unchanged. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R20-01 | Minor | §20.4.6 table; §20.8.1 | ◐ requirement list verified against the Final Security Profile (22 Feb 2025). Missing or vague: **public clients are out of scope** (confidential clients only); authorization codes at most **60 seconds**; PAR `request_uri` under 600 seconds; refresh-token rotation **not used** except in extraordinary circumstances; concrete algorithm, key-size and TLS rules. §20.8.1 implied the customer AS runs FAPI 2.0 for all clients, although its mobile app is a public client. | Complete the table; scope §20.8.1 to confidential open-finance clients. |
| R20-02 | Minor | §20.4.2, §20.4.4, §20.4.7 | ◐ on constraint names, trust-mark claims and CIBA details. Verified: `max_path_length`, `naming_constraints` (`permitted`/`excluded`), `allowed_entity_types`; trust-mark required `iss`, `sub`, `trust_mark_type`, `iat`, optional `exp` (absent means no expiry), `logo_uri`, `ref`, `delegation`; CIBA exactly one hint, modes fixed at registration, `interval` default 5. | State them; mark ✔. |
| R20-03 | Minor | Back matter | No *Further reading*. | Add. |
| R20-04 | Nit | §20.1.1, §20.4.5, §20.4.6 | Remaining ◐ are descriptive: OpenID Federation's 2016 origin, wallet adoption, Attacker Model wording, Message Signing scope, conformance availability, the 1.1 registration split. None is a requirement Enterprise One's design depends on. | Keep marked; re-check at publication. |
| R20-05 | Nit | Uncaptioned tables | — | Phase 6. |

Probe points: OpenID Federation 1.1 §6.1.4 merge (`default`, `add`) — Lab 31 implements a documented subset; §10.2 chain validation — matches; FAPI 2.0 SP §5 — R20-01; CIBA push in FAPI-CIBA — the decision table's "push only where the profile allows it" is appropriately hedged.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| FAPI 2.0 Security Profile requirements | ✔ / **completed** | openid.net/specs/fapi-security-profile-2_0-final.html |
| CIBA Core 1.0 (Final, 1 Sep 2021): modes, grant type, hints, parameters, errors | ✔ | openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html |
| OpenID Federation 1.1 §6.2 constraints, §7.1 trust-mark claims | ✔ | openid.net/specs/openid-federation-1_1-final.html |
| FAPI 2.0 Message Signing Final (Sep 2025) | ✔ (C20-02) | register |

## 4. Claims not verifiable

Descriptive items listed in R20-04 (peripheral).
