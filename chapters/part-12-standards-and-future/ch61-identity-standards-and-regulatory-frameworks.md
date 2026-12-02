---
chapter: "61"
title: "Identity Standards and Regulatory Frameworks"
part: "XII"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "Hands-on laboratory: exercises (standards tracking and control mapping are desk work; evidence queries are Lab 44's)"
  - "Protocol operation, message formats, cryptographic foundations of each standard: owning chapters (cross-referenced per row of Figure 61.1 and Table 61.4)"
  - "Control-level evidence detail: Chapter 55, Table 55.3 (cross-referenced, not repeated)"
enterprise_one_elements: [C-01, C-03, C-05, C-06, C-07, C-08, C-11, C-13, C-14, C-15, C-18, C-22, C-26, C-29, C-30, C-34, C-36, C-37, C-38, TB-2W, TB-2C, TB-7, TB-8, TB-9, AF-01, AF-04, AF-05, AF-07, AF-13, AF-18, AZ-04, AZ-08, AZ-11, AZ-12, LF-01, LF-02, LF-03, AP-03, AP-08, AP-09, AP-10]
labs: []
code: []
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 61 — Identity Standards and Regulatory Frameworks

## Chapter overview

Every chapter of this book has cited standards: an RFC for a token, an OpenID specification for a profile, a NIST publication for an assurance level, a regulation for an obligation. Seen one at a time they are footnotes. Seen together they are a system with its own structure: a handful of bodies that write identity standards by different processes and with different meanings of "final"; a set of assurance and control frameworks that turn standards into requirements; and a set of laws that make some of those requirements mandatory for a regulated payments and lending firm such as Enterprise One.

This chapter maps that system as of 24 November 2026. It explains who writes what and how to read a status, lists the status of the specifications the book depends on, summarises the regulation that binds Enterprise One's identity architecture, shows how Enterprise One tracks change, and maps regulatory requirements onto Enterprise One's controls so that one control answers many citations. It does not repeat the control-level evidence detail of Chapter 55 (Table 55.3); it points to it.

## Learning objectives

After studying this chapter you will be able to:

1. Name the bodies that produce identity standards and explain what each one's status labels mean.
2. State the status, as of November 2026, of the identity specifications an enterprise depends on, and say how you verified it.
3. Distinguish standards, profiles, assurance frameworks, control frameworks, certifications and regulation, and explain how each binds an architecture.
4. Summarise the identity obligations of PCI DSS v4.0.1, Digital Operational Resilience Act (DORA), Network and Information Security Directive 2 (NIS2), second Payment Services Directive (PSD2) and its successor, eIDAS 2.0, General Data Protection Regulation (GDPR), SOC 2, Sarbanes–Oxley and, for Enterprise One's other markets, the RBI's directions and India's Digital Personal Data Protection (DPDP) Act.
5. Run a standards and regulatory watch that turns status changes into architecture decisions.
6. Map requirements onto controls rather than controls onto requirements, and explain why.

## 61.1 Why

### 61.1.1 The problem: many documents, one architecture

Enterprise One's identity architecture is shaped by more than a hundred documents. Its customer sign-in follows OpenID Connect and OAuth security practice (Chapters 13–16); its partner APIs follow the FAPI 2.0 Security Profile (Chapter 20); its passkeys follow WebAuthn (Chapter 8); its assurance targets come from NIST SP 800-63-4 (Chapter 5); its card environment is assessed against PCI DSS; its operational resilience is supervised under DORA; its customers' payments must meet strong customer authentication rules; and from December 2027 it must accept European Digital Identity Wallets on request (Chapter 11). These documents change on different schedules, use different vocabularies and carry different consequences when ignored: a superseded Internet-Draft breaks interoperability, a missed regulatory obligation breaks a licence.

Two failures recur. The first is **stale status**: a team implements a draft revision that later changes, or cites a specification as "the latest" without a date, or believes a vendor's statement that a product "supports the standard" without saying which version. The second is **compliance by regulation**: each regulation gets its own project, its own spreadsheet and its own evidence, so one access review is performed four times in four formats while nobody can say which architecture control satisfies which obligation.

### 61.1.2 What came before, and its limits

Before open identity standards, integration was proprietary: each web single sign-on product had its own agent and cookie format, and each directory its own schema. SAML 2.0 (2005), OAuth 2.0 (2012) and OpenID Connect (2014) replaced much of that with documents anyone could implement; the cost was a new skill — reading specifications and their status correctly.

Compliance followed a similar path. Early programmes treated each regulation as a checklist owned by an audit function; architecture was consulted late, if at all. Control frameworks (ISO/IEC 27001/27002, NIST SP 800-53, the American Institute of Certified Public Accountants (AICPA) Trust Services Criteria behind SOC 2) introduced the idea of a managed set of controls, but organisations often mapped *their controls to each framework* separately, producing parallel mappings that drifted apart. Certifications added a third layer: a certificate shows that an assessor tested something on a date, which is evidence, but not the same thing as being secure.

The approach of this chapter — track status as a dated fact, map every obligation to one set of architecture controls, and keep the evidence in the telemetry pipeline (Chapter 55) — answers both limits. It is not new; it is what mature regulated firms converge on. What is new in 2026 is the volume: agent, wallet, workload and post-quantum specifications are moving at once.

### 61.1.3 Problems being solved

- Knowing, for every specification the architecture depends on, its exact status and the date it was checked.
- Knowing which body's "final" is final in which sense (an RFC is immutable; an OpenID Final can be revised by a new version; a regulation applies on a date set in its text).
- Turning a regulatory change into an architecture decision with an owner and a record (Chapter 62).
- Answering an auditor or supervisor once per control, not once per framework.

## 61.2 Foundations

### 61.2.1 Where this sits

<!-- html-figure: ch61-where -->
<!-- static-only -->
![Figure 61.0 — Where standards and regulation bind the enterprise identity ecosystem (CD-1)](../../diagrams/canonical/CD-1.svg)

Highlighted in the interactive edition: Employees; Customers; Partners; Workforce IdP (C-01); IGA / CIEM (C-11); MFA and passkeys (C-08); SCIM services (C-37); Customer IdP / AS (C-03); Federation broker (C-06); M2M auth server (C-07); API gateway (C-18); Policy decision (C-15); SPIRE (C-22); MCP gateway (C-34); PAM (C-13); HSM / KMS (C-26); Logging pipeline (C-38); SIEM / ITDR (C-29); Shared Signals (C-30).
<!-- /static-only -->

*Figure 61.0 — Where standards and regulation bind the enterprise identity ecosystem (CD-1).*

Standards bind Enterprise One at its interfaces; regulation binds it at its outcomes. On canonical diagram CD-1, the **interfaces** are the artefacts that cross components: OIDC and SAML assertions from the workforce IdP C-01 (AF-01; Chapters 12, 16) and the federation broker C-06 (AF-06, TB-7; Chapter 17); OAuth tokens from the customer AS C-03 (AF-04; Chapters 13–15) and the M2M authorization server C-07 (AF-13; Chapter 34); WebAuthn ceremonies at C-08 (Chapter 8); SCIM messages from C-37 (LF-01…LF-03; Chapter 19); AuthZEN decision requests to C-15 (Chapter 27); SPIFFE SVIDs from C-22 (Chapter 32); Model Context Protocol (MCP) requests at C-34 (Chapter 52A); Security Event Tokens through C-30 (Chapter 40A). The **outcomes** that regulation tests are elsewhere: strong customer authentication at C-03 (AF-05, AZ-11; Chapters 7 and 20), access reviews and leaver revocation at C-11 (Chapters 41–42), privileged access at C-13 (AF-07, AZ-08, TB-8; Chapter 43), key custody at C-26 (TB-9; Chapters 35 and 60A), and the evidence of all of them in C-38 and C-29 (Chapter 55). The populations — employees, customers and partners — are where regulation begins: each has a different regulator interest.

