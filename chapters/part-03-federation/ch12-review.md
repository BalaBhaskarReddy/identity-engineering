# Chapter 12 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 15 TOC topics. ECP/Artifact/SOAP summarised; metadata aggregation → Ch 17; Golden SAML response → Ch 54/56. |
| 2 Technical accuracy | Pass (self), ◐ | ruby-saml CVEs ✔ (C12-03); signxml behaviour measured (C12-04). XML spec versions, CBC attack citation and XSW study counts from prior knowledge (◐, C12-02); Duo 2018 URL not re-checked. |
| 3 Security | Pass (self) | Vulnerability table covers XSW, parser differentials, comment injection, XXE, replay, audience, login CSRF, weak crypto, Golden SAML. |
| 4 Diagrams | Pass | Interactive 12.1 and 12.2 (with static tables) run without script errors; Mermaid 12.3 parses. |
| 5 Implementation | Pass | Lab 07: 15 tests; Listing 12.1 verbatim. Deviation: Python + signxml instead of Spring Security SAML2 + Keycloak. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: SAML core rules on signed Response vs signed Assertion processing; AuthnRequest ACS URL validation wording in the profiles spec; XML Encryption 1.1 GCM identifiers.

## Independent review — disposition (v0.2.1, 2026-11-21)

Independent review: `ch12-independent-review.md` (APPROVE WITH MINOR REVISIONS; 2 Minor, 2 Nit). v0.2.0 archived in `archive/ch12-v0.2.0-prereview/`.

| Finding | Disposition |
|---|---|
| R12-01 | Fixed; register C12-02 ✔; [Jager2011XMLENC] added to the bibliography. |
| R12-02 | Fixed. |
| R12-03 | Fixed. |
| R12-04 | Not fixed — Phase 6. |

Lab 07: 15 tests; Listing 12.1 verbatim; Mermaid 1/1. **Status: COMPLETE** (v0.2.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.2.1, giving v0.3.0. Pre-retrofit copy: `archive/ch12-v0.2.1-rules/`.

**Added or changed**

- Section 12.2.1 Where this sits: Figure 12.0, CD-4 highlight (`ch12-where`; P-EMP, C-01, VKEY, SAAS, APPS, P-PU, PIDP, C-06, PORTAL) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 12.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 12.5.3 (new): seven numbered steps of SP-initiated SSO from an internal Spring Security SAML2 SP to C-01 (AF-02): signed AuthnRequest with pending ID, IdP checks of entity ID and ACS URL, passkey authentication, assertion contents and signature, SP validation in the order of Listing 12.1, session and records; failure branches for signature wrapping and Golden SAML. FS-03 (SaaS) is referenced in Chapter 17, not repeated. N.5 prose 299 → 977 words.
- Section 12.7.3 When not to use it: new integrations where OIDC is supported; mobile apps and APIs; assertions as API credentials; hand-written SAML processing; IdP-initiated SSO by default; SLO as revocation.
- Metadata: version 0.3.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-38, C-29, TB-0).
- Section 12.1.1 now opens with the predecessor — proprietary web access management confined to one DNS domain and one vendor — and its limits (Rule 1; the history previously began at SAML 1.0).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 12.1.1 (now names the proprietary web-SSO predecessor and its limits), 12.1.2 |
| Rule 1 — where to use / not use | 12.7.1; 12.7.3 |
| Rule 2 — N.2.1 Where this sits | 12.2.1, Figure 12.0 (CD-4) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 12.5.3 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 12.0 only; Figures 12.1–12.3 are a message anatomy, a stepper and a sequence |
| Rule 4 — complete numbered walkthrough + failure branch | 12.5.3 (new) |
| Rule 4 — flagship scenario | Applies FS-03 (owner Ch 17) by reference; FS-02 (Ch 8) for step 3 |
| Rule 5 — When not to use it (≥3, with alternatives) | 12.7.3 |
| Rule 5 — conditions and costs; belief corrections | None owned |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Every message field and SP check restates Figure 12.1, Figure 12.2 and Listing 12.1 (register C12-01/02). Entra ID as SAML IdP with vendor-held keys and Spring Security SAML2 for internal SPs restate Section 12.8.1.
- The predecessor sentence states well-established history (agent-and-cookie web access management products) without dates or vendor claims.
- RFC 7522 named correctly as the SAML 2.0 bearer assertion profile for OAuth.
- Identifiers: C-01, C-06, C-29, C-38, AF-02, AF-06, TB-2W, TB-7.

**Status: COMPLETE (v0.3.0)**
