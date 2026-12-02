# Chapter 7 — Independent technical review

**Chapter reviewed:** `ch07-multi-factor-and-adaptive-authentication.md` v0.2.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 7.1 (Mermaid); Listing 7.1 and Lab 03 (8 tests); ◐ items in `ch07-review.md`.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The OTP, push and adaptive-authentication guidance is correct and defensive (one-time use, attempt limits, fail to the policy floor, risk may only raise friction). RFC 9470 is described exactly: status, error code, parameters and the token claims the resource server checks. Lab 03 passes its 8 tests (including the RFC 4226/6238 vectors) and Listing 7.1 is verbatim. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R7-01 | Minor | §7.10.4 Architecture challenge | "the API gateway (AP-03)" — AP-03 is the phishing-resistance principle; the gateway is C-18. | C-18. |
| R7-02 | Minor | Back matter | No *Further reading* section. | Add. |
| R7-03 | Minor | §7.1.1 | "Microsoft made [number matching] mandatory … in 2023" (◐, prior knowledge). Verified and made precise: enforced for all Authenticator push notifications after 8 May 2023. | Date it. |
| R7-04 | Nit | Figure 7.1 | Token shows `acr = aal2` while the challenge uses `urn:e1:acr:aal2`; Lab 03 uses the URN form. | Use the URN form throughout. |
| R7-05 | Nit | §7.2.2, §7.4.4, §7.6.1, §7.7.1, §7.8.1, §7.9 | Uncaptioned tables; threat/control table rather than full threat model (Focused). | Phase 6. |

Also checked: HOTP dynamic truncation and TOTP 30-second step; §7.4.4 signals table and the C-05 PIP role (ENTERPRISE_ONE §4); customer step-up `max_age` 300 s matches §7.8.1; dynamic linking for EU SCA. The risk-engine outage row (§7.6.1, "default to step-up for sensitive actions only") is consistent with §7.4.4's "fail to the floor".

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| RFC 9470: 401, `error="insufficient_user_authentication"`, `acr_values`, `max_age`; `acr` and `auth_time` in JWT access tokens and introspection; Proposed Standard, Sep 2023 | ✔ | rfc-editor.org/rfc/rfc9470 |
| Number matching enforced for all Microsoft Authenticator push notifications after 8 May 2023 | ✔ (corrected to a precise date) | techcommunity.microsoft.com, Microsoft Entra change announcements — March 2023 train |

## 4. Claims not verifiable

None outstanding.