### 61.2.2 Before you read

This chapter assumes Chapter 4 (Enterprise One), Chapter 5 (assurance levels), Chapter 55 (evidence and Table 55.3) and the status vocabulary of the book's editorial guidelines. Chapter 62 continues with how standards and regulation are governed inside the organisation.

### 61.2.3 Key terms

| Term | Meaning in this chapter |
|---|---|
| Standard | A specification published by a standards body through a defined process (an RFC, an OpenID Final, a W3C Recommendation, an ISO/IEC standard, a FIDO Proposed Standard). |
| Profile | A standard that constrains other standards for a use case (FAPI 2.0 profiles OAuth; HAIP profiles OpenID4VC; Interoperability Profiling for Secure Identity in the Enterprise (IPSIE) is drafting enterprise profiles). |
| Assurance framework | Levels and criteria for confidence in proofing, authentication or federation (NIST SP 800-63-4, ISO/IEC 29115, eIDAS levels). |
| Control framework | A catalogue of security controls an organisation implements and is assessed against (ISO/IEC 27001 Annex A with 27002, NIST SP 800-53, AICPA Trust Services Criteria). |
| Regulation | Law with a scope, an accountable party and enforcement (PCI DSS is a contractual industry standard, not law, but behaves like regulation for card businesses). |
| Certification | An assessor's or test suite's statement that something conformed to criteria on a date (ISO/IEC 27001 certificate, SOC 2 report, OpenID certification, FIDO certification, Kantara approval). |
| Status | A dated label from the issuing body's own vocabulary. |
| Control | An Enterprise One mechanism with an owner, identified by its architecture identifiers (`AP-`, `AF-`, `AZ-`, `LF-`, `C-`). |

*Table 61.1 — Standards and regulation terms.*

## 61.3 Mental models

### 61.3.1 Standards say how; regulation says what, and who answers for it

A standard tells an implementer how to build an interoperable mechanism; it rarely says whether you must. Regulation tells an accountable party what outcome it must achieve, sometimes naming a standard as one way to achieve it, and attaches consequences. Architecture sits between them: it chooses standards that achieve regulated outcomes and records why.

**Rule:** cite a standard for the mechanism and a regulation for the obligation; never use one in place of the other.
### 61.3.2 Status is a dated fact, not a property

"OAuth 2.1 is a draft" was true in 2020 and is still true on 24 November 2026 (revision -17); "SD-JWT is a draft" was true until November 2025 and is now false (RFC 9901). A status without a date is a guess. Each status in this chapter carries the date it was checked; re-check before relying on it.

**Rule:** every status statement carries its check date and source; re-check before you rely on it.
### 61.3.3 Interoperability happens in profiles

Base specifications leave options open; profiles close them. OAuth 2.0 alone lets two compliant implementations fail to interoperate securely; FAPI 2.0 fixes PAR, sender-constrained tokens and client authentication methods (Chapter 20). The same pattern recurs in OpenID4VC with HAIP (Chapter 50) and, in drafting, in IPSIE for enterprise SaaS.

**Rule:** require a profile, not a base specification, when you need two parties to interoperate securely.
### 61.3.4 Map obligations to controls, not controls to obligations

If each regulation is mapped separately, the access review becomes four projects. If each obligation is mapped to one control with one owner and one evidence query, the access review is one control cited four times.

**Rule:** keep one set of controls; let each framework point at it.
### 61.3.5 A certificate is evidence of a test, not of security

An ISO/IEC 27001 certificate, a SOC 2 report or an OpenID conformance certification says that criteria were met when tested. It is valuable evidence and says nothing about controls outside the tested scope or after the test date.

**Rule:** read the scope and the date before you read the conclusion.
## 61.4 Mechanics

### 61.4.1 The standards bodies and what their labels mean

| Body | Produces | Process and status labels | Identity work the book depends on |
|---|---|---|---|
| **IETF** | RFCs | Working-group Internet-Drafts → Internet Engineering Steering Group (IESG) approval → RFC Editor queue → RFC (Proposed Standard, Internet Standard, BCP, Informational, Experimental). An RFC never changes; it is updated or obsoleted by a later RFC. | OAuth WG (OAuth 2.0 family, SD-JWT, Token Status List, Transaction Tokens, Identity Assertion JWT Authorization Grant (ID-JAG)); SCIM WG; Secure Patterns for Internet CrEdentials (SPICE) WG; Workload Identity in Multi System Environments (WIMSE) WG; SecEvent RFCs; TLS and Limited Additional Mechanisms for PKIX and SMIME (LAMPS) (PKI, post-quantum) |
| **OpenID Foundation** | OpenID specifications | WG Draft → Implementer's Draft (IPR-protected snapshot) → Final, by member vote; a Final can be succeeded by a new version | OpenID Connect; FAPI 2.0; CIBA; OpenID Federation; OpenID4VCI, OpenID4VP, HAIP; Shared Signals (Shared Signals Framework (SSF), Continuous Access Evaluation Profile (CAEP), Risk Incident Sharing and Coordination (RISC)); AuthZEN; IPSIE |
| **W3C** | Recommendations | Working Draft → Candidate Recommendation (Snapshot or Draft) → Recommendation; Group Notes for non-normative work. The W3C Process of 18 August 2025 has no separate Proposed Recommendation stage | WebAuthn; Verifiable Credentials; DIDs; Digital Credentials API; XML Signature and Encryption |
| **FIDO Alliance** | FIDO specifications | Document labels on the download pages include Working Draft, Review Draft, Implementation Draft and Proposed Standard; certification programmes | CTAP; Metadata Service; Credential Exchange (CXF, CXP); biometric and authenticator certification |
| **Organization for the Advancement of Structured Information Standards (OASIS)** | OASIS Standards | Committee Specification → OASIS Standard | SAML 2.0; XACML 3.0; WS-Federation; KMIP |
| **ISO/IEC Joint Technical Committee (JTC) 1/SC 27** | International Standards | Working Draft (WD) → Committee Draft (CD) → Draft International Standard (DIS) → Final Draft International Standard (FDIS) → published (stage codes) | ISO/IEC 27001/27002; 29115; 24760; 29146; 29100 |
| **NIST** | FIPS, SPs, IRs, CSWPs | Initial/second public draft → final; FIPS approved by the Secretary of Commerce | SP 800-63-4; SP 800-207; Cybersecurity Framework (CSF) 2.0; SP 800-53; FIPS 203–205; IR 8547 |
| **Kantara Initiative** | Recommendations; assurance programme | Approves assessors and services against criteria derived from NIST SP 800-63 | Identity Assurance Framework criteria; UMA 2.0 |
| **CNCF** | Project specifications | Sandbox → Incubating → Graduated (project maturity, not a standards process) | SPIFFE/SPIRE; OPA; OpenFGA; Cedar |
| **OWASP** | Verification standards and awareness lists | Project releases | ASVS 5.0.0; API Security Top 10; Non-Human Identities Top 10 |

