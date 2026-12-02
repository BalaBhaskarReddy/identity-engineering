# Chapter 15 — Independent technical review

**Chapter reviewed:** `ch15-advanced-oauth-capabilities.md` v0.1.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 15.1; Interactive Figure 15.2 and static table; Listing 15.1 and Lab 50 (16 tests); ◐ items (register C15-04).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The delegation model (exchange, never forward; narrowing authority; `act` nesting; `may_act`), RAR, introspection and revocation limits, registration risks, RFC 9728 discovery and identity chaining are correct and security-led. Listing 15.1's three checks (client policy, subject-token audience, target and scope ceilings) are the right ones. The ◐ pass found one overstatement of RFC 10070 and two simplifications. Lab 50: 16 tests pass; Listing 15.1 verbatim. Counts: **Critical 0 · Major 0 · Minor 4 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R15-01 | Minor | §15.4.6 | "RFC 10070 updated all three and PAR to require the issuer identifier as the sole audience" — true for client-authentication JWTs only; for assertion *grants* RFC 10070 lets the client choose the issuer identifier or the token endpoint URL. §15.4.8 likewise presented "sole audience" for the chaining grant as a protocol rule; it is Lab 50's policy. | Correct both. |
| R15-02 | Minor | §15.4.1 | "Without an actor token, the result is impersonation" — RFC 8693 leaves delegation versus impersonation to the AS. | Attribute the rule to Lab 50 and common practice. |
| R15-03 | Minor | §15.10.4 | "(AZ-13)" for approvals by corporate customers' employees; AZ-13 is Enterprise One's workforce approval. Customer payment authorization is AF-05. | AF-05. |
| R15-04 | Minor | Back matter | No *Further reading*. | Add. |
| R15-05 | Nit | §15.1.1, §15.4.2, §15.4.4, §15.4.7, §15.4.9 | ◐ markers on dates, RFC 9701 encryption, RFC 7009 wording, RFC 9728 check and the vendor OBO parameter — all verified; RFC 7009's actual rule (SHOULD invalidate the grant's access tokens; MAY revoke the refresh token) is more precise than "should revoke the grant". | Mark ✔ with precise wording. |
| R15-06 | Nit | Uncaptioned tables | — | Phase 6. |

Probe points: RFC 8693 nested `act` (outermost is current) and `may_act` — correct; RFC 7009 §2.1 cascading — corrected (R15-05); RFC 9728 §3.3 — "MUST be identical … MUST NOT be used" — stated; identity-chaining claims transcription is not described in detail by the chapter (nothing to verify). E1: AF-05, AF-15, AF-16, AF-17, C-17, C-22, C-30, C-34 used correctly.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| RFC 7009 §2.1, §2.2 | ✔ (wording sharpened) | rfc-editor.org/rfc/rfc7009 |
| RFC 9728 §2, §3.3, §5.1; Apr 2025 | ✔ | rfc-editor.org/rfc/rfc9728 |
| RFC 10070 audience rules for client authentication versus grants | **Corrected** | rfc-editor.org/rfc/rfc10070 |
| Identity chaining -17 in RFC Editor queue; attestation-based client auth -12; CVE-2025-55241 | ✔ (C15-01..03, unchanged) | register |

## 4. Claims not verifiable

None outstanding (the CIMD draft revision is deliberately not stated).
