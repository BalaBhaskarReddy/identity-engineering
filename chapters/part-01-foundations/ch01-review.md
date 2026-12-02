# Chapter 1 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-12 · **Status after review:** TECHNICAL REVIEW (independent review pending)

## Self-review against quality gates

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass | All Chapter 1 subject sections from `TABLE_OF_CONTENTS.md` covered (evolution, traditional, distributed, cloud-native, control plane, modern architecture, future, Enterprise One, organization). Focused depth; omitted template sections justified in metadata. |
| 2 Technical accuracy | Pass (self) | Historical dates checked against Wave 1 research (`RESEARCH_REGISTER.md` §2.2). OAuth presented as delegation, OIDC as authentication. Statistics stated with their unit of measurement. |
| 3 Standards | Pass with follow-ups | Status labels in §1.15. Follow-ups: re-verify DBIR 2026 figures against the full report; confirm exact titles of Okta RCA and GTIG UNC6395 report; FIDO figures labelled as estimates. |
| 4 Diagrams | Pass | Three Mermaid figures parse with Mermaid 11. |
| 5 Implementation | N/A | No code in this chapter. |
| 6 Security | Pass | Incident table (Table 1.1) maps each case to lifecycle weakness and owning chapter; full threat models belong to owning chapters. |
| 7 Operations | N/A (Focused) | Control-plane/data-plane staleness and key custody introduced as operational concerns. |
| 8 Cross-references | Pass | Forward references recorded in `CROSS_REFERENCES.md` §3. |
| 9 Editorial | Pass | Acronyms expanded on first use (corrected in this review: NIST, ITU-T, PKI, OASIS, FIDO, SPIRE, IETF, SCIM, AAL, SD-JWT, SSF/CAEP/RISC). New acronyms and glossary entry added. |
| 10 Independent review | **Pending** | Requires a reviewer that did not draft the chapter (six perspectives). |

## Findings fixed during self-review

1. Lifecycle mapping in §1.5.3 incorrectly placed account recovery at steps 2–3; corrected to re-enrollment and credential issuance (steps 3–4).
2. First-use acronym expansions added (see Gate 9).

## Open items before COMPLETE

- Independent technical review (identity, security, cryptography, software, cloud, operations perspectives).
- Copy-edit verification of secondary-sourced figures (DBIR 2026) against primary documents.

---

## Independent review — disposition (v0.3.0, 2026-11-12)

Independent review: `ch01-independent-review.md` (verdict REVISION REQUIRED; 1 Critical, 6 Major, 24 Minor, 8 Nit). Version 0.2.0 of the chapter and figures is archived in `archive/ch01-v0.2.0/`. Self-review correction: Gate 9 above wrongly claimed OASIS and SSF/CAEP/RISC were expanded at first use (R1-28).

