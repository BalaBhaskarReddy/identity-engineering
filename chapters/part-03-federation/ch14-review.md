# Chapter 14 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 15 TOC topics incl. RFC 9207 and Token Binding (historical). Browser/native patterns → Ch 46; FAPI 2.0 → Ch 20; partner Private Key JWT → Ch 34. |
| 2 Technical accuracy | Pass (self), ◐ | OAuth 2.1 status ✔ (C13-01); RFC 10070 rules ✔ (catalogue); FAPI 2.0 SP Final ✔. RFC dates, DPoP parameters (`DPoP-Nonce`, `dpop_jkt`), PAR metadata name, RFC 9700 requirement wording, JARM date, Token Binding history and the research behind RFC 10070 ◐ (C14-01, C14-02). Dirty dancing details ◐ (C14-03). |
| 3 Security | Pass (self) | Threat-model table; attack points in 14.4.4 and Figure 14.2. |
| 4 Diagrams | Pass | Mermaid 14.1 parses; interactive 14.2 (attacks × 3 profiles) runs without script errors, static table provided. |
| 5 Implementation | Pass | Lab 05 hardening: 14 tests (27 total); Listing 14.1 verbatim. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: RFC 9449 §4.3 checks and `htu` normalisation; RFC 9700 §2.1.1 PKCE downgrade wording; RFC 8705 §3 binding semantics; RFC 10070 text on `typ` (SHOULD) and sole-audience (MUST).

## Independent review — disposition (v0.1.1, 2026-11-21)

Independent review: `ch14-independent-review.md` (APPROVE WITH MINOR REVISIONS; 3 Minor, 2 Nit). v0.1.0 and the pre-fix Lab 05 source/README archived in `archive/ch14-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R14-01 | Fixed: chapter and Lab 05 comment/README state that refusing untyped assertions is Enterprise One's profile, not an RFC 10070 requirement (behaviour unchanged; 27 tests pass). |
| R14-02 – R14-04 | Fixed; register C14-01..03 ✔. |
| R14-05 | Not fixed — Phase 6. |

**Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch14-v0.1.1-rules/`.

**Added or changed**

- Section 14.2.1 Where this sits: Figure 14.0, CD-3 highlight (`ch14-where`; P-USER, PLAT, CLIENT, C-03, C-08, SESS, API, C-05) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 14.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 14.5.3 (new, flagship FS-04): ten numbered steps of the mobile app calling the payments API: DPoP key in the keystore, PAR with dpop_jkt and one-time request_uri, authorization with passkey and C-05, claimed HTTPS redirect with state and iss checks, token request with DPoP proof, issuance with cnf.jkt and bound rotated refresh token, API call with ath, gateway token-and-proof validation (AZ-01), payments-service introspection and C-15 decision (AZ-02), records; failure branches: replayed stolen token (refused without the key) and on-device malware (binding confines but does not stop). N.5 prose 113 → 950 words.
- Section 14.7.3 When not to use it: DPoP in a browser-only client as an XSS defence; mTLS through TLS-terminating intermediaries; JAR/JARM everywhere; full FAPI 2.0 for low-risk internal apps; sender-constraining against on-device malware; static client secrets.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-05, C-08, C-15, C-38, C-29, AZ-01, AZ-02).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 14.1.1 (a decade of OAuth attacks, separate BCP documents) |
| Rule 1 — where to use / not use | 14.7.1; 14.7.3 |
| Rule 2 — N.2.1 Where this sits | 14.2.1, Figure 14.0 (CD-3) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 14.5.3 (new, flagship FS-04) |
| Rule 3 — canonical diagrams only for architecture | Figure 14.0 only; Figures 14.1–14.2 are a sequence and a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 14.5.3 (new, flagship FS-04) |
| Rule 4 — flagship scenario | Owner of FS-04 — complete walkthrough in 14.5.3; Ch 45 and 46 extend |
| Rule 5 — When not to use it (≥3, with alternatives) | 14.7.3 |
| Rule 5 — conditions and costs; belief corrections | JWT-versus-opaque (Ch 12A) consistent: the payments API introspects, per Section 15.8.1 |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- PAR, PKCE, RFC 9207, DPoP (proof claims htm/htu/iat/jti/ath, dpop_jkt, cnf.jkt, token_type DPoP) restate Sections 14.4.1–14.4.4 and Figure 14.1 (register C14-01/02).
- Step 9 corrected during the check: Enterprise One's payments APIs introspect with a five-second cache (Section 15.8.1), so the first draft's 'validates the token again locally' was replaced. The same inconsistency was found and fixed in Chapter 12A's walkthrough, whose example now uses the accounts API.
- Claimed HTTPS redirects and the five-minute lifetime restate Section 14.8.1. No new external facts.
- Identifiers: C-03, C-05, C-08, C-15, C-18, C-29, C-38, AF-04, AZ-01, AZ-02, TB-1, TB-3.

**Status: COMPLETE (v0.2.0)**
