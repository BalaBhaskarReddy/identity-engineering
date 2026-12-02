# Chapter 15 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All TOC topics incl. RFC 9701, CIMD, attestation-based client auth, identity chaining, RFC 9728, GNAP. PAR covered only with RAR (owned by Ch 14); transaction tokens → Ch 30. |
| 2 Technical accuracy | Pass (self), ◐ | Identity chaining status ✔ (C15-01), CVE-2025-55241 ✔ (C15-02), attestation draft ✔ (C15-03), RFC 10070 ✔ (catalogue), MCP CIMD preference ✔ (catalogue). RFC parameter details, RFC 9701 encryption, RFC 7009 grant revocation wording, RFC 9728 resource check, GNAP date and vendor OBO ◐ (C15-04). |
| 3 Security | Pass (self) | Threat-model table; attack points in 15.4.1, 15.4.5 and Figure 15.2. |
| 4 Diagrams | Pass | Mermaid 15.1 parses; interactive 15.2 (delegation and chaining) runs without script errors, static table provided. |
| 5 Implementation | Pass | Lab 50: 16 tests; Listing 15.1 verbatim. Deviation: Python instead of the Java stack. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: RFC 8693 §4.1 nested `act` semantics and §4.4 `may_act`; RFC 7009 §2.1 cascading revocation; RFC 9728 §3.3 resource validation; identity-chaining draft claims transcription rules.

## Independent review — disposition (v0.1.1, 2026-11-21)

Independent review: `ch15-independent-review.md` (APPROVE WITH MINOR REVISIONS; 4 Minor, 2 Nit). v0.1.0 archived in `archive/ch15-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R15-01 – R15-04 | Fixed. |
| R15-05 | Fixed; register C15-04 ✔. |
| R15-06 | Not fixed — Phase 6. |

Lab 50: 16 tests; Listing 15.1 verbatim; Mermaid 1/1. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch15-v0.1.1-rules/`.

**Added or changed**

- Section 15.2.1 Where this sits: Figure 15.0, CD-5 highlight (`ch15-where`; C-03, P-CALLER, C-17, C-18, SVC, C-34, C-15) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 15.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 15.5.2 (new); 15.5.1 now points to FS-10: seven numbered steps of identity chaining to a partner bank: local token, RFC 8693 exchange at C-17 with per-partner trust record and scope intersection, JWT grant with sole audience and jti, RFC 7523 presentation with client authentication, partner AS checks (issuer trust, sole audience as a profile choice, expiry, one-time jti, recorded subject mapping, scope ceiling), domain-B token and call, records on both sides; failure branch: replayed grant and a compromised domain-A key bounded by subject mapping and scope ceiling (Lab 50 message quoted). N.5 prose 156 → 796 words.
- Section 15.7.3 When not to use it: token exchange on every internal hop; impersonation; RAR for coarse access; introspection for every API (with the JWT-versus-opaque pointer to Ch 12A); open DCR; chaining without subject-mapping agreements; GNAP in production.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-15, C-22, C-34, C-38, C-29, AZ-02, AZ-11).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 15.1.1 |
| Rule 1 — where to use / not use | 15.7.1; 15.7.3 |
| Rule 2 — N.2.1 Where this sits | 15.2.1, Figure 15.0 (CD-5) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 15.5.2 (new); 15.5.1 now points to FS-10 |
| Rule 3 — canonical diagrams only for architecture | Figure 15.0 only; Figures 15.1–15.2 are a stepper and a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 15.5.2 (new); 15.5.1 now points to FS-10 |
| Rule 4 — flagship scenario | Applies FS-10 (owner Ch 28): 15.5.1 is the token-service view and now points to Section 28.5 |
| Rule 5 — When not to use it (≥3, with alternatives) | 15.7.3 |
| Rule 5 — conditions and costs; belief corrections | JWT-versus-opaque (owner Ch 12A) stated as a conditional trade-off and pointed to the owner |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Chaining checks match `labs/lab-50-token-exchange/src/exchange_lab.py` (chaining_grant, jwt_bearer: trusted issuer, audience exactly the AS issuer, jti one-time, subject map, scope intersection).
- The sole-audience requirement was first attributed to RFC 10070; corrected during the check to a profile choice, because RFC 10070's sole-audience rule binds client-authentication assertions (Section 15.4.6; independent-review correction of 2026-11-21 preserved).
- Per-partner trust records and introspection policy restate Section 15.8.1.
- Identifiers: C-03, C-15, C-17, C-18, C-22, C-29, C-34, C-38, AF-15, AF-16, AF-17, AZ-02, AZ-11, TB-7, TB-10.

**Status: COMPLETE (v0.2.0)**