*Table 61.2 — Standards bodies, their processes and the identity work this book depends on.*

Two consequences follow. First, the same word means different things: an OpenID "Final" and an IETF "Proposed Standard" are both stable enough to build on, but a FIDO "Proposed Standard" is the FIDO Alliance's own final label, and a CNCF "Graduated" project is mature software, not a standard. Second, the processes differ in speed and in who can participate, which is why some identity work starts in one body and moves to another (SD-JWT credentials appear in both the IETF OAuth WG and OpenID's HAIP).

### 61.4.2 The standards map, November 2026

Figure 61.1 is the book's status map of the specifications it depends on. Filter by body; every entry gives the status label of the issuing body and its date. Each status was checked against the issuing body's own pages between 12 and 24 November 2026; the Standards index in the back matter lists every standard the book cites.

<!-- html-figure: ch61-standards -->
<!-- static-only -->
*Figure 61.1 — The identity standards map, status as of 24 November 2026. Interactive in the HTML edition (filter by body).*

| Body | Specification | Status (date) | Chapter |
|---|---|---|---|
| IETF OAuth | OAuth 2.0 (RFC 6749); Security BCP (RFC 9700, BCP 240) | Proposed Standard (2012); BCP (Jan 2025) | 13, 14 |
| IETF OAuth | OAuth 2.0 for Browser-Based Applications (RFC 10017) | BCP 212 (Aug 2026) | 46 |
| IETF OAuth | RFC 10070, JWT client authentication updates | Proposed Standard (Nov 2026) | 14, 34 |
| IETF OAuth | OAuth 2.1 (draft-ietf-oauth-v2-1) | Internet-Draft (WG), -17 (31 Oct 2026) | 13 |
| IETF OAuth | SD-JWT (RFC 9901) | Proposed Standard (Nov 2025) | 50 |
| IETF OAuth | SD-JWT VC (draft-ietf-oauth-sd-jwt-vc) | Internet-Draft (WG), -27 (16 Nov 2026), IESG evaluation | 50 |
| IETF OAuth | Token Status List; Identity Chaining | In RFC Editor queue (no RFC number) | 15, 50 |
| IETF OAuth | Transaction Tokens | Internet-Draft (WG), -11 (Jul 2026) | 30 |
| IETF OAuth | ID-JAG | Internet-Draft (WG), -06 (31 Oct 2026) | 52A |
| IETF SCIM | SCIM 2.0 (RFC 7643, 7644); cursor pagination (RFC 9865); device schema (RFC 9944); SCIM events (RFC 9967) | Proposed Standards (2015; Oct 2025; May 2026; May 2026) | 19 |
| IETF SPICE | SD-CWT; OIDC claims in CWT; GLobal Unique Enterprise (GLUE) identifiers; verifiable digital credential (VDC) architecture | Internet-Drafts (WG): sd-cwt -09 (AD evaluation), oidc-cwt -07 (last call requested), glue-id -10, vdcarch -02; no RFC | 50, 63 |
| IETF WIMSE | WIMSE architecture and workload credential drafts | Internet-Drafts (WG); architecture -09 (16 Nov 2026) | 29, 32 |
| IETF SecEvent | SET (RFC 8417), push (8935), poll (8936), subject identifiers (9493) | Proposed Standards (2018–2023) | 40A |
| IETF TLS / LAMPS | Hybrid ML-KEM key agreement (RFC 10024); ML-DSA in JOSE/COSE (RFC 9964); composite ML-DSA (RFC 10073) | Proposed Standard (Aug 2026; May 2026; Nov 2026) | 60A |
| OpenID | OpenID Connect Core 1.0 (errata set 2) | OpenID Final | 16 |
| OpenID | FAPI 2.0 Security Profile and Attacker Model; Message Signing | OpenID Final (Feb 2025; Sep 2025) | 20 |
| OpenID | OpenID Federation 1.1 | OpenID Final (2026) | 20 |
| OpenID | OpenID4VCI 1.0; OpenID4VP 1.0; HAIP 1.0 | OpenID Final (Sep 2025; Jul 2025; Dec 2025) | 50 |
| OpenID | Shared Signals Framework 1.0; CAEP 1.0; RISC 1.0 | OpenID Final (Aug 2025) | 40A |
| OpenID | AuthZEN Authorization API 1.0 | OpenID Final (Jan 2026) | 26, 27 |
| OpenID | IPSIE | WG draft only; no Implementer's Draft (specifications page dated 1 July 2026) | 4, 57 |
| W3C | WebAuthn Level 3 | W3C Recommendation (25 Aug 2026); Level 4 chartered, no First Public Working Draft | 8 |
| W3C | Verifiable Credentials Data Model 2.0; Bitstring Status List | W3C Recommendation (15 May 2025) | 50 |
| W3C | DID 1.1; DID Resolution | Candidate Recommendation Snapshot (Mar 2026); Candidate Recommendation Draft (20 Nov 2026) | 49 |
| W3C | Digital Credentials API | Working Draft | 50 |
| FIDO | CTAP 2.2; CTAP 2.3 | Proposed Standard (Jul 2025); Proposed Standard (Feb 2026); 2.3.1 Working Draft | 8 |
| FIDO | Credential Exchange Format 1.0; Credential Exchange Protocol | Proposed Standard (document dated 9 Mar 2026); Working Draft | 8, 63 |
| OASIS | SAML 2.0; XACML 3.0 | OASIS Standard (2005; 2013) | 12, 26 |
| NIST | SP 800-63-4 (base, A, B, C) | NIST Final (31 Jul 2025) | 5, 11, 17 |
| NIST | SP 800-207; SP 800-207A | NIST Final (Aug 2020; Sep 2023) | 38 |
| NIST | Cybersecurity Framework 2.0 | NIST Final (26 Feb 2024) | 61, 62 |
| NIST | SP 800-53 Rev. 5 | Release 5.2.0 (27 Aug 2025) | 61 |
| NIST | FIPS 203, 204, 205; IR 8547 | NIST Final (13 Aug 2024; IR 8547 27 Oct 2026); FIPS 206 no initial public draft found | 60A |
| ISO/IEC | 27001:2022; 27002:2022 | ISO/IEC published (2022) | 61 |
| ISO/IEC | 29115 (entity authentication assurance) | 2013 edition published; revision registered as DIS (stage 40.00, 5 Nov 2026) | 5, 61 |
| ISO/IEC | 24760-1 (identity management framework) | ISO/IEC published, edition 3 (Sep 2025) | 2 |
| Kantara | Service Assessment Criteria for SP 800-63-4 | Published for 63A-4 (Mar 2026), 63B-4 and base (Jul 2026); 63C-4 in development | 61 |
| CNCF | SPIFFE/SPIRE; OPA; OpenFGA; Cedar | Graduated; Graduated; Incubating; Sandbox | 32, 26, 24 |
| OWASP | ASVS 5.0.0; API Security Top 10 2023; NHI Top 10 2025 | Project releases (May 2025; 2023; 2025) | all, 45, 29 |
<!-- /static-only -->

