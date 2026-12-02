# Chapter 2 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-12 · **Status after review:** TECHNICAL REVIEW (independent review pending)

## Self-review against quality gates

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass | All Chapter 2 subject sections from `TABLE_OF_CONTENTS.md` covered: terminology, access chain, assurance (IAL/AAL/FAL, DIRM, reauthentication), 14-step lifecycle across four principal types, accounting vs accountability, non-repudiation, trust establishment, delegation and the actor problem. Template sections 9, 10, 12 and 21 omitted with justification in metadata. Length ~9,700 words — below the 12–14k planning estimate; content is complete for the chapter's scope, and protocol depth is deliberately deferred to owning chapters. |
| 2 Technical accuracy | Pass (self) | Definitions checked against RFC 4949 and NIST SP 800-63-4/63B-4/63C-4 primary text (`RESEARCH_REGISTER.md` §2.3, C2-01–C2-05). Unverified NIST section numbers removed; only §2.3.2 (verified) is cited. OAuth "authorization" (grant) distinguished from access-control authorization (decision). |
| 3 Standards | Pass with follow-ups | Status column in §2.26. Follow-ups: confirm SHOULD/SHALL keyword for AAL1/AAL2 reauthentication limits and AAL3 inactivity (C2-03 ◐); re-check historical bibliographic details (C2-06 ◐); re-confirm Spring Security 7 component names at Chapter 13 (C2-08 ◐). |
| 4 Diagrams | Pass | Two Mermaid figures (2.2, 2.5) parse with Mermaid 11. Three interactive figures (2.1, 2.3, 2.4) run in jsdom with every control exercised, zero script errors; visually checked in headless Chrome; static fallbacks present for the Markdown/PDF edition. Figure numbers follow document order. |
| 5 Implementation | Pass | Listing 2.1 excerpt matches `reference_monitor.py` exactly. Code labelled as teaching code; simplifications (simulated second factor; delegation test without token exchange) stated in text and code. 10 unit tests pass. Illustrative passwords only. |
| 6 Security | Pass | STRIDE threat model per link (Table 2.4); three attack scenarios described defensively with owning chapters; anti-patterns and controls by link. |
| 7 Operations | Pass | Clock sync, identifier hygiene, policy-as-code, fail modes, monitoring events and failure-mode table. |
| 8 Cross-references | Pass | Forward and back references logged in `CROSS_REFERENCES.md` §3. |
| 9 Editorial | Pass | Acronyms expanded on first use (corrected in this review: NIST, IETF, RADIUS, JWT, IdP, PEP/XACML, SPIFFE, SVID, SPIRE, RBAC/ABAC/ReBAC, PCI DSS, SOC 2, eIDAS, CIAM, OTP, IGA, SIEM, ITDR, JIT, SCIM, STRIDE, BOLA, SoD, TTL). Quotations from RFC 4949 kept short. |
| 10 Independent review | **Pending** | Requires a reviewer that did not draft the chapter (six perspectives). |

## Findings fixed during self-review

1. Section numbers for NIST SP 800-63-4, 63B-4 and 63C-4 that had not been checked against the primary text were removed; a quotation from the base volume that could not be confirmed verbatim was paraphrased.
2. A table reference ("Table 1") in the Table 2.3 caption was removed as unverified.
3. First-use acronym expansions added (Gate 9).

## Open items before COMPLETE

- Independent technical review.
- Items marked ◐ in `RESEARCH_REGISTER.md` §2.3.
- The interactive lifecycle figure (2.4) says "CAEP event"; CAEP is expanded in the static table but not inside the figure component.

---

## Independent review — disposition (v0.2.0, 2026-11-12)

Independent review: `ch02-independent-review.md` (verdict REVISION REQUIRED; 1 Critical, 9 Major, 21 Minor, 4 Nit). Version 0.1.0 of the chapter, code and figures is archived in `archive/ch02-v0.1.0/`. Self-review corrections: Gate 9 above wrongly claimed SoD and TTL were expanded (R2-31); Gate 5 wrongly claimed the listing matched the code exactly (R2-33).

