# Chapter 12A — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 17 TOC topics. JWS JSON serialization and RFC 7797 summarised; SD-JWT → Ch 50; ML-DSA JOSE → Ch 60A. |
| 2 Technical accuracy | Pass (self), ◐ | rfc8725bis status ✔ (C12A-01); CVE-2022-21449 ✔ (C12A-03); RFC 9864/9964/10070 ✔ (catalogue). JOSE RFC dates, RFC 9068 required-claim list, RFC 8037, RSA1_5 guidance section and registered `typ` values from prior knowledge (◐, C12A-02). Header size limits stated as ◐. |
| 3 Security | Pass (self) | Attack catalogue (11 classes) and threat-model table; attack points flagged in 12A.4.1 and Figure 12A.3. |
| 4 Diagrams | Pass | Mermaid 12A.1 (validation order) and 12A.2 (issuance and rotation) parse; interactive 12A.3 (attack catalogue × 3 validators) runs without script errors, static table provided. |
| 5 Implementation | Pass | Lab 38: 20 tests; Listing 12A.1 verbatim (tools/listing.py). Deviation: Python only instead of Java, Go and Python. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: RFC 9068 §2.2 required claims; RFC 8725 §3.2 wording on RSA1_5; whether `typ` comparison must be case-insensitive (RFC 7515 §4.1.9); JWKS refresh-on-unknown-kid guidance in OIDC Core §10.1.1.

## Independent review — disposition (v0.1.1, 2026-11-21)

Independent review: `ch12a-independent-review.md` (APPROVE WITH MINOR REVISIONS; 2 Minor, 2 Nit). v0.1.0 archived in `archive/ch12a-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R12A-01 | Fixed; register C12A-02 ✔. |
| R12A-02 | Fixed. |
| R12A-03 | Kept ◐ (operational, peripheral). |
| R12A-04 | Not fixed — Phase 6. |

Lab 38: 20 tests; Listing 12A.1 verbatim; Mermaid 2/2; Figure 12A.3 regenerates unchanged. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch12a-v0.1.1-rules/`.

**Added or changed**

- Section 12A.2.1 Where this sits: Figure 12A.0, CD-3 highlight (`ch12a-where`; CLIENT, C-01, C-03, RP, API, SESS) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 12A.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 12A.5.3 (new): seven numbered steps of one access token: RFC 9068 claims with cnf.jkt, signing, DPoP presentation, gateway validation in Figure 12A.1 order, service re-validation and claims as C-15 inputs (AZ-02), the revocation gap after a stolen-phone report (CAEP or DPoP as the only closers; opaque/introspection as the alternative), records by jti; failure branch: decode-without-verify behind the gateway, closed by service re-validation and mesh admission by SPIFFE ID (AZ-06). N.5 prose 154 → 766 words.
- Section 12A.7.3 When not to use it: the mandatory correction 'JWTs are not automatically better than opaque tokens' (revocation, size, claim leakage, validation mistakes, each with the alternative), then JWT session cookies, HS256 between parties, long-lived credentials, own JWT libraries.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-15, C-21, C-30, C-38, AF-04, AZ-02, AZ-06).
- Section 12A.8.1 'Verifiers' clarified: services behind the gateway re-validate signature and audience (previously 'audience'), consistent with the new walkthrough's failure branch.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 12A.1.1–12A.1.2 |
| Rule 1 — where to use / not use | 12A.7.1; 12A.7.3 |
| Rule 2 — N.2.1 Where this sits | 12A.2.1, Figure 12A.0 (CD-3) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 12A.5.3 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 12A.0 only; Figures 12A.1–12A.3 are a decision flow, a sequence and a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 12A.5.3 (new) |
| Rule 4 — flagship scenario | None owned; applies FS-04 (Ch 14) and FS-09 (Ch 10) by reference |
| Rule 5 — When not to use it (≥3, with alternatives) | 12A.7.3 |
| Rule 5 — conditions and costs; belief corrections | JWTs are not automatically better than opaque tokens — owner; present in full in 12A.7.3 |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- RFC 9068 claim set, typ at+jwt, ES256 and the five-minute illustrative lifetime restate Section 12A.8.1 (register C12A-02). DPoP header scheme and cnf.jkt restate Chapter 14.
- Opaque-token introspection (RFC 7662) restates Section 12A.7.2 and Chapter 15. CAEP behaviour at C-18 restates Chapter 10 Section 10.8.1.
- The 12A.8.1 clarification (signature and audience re-validated behind the gateway) was checked for contradictions: no other chapter states that services skip signature validation.
- Identifiers: C-03, C-15, C-18, C-21, C-30, C-38, AF-04, AZ-02, AZ-06.

**Status: COMPLETE (v0.2.0)**

*Follow-up (2026-11-23, during the Chapter 14–15 retrofit):* Section 15.8.1 states that Enterprise One's payments and administrative APIs introspect tokens. The 12A.5.3 walkthrough originally used the payments API as an example of local JWT validation; it now uses the accounts API and names the introspection choice for payments explicitly. Status unchanged.