Three observations matter for architecture. **The core is stable**: OAuth 2.0 with its security BCP, OpenID Connect, SAML, WebAuthn Level 3, SCIM, FAPI 2.0, SSF/CAEP/RISC and AuthZEN are all at their bodies' final labels; Enterprise One can build on them without expecting incompatible change. **The edges are moving**: workload identity (WIMSE), credential formats for constrained devices (SPICE), agent authorization (ID-JAG and the MCP authorization extensions, Chapter 52A), transaction tokens and enterprise interoperability profiles (IPSIE) are drafts; Chapter 63 discusses what to do with them. **Some long-awaited documents are still drafts**: OAuth 2.1 consolidates practice that is already final elsewhere (RFC 9700, RFC 10017), so its draft status costs little.

Two status details were corrected or clarified during this chapter's research. FIDO's credential-exchange download page describes both credential-exchange documents as early review drafts while listing the Format 1.0 document as a Proposed Standard; the book follows the document label and Chapter 8 already states it this way. The ISO/IEC 29115 revision has reached the Draft International Standard stage according to the Serbian national standards body's mirror of the ISO project record; ISO's own page could not be fetched, so the stage is recorded with that source.

### 61.4.3 Assurance frameworks

Assurance frameworks say how confident a relying party can be in an identity claim. **NIST SP 800-63-4** (final, 31 July 2025) is the reference Enterprise One uses: identity assurance levels (IAL) for proofing (63A-4, Chapter 11), authentication assurance levels (AAL) for authenticators (63B-4, Chapters 5–8) and federation assurance levels (FAL) for assertions (63C-4, Chapter 17), with a risk-management process in the base volume. Its rules recur throughout the book: syncable authenticators are not permitted at AAL3 (Chapter 8), and verifiers at AAL2 must offer a phishing-resistant option.

**ISO/IEC 29115:2013** defines four levels of entity authentication assurance; its revision reached the DIS stage in November 2026, so a successor edition may appear within the life of this book. **ISO/IEC 24760-1** (edition 3, September 2025) supplies the identity-management vocabulary the book's terminology follows (Chapter 2). **eIDAS** defines its own levels of assurance for notified electronic identification schemes; the European Digital Identity (EUDI) Wallet regime of eIDAS 2.0 builds on them (Chapter 50).

The **Kantara Initiative** connects NIST's guidelines to certification: it publishes Service Assessment Criteria derived from SP 800-63 and approves assessors and services. In 2026 it published criteria for SP 800-63A-4 (March) and for SP 800-63B-4 and the base volume (July), with SP 800-63C-4 criteria in development; existing Revision 3 approvals remain valid, and holders may move to Revision 4 at their next triennial assessment or earlier. For Enterprise One this matters when it buys proofing or authentication services: a Kantara approval at a stated level and revision is better evidence than a vendor's own "NIST-compliant" claim.

### 61.4.4 Security management and control frameworks

| Framework | Status (Nov 2026) | What it gives an identity architect | Enterprise One's use |
|---|---|---|---|
| ISO/IEC 27001:2022 with 27002:2022 | ISO/IEC published | A management system (scope, risk assessment, Statement of Applicability) and an Annex A control set; identity controls include 5.15–5.18 (access control, identity management, authentication information, access rights), 8.2 (privileged access rights) and 8.5 (secure authentication) | Annex A controls mapped once to the control set of Table 61.5 |
| NIST Cybersecurity Framework 2.0 | NIST Final, 26 Feb 2024 | Six functions (Govern — new in 2.0 — Identify, Protect, Detect, Respond, Recover); category PR.AA, *Identity Management, Authentication, and Access Control*; four Tiers (Partial, Risk Informed, Repeatable, Adaptive) | Board-level reporting language; Tiers used as context, not as a maturity score (Chapter 62) |
| NIST SP 800-53 Rev. 5 | Release 5.2.0, 27 Aug 2025 | Control catalogue with AC (access control) and IA (identification and authentication) families | Reference for control wording when a regulation is vague |
| AICPA Trust Services Criteria (SOC 2) | 2017 criteria, points of focus revised 2022 | CC6 logical access and CC7 system operations criteria, tested in SOC 2 Type II reports | Enterprise One's audit team maps SOC 2 evidence to the same controls (Chapter 42) and reads its suppliers' reports |
| OWASP ASVS 5.0.0 | May 2025 | Testable application requirements, including chapters for self-contained tokens and OAuth/OIDC | Security requirements for every application on the paved road (Chapter 57) |
| OWASP API Security Top 10 (2023); non-human identity (NHI) Top 10 (2025) | Project releases | Risk lists for APIs and non-human identities | Threat modelling prompts (Chapters 29, 45) |
| NIST SP 800-207; CISA Zero Trust Maturity Model v2.0 | NIST Final (2020); CISA guidance (Apr 2023) | Zero Trust architecture and a maturity model across five pillars | Architecture reference (Part VI); maturity discussion in Chapter 62 |

*Table 61.3 — Control and management frameworks relevant to identity.*

The ISO/IEC 27002:2022 clause numbers and titles were checked against the standard's published table of contents (third edition, 2022-02); the control text itself is behind ISO's paywall.

### 61.4.5 Regulation for a payments and lending firm

Enterprise One is a regulated financial-services organisation supervised in the European Union, with card data in scope of PCI DSS (decision D2, Appendix A, §1.2) and customers onboarded in the EU, India and the United States (Chapter 11). Table 61.4 lists the instruments that bind its identity architecture, their status as of 24 November 2026, and the chapter that carries the detail. The paraphrases are short; the official texts govern.

