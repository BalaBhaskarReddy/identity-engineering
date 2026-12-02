# Chapter 8 — Independent technical review

**Chapter reviewed:** `ch08-fido2-webauthn-ctap-and-passkeys.md` v0.2.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 8.1 (Mermaid); Listing 8.1 and Lab 04 (14 tests); ◐ items in the text, `ch08-review.md` and register C8-03.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The relying-party checks (§8.4.4), origin and RP ID model (§8.4.3), authenticator-data layout, backup flags and attestation guidance are correct and security-sound. Every Level 3 feature the chapter describes is in the 25 August 2026 Recommendation as described. One historical date was wrong, Enterprise One's customer RP ID used a non-Enterprise One domain, and the workforce description diverged from the reference architecture. Lab 04: 14 tests pass; `_auth_data` checks the RP ID hash, UP, UV (when required) and rejects BS without BE; Listing 8.1 verbatim. Counts: **Critical 0 · Major 0 · Minor 4 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R8-01 | Minor | §8.1.1 | **Factual error (◐ item).** "The FIDO Alliance was formed in 2013". It was formed in July 2012 and launched publicly on 12 February 2013 (FIDO Alliance launch release). Chapter 1 already says "formed in 2012 and launched publicly in 2013". | Correct the date. |
| R8-02 | Minor | §8.8.1 customers | Enterprise One's customer RP ID given as `bank.example`; EDITORIAL_GUIDELINES §5 reserves `enterprise-one.example` for Enterprise One's public names (Chapter 5 uses `login.enterprise-one.example`). Generic examples in §8.4.3 may keep `bank.example`. | `enterprise-one.example`. |
| R8-03 | Minor | §8.8.1 workforce; §8.4.6 policy | "Passkeys in the platform authenticator or the corporate authenticator app" and "synced passkeys for … general workforce sign-in" read as Enterprise One's workforce design, but ENTERPRISE_ONE §5 (and Chapter 5 §5.8.1) specify device-bound passkeys on managed devices. | State the Enterprise One choice; keep synced passkeys as a generally acceptable AAL2 option. |
| R8-04 | Minor | Back matter | No *Further reading*. | Add. |
| R8-05 | Nit | §8.4.5 | The attestation-format list omitted `android-safetynet` and `compound` (Level 3). | Complete the list. |
| R8-06 | Nit | §8.2.2, §8.4.2, §8.6.1, §8.7.1, §8.9 | Uncaptioned tables. | Phase 6. |

Probe points: related-origins document name and format — confirmed; Signal API, hints and conditional create in the Recommendation — confirmed; syncable rule (C5-01) — confirmed from the primary text; Keycloak names — "WebAuthn Passwordless Authenticator" and "WebAuthn Passwordless Policy"; the software authenticator's simplification is flagged as teaching code in §8.10.1 and Listing 8.1's caption — adequate.

## 3. Claims verified (◐ → ✔ unless stated)

| Claim | Outcome | Source |
|---|---|---|
| WebAuthn L3 Recommendation, 25 Aug 2026 | ✔ | w3.org/TR/webauthn-3 |
| Related origins: `https://<RP ID>/.well-known/webauthn`, `origins` array, `application/json` | ✔ | same, §5.11 |
| Hints `security-key`, `client-device`, `hybrid` | ✔ | same, §5.8.8 |
| JSON helpers, `getClientCapabilities()`, conditional create, Signal API method names | ✔ | same, §5.1.7–5.1.10 |
| Conveyance `none`/`indirect`/`direct`/`enterprise`; attestation formats | ✔ (list completed) | same, §5.4.7, §8 |
| Flags UP 0, UV 2, BE 3, BS 4, AT 6, ED 7; BE = 0 with BS = 1 invalid | ✔ | same, §6.1 |
| FIDO Alliance founding | **Corrected**: formed July 2012, launched 12 Feb 2013 | fidoalliance.org launch release (12 Feb 2013) |
| Syncable authenticators SHALL NOT be used at AAL3 | ✔ | pages.nist.gov/800-63-4/sp800-63b/aal/ |
| Keycloak passwordless names | ✔ | Keycloak Server Administration Guide, WebAuthn chapter |

## 4. Claims not verifiable

None outstanding. (CTAP version numbers are deliberately not claimed.)
