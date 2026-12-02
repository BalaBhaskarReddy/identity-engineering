# Chapter 10 — Independent technical review

**Chapter reviewed:** `ch10-sessions-cookies-and-authentication-state.md` v0.2.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figures 10.1 and 10.3 (Mermaid), Interactive Figure 10.2 and its static table; Listing 10.1 and Lab 09 (14 tests); ◐ items in the text, `ch10-review.md` and register C10-01, -02, -06.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The session model, cookie guidance, RFC 10017 summary, rotation with reuse detection, DBSC description and logout/revocation design are accurate and defensive; Figure 10.2 states the essential limit (no session control fixes a phishable sign-in). Most findings are Enterprise One identifier errors and the status of RFC 6265bis. Counts: **Critical 0 · Major 0 · Minor 5 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R10-01 | Minor | §10.8.1 Revocation | "the API gateway (AP-03)" — the gateway is C-18; "the HR leaver process (C-05)" — C-05 is the risk engine; HR is C-12, feeding governance C-11. | C-18; C-12 via C-11. |
| R10-02 | Minor | §10.8.1, §10.9 | Session anomaly detection attributed to C-08 (MFA and passkey services). | Risk engine C-05 (and SIEM C-29 for detection). |
| R10-03 | Minor | §10.5.2, §10.8.1, front matter | Customer payment step-up attributed to AZ-13, which is the *workforce* payment-approval flow (ENTERPRISE_ONE §8); the customer flow is AF-05. (The same slip was found in Chapter 9 §9.8.1 and fixed there as R9-07.) | AF-05; update `enterprise_one_elements`. |
| R10-04 | Minor | Official references | "its revision draft (RFC 6265bis)" names a draft as if it had an RFC number. Verified: draft-ietf-httpbis-rfc6265bis-22 is IESG-approved and in the RFC Editor queue (state "blocked: final approval pending", 19 Oct 2026), with no RFC number. | State the draft name and queue status (EDITORIAL_GUIDELINES §6). |
| R10-05 | Minor | Back matter; Figure 10.1, §10.8.1 | No *Further reading*; Enterprise One's BFF host uses `app.bank.example` instead of the reserved `enterprise-one.example` (EDITORIAL_GUIDELINES §5). | Add; rename host. |
| R10-06 | Nit | Figure 10.3 caption | Header names were ◐; verified, and the Chrome challenge exchange (403 with `Secure-Session-Challenge`, answered with `Secure-Session-Response`) can be named in the caption. | Update caption. |
| R10-07 | Nit | Tables in §10.2.2, §10.4.1, §10.4.2, §10.4.4, §10.6.1, §10.7.1, §10.9 | Uncaptioned. | Phase 6. |

Also checked: `__Host-` prefix semantics; `SameSite=Lax` and the OIDC top-level redirect; 64-bit session-secret minimum (C10-04); RFC 9700's rotate-or-sender-constrain rule for public-client refresh tokens; back-channel logout token (event claim, no `nonce`); CAEP `session-revoked`/`credential-change`, RISC account events, SET (RFC 8417), subject identifiers (RFC 9493); the "day in a session" timeline is consistent with the 1 h/24 h AAL2 limits. Lab 09: 14 tests pass; Listing 10.1 verbatim; Mermaid 2/2.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| RFC 10017, BCP 212 (with RFC 8252), Aug 2026; BFF "strongly recommended for business applications, sensitive applications, and applications that handle personal data"; client hijacking | ✔ | rfc-editor.org/info/rfc10017; rfc-editor.org/rfc/rfc10017 §5.2.3, §6.1.4.3 |
| AAL3: overall ≤ 12 h (SHALL), inactivity ≤ 15 min (SHOULD) | ✔ (◐ → ✔) | pages.nist.gov/800-63-4/sp800-63b/aal/ |
| PCI DSS 8.2.8: reauthenticate after 15 minutes idle | ✔ (◐ → ✔) | pcisecuritystandards.org FAQ on Requirement 8.2.8 |
| DBSC `Secure-Session-Registration`; refresh challenge/response; malware at registration may extract the key | ✔ (◐ → ✔) | developer.chrome.com/docs/web-platform/device-bound-session-credentials |
| RFC 6265bis status | **Corrected** (draft in RFC Editor queue) | datatracker.ietf.org/doc/draft-ietf-httpbis-rfc6265bis/history/ |

## 4. Claims not verifiable

DBSC macOS release version (◐; peripheral — the text says only "rolling out").
