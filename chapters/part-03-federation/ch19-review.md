# Chapter 19 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused, shorter) | All 12 TOC topics. Lifecycle governance → Ch 41/42; events and device drafts summarised. |
| 2 Technical accuracy | Pass (self), ◐ | RFC 9865 ✔ (C19-01); Cash App 8-K ✔ (C19-02). SCIM history, attribute lists, scimType list and draft revisions ◐ (C19-03). |
| 3 Security | Pass (self) | Threat-model table; attack point (mover omission, leaver revocation) in Figure 19.2. |
| 4 Diagrams | Pass | Mermaid 19.1 parses; interactive 19.2 (JML) runs without script errors, static table provided. |
| 5 Implementation | Pass | Lab 46: 16 tests (stdlib only); Listing 19.1 verbatim. Bulk `bulkId` resolution rewritten without code evaluation during self-review. Deviation: in-process Python, no Keycloak. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: RFC 7644 §3.5.2 PATCH path grammar for extension attributes; §3.12 scimType list; RFC 7643 §8.7.1 enterprise attributes; current revision of draft-ietf-scim-events.

## Independent review — disposition (v0.1.1, 2026-11-21)

Independent review: `ch19-independent-review.md` (APPROVE WITH MINOR REVISIONS; 2 Minor, 2 Nit). v0.1.0 archived in `archive/ch19-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R19-01 | Fixed: RFC 9967 and RFC 9944 cited; STANDARDS_CATALOGUE and BIBLIOGRAPHY updated; register C19-03 ✔. |
| R19-02, R19-03 | Fixed. |
| R19-04 | Not fixed — Phase 6. |

Lab 46: 16 tests; Listing 19.1 verbatim; Mermaid 1/1. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch19-v0.1.1-rules/`.

**Added or changed**

- Section 19.2.1 Where this sits: Figure 19.0, CD-2 highlight (`ch19-where`; LS-01, LS-03, LS-04, LS-06, LS-11, LS-12, LS-13, C-12, C-11, C-01, C-37, APPS, C-30, C-02, C-08, P-EMP) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 19.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 19.5.3 and 19.5.4 (new, flagships FS-01 and FS-08): FS-01 in seven numbered steps (HR hire event, IGA identity and birthright with SoD check, accounts in C-01 and C-02 ahead of start, SCIM push by C-01 and C-11/C-37, on-site IAL2 proofing with two passkeys bound through C-08, first sign-in behind C-19, records) with a day-one-workaround failure branch caught by reconciliation; FS-08 in eight numbered steps (termination event, disable in C-01/C-02, session and refresh-token revocation and CAEP through C-30, SCIM active=false everywhere, agent delegations/SaaS OAuth grants/PATs/PAM credentials, device retirement and ownership transfer, reconciliation and SLA evidence, final state) with a non-SCIM application failure branch modelled on the Cash App Investing incident. N.5 prose 300 → 1584 words.
- Section 19.7.3 When not to use it: SCIM as the revocation mechanism; apps needing only federated sign-in; fine-grained entitlements; inbound partner SCIM without namespace restrictions; HR as source for non-employees; immediate deletion.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-02, C-08, C-13, C-17, C-19, C-31, C-38, C-29, AF-01, AZ-04, AZ-12, LF-01, LF-03).
- Figure 19.1 caption now names Figure 19.0 (CD-2) as the architecture view (Rule 3; the figure predates the rules and shows data flows).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 19.1.1 (per-application connectors, SPML, SCIM history, Cash App incident) |
| Rule 1 — where to use / not use | 19.7.1; 19.7.3 |
| Rule 2 — N.2.1 Where this sits | 19.2.1, Figure 19.0 (CD-2) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 19.5.3 and 19.5.4 (new, flagships FS-01 and FS-08) |
| Rule 3 — canonical diagrams only for architecture | Figure 19.0; Figure 19.1 retained as a data-flow view captioned against CD-2; Figure 19.2 is a table of operations |
| Rule 4 — complete numbered walkthrough + failure branch | 19.5.3 and 19.5.4 (new, flagships FS-01 and FS-08) |
| Rule 4 — flagship scenario | Owner of FS-01 (19.5.3) and FS-08 (19.5.4); Ch 41 extends both; Ch 17 hands its leaver step to FS-08 |
| Rule 5 — When not to use it (≥3, with alternatives) | 19.7.3 |
| Rule 5 — conditions and costs; belief corrections | None owned |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- SCIM operations (POST /Users with externalId, PATCH Groups, PATCH active=false) restate Listing 19.1 and Figure 19.2; one-hour deactivation SLA and nightly reconciliation restate Section 19.8.1.
- Workforce proofing on site at IAL2 and binding at the end of the proofing session restate Chapter 11 Sections 11.5.1 and 11.8; two passkeys restate Chapter 6 Section 6.5.2.
- CAEP one-minute objective restates Chapter 10 Section 10.8.1; Cash App Investing facts restate Section 19.1.1 (register C19-02).
- AWS role sessions are described only as expiring within their configured duration; no AWS-specific revocation mechanism is claimed.
- Identifiers: C-01, C-02, C-08, C-09, C-11, C-12, C-13, C-17, C-19, C-29, C-30, C-31, C-37, C-38, AF-01, AZ-04, AZ-12, LF-01, LF-03.

**Status: COMPLETE (v0.2.0)**

*Follow-up (2026-11-23, during the Chapter 28 retrofit):* Section 28.8.1 sets a 15-minute target for all of a workforce leaver's sessions and tokens, while Section 10.8.1 sets one minute from event to enforcement at CAEP receivers. FS-08 step 3 now states both objectives and what each covers. Status unchanged.