| Finding | Disposition |
|---|---|
| R1-01 Critical | Fixed. §1.5.3, §1.3.3 and the heat view now agree with Figure 1.1: one incident won at login alone, two begun at login, five with no login weakness. |
| R1-02 | Fixed. Device-bound versus synced passkeys distinguished in §1.4.3. |
| R1-03 | Fixed. "Phishing-resistant MFA prevents up to 99 percent"; "mass password-guessing attempts". |
| R1-04 | Fixed. "Overwhelmingly" removed in §1.3.2, §1.8 and §1.13; each figure stated with what it measures. |
| R1-05 | Fixed. MGM removed from Table 1.1 and the figure. |
| R1-06 | Fixed. Layers figure: ID token to the client, access token to the API. |
| R1-07 | Fixed. Vendor-blog 16% claim removed; pretexting stated as share of breaches; ranking corrected; readers told to check each edition's data period. |
| R1-08 | Fixed. Five stages everywhere (passwordless as the latest phase of the web stage); HTML timeline has five lanes. |
| R1-09 – R1-13 | Fixed (Snowflake steps 5 and 10; Storm-0558 key acquisition undetermined; Okta "most likely" and scale; Salesloft secrets harvesting and chapter mapping 15, 28, 29, 48; Midnight Blizzard "detected January 2024"). |
| R1-14, R1-15 | Fixed. Unsupported generalizations removed or qualified; survey publisher, respondents and AI-agent inclusion stated. |
| R1-16 | Fixed. MCP 2026-07-28 described as mainly stateless, with refined authorization. |
| R1-17, R1-18 | Fixed. PQC key agreement versus signatures separated; cost factor is a recommendation. |
| R1-19 | Fixed. Figure 1.3 assumptions, backstop, cache and refresh-load caveats in print caption and HTML; RISC account-disabled named. |
| R1-20, R1-21 | Fixed. Print and HTML milestone sets identical; CTSS "Early 1960s"; BeyondCorp, SP 800-207 and IR 8547 moved out of the timeline; L1→L4 and L3→L7 edges added to the HTML figure. |
| R1-22 | Fixed. Caption explains overlapping stages; Mermaid sources exported to `diagrams/`. |
| R1-23 | Fixed. Delegated-token edges to agents; TB labels and element IDs in Figure 1.5. |
| R1-24 | Fixed. IAM preview 2010, GA 2011; Kubernetes releases deferred to Chapter 33. |
| R1-25, R1-26 | Fixed. MS-NLMP for NTLM; RFC 2866 for accounting; "largely standardized". |
| R1-27 | Partly fixed. Missing references added with status labels and an access date; **URLs for every entry still to be completed in BIBLIOGRAPHY.md** ◐. |
| R1-28, R1-29 | Fixed. Acronyms expanded; Tables 1.4–1.7 numbered and captioned. |
| R1-30 | Noted in §1.10.3 and CROSS_REFERENCES.md; renumbering pass is a Phase 6 build task. |
| R1-31 | Fixed. Lab count aligned with LAB_STRATEGY §5.3. |
| R1-32 – R1-39 | Fixed (WIMSE name; NCCoE IPD label; Exercise 1; OAuth 2.1 status added to §1.9; CISA pillars wording; "In 2025"; FIDO sources split; IP-address wording). |

Status: revisions complete; awaiting the reviewer's confirmation of the fixes before COMPLETE.

## Fix verification and final disposition (v0.3.1, 2026-11-12)

The reviewer's fix verification (appended to `ch01-independent-review.md`) returned **APPROVE WITH MINOR REVISIONS**: 35 of 39 resolved, 4 partial, none unresolved; 1 new Minor (V-01) and 10 Nits (V-02 – V-11). Applied in v0.3.1:

- V-01: mapping rule stated (step 5 wherever the attacker logged in with stolen or weakly protected credentials); Okta now steps 5, 8, 11; §1.3.3, §1.5.3, Figure 1.1 and the heat view agree (one won at login alone, three begun at login, four with no login weakness).
- R1-02: "passkey" covers synced and device-bound credentials.
- R1-15 / V-03: "Palo Alto Networks (which acquired CyberArk in February 2026)" in §1.15 and the bibliography.
- V-02, R1-27: bibliography §2.7 adds every missing key with its official URL; the §1.15 note no longer claims all URLs are present. Remaining report URLs are listed in BIBLIOGRAPHY §2.7 as a copy-edit item ◐.
- V-04 – V-11: Historic/obsoleting RFCs named; RFC 9700 (BCP 240) cited and listed; ML-DSA expanded; MCP authorization described as optional; DBIR comparability hedged; HTML timeline panels aligned with the text; NTLM date no longer attributed to MS-NLMP (and removed from the 1993 milestone); Jericho Forum dates refined.
- R1-30: renumbering remains a Phase 6 build task (accepted by the reviewer).

**Status: COMPLETE** (independent review passed with minor revisions, all applied). Open copy-edit items for Phase 6: report URLs (BIBLIOGRAPHY §2.7); Kindervag title matched to secondary sources only.

## Delta review — disposition (v0.4.1, 2026-11-21)

Delta review appended to `ch01-independent-review.md` (APPROVE WITH MINOR REVISIONS; 4 Minor, 1 Nit). v0.4.0 and the timeline figure archived in `archive/ch01-v0.4.0-prereview/`.

