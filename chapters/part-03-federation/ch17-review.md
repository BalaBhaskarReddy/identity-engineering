# Chapter 17 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 12 TOC topics incl. "federation versus SSO". OpenID Federation → Ch 20; multi-tenant B2B → Ch 48. |
| 2 Technical accuracy | Pass (self), ◐ | Storm-0558 existence ✔ (C17-02); federation history, FAL definitions in 63C-4 and OIDC third-party-initiated login ◐ (C17-01). |
| 3 Security | Pass (self) | Threat-model table; attack points in 17.4.4. |
| 4 Diagrams | Pass | Mermaid 17.1 parses; interactive 17.2 (topologies) runs without script errors, static table provided. |
| 5 Implementation | Pass | Lab 08: 13 tests; Listing 17.1 verbatim. Deviation: Python decision logic instead of Keycloak brokering. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: SP 800-63C-4 FAL2 injection-protection wording; OIDC Core §4 third-party-initiated login; CSRB findings on key scope validation.

## Independent review — disposition (v0.1.1, 2026-11-21)

Independent review: `ch17-independent-review.md` (APPROVE WITH MINOR REVISIONS; 2 Minor, 2 Nit). v0.1.0 archived in `archive/ch17-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R17-01, R17-02 | Fixed. |
| R17-03 | Fixed; register C17-01, C17-02 ✔. |
| R17-04 | Not fixed — Phase 6. |

Lab 08: 13 tests; Listing 17.1 verbatim; Mermaid 1/1. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch17-v0.1.1-rules/`.

**Added or changed**

- Section 17.2.1 Where this sits: Figure 17.0, CD-4 highlight (`ch17-where`; P-EMP, P-PU, PIDP, FEDTA, VKEY, C-01, C-06, C-03, SAAS, APPS, PORTAL, C-09, C-10) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 17.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 17.5.3 (new, flagship FS-03): eight numbered steps of an employee reaching a SaaS CRM by SAML: IGA entitlement and SCIM provisioning with SSO-only tenant configuration, home-realm discovery at the SaaS, IdP registration/ACS/assignment checks, passkey and Conditional Access, assertion contents, SaaS validation and account match, records, leaver hand-off to FS-08; failure branch: the side doors SSO does not close (a surviving third-party OAuth grant inside the SaaS — the Salesloft Drift pattern — and a near-miss local password). N.5 prose 77 → 741 words.
- Section 17.7.3 When not to use it: a broker for a few SaaS; guest accounts for partners; JIT where deprovisioning matters; email-based linking; trusting partner acr; federation as the whole of SaaS security; multilateral federation without a trusted operator.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-08, C-10, C-11, C-12, C-31, C-37, C-38, C-29, AZ-04).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 17.1.1 (Kerberos and web access management, SAML/Shibboleth/Liberty, multilateral federations, SaaS hubs, Storm-0558) |
| Rule 1 — where to use / not use | 17.7.1; 17.7.3 |
| Rule 2 — N.2.1 Where this sits | 17.2.1, Figure 17.0 (CD-4) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 17.5.3 (new, flagship FS-03) |
| Rule 3 — canonical diagrams only for architecture | Figure 17.0 only; Figures 17.1–17.2 are a sequence and a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 17.5.3 (new, flagship FS-03) |
| Rule 4 — flagship scenario | Owner of FS-03 — complete walkthrough in 17.5.3; Ch 12 gives message-level checks; Ch 48 extends |
| Rule 5 — When not to use it (≥3, with alternatives) | 17.7.3 |
| Rule 5 — conditions and costs; belief corrections | None owned |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Provisioning and leaver steps restate Chapter 19 (SCIM active=false) and hand off to FS-08 rather than repeating it; SaaS federation choices restate Section 17.8.1.
- Salesloft Drift reference restates Chapter 1 Table 1.1 (GTIG-UNC6395); no new incident facts.
- The failure branch was rewritten during the check so that the exfiltration path (the OAuth grant) and the near miss (local password) are distinct.
- Identifiers: C-01, C-06, C-09, C-10, C-11, C-12, C-29, C-31, C-37, C-38, AF-01, AF-02, AF-06, AZ-04, TB-5, TB-7.

**Status: COMPLETE (v0.2.0)**
