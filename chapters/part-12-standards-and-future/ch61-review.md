# Chapter 61 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE v1.0.0 after the independent review of 2026-11-24 (below)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Spec topics: NIST SP 800-63 (61.4.3), SP 800-207 (Table 61.3), ISO 27001/27002 (61.4.4), ISO 29115 (61.4.3), SOC 2, PCI DSS, GDPR (61.4.5), OWASP ASVS and API Top 10 (Table 61.3), FIDO, W3C, IETF, OASIS, OpenID, CNCF (61.4.1–61.4.2), regulatory compliance mapping (61.4.7). Also SPICE/WIMSE, IPSIE, Kantara, DORA, NIS2, PSD2/PSR, eIDAS 2.0, SOX, US federal, AMLR, RBI, DPDP, US CIP. |
| 2 Technical accuracy | Pass (self) | Every status from catalogue ✔ rows or new checks C61-01…C61-16; ◐ only C61-07 (27002 titles), C61-17 (process descriptions), C61-18 (catalogue identifiers). |
| 3 Standards | Pass | Status labels per editorial §6 with dates; drafts cited with revision; PSR stated as not in force with dated absence of OJ publication; discrepancy (FIDO page label) explained in 61.4.2. |
| 4 Diagrams | Pass | Figure 61.0 (ch61-where, CD-1); interactive 61.1 (ch61-standards board, filter by body), 61.2 (ch61-mapping cards); Mermaid 61.3 sequence (ch61-mmd-1) with failure-branch note. |
| 5 Implementation | Pass (n/a) | No lab; exercises with live sources. |
| 6 Security | Pass | Table 61.8 threat model of standards/regulatory dependencies with STRIDE. |
| 7 Operations | Pass | 61.4.6 watch process; 61.8 ownership, measurement, supplier management; Table 61.6 failure modes. |
| 8 Cross-references | Pass | Ch 4, 5, 8, 11, 13–20, 26–27, 29–30, 37, 40A, 41–43, 45–46, 50–52A, 55–57, 60A, 62–63; Ch 55 Table 55.3 cross-referenced, not repeated. |
| 9 Editorial | Pass | Tables 61.1–61.8; acronyms added (SPICE, PSR, PSD3, DPDP, RBI, AMLR, CSF, SAC, ISMS, CIP). |
| 10 Independent review | Pass (2026-11-24, below) | Single agent that did not draft the chapter |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 61.1.1–61.1.2: proprietary integration → open standards; checklist compliance → control frameworks → parallel mappings; limits stated. |
| Rule 1 — use / not | Table 61.7 decisions; 61.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 61.2.1 Figure 61.0 (CD-1) + paragraph naming C-01, C-03, C-06, C-07, C-08, C-11, C-13, C-15, C-22, C-26, C-30, C-34, C-37, C-38/C-29 with AF/AZ/LF/TB and the artefact at each interface. |
| Rule 2 — E1 flow before isolation | 61.5.1 regulatory-change walkthrough through the watch, ARB, C-14/C-15, C-03, C-38/C-29. |
| Rule 3 — canonical diagrams | CD-1 highlight; other figures are a status board, a comparison matrix and a sequence. |
| Rule 4 — complete walkthrough + failure branch | 61.5.1 nine steps (dates after 24 Nov 2026 labelled illustrative); failure branch: acting on the agreed text as if law. |
| Rule 4 — flagship | None owned; none applied. |
| Rule 5 — When not to use it; conditional claims | 61.7.3; conditions in 61.7.1–61.7.2. |
| Rule 5 — belief corrections | None assigned; none contradicted. |

**Open ◐ items:** C61-07 (ISO/IEC 27002 control titles), C61-17 (process descriptions in Table 61.2), C61-18 (ISO 27001/27002, PSD2 RTS identifier, GDPR date reused from catalogue ◐ rows).

**Self-review notes:** Consistency check against earlier chapters (61.4.8): no conflicts; Chapter 11 shows Enterprise One onboards customers in the EU, India and the US, so Indian and US instruments were added to Table 61.4 (an earlier draft sentence saying Enterprise One does not operate in India was removed before review). No earlier chapter modified. Catalogue rows updated: CTAP 2.2 (⚠ → ✔), CXF/CXP, PSD2 successor, ISO/IEC 29115, CSF 2.0, SP 800-53; new rows SPICE, RFC 9865, Kantara SAC, PSR, RBI, DPDP, AMLR.

Checks: `python3 publication/html/build.py` OK (70 chapters); `node /tmp/mmd/check.mjs` OK (1 block); `runpage.mjs` 0 errors on ch61–ch64 and index.html; balanced `<div>` on all site pages; `canonical.py --check` (70 variants) and `mmdfigs.py --check` (61 blocks) clean; `tools/listing.py` exit 0 (no listings); headless Chrome screenshots of the page and of each interactive figure inspected (explorer and recovery column subtitles shortened after inspection).

