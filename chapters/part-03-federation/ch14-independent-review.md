# Chapter 14 — Independent technical review

**Chapter reviewed:** `ch14-modern-oauth-2-0-security.md` v0.1.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 14.1; Interactive Figure 14.2 and static table; Listing 14.1 and Lab 05 hardening tests; ◐ items (register C14-01..03).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The mechanisms are explained by the attack each stops, and the hardened profile is sound. The RFC 9700 summary, PKCE downgrade, DPoP proof contents and binding, mTLS binding and PAR behaviour match the RFCs. One statement taught a stricter-than-standard rule as if it were the standard. Lab 05: 27 tests pass; Listing 14.1 verbatim. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R14-01 | Minor | §14.4.6, §14.10.1; Lab 05 `token()` comment and README | The lab refuses untyped client assertions with the comment "RFC 10070 explicit typing", and the chapter lists that refusal among the RFC 10070 checks. RFC 10070 makes typing a client SHOULD and says it is **NOT RECOMMENDED** for servers to reject untyped client-authentication JWTs; only the sole-issuer audience is a MUST-reject. | Present the refusal as Enterprise One's closed-profile choice; correct the code comment and README (no behaviour change). |
| R14-02 | Minor | §14.1.1, §14.4.1–14.4.7 | ◐ markers on RFC dates, PKCE section, JARM, PAR metadata, `dpop_jkt` and the RFC 9700 table. All verified; the table now cites §4.3.2 (tokens in URLs) and §4.16 (clickjacking), which are outside §2. PAR can be required globally or per client. | Mark ✔ with section references. |
| R14-03 | Minor | Back matter | No *Further reading*. | Add. |
| R14-04 | Nit | §14.4.1 | PKCE downgrade: RFC 9700 makes mitigation an AS MUST; worth saying. | Add. |
| R14-05 | Nit | Uncaptioned tables | — | Phase 6. |

Probe points: RFC 9449 §4.3 checks (`typ`, asymmetric `alg`, public `jwk`, signature, `htm`, `htu` without query/fragment, `iat` window, `jti` replay, `ath` at the RS, nonce) — all in Listing 14.1 except nonce (exercise 1); RFC 9700 §2.1.1 downgrade wording — confirmed; RFC 8705 binding via `cnf.x5t#S256` — correct; RFC 10070 — `typ` SHOULD and sole-audience MUST confirmed (R14-01). E1: AF-04, AF-13, AP-05, C-03/C-07/C-18 used correctly.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| RFC 9700 §2 requirements; §4.3.2 | ✔ | rfc-editor.org/rfc/rfc9700 |
| RFC 10070 audience and typing rules | ✔ / **corrected emphasis** | rfc-editor.org/rfc/rfc10070 |
| RFC 7636 (2015), 9126 (Sep 2021), 9101 (Aug 2021), 9207 (Mar 2022), 8705 (Feb 2020), 9449 (Sep 2023); `DPoP-Nonce`, `dpop_jkt`, `require_pushed_authorization_requests` | ✔ | RFC Editor records |
| FAPI 2.0 Security Profile Final (Feb 2025); JARM Final (Nov 2022) | ✔ (catalogue) | openid.net |

## 4. Claims not verifiable

None outstanding.
