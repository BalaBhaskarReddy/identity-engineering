# Chapter 16 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 20 TOC topics incl. RP-initiated logout and identity assurance claims (summarised; → Ch 11, 50). |
| 2 Technical accuracy | Pass (self), ◐ | OIDC4IDA Final ✔ (C16-02); nOAuth existence and gist ✔ (C16-03). Spec dates, ISO numbering, §3.1.3.7 wording, logout-token rules and Entra `oid`/`tid` guidance ◐ (C16-01). |
| 3 Security | Pass (self) | Threat-model table; attack points in 16.4.3 and Figure 16.1. |
| 4 Diagrams | Pass | Interactive 16.1 (code vs implicit) runs without script errors with static table; Mermaid 16.2 (logout fan-out) parses. |
| 5 Implementation | Pass | Lab 06: 16 tests; Listing 16.1 verbatim. Deviation: Python instead of Java and Go RPs. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: OIDC Core §3.1.3.7 step list (including `azp` SHOULD/MUST wording); Back-Channel Logout §2.4 and §2.6; Discovery §4.3 issuer validation; ISO/IEC 26131 series numbering.

## Independent review — disposition (v0.1.1, 2026-11-21)

Independent review: `ch16-independent-review.md` (APPROVE WITH MINOR REVISIONS; 4 Minor, 2 Nit). v0.1.0 and the pre-fix Lab 06 source archived in `archive/ch16-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R16-01 | Fixed in text; Lab 06 now refuses logout tokens without a valid `exp` (16 tests pass; a dedicated regression test is a suggested follow-up). |
| R16-02 – R16-04 | Fixed. |
| R16-05 | Fixed; register C16-01 ✔. |
| R16-06 | Kept (peripheral); Phase 6. |

Mermaid 1/1; Listing 16.1 verbatim. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch16-v0.1.1-rules/`.

**Added or changed**

- Section 16.2.1 Where this sits: Figure 16.0, CD-4 highlight (`ch16-where`; P-EMP, P-CUST, C-01, C-03, C-06, APPS, CAPPS, SAAS, VKEY, C-26) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 16.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 16.5.3 (new): nine numbered steps of a workforce OIDC sign-in extending FS-02: discovery and JWKS caching, authentication request with state/nonce/PKCE, passkey and Conditional Access at C-01, code, token request, ID token validation in OIDC Core §3.1.3.7 order (Listing 16.1), account by (iss, object id) and session with sid, logout and CAEP, records; failure branch: nOAuth against a multi-tenant, email-keyed registration, blocked by the single-tenant issuer check and immutable-identifier lookup. N.5 prose 77 → 679 words.
- Section 16.7.3 When not to use it: ID tokens for API authorization; identifying users by email; multi-tenant registrations for internal apps; SAML-only counterparties; front-channel logout; an OP in front of a single application; profile and entitlement data in the ID token.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-08, C-38, C-29, TB-0).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 16.1.1 (OpenID 1.0/2.0, OAuth-as-login, nOAuth) |
| Rule 1 — where to use / not use | 16.7.1; 16.7.3 |
| Rule 2 — N.2.1 Where this sits | 16.2.1, Figure 16.0 (CD-4) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 16.5.3 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 16.0 only; Figures 16.1–16.2 are a stepper and a sequence |
| Rule 4 — complete numbered walkthrough + failure branch | 16.5.3 (new) |
| Rule 4 — flagship scenario | Extends FS-02 (owner Ch 8) into the OIDC sign-in, as §3A.4 requires |
| Rule 5 — When not to use it (≥3, with alternatives) | 16.7.3 |
| Rule 5 — conditions and costs; belief corrections | None owned |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Validation order restates Listing 16.1 and Section 16.4.3; single-tenant registrations and (iss, object identifier) keying restate Section 16.8.1; nOAuth restates Section 16.1.1 (register C16-03).
- The 'Lab 06 refuses an ID token as access token' claim in the first draft of 16.7.3 was corrected to Lab 38 (Figure 12A.3), which is where that test exists.
- Workforce revocation wording kept to what Section 16.8.1 states (Entra ID session controls; CAEP events published through C-30).
- Identifiers: C-01, C-03, C-06, C-08, C-19, C-29, C-30, C-31, C-38, AF-01, AF-04.

**Status: COMPLETE (v0.2.0)**
