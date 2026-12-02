# Chapter 18 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused, shorter) | All 13 TOC topics incl. FAST and PKINIT. AD design → Ch 44; 802.1X → Ch 31A. |
| 2 Technical accuracy | Pass (self), ◐ | NTLM phases ✔ (C18-01); RC4 change ✔ (C18-02, with Microsoft's own date inconsistency noted); RFC 9887 ✔ (C18-03); BlastRADIUS existence and RadSec draft ✔ (C18-04). Protocol details, NTLMv1 changes, LDAP signing guidance and proxy KCD ◐ (C18-05). |
| 3 Security | Pass (self) | Threat-model table; attack points in 18.4.1 and Figures 18.1–18.2. |
| 4 Diagrams | Pass | Mermaid 18.1 (NTLM relay) parses; interactive 18.2 (Kerberos and attacks) runs without script errors, static table provided. Numbers swapped to reading order during self-review. |
| 5 Implementation | Pass | Lab 49: 12 tests (teaching model, clearly labelled not Kerberos); Listing 18.1 verbatim. Deviation: Samba AD lab deferred. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: RFC 4120 §1.5 / Windows default skew; KB5073381 current enforcement dates; whether RFC 9887 is Standards Track; Message-Authenticator requirements in the BlastRADIUS update drafts.

## Independent review — disposition (v0.1.1, 2026-11-21)

Independent review: `ch18-independent-review.md` (APPROVE WITH MINOR REVISIONS; 2 Minor, 2 Nit). v0.1.0 archived in `archive/ch18-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R18-01, R18-02 | Fixed. |
| R18-03 | Fixed; register C18-04 ✔, C18-05 ✔ (RFC facts). |
| R18-04 | Kept ◐ (peripheral); Phase 6. |

Lab 49: 12 tests; Listing 18.1 verbatim; Mermaid 1/1. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch18-v0.1.1-rules/`.

**Added or changed**

- Section 18.2.1 Where this sits: Figure 18.0, CD-1 highlight (`ch18-where`; P-EMP, P-DEV, C-01, C-02, LEG, C-19, C-13) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 18.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 18.5.3 (new): six numbered steps of a legacy reporting application behind C-19: request, OIDC sign-in at C-01, protocol transition (S4U2self), constrained delegation (S4U2proxy) to one SPN, AP-REQ via Negotiate to the gMSA-keyed service with group-based authorization, records including event 4769; failure branch: Kerberoasting defeated by gMSA and AES-only, with detection. N.5 prose 152 → 637 words.
- Section 18.7.3 When not to use it: new web applications; NTLM; LDAP bind as web sign-in; LDAP for SaaS provisioning; unconstrained delegation; RADIUS over UDP with passwords or without Message-Authenticator; password service accounts.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-08, C-13, C-38, C-29).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 18.1.1–18.1.2 |
| Rule 1 — where to use / not use | 18.7.1; 18.7.3 |
| Rule 2 — N.2.1 Where this sits | 18.2.1, Figure 18.0 (CD-1) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 18.5.3 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 18.0 only; Figures 18.1–18.2 are a sequence and an attack stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 18.5.3 (new) |
| Rule 4 — flagship scenario | Applies FS-02 (Ch 8) in step 2 |
| Rule 5 — When not to use it (≥3, with alternatives) | 18.7.3 |
| Rule 5 — conditions and costs; belief corrections | None owned |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- S4U2self/S4U2proxy semantics verified against Microsoft's MS-SFU specification (RESEARCH_REGISTER RR-02); which proxy products implement KCD remains ◐ and the walkthrough says so.
- gMSA, AES-only and RC4 disabled restate Sections 18.5.2 and 18.8.1; event 4769 is the standard Windows service-ticket audit event.
- Identifiers: C-01, C-02, C-13, C-19, C-29, C-32, C-38, AF-03, AF-08, TB-6, TB-8.

**Status: COMPLETE (v0.2.0)**