| Instrument | Status (24 Nov 2026) | Identity obligations in summary | Detail |
|---|---|---|---|
| **PCI DSS v4.0.1** (PCI SSC) | Current version (11 Jun 2024); future-dated requirements effective since 31 Mar 2025. PCI SSC ran a request for comments on the next iteration from 3 Jun to 20 Jul 2026; no publication date for a successor has been announced | Requirement 7 (least privilege, six-monthly account reviews — 7.2.4), Requirement 8 (unique IDs, timely revocation — 8.2.5, inactivity — 8.2.6, MFA into the cardholder data environment — 8.4.1, 8.4.2, system and application accounts — 8.6), Requirement 10 (logging) | Chapters 6, 7, 41–43; Ch 55 Table 55.3 |
| **DORA**, Regulation (EU) 2022/2554, with regulatory technical standards (RTS) (EU) 2024/1774 and (EU) 2025/301 | Applies from 17 Jan 2025 | Access-control and strong-authentication policies (Art 9(4)(c), (d)); anomaly detection (Art 10(1)); incident reporting (Art 19, time limits in RTS 2025/301); identity management and access control in RTS 2024/1774 Arts 20–21 (least privilege, privileged and emergency access, withdrawal without undue delay, reviews at least yearly and six-monthly for critical functions) | Chapters 55, 56, 60 |
| **NIS2**, Directive (EU) 2022/2555 | Transposition deadline 17 Oct 2024; national measures apply from 18 Oct 2024. Under NIS2 Article 4, sector-specific Union acts take precedence where equivalent; for financial entities DORA is such an act | Art 21(2)(i) human-resources security, access control and asset management; Art 21(2)(j) multi-factor or continuous authentication; Art 23(4) early warning 24 h, notification 72 h, final report one month | Chapter 55 |
| **PSD2 strong customer authentication**, Commission Delegated Regulation (EU) 2018/389 | In force | Two independent elements from knowledge, possession and inherence; dynamic linking of the authentication to amount and payee for remote payments; exemptions | Chapters 7, 15, 20 |
| **third Payment Services Directive (PSD3) and the Payment Services Regulation (PSR)** | Provisional political agreement (Nov 2025); agreed texts published by the Council on 23 Apr 2026; Council first-reading position adopted 29 Oct 2026 (Council voting result 15154/26 for the PSR). Parliament's approval at second reading and Official Journal publication outstanding (none found at 24 Nov 2026). Most requirements expected to apply 21 months after entry into force | The PSR keeps two-element SCA and, per legal commentary on the agreed text, allows two inherence elements where their independence is preserved; the European Banking Authority (EBA) is to issue SCA guidelines within 18 months of entry into force | This chapter, Section 61.5.1 |
| **eIDAS 2.0**, Regulation (EU) 2024/1183 | In force since 20 May 2024 | Member States provide EU Digital Identity Wallets by the end of 2026; private relying parties required to use strong user authentication, including banks, must accept wallets on the user's request by December 2027 | Chapters 11, 50 |
| **GDPR**, Regulation (EU) 2016/679 | Applies since 2018 | Data minimisation (Art 5(1)(c)) for identity attributes and logs; biometric data for unique identification is special-category data (Art 9(1)) | Chapters 51, 55 |
| **SOC 2** (AICPA) | Attestation framework | CC6.1–CC6.3 logical access, registration and least privilege; CC7.2–CC7.3 monitoring and incident evaluation (criterion text paraphrased from secondary renderings) | Chapters 42, 55 |
| **Sarbanes–Oxley Act (SOX), Section 404** | US law | Management's assessment of internal control over financial reporting with auditor attestation; access controls over financial applications are tested as IT general controls | Chapter 42 |
| **Anti-Money Laundering Regulation (AMLR)**, Regulation (EU) 2024/1624 | Applies from 10 Jul 2027; the Anti-Money Laundering Authority's (AMLA's) customer-due-diligence RTS submitted to the Commission, not yet adopted | Electronic identification at assurance level substantial or high is valid identity verification (Art 22(6)(b)); remote-onboarding rules for proofing | Chapter 11 |
| **India: RBI Authentication Mechanisms for Digital Payment Transactions Directions, 2025** | Issued 25 Sep 2025; compliance from 1 Apr 2026 | Two factors for digital payments; for payments other than card-present, at least one factor dynamic (unique proof of possession); risk-based checks | Chapters 7, 11 |
| **India: RBI know your customer (KYC) Directions, 2025; DPDP Act, 2023 with DPDP Rules, 2025** | KYC Directions issued 28 Nov 2025, one set per class of regulated entity, since updated (for example 18 Sep 2026); DPDP Rules notified Nov 2025 (Gazette date 13 Nov 2025 per legal commentary), substantive obligations 18 months later (13 May 2027) | Video-based customer identification (V-CIP) rules for proofing; notice, consent, data-fiduciary duties and data-principal rights for identity data | Chapter 11 |
| **US: Customer Identification Program**, 31 Code of Federal Regulations (CFR) 1020.220 | In force | Identifying information and documentary or non-documentary verification before account opening | Chapter 11 |
| **US federal policy** (EO 14412 and OMB M-26-15; OMB M-22-09) | In force for federal agencies | Post-quantum key establishment by 31 Dec 2030 and signatures by 31 Dec 2031 for high-value and high-impact federal systems; federal Zero Trust strategy. Not binding on Enterprise One; they shape suppliers' roadmaps | Chapters 37, 60A |

*Table 61.4 — Regulation binding Enterprise One's identity architecture, status as of 24 November 2026.*

Enterprise One also onboards customers in India and the United States (Chapter 11, Section 11.8.2), so the Indian and US instruments that touch identity are listed; their proofing detail stays in Chapter 11. In the mapping of Section 61.4.7, the RBI's authentication directions fall under the customer-authentication theme (AF-05) and the DPDP Act under personal data in identity systems. Jurisdictions outside the footprint are out of scope, and the method of Section 61.4.6 applies unchanged to any new one.

### 61.4.6 Tracking standards and regulation

Enterprise One runs a **standards and regulatory watch** owned by the identity architecture function (Chapter 62 assigns the roles). It has four parts.

1. **An inventory of dependencies.** Every specification and regulation the architecture relies on has a row with: identifier, status label, check date, source, the components and flows that depend on it (`C-`, `AF-`, `AZ-`), the owning chapter of this book or the internal design, and a "next event" (for example "RFC number assignment", "Official Journal publication", "EBA guidelines").
2. **Primary sources and cadence.** Status is read from the issuing body: the IETF Datatracker (document and IESG state, revision), openid.net specification pages and vote announcements, the W3C technical reports index, the FIDO specifications download pages, NIST CSRC, ISO project records, EUR-Lex and the Official Journal, the PCI SSC document library and blog, and supervisors' publications. Volatile rows (drafts, pending regulation) are checked monthly and before any design decision that depends on them; stable rows quarterly.
3. **Triggers.** A status change opens a review when it crosses a threshold that matters to the architecture: a draft adopted by a working group, a document entering the RFC Editor queue, an OpenID Implementer's Draft or Final vote, a W3C Candidate Recommendation, a regulation's publication in the Official Journal (which fixes application dates), and a supervisor's guideline.
4. **Decisions with records.** A triggered review ends in a decision — adopt, pilot, watch or reject — recorded as an ADR when it changes the architecture (Chapter 62), with the status and date that justified it.

The watch is deliberately boring. Its value is that nobody in Enterprise One builds against "the latest draft", and that the date on which a regulatory obligation starts is known as soon as it can be known.

### 61.4.7 Mapping requirements to controls

Enterprise One keeps one set of identity controls, expressed in its architecture identifiers, and lets every framework point at them. Figure 61.2 shows the mapping across eight frameworks; the cell text names the clause where the framework states the requirement. "Not mapped" means that the framework does not impose that theme on Enterprise One in this mapping, not that the theme is unimportant.

<!-- html-figure: ch61-mapping -->
<!-- static-only -->
*Figure 61.2 — Requirement themes mapped onto Enterprise One controls, by framework. Interactive in the HTML edition (choose a framework).*

| Theme → Enterprise One control | PCI DSS v4.0.1 | DORA + RTS | NIS2 | PSD2 / PSR | eIDAS 2.0 | GDPR | SOC 2 | SOX 404 |
|---|---|---|---|---|---|---|---|---|
| Strong workforce and administrator authentication → AP-03, AF-01, AF-07, C-01, C-08 | 8.4.1, 8.4.2 | Art 9(4)(d); RTS Art 21 | Art 21(2)(j) | not mapped | not mapped | not mapped | CC6.1 (supporting) | not mapped |
| Customer SCA and transaction binding → AF-05, AZ-11, C-03, C-05 | not mapped | not mapped | not mapped | RTS 2018/389; PSR when it applies | not mapped | not mapped | not mapped | not mapped |
| Joiner, mover, leaver and timely revocation → LF-01…LF-03, AZ-12, C-11, C-30 | 8.2.4, 8.2.5, 8.2.6 | RTS Art 21 | Art 21(2)(i) (supporting) | not mapped | not mapped | not mapped | CC6.2 | ICFR access evidence (supporting) |
| Least privilege and access reviews → AZ-04, C-11 | 7.2.2, 7.2.4 | RTS Art 21 | Art 21(2)(i) (supporting) | not mapped | not mapped | not mapped | CC6.3 | ICFR access evidence (supporting) |
| Privileged access → AF-07, AZ-08, C-13, TB-8 | 8.4.1; 10.2.1.2 | RTS Art 21 | Art 21(2)(i) (supporting) | not mapped | not mapped | not mapped | CC6.3 (supporting) | ICFR access evidence (supporting) |
| Machine and application accounts → AP-04, C-22, C-23, C-27 | 8.6.1–8.6.3; 7.2.5.1 | RTS Art 21: no unjustified generic accounts (supporting) | Art 21(2)(i) (supporting) | not mapped | not mapped | not mapped | CC6.1 (supporting) | not mapped |
| Logging and monitoring → AP-08, C-38, C-29 | Requirement 10 | Art 10(1) | Art 21 measures (supporting) | not mapped | not mapped | Logs are personal data (supporting) | CC7.2 | Change and access records (supporting) |
| Incident reporting and recovery → C-29, Chapter 56 playbooks | 10.7.2 (supporting) | Art 19; RTS 2025/301 | Art 23(4) | not mapped | not mapped | Breach notification (supporting) | CC7.3 (supporting) | not mapped |
| Personal data in identity systems → C-04, C-36, C-38 retention | not mapped | not mapped | not mapped | not mapped | not mapped | Art 5(1)(c); Art 9(1) | not mapped | not mapped |
| Wallet-based identification → AF-18, C-36 | not mapped | not mapped | not mapped | not mapped | Wallet acceptance by Dec 2027 | Art 5(1)(c) (supporting) | not mapped | not mapped |