| Finding | Disposition |
|---|---|
| R2-01 Critical | Fixed. Second factors match only if enrolled and non-empty; regression test added. |
| R2-02 | Fixed. `ResourceStore` (PIP); requests carry only `resource_id`; tests for spoofed initiator and amount. |
| R2-03 | Fixed. Actor is the transport-authenticated peer; non-human peers must present an issuer-signed delegated token binding subject, actor and scope; tests added. |
| R2-04 | Fixed. Text now requires an external anchor; `Notary` checkpoint detects rewrite and truncation; tests added. |
| R2-05 | Fixed. Permit recorded before the operation; operation refused if it cannot be recorded; failed operations recorded as permit/failed. |
| R2-06 | Fixed. AAL3 two-factor rule in §2.8.1, takeaways, Q9, code, Figures 2.1 and 2.3. |
| R2-07 | Fixed. ISO/IEC 24760-1:2025 (Ed. 3, Sep 2025) verified on iso.org; chapter, catalogue and bibliography updated; Entity/Identity wording marked as the book's. |
| R2-08 | Fixed. DIRM described as an expansion of Rev 3's risk method. |
| R2-09 | Fixed. AAA history reworded; accounting attributed to RADIUS Accounting (RFC 2866). |
| R2-10 | Fixed. Sentence now matches Chapter 1 (steps 4, 7, 11, 13) and cites OWASP NHI Top 10. |
| R2-11 | Fixed. Threshold 25,000 EUR in code and text, marked illustrative; AZ-13 added to ENTERPRISE_ONE.md. |
| R2-12 | Fixed. Appendix B conditions for syncable authenticators at AAL2. |
| R2-13, R2-14 | Fixed. NIST digital identity wording; assertion paraphrase; authorization senses attributed correctly. |
| R2-15, R2-16 | Fixed. IAL3 on-site and biometric; reauthentication normative notes. |
| R2-17 | Fixed. Spring grant events not published by default. |
| R2-18 – R2-21 | Fixed in code (invalid amounts, generic denials with dummy work, no rebinding and type-specific normalization, full audit fields). |
| R2-22 | Fixed. 21 tests including negative cases; text updated. |
| R2-23, R2-24 | Fixed. Reference monitor = PEP with trusted PDP and policy store; STRIDE framing reworded, cited (Kohnfelder and Garg 1999, verified), TB-10 added. |
| R2-25 | Fixed. Front matter synced; AZ-13 added; Figure 2.1 uses C-19 and the payments service. |
| R2-26 | Fixed. Signature caveats and custody wording. |
| R2-27 | Fixed. Figure claims aligned with the text or removed; figures described as Enterprise One design choices. |
| R2-28 | Fixed. OMB M-04-04 origin of the levels. Publication month of SP 800-63-4 kept as July 2025 (Phase 1 register); re-confirm on CSRC at copy-edit ◐. |
| R2-29 | Fixed. Cached-permit caveat per path class; audit-data privacy bullet. |
| R2-30 – R2-35 | Fixed (wording, acronyms, Q3, listing marked "lightly abridged" with enforcement comment moved, step names harmonized in Chapter 1, eIDAS wording and RFC 3161, table order). |

Status: revisions complete; awaiting the reviewer's confirmation of the fixes before COMPLETE.

## Fix verification and final disposition (v0.2.1, 2026-11-12)

The reviewer's fix verification (appended to `ch02-independent-review.md`) returned **APPROVE WITH MINOR REVISIONS**: 32 of 35 resolved, 3 partial (R2-03, R2-19, R2-27), none unresolved; 6 new Minor (N-01 – N-06) and 1 Nit (N-07). The reviewer re-ran all earlier probes; the Critical and every Major are fixed. Applied in v0.2.1 (27 tests pass):

- R2-03 / N-01 / N-02: the transport peer is now a separate argument supplied by the transport layer, never a request field; every request needs an authenticated non-human peer; only the identity-aware proxy (C-19) may forward user credentials; the peer is recorded in every audit event; §2.11.1 states the transport and AP-11 preconditions explicitly.
- R2-19 / N-03: equal scrypt work for missing passwords as well as unknown identifiers.
- R2-27: AZ-09 human approval for high-risk agent tool calls now stated in §2.10.2.
- N-04: a permitted operation that fails returns "operation failed", not "access denied".
- N-05: delegated tokens carry and are checked for an audience; the issuer requires recorded consent (the role of `may_act`).
- N-06: atomic registration; registered principals cannot be silently replaced; only ASCII Enterprise One addresses are case-normalized.
- N-07: the monitor takes periodic notary checkpoints; the text states what a checkpoint does and does not cover; post-operation audit failure behaviour documented in code.
- Register: SP 800-63-4 publication month (July 2025) confirmed by the reviewer on CSRC.