## Independent review (2026-11-24)

Reviewer: single agent that did not draft the chapter. Verdict: **APPROVE WITH MINOR REVISIONS** (Critical 0, Major 0, Minor 4, Nit 1); all applied → **COMPLETE v1.0.0**. Pre-review copy: `archive/ch61-v0.1.0-prereview/`.

**Status spot-checks (20, primary sources; register §2.22):** IETF OAuth (OAuth 2.1 -17; SD-JWT VC -27 in IESG evaluation; Token Status List and Identity Chaining in the RFC Editor queue; Txn-Tokens -11; ID-JAG -06; RFC 9901, RFC 10017 = BCP 212, RFC 10070), WIMSE arch -09, four SPICE drafts, RFC 9865, OpenID Finals (FAPI 2.0 ×3, SSF/CAEP/RISC — published 29 Aug 2025, OpenID4VCI/VP, HAIP, AuthZEN Jan 2026, Federation 1.1), IPSIE (no Implementer's Draft), WebAuthn L3 REC 25 Aug 2026, DID 1.1 CRS Mar 2026, CTAP 2.2/2.3/2.3.1, SP 800-53 5.2.0. All agree with the chapter. Regulation: PCI DSS 4.0.1, DORA + RTS, NIS2 (Arts 4, 21, 23, 41), PSD2 RTS 2018/389 (EUR-Lex), eIDAS 2.0, GDPR (EUR-Lex), SOX 404, AMLR Art 22(6)(b), RBI (rbi.org.in, primary), DPDP, US CIP — agree except as below.

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| IR61-01 | Minor | PSD3/PSR status stale: the Council adopted its first-reading position on 29 Oct 2026 (ST-15154-2026-INIT; COM(2026) 609); Parliament's second reading and OJ publication outstanding. | Fixed: Table 61.4 row, Figure 61.1 entry, walkthrough steps 1 and 5, official references; catalogue v0.2.5. |
| IR61-02 | Minor | Table 61.2 gave W3C a Proposed Recommendation stage; the W3C Process of 18 Aug 2025 has none. FIDO stage sequence not sourced. | Fixed: W3C row corrected; FIDO row now states the document labels used on the download pages. |
| IR61-03 | Minor | RBI KYC Directions "consolidated Oct 2026" not supported: the Directions were issued 28 Nov 2025 per class of regulated entity and updated (e.g. 18 Sep 2026). DPDP Rules day differs between sources (13 vs 14 Nov 2025). RBI cited via KPMG only. | Fixed: row reworded; DPDP "notified Nov 2025 (Gazette 13 Nov per legal commentary)"; RBI primary URLs added to official references. |
| IR61-04 | Minor | Gate 9: acronyms not expanded on first use (IESG, OASIS, JTC, WD/CD/DIS/FDIS, LAMPS, GLUE, VDC, AICPA, SOX, AMLA, CFR, EUDI). | Fixed in text; missing entries added to ACRONYMS.md. |
| IR61-05 | Nit | ISO/IEC 27002 note said control titles came from prior knowledge. | Fixed: titles verified against the published table of contents; note reworded. |

**◐ items:** C61-07, C61-17 and C61-18 resolved (RV12-05…07). DPDP notification day accepted with note (month verified; Gazette not fetched — RV12-03). SOC 2 criterion wording remains C55-06 (accepted with note in Chapter 55; listed in LOCAL_VALIDATION.md).

**Gate 11:** Rule 1 — 61.1.1–61.1.3, Table 61.7, 61.7.3 (five cases). Rule 2 — 61.2.1 Figure 61.0 (CD-1, `where("ch61-where")`), paragraph naming C-/TB-/AF-/AZ-/LF- with artefacts; E1 flow 61.5.1 before isolation. Rule 3 — CD-1 highlight; other figures are a board, a matrix and a sequence. Rule 4 — 61.5.1 nine steps with failure branch (agreed text treated as law); no flagship owned. Rule 5 — 61.7.3; conditional claims. All Enterprise One identifiers checked against ENTERPRISE_ONE.md (AP-xx used as principles). **All gates pass.**

Checks after the fixes: `python3 publication/html/build.py` OK (70 chapters); `node /tmp/mmd/check.mjs` OK on Chapters 61 and 62 (no Mermaid in 63, 64); `runpage.mjs` 0 errors on ch61–ch64, canonical.html and index.html; balanced `<div>` on all 72 site pages; `canonical.py --check` (70 variants) and `mmdfigs.py --check` (61 blocks) clean; `tools/listing.py` exit 0; standalone headless-Chrome renders of Figures 61.1, 61.2, 62.1, 63.1, 63.2, 64.1 and 64.2 inspected (complete at rest).