*Table 61.5 — Requirement themes, Enterprise One controls and framework clauses (the static form of Figure 61.2).*
<!-- /static-only -->

The mapping is short because the controls are few. Ten themes cover what eight frameworks ask of identity; each theme points at one control with one owner (Chapter 62's responsible, accountable, consulted, informed (RACI)) and at evidence produced by one query over the telemetry pipeline (Chapter 55, Table 55.3, gives the record-level evidence for the PCI DSS, SOC 2, DORA and NIS2 rows). When a framework changes, Enterprise One changes a row of the mapping and, rarely, a control; it does not start a new project.

### 61.4.8 Where the book's earlier chapters stand against this map

Every standard and regulation named in Figure 61.1 and Tables 61.3–61.4 was compared with its statement in earlier chapters. No conflict was found: Chapter 8's credential-exchange statuses, Chapter 11's eIDAS dates (end of 2026 for wallets; December 2027 for private relying parties), Chapter 20's FAPI statuses, Chapter 50's OpenID4VC statuses, Chapter 52A's agent-protocol statuses and Chapter 60A's post-quantum statuses agree with this chapter's checks. Chapter 20 refers PSD3 detail to this chapter; Section 61.4.5 supplies it. The catalogue rows that still said "confirm" — CTAP 2.2, the PSD2 successor and ISO/IEC 29115 — are updated with the statuses above.

## 61.5 End-to-end flows

### 61.5.1 A regulatory change through Enterprise One: a complete walkthrough

The Payment Services Regulation will change the rules for strong customer authentication. Its text exists, but it is not yet law. This walkthrough follows the change from the first signal to audited evidence, naming the component or function that acts at each step. Dates up to 24 November 2026 are real; later steps are Enterprise One's plan and are illustrative.

1. **Signal (standards and regulatory watch).** On 23 April 2026 the Council publishes the agreed texts of PSD3 and the PSR. The watch updates the inventory row for the PSR: status "provisional agreement; agreed text available; not in force", source and date. On 29 October 2026 the Council adopts its first-reading position; the row becomes "Council position adopted; Parliament second reading pending; not in force". The row's dependents are AF-05 (customer step-up at C-03), AZ-11 (payment authorization at the payments service with C-15), the risk engine C-05 and the passkey service C-08.
2. **Trigger and impact analysis (identity architecture with compliance).** The row crossed a trigger (a stable text exists), so a review opens. Architects and compliance read the SCA provisions of the agreed text against the current design: Enterprise One's customer step-up uses a passkey with user verification (possession plus inherence or knowledge) bound to the payment's `authorization_details` (Chapters 7, 15 and 20). The analysis records three findings: the design already meets two-element SCA and dynamic linking; the two-inherence option is not needed; the timeline depends on entry into force, which is unknown.
3. **Decision (architecture review board).** The board records a Proposed ADR: "No change to AF-05 before the Official Journal text and the EBA guidelines; prepare policy for exemption changes behind configuration". The ADR is not accepted, because the legal text that justifies it is not final.
4. **Preparation (C-14 → C-15, C-03).** The policy team adds the PSR's expected exemption thresholds to the AZ-11 policy package as inactive rules with tests, and C-03's step-up configuration gains a feature flag for the new rules. Nothing changes in production.
5. **Status change (watch).** When Parliament has approved the Council's position at second reading and the regulation is published in the Official Journal, the watch records the identifier, entry-into-force date and the application date 21 months later (the expected period). The ADR's justification is now law; the board accepts it with the dates.
6. **Guidelines (watch).** Within 18 months of entry into force, the EBA issues SCA guidelines. The watch triggers a second review; the policy rules are adjusted to the guidelines and their tests updated.
7. **Activation (C-14 → C-15, C-03).** On the application date the feature flag is switched by the normal change process; the policy bundle is signed and distributed (Chapter 25), and C-03 issues step-up challenges under the new rules.
8. **Evidence (C-38, C-29).** Every payment authorization record carries `acr`, `amr`, the exemption applied (if any) and the policy revision (Chapter 55). Compliance adds an evidence query for the PSR row of the mapping: authentications per method, exemptions per type, fraud rates by exemption.
9. **Audit.** When the supervisor or an auditor asks how Enterprise One meets the PSR's SCA rules, the answer is the ADR (why), the policy package and its tests (what), the change record (when) and the evidence query (proof).

**Failure branch — building on the agreed text as if it were law.** Suppose a product team, eager to reduce friction, had switched the two-inherence option on in May 2026, citing the agreed text. Until publication, the text is not law and the EBA guidelines that will interpret it do not exist; the legal basis for the authentications would be PSD2's RTS, which the change may not satisfy. If the final text or the guidelines then differ, Enterprise One would have both a compliance gap and a customer-facing rollback. The watch prevents this by construction: the ADR stays Proposed, production rules stay behind a flag, and the inventory row shows "not in force". The general lesson is the same as for Internet-Drafts in Section 61.6: a stable text is not a final status.

```mermaid
sequenceDiagram
    autonumber
    participant W as Standards and regulatory watch
    participant A as Identity architecture and ARB
    participant P as C-14 policy and C-15 decision
    participant I as C-03 customer IdP
    participant E as C-38 and C-29 evidence
    participant R as Supervisor or auditor
    W->>W: Council publishes agreed PSR text (23 Apr 2026)
    W->>A: Trigger - stable text, dependents AF-05 and AZ-11
    A->>A: Impact analysis - design meets two-element SCA
    A->>P: Proposed ADR - prepare rules behind a flag
    P->>P: Inactive rules with tests in the AZ-11 package
    A->>I: Step-up feature flag added, off
    Note over A,I: Failure branch - enabling rules before the law applies
    W->>A: Official Journal publication fixes dates
    A->>A: ADR accepted with dates
    W->>A: EBA guidelines published
    A->>P: Adjust rules to the guidelines
    P->>I: Application date - flag switched by change process
    I->>E: Payment authorizations with acr, amr, exemption, policy revision
    R->>E: How do you meet the PSR SCA rules
    E->>R: ADR, policy tests, change record, evidence query
```
<!-- html-figure: ch61-mmd-1 -->

*Figure 61.3 — A regulatory change through Enterprise One: from the agreed PSR text to audited evidence (steps after 24 November 2026 are illustrative).*

### 61.5.2 One control, many citations

A SOC 2 auditor, a PCI DSS assessor and the DORA supervisor each ask about access reviews in the same quarter. The mapping of Table 61.5 sends all three to the same control: certification campaigns in C-11 (Chapter 42) for AZ-04 entitlements, with the evidence query of Chapter 55's Section 55.5.2. The query returns campaigns, reviewers, decisions and revocation latency once; each requester receives the same records with their own clause in the cover note (PCI DSS 7.2.4, SOC 2 CC6.3, RTS 2024/1774 Article 21). The DORA supervisor's question about review frequency for systems supporting critical or important functions is answered by the campaign schedule, which already runs six-monthly for those systems because the strictest requirement sets the cadence.

## 61.6 Failure modes

### 61.6.1 Operational failure modes

| Failure | Cause | Effect | Prevention |
|---|---|---|---|
| Stale status | Status copied from an old document or vendor slide | Implementation against a superseded draft; audit finding for an outdated citation | Dated inventory rows; monthly check of volatile rows |
| Draft dependency in a critical path | Building payments or federation on an Internet-Draft revision | Incompatible change in the next revision breaks partners | Pin the revision, isolate behind configuration, monitor the working group, plan a migration |
| "Compliant" product claims | Vendor states compliance without version, scope or test | Gap discovered at assessment | Require version, conformance test or certification, and scope in contracts |
| Mapping drift | Separate mappings per framework maintained by different teams | Same control evidenced inconsistently; contradictory answers to supervisors | One control set, one mapping (Table 61.5), one owner |
| Jurisdiction creep | New product launched into a market without a regulatory review | Unknown obligations (proofing, data localisation, SCA variants) | Watch inventory includes markets; product launch gate |
| Certificate scope misread | Supplier's ISO/IEC 27001 or SOC 2 scope excludes the identity service bought | False assurance about a critical supplier | Read scope and period; ask for bridge letters and the relevant system description |
| Regulation read as architecture | Copying a regulatory clause as a design ("MFA everywhere") | Weak designs that satisfy the words (SMS one-time passwords) and miss the intent | Map obligations to controls chosen by threat (phishing resistance, Chapter 5) |

*Table 61.6 — Failure modes of standards and regulatory management.*

### 61.6.2 Common mistakes

- Writing "the latest version" without a date or identifier.
- Treating an OpenID Implementer's Draft or an IETF WG draft as final because a major vendor ships it.
- Assuming a certification covers the deployment you bought rather than the product configuration that was tested.
- Implementing each regulation's evidence separately, so that the strictest cadence is applied nowhere.
- Forgetting that an RFC is immutable: errata and updates live in other documents, which must be tracked too (RFC 10070 updates RFC 7521, 7522, 7523 and 9126).

## 61.7 Trade-offs

### 61.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Adopting a draft specification | Adopt now; pilot behind configuration; watch; reject | Adopt now only when no final alternative exists and the interface is internal or bilateral; pilot when partners or vendors are converging | Migration work at each incompatible revision; vendor lock-in to a pre-standard version |
| Base specification or profile | Base; published profile; own profile | Use a published profile (FAPI 2.0, HAIP) for external interoperability; an own profile only for internal interfaces | Profiles restrict options and some products; own profiles need maintenance |
| Certification | Formal certification; self-assessment against the criteria; none | Certify where customers or regulators rely on it (SOC 2, PCI DSS, OpenID certification for the customer OP) | Assessment cost and scope management |
| Control framework | One unified control set mapped to all frameworks; per-framework controls | Unified control set for any firm with more than two frameworks in scope | Up-front mapping work; a mapping owner |
| Regulatory interpretation | Wait for guidelines; act on the legal text; act on industry consensus | Prepare from the text, activate on application, adjust to guidelines (Section 61.5.1) | Rework when guidelines differ |

*Table 61.7 — Standards and regulation decisions.*

### 61.7.2 Comparison with alternatives

Commercial **common control frameworks** offer a pre-built mapping of hundreds of regulations onto a generic control list. They save research and are a reasonable starting point for a GRC team; their weakness for identity is that the controls are generic ("MFA is implemented") rather than architectural ("AF-01 with device-bound passkeys at AAL2"), so they cannot tell a supervisor *which* mechanism satisfies the obligation. Enterprise One uses one as an index and keeps its own control set as the target. A **regulation-first** organisation, where compliance teams write requirements and architecture implements them, is simpler to govern and produces the failure of the last row of Table 61.6.

### 61.7.3 When not to use it

- **A full standards watch for a small firm.** A company that buys one SaaS identity provider and builds no protocols needs the vendor's certification and a yearly review, not an inventory of drafts. Use the vendor's conformance and compliance reports instead.
- **Adopting drafts in regulated payment paths.** Where a failed authentication has legal consequences, build on final specifications and profiles; pilot drafts on internal or low-risk paths first. Transaction tokens inside Enterprise One are acceptable (Chapter 30); a draft authorization grant on the payment path is not.
- **Certification as a security goal.** An ISO/IEC 27001 certificate or a SOC 2 report is not a substitute for threat-driven design; use the threat models of each chapter's Security part to choose controls, and certification to evidence them.
- **Exhaustive mapping matrices.** Mapping every clause of every framework to every control produces a document nobody reads. Map the themes that identity controls answer (Table 61.5) and leave the rest to the GRC tool.
- **Profiles you cannot test.** Requiring a profile that has no conformance tests or certification programme adds words to contracts without assurance; prefer profiles with tests (FAPI 2.0 and OpenID Connect have OpenID certification).

## 61.8 Production reality

### 61.8.1 Ownership at Enterprise One

The identity architecture function owns the standards inventory and the watch; compliance owns regulatory interpretation; the GRC team owns the mapping tool; control owners (Chapter 62's RACI) own evidence. A monthly forty-five-minute review walks the volatile rows; a quarterly review walks the rest and reports to the identity steering group. Legal counsel signs off interpretations that change customer-facing behaviour.

### 61.8.2 Measurement

Enterprise One tracks (values illustrative): the share of inventory rows checked within their cadence (target 100% for volatile rows); the number of production dependencies on Internet-Drafts, each with an owner and exit plan (for example Transaction Tokens inside the mesh, Chapter 30; ID-JAG in the agent pilot, Chapter 52A; SD-JWT VC at the wallet verifier, Chapter 50); the number of controls with a single evidence query; and the time from a trigger to a recorded decision.

### 61.8.3 Supplier management

Every identity supplier contract states the specification versions supported, the conformance or certification evidence provided, the notice period for dropping a version, and the right to receive SOC 2 or ISO/IEC 27001 evidence with scope. Supplier statements of "support" for a draft specification are recorded with the draft revision.

## 61.9 Security

| Category | Content |
|---|---|
| Assets | The correctness of the architecture's dependencies on standards; regulatory standing; evidence integrity |
| Threat actors | External attackers exploiting specification-level flaws or legacy profiles; vendors overstating conformance; insiders bypassing controls that only exist on paper |
| Entry points | Optional features of base specifications; downgrade to older protocol versions; unpinned draft revisions; supplier components outside certified scope |
| Trust boundaries | TB-7 partners (profiles decide what partners may send); TB-2W/TB-2C planes (different regulators); TB-9 custody (cryptographic standards) |
| Attack scenarios | Downgrade from a profile to the base specification (Tampering); implementing a vulnerable optional mode allowed by a base specification (Elevation of privilege); evidence assembled per framework and inconsistent (Repudiation); a supplier's uncertified component on a critical path (Spoofing) |
| Preventive controls | Profiles (FAPI 2.0, HAIP) at external boundaries; pinned versions; conformance testing in CI; contract terms |
| Detective controls | Configuration drift detection against the profile; evidence completeness checks (Chapter 55) |
| Recovery | Version rollback plans for every draft dependency; supervisor communication plan for compliance gaps (Chapter 56) |

*Table 61.8 — Threat model of standards and regulatory dependencies.*

## 61.10 Practice

### 61.10.1 Practical implementation: exercises

This chapter has no laboratory. Its practice is desk work with live sources: the exercises below use the IETF Datatracker, openid.net, the W3C technical reports index, the FIDO specifications pages, NIST CSRC and EUR-Lex. Lab 44's evidence pack (Chapter 55) shows how a mapped control becomes a query.

### 61.10.2 Exercises

1. Choose five rows of Figure 61.1 and re-check them today. Record the status, the date and the source. Which changed since 24 November 2026, and what would each change trigger at Enterprise One?
2. Add a row to Table 61.5 for "external partner federation" (AF-06, TB-7). Which frameworks impose requirements on it, and where?
3. A vendor states that its gateway "supports OAuth 2.1". Write the three questions you ask before believing it.
4. Write the inventory row for the EUDI Wallet acceptance obligation, including its dependents and next events.

### 61.10.3 Investigation: the status history of one specification

Take `draft-ietf-oauth-status-list` (Token Status List) on the IETF Datatracker. Reconstruct its history from individual draft to working-group adoption, last call, IESG approval and the RFC Editor queue, using the document's history tab. Then find every place this book states its status (Chapters 15 and 50, the standards catalogue and the research register). Questions: (a) At which revision would an implementer have been safe to build on its wire format, and why? (b) Did any statement in the book become stale between its writing and today? (c) What would Enterprise One's watch have triggered at each state change?

### 61.10.4 Architecture challenge

Enterprise One plans to launch a lending product in a non-EU market within 18 months. Design the regulatory intake: which questions the watch must answer before the architecture review (proofing requirements, authentication rules, data localisation, incident reporting, supervisor expectations for outsourcing), how new obligations enter Table 61.5, which controls might need a new variant (for example a local proofing provider behind C-03), and what you would refuse to start building before the answers are known.

### 61.10.5 Review questions

1. What is the difference between an OpenID Final and an IETF Proposed Standard, and why can both be built on?
2. Why does FAPI 2.0 matter more for interoperability than OAuth 2.0 alone?
3. What is the status of the PSR on 24 November 2026, and why does Enterprise One not act on it yet?
4. Name three identity obligations of DORA's RTS 2024/1774 Article 21.
5. Why map obligations to controls rather than controls to obligations?
6. What does a SOC 2 report tell you about a supplier's identity service, and what does it not?

## Key takeaways

- Standards say how; regulation says what and who answers for it; architecture chooses standards that meet regulated outcomes and records why.
- Status is a dated fact read from the issuing body; "final" means different things in different bodies.
- The core identity standards are final; the edges — workload, agents, constrained credentials, enterprise profiles — are drafts.
- For Enterprise One in November 2026: PCI DSS v4.0.1, DORA and its RTS, NIS2, PSD2 SCA (with the PSR pending), eIDAS 2.0 wallet acceptance by December 2027, GDPR, SOC 2 and SOX 404 bind the identity architecture, with the AMLR, the RBI's directions, the DPDP Act and the US CIP rule shaping proofing and customer authentication.
- Keep one control set and let each framework point at it; evidence comes from one pipeline.

## Further reading

- The Standards index in the back matter — every standard the book cites, with its status.
- Chapter 55, Section 55.4.8 — record-level evidence for PCI DSS, SOC 2, DORA and NIS2 controls.
- NIST, *SP 800-63-4 Implementation Resources* — conformance criteria and implementation notes for Revision 4.
- Kantara Initiative — Service Assessment Criteria for SP 800-63-4, as described in Biometric Update (17 July 2026).

## Official references

- IETF Datatracker — SCIM and SPICE working-group document lists: https://datatracker.ietf.org/wg/scim/documents/, https://datatracker.ietf.org/wg/spice/documents/ (accessed 2026-11-24); OAuth and WIMSE documents as cited in Chapters 13, 29, 50 and 52A.
- OpenID Foundation — IPSIE specifications: https://openid.net/wg/ipsie/specifications/ (accessed 2026-11-24); other OpenID specifications as cited in Chapters 16, 20, 26, 40A and 50.
- FIDO Alliance — specifications download and Credential Exchange specifications: https://fidoalliance.org/specifications/download/ (accessed 2026-11-24).
- NIST — SP 800-63-4 (https://csrc.nist.gov/pubs/sp/800/63/4/final); CSF 2.0, NIST CSWP 29 (https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf); SP 800-53 Rev. 5 (https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) (accessed 2026-11-24).
- ISO/IEC DIS 29115 project record (Institute for Standardization of Serbia mirror): https://iss.rs/en/project/show/iso:proj:89526 (accessed 2026-11-24).
- PCI SSC — "Request for Comments: PCI Data Security Standard (PCI DSS) v4.0.1": https://blog.pcisecuritystandards.org/request-for-comments-pci-data-security-standard-pci-dss-v4.0.1 (accessed 2026-11-24).
- EUR-Lex — Regulation (EU) 2022/2554 (DORA); Commission Delegated Regulations (EU) 2024/1774 and 2025/301; Directive (EU) 2022/2555 (NIS2); Regulation (EU) 2024/1183 (eIDAS 2.0); Regulation (EU) 2016/679 (GDPR); Commission Delegated Regulation (EU) 2018/389 — as cited in Chapters 11, 51 and 55.
- European Commission — "European Digital Identity Regulation": https://digital-strategy.ec.europa.eu/en/policies/eudi-regulation (accessed 2026-11-24).
- PSD3 and PSR status — Addleshaw Goddard, "PSD3: a new era for EU payment services regulation" (September 2026); Alston & Bird advisory (20 October 2026): https://www.alston.com/en/insights/publications/2026/10/psd3-psr-europe-business-operations (accessed 2026-11-24); Council of the EU, voting result 15154/26 (30 October 2026): https://data.consilium.europa.eu/doc/document/ST-15154-2026-INIT/en/pdf and cover note 15729/26 (11 November 2026): https://data.consilium.europa.eu/doc/document/ST-15729-2026-INIT/en/pdf (accessed 2026-11-24).
- Reserve Bank of India — (Authentication mechanisms for digital payment transactions) Directions, 2025, RBI/2025-26/79, 25 September 2025: https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12898&Mode=0 (accessed 2026-11-24); KYC Directions, 2025 (for example Master Direction 13040): https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=13040 (accessed 2026-11-24); DPDP Rules, 2025 phasing — AZB & Partners (19 November 2025): https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/ (accessed 2026-11-24).
- Kantara Initiative criteria for SP 800-63-4 — Biometric Update, 17 July 2026: https://www.biometricupdate.com/202607/kantara-updates-digital-identity-certification-criteria-for-latest-nist-revision (accessed 2026-11-24).