| Finding | Disposition |
|---|---|
| D1-01 | Fixed. Former unnumbered section is now §1.1.5; Figure 1.2 caption points to it. |
| D1-02 | Fixed. 1.3.4 ends with a Rule. |
| D1-03 | Fixed. 1.7.1 sentence reworded; 1.9.1 "for most of these stages". |
| D1-04 | Fixed. Timeline note references 1.1.4.1–1.1.4.5, 1.3.5.1, 1.1.5. |
| D1-05 | Fixed. |

**Status: COMPLETE** (v0.4.1). Open, non-load-bearing: report URLs in BIBLIOGRAPHY §2.7 (Phase 6 copy-edit).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.4.2, giving v0.5.0. Pre-retrofit copy: `archive/ch01-v0.4.2-rules/`.

**Added or changed**

- Section 1.2.1 Where this sits: Figure 1.0, CD-1 highlight (`ch01-where`; five populations, C-01, C-03, C-06, C-15, C-18, C-19, C-22, C-26, C-38, C-29) and one paragraph naming the neighbours and their chapters. Former 1.2.1–1.2.3 renumbered 1.2.2–1.2.4 (1.2.2.x to 1.2.3.x); references updated in the front matter (1.2.3.3) and CROSS_REFERENCES.md; 1.2.2 'Before you read' text adjusted to say the note follows the Where this sits figure.
- Section 1.5.1 expanded from 110 to 714 words: eight numbered steps of AZ-13 (C-12/C-11/C-37 lifecycle, C-19, C-01 with C-08, token issuance, payments service validation, C-15 decision with AAL3 step-up obligation, enforcement, C-38/C-29 audit) and a leaver failure branch (stale token, attribute freshness, Shared Signals).
- Section 1.7.2 When not to use it: single small application; identity as the only control (perimeter controls remain — consistent with the Ch 37 correction); one system for every population; business correctness.
- Figure 1.5 caption now names CD-1 (Figure 1.0) as the authoritative component view (Rule 3; the figure predates the rules and is a population-level simplification).
- Metadata: version 0.5.0, editorial_rules, revision note, enterprise_one_elements + C-08, C-26, C-38, C-29, AZ-13.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 1.1.1–1.1.4 (1.1.4.6 'What each stage left behind') |
| Rule 1 — where to use / not use | 1.7.1 decision table; 1.7.2 |
| Rule 2 — N.2.1 Where this sits | 1.2.1, Figure 1.0 (CD-1) |
| Rule 2 — shown in an E1 flow first; what crosses | 1.5.1 (tokens, decision request, audit records named per hop) |
| Rule 3 — canonical diagrams | Figure 1.0; Figure 1.5 retained as a pre-rules population-level view, captioned against CD-1 (recorded) |
| Rule 4 — complete walkthrough + failure branch | 1.5.1 steps 1–8 + leaver branch |
| Rule 4 — flagship scenario | None owned; FS-01/FS-08 (Ch 19) and FS-07 (Ch 27) are previewed, not repeated |
| Rule 5 — When not to use it (≥3) | 1.7.2, four situations with alternatives |
| Rule 5 — belief corrections | None owned; Zero Trust/perimeter correction (owner Ch 37) is stated consistently |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- AZ-13 details (approver role, separation of duties, AAL3 at or above the illustrative 25,000 EUR threshold, hardware-key step-up, policy version logged) match ENTERPRISE_ONE.md §AZ and Chapter 23 Figure 23.2. Device-bound passkey at AAL2 matches AF-01.
- Role provisioning wording aligned with AZ-04 (IGA-governed groups in C-01, provisioned through SCIM) after the check; an earlier draft said SCIM provisioned the role directly to the console.
- Leaver branch: corrected during the check to respect attribute freshness limits (Chapter 23 allows cached HR status up to its freshness bound); exposure figures consistent with Figure 1.3.
- All component IDs (C-01, C-08, C-11, C-12, C-15, C-19, C-26, C-29, C-30, C-37, C-38) and chapter pointers checked against ENTERPRISE_ONE.md and TABLE_OF_CONTENTS.md. Figure 1.0 numbering does not disturb Figures 1.1–1.5.
- No new external facts introduced; nothing to add to RESEARCH_REGISTER.

**Status: COMPLETE (v0.5.0; the additions were checked as above and introduce no unverified load-bearing claims)**
