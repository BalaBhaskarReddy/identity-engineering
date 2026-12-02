# Chapter 13 — Independent technical review

**Chapter reviewed:** `ch13-oauth-2-0-architecture-and-fundamentals.md` v0.1.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figures 13.1 and 13.3; Interactive Figure 13.2 (generated) and static table; Listing 13.1 and Lab 05 core tests; ◐ items (register C13-02, C13-04).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** Correct and well-sequenced: roles, client types, the code grant with PKCE and its attack points, deprecated grants, refresh-token rotation and metadata. Listing 13.1 implements RFC 6749 §4.1.2's "deny and SHOULD revoke" on code reuse. RFC 9700 statements, now verified, are accurate; two were sharpened. Lab 05: 27 tests pass (13 core); Listing 13.1 verbatim; Figure 13.2 regenerates unchanged. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R13-01 | Minor | §13.4.8 | "`issuer` must equal the URL the metadata was fetched from (minus the well-known suffix)" is wrong for issuers with a path: RFC 8414 §3 inserts the well-known string between host and path, and the returned `issuer` must be identical to the issuer identifier used to build the URL. | State the rule precisely. |
| R13-02 | Minor | Figure 13.1 | The gateway and API sit in a subgraph labelled "TB-3 runtime". TB-3 is the identity-plane-to-runtime *boundary* (ENTERPRISE_ONE §6), and Chapter 4 places C-18 at TB-0; labelling a zone "TB-3" conflicts with the reference architecture. | Label the zone "Runtime plane (tokens cross TB-3)". |
| R13-03 | Minor | Back matter | No *Further reading*. | Add. |
| R13-04 | Nit | §13.4.5, §13.4.7, §13.6.2, §13.1.1 | ◐/"catalogue" markers on RFC 9700, RFC 5849 and RFC 6749 facts; all verified. "RFC 9700 recommends it for all clients" blurs MUST (public) and RECOMMENDED (confidential). | Mark ✔ with section numbers; distinguish. |
| R13-05 | Nit | §13.6.1 rotation race; uncaptioned tables | The duplicate-refresh grace period remains ◐ (a product feature, correctly labelled); tables uncaptioned. | Keep ◐; Phase 6. |

Probe points: RFC 6749 §4.1.2 on code reuse (deny; SHOULD revoke tokens issued from it) — matches Listing 13.1; RFC 9700 §2.1.1 PKCE for confidential clients — RECOMMENDED; RFC 8628 §3.5 `slow_down` — the client increases its interval (the chapter states the error, not the increment; correct). C13-04 (device-code phishing campaign) is not cited by name; nothing to verify. E1: AF-04, AF-13, AZ-01 (coarse admission at C-18) used correctly.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| RFC 9700 §2.1.1, §2.1.2, §2.4, §2.2.2 | ✔ | rfc-editor.org/rfc/rfc9700 |
| RFC 5849 (Informational, Apr 2010); RFC 6749/6750 (PS, Oct 2012); RFC 9635 GNAP (PS) | ✔ | RFC Editor records |
| OAuth 2.1 -17 (WG, 31 Oct 2026) | ✔ (C13-01) | register |

## 4. Claims not verifiable

Product-specific refresh grace periods (peripheral; labelled as a product feature).