**Status: COMPLETE** (independent review passed with minor revisions, all applied). The new code changes in v0.2.1 were not re-verified by the reviewer; they are covered by the 27 regression tests.

## Delta review — disposition (v0.3.1, 2026-11-21)

Delta review appended to `ch02-independent-review.md` (APPROVE WITH MINOR REVISIONS; 3 Minor, 1 Nit). v0.3.0 archived in `archive/ch02-v0.3.0-prereview/`.

| Finding | Disposition |
|---|---|
| D2-01 | Fixed. Table 2.5 (decisions: PDP placement, impersonation versus delegation, audit timing) added to 2.7.2; threat model renumbered Table 2.6 (two references updated; no external references existed). |
| D2-02 | Fixed. |
| D2-03 | Fixed. |
| D2-04 | Fixed; IDOR added to ACRONYMS.md. |

**Status: COMPLETE** (v0.3.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.3.1, giving v0.4.0. Pre-retrofit copy: `archive/ch02-v0.3.1-rules/`.

**Added or changed**

- Section 2.2.1 Where this sits: Figure 2.0, CD-2 highlight (`ch02-where`; all fourteen lifecycle steps, P-EMP, C-01, C-15, APPS, C-38) and a paragraph mapping the access chain to lifecycle steps and components (C-01/C-08, C-15, C-18/C-19, C-38/C-29, C-12/C-11, SCIM and SSF downstream). Former 2.2.1–2.2.2 renumbered 2.2.2–2.2.3; RESEARCH_REGISTER rows citing 'Ch 2 §2.2.2' updated to §2.2.3.
- New Section 2.5.3 (556 words): seven-step walkthrough of a customer viewing a statement (AF-04, AZ-01, AZ-02) — identification at C-03/C-04, passkey authentication with C-08 and C-05, sender-constrained token, gateway C-18, PDP C-15 with owner from the system of record, enforcement, audit to C-38/C-29 — and a confused-deputy (IDOR) failure branch. N.5 827 → 1383 words.
- Section 2.7.3 When not to use it: central PDP for one simple application; synchronous audit for every request; fabricated subject/actor delegation for a workload acting on its own authority; SP 800-63 assurance levels for non-human principals; signatures as proof of intent.
- Metadata: version 0.4.0, editorial_rules, revision note, enterprise_one_elements + C-12, C-37, AZ-01, AZ-02.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — predecessors and limits | 2.1.1 (access matrix, AAA/RADIUS-era accounting vs accountability), 2.7.1 Table 2.4 |
| Rule 1 — where to use / not use | 2.7.2 Table 2.5; 2.7.3 |
| Rule 2 — Where this sits | 2.2.1, Figure 2.0 (CD-2) |
| Rule 2 — E1 flow; what crosses | 2.5.3 (token claims, decision request fields, audit record fields per step) |
| Rule 3 | Figure 2.0; other figures are sequences, steppers and tables |
| Rule 4 — walkthrough + failure branch | 2.5.3 steps 1–7 + confused-deputy branch |
| Rule 4 — flagship | None owned; delegation flagship FS-10 is Ch 28 (Figure 2.5 previews it) |
| Rule 5 — When not to use it | 2.7.3, five situations |
| Rule 5 — belief corrections | None owned; agent-as-service-account correction (Ch 52) consistent with 2.5.2 |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Customer AAL for passkey sign-in stated as Enterprise One's assessment (AF-04 allows AAL1/AAL2; ENTERPRISE_ONE §5 requires AAL2 for payments and profile changes) — consistent.
- Sender-constrained mobile tokens match AF-04 (DPoP) and AP-05; gateway checks match AZ-01; ownership decision matches AZ-02. 'access denied' as the only client-visible reason matches Listing 2.1 (DENIED constant).
- The policy version '2026.11.3' and identifiers c-40211, ac-7731, ac-9902 are illustrative and labelled as an example.
- IDOR already defined in ACRONYMS.md (D2-04). No new external facts.

**Status: COMPLETE (v0.4.0)**
